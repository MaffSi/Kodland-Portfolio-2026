import curses, math, time, random


FPS = 20
GRAVIDADE = 0.205
PULO = -1.1
VEL_MAX = 1.4
LARGURA_CANO = 3
ALTURA_BURACO = 6
VEL_CANO = 0.7
ESPACO_CANOS = 22


def criar_cano(altura, largura):
    buraco = random.randint(2, max(2, altura - ALTURA_BURACO - 3))
    return {"x": float(largura - 2), "buraco": buraco, "pontuado": False}


def desenhar_texto(stdscr, y, x, texto, estilo=0):
    altura, largura = stdscr.getmaxyx()
    if 0 <= y < altura and 0 <= x < largura - 1:
        try:
            stdscr.addstr(y, x, texto[: largura - 1 - x], estilo)
        except curses.error:
            pass


def main(stdscr):
    # Configuração inicial do terminal
    curses.curs_set(0)
    stdscr.keypad(True)  # Para ler setas do teclado

    # Cores (com fallback caso o terminal não suporte)
    if curses.has_colors():
        curses.start_color()
        curses.use_default_colors()
        curses.init_pair(1, curses.COLOR_YELLOW, -1)  # Pássaro
        curses.init_pair(2, curses.COLOR_GREEN, -1)   # Canos
        curses.init_pair(3, curses.COLOR_RED, -1)     # Game Over
        curses.init_pair(4, curses.COLOR_CYAN, -1)    # Placar
        cor_passaro = curses.color_pair(1) | curses.A_BOLD
        cor_cano = curses.color_pair(2) | curses.A_BOLD
        cor_gameover = curses.color_pair(3) | curses.A_BOLD
        cor_placar = curses.color_pair(4) | curses.A_BOLD
    else:
        cor_passaro = cor_cano = cor_gameover = cor_placar = curses.A_NORMAL

    recorde = 0

    # Loop de partidas (permite jogar de novo sem fechar o programa)
    while True:
        stdscr.nodelay(True)
        altura, largura = stdscr.getmaxyx()

        # Evita morte instantânea se o terminal estiver muito pequeno
        if altura < 10 or largura < 30:
            stdscr.erase()
            desenhar_texto(stdscr, 0, 0, "Aumente o terminal (min 30x10). [q] Sair")
            stdscr.refresh()
            if stdscr.getch() == ord("q"):
                return
            time.sleep(0.1)
            continue

        tela_toda = largura - 1
        bird_x = 10
        bird_y = float(altura // 2)
        vel = 0.0
        score = 0
        vivo = True
        esperando = True
        tick = 0
        canos = [criar_cano(altura, largura)]

        while vivo:
            inicio_frame = time.time()
            altura, largura = stdscr.getmaxyx()
            tela_toda = largura - 1
            tick += 1

            # 1. Entrada do teclado
            tecla = stdscr.getch()
            if tecla == ord("q"):
                return
            if tecla in (ord(" "), curses.KEY_UP, ord("w")):
                esperando = False
                vel = PULO

            # 2. Física do pássaro e canos
            if esperando:
                # Fica voando sozinho no meio da tela até o primeiro comando
                bird_y = (altura // 2) + math.sin(tick * 0.25)
                by = int(round(bird_y))
            else:
                vel = min(vel + GRAVIDADE, VEL_MAX)
                bird_y += vel

                # 3. Atualiza canos e pontuação
                for cano in canos:
                    cano["x"] -= VEL_CANO
                    if not cano["pontuado"] and cano["x"] + LARGURA_CANO < bird_x:
                        cano["pontuado"] = True
                        score += 1

                # Remove o primeiro cano se já saiu de cena
                if canos and canos[0]["x"] + LARGURA_CANO <= 0:
                    canos.pop(0)

                # Cria um novo cano quando o último já andou o suficiente
                if not canos or canos[-1]["x"] < largura - ESPACO_CANOS:
                    canos.append(criar_cano(altura, largura))

                # 4. Colisão (teto, chão e canos)
                by = int(bird_y)
                if by <= 0 or by >= altura - 2:
                    vivo = False

                for cano in canos:
                    cx = int(cano["x"])
                    if cx <= bird_x < cx + LARGURA_CANO:
                        if by < cano["buraco"] or by >= cano["buraco"] + ALTURA_BURACO:
                            vivo = False

            # 5. Desenho
            stdscr.erase()
            desenhar_texto(stdscr, 0, 0, "─" * tela_toda)
            desenhar_texto(stdscr, altura - 2, 0, "═" * tela_toda)

            if not esperando:
                for cano in canos:
                    cx = int(cano["x"])
                    buraco = cano["buraco"]
                    for y in range(1, altura - 2):
                        if y < buraco or y >= buraco + ALTURA_BURACO:
                            for dx in range(LARGURA_CANO):
                                col = cx + dx
                                if 0 <= col < largura - 1:
                                    desenhar_texto(stdscr, y, col, "█", cor_cano)

            if not vivo:
                desenho_passaro = "X"
            elif esperando:
                desenho_passaro = "^" if (tick // 5) % 2 == 0 else ">"
            else:
                desenho_passaro = "^" if vel < 0 else ">"

            by_desenho = max(1, min(altura - 3, by))
            desenhar_texto(
                stdscr,
                by_desenho,
                bird_x,
                desenho_passaro,
                cor_gameover if not vivo else cor_passaro,
            )

            if esperando:
                aviso = " Aperte [Espaço / W / ↑] para começar a voar! "
                desenhar_texto(
                    stdscr,
                    max(2, altura // 2 - 3),
                    max(0, (largura - len(aviso)) // 2),
                    aviso,
                    cor_placar,
                )

            desenhar_texto(
                stdscr,
                altura - 1,
                2,
                f"Pontos: {score}  |  Recorde: {recorde}  |  [Espaço / W / ↑] Pular  |  [q] Sair",
                cor_placar,
            )
            stdscr.refresh()

            # Controle de quadros
            decorrido = time.time() - inicio_frame
            if decorrido < 1 / FPS:
                time.sleep(1 / FPS - decorrido)

        # Atualiza recorde e exibe tela de Game Over
        if score > recorde:
            recorde = score

        msg_titulo = " GAME OVER! "
        msg_pontos = f" Pontos: {score}  |  Recorde: {recorde} "
        msg_opcoes = " [Espaço / r] Jogar de novo  |  [q] Sair "

        meio_y = altura // 2
        desenhar_texto(stdscr, meio_y - 1, max(0, (largura - len(msg_titulo)) // 2), msg_titulo, cor_gameover)
        desenhar_texto(stdscr, meio_y, max(0, (largura - len(msg_pontos)) // 2), msg_pontos, cor_placar)
        desenhar_texto(stdscr, meio_y + 2, max(0, (largura - len(msg_opcoes)) // 2), msg_opcoes)
        stdscr.refresh()

        # Pausa curta e limpa teclas acumuladas para não pular o Game Over sem querer
        time.sleep(0.25)
        curses.flushinp()
        stdscr.nodelay(False)

        while True:
            tecla = stdscr.getch()
            if tecla in (ord("q"), 27):  # q ou ESC
                return
            if tecla in (ord(" "), ord("r")):
                break


if __name__ == "__main__":
    curses.wrapper(main)