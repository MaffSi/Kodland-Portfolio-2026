# Portfólio para Kodland

Um jogo simples, escrito em Python utilizando as bibliotecas:

- `curses` — para gerar a interface no terminal
- `math` — para as operações matemáticas
- `time` — para as operações envolvendo tempo
- `random` — para números randômicos

Esse jogo tem base direta no Flappy Bird e tem como objetivo maior demonstrar minhas habilidades com a linguagem Python.

## Como executar

**1ª Opção:** baixe o executável de acordo com seu sistema — Windows, Mac ou Linux (Debian Based) — e execute dando um duplo clique.

**2ª Opção:** baixe esse repositório, instale as dependências usando:

```bash
pip install -r requirements.txt
```

*PS: apenas para Windows (pois o `curses` não vem por padrão) ou se quiser gerar o executável com `package.py`.*

E rode o app com:

```bash
python main.py
```

## Capturas de tela

![Um terminal branco com uma seta amarela, em fundo branco](docs/tela_inicial.png)

![Um terminal branco com uma seta amarela, em fundo branco, e barras verdes simbolizando tubos, similar ao Flappy Bird](docs/jogo.png)

![Um terminal branco com uma seta amarela, em fundo branco, sobreposto por uma escrita em vermelho Game Over e logo abaixo dela um campo de pontos e recorde e a instrução aperte espaço ou r para jogar novamente](docs/game_over.png)
