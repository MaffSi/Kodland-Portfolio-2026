import platform
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
BUILD_DIR = ROOT / "build"


def target_os() -> str:
    system = platform.system().lower()
    if system == "darwin":
        return "mac"
    if system == "windows":
        return "windows"
    if system == "linux":
        return "linux"
    raise RuntimeError(f"Sistema operacional não suportado: {system}")


def main() -> None:
    os_name = target_os()
    dist_dir = BUILD_DIR / os_name
    work_dir = BUILD_DIR / "_work" / os_name
    dist_dir.mkdir(parents=True, exist_ok=True)
    work_dir.mkdir(parents=True, exist_ok=True)

    if os_name == "windows":
        try:
            import _curses  # noqa: F401
        except ImportError:
            print("Instalando 'windows-curses' (necessário para curses no Windows)...")
            subprocess.check_call([sys.executable, "-m", "pip", "install", "windows-curses"])

    # No macOS, --onedir evita que o Gatekeeper reescaneie cada .so extraído
    # em /tmp a cada execução (o que atrasa muito o --onefile).
    mode_flag = "--onedir" if os_name == "mac" else "--onefile"

    cmd = [
        sys.executable,
        "-m",
        "PyInstaller",
        mode_flag,
        "--console",
        "--clean",
        "--noconfirm",
        "--name",
        "flappy",
        "--distpath",
        str(dist_dir),
        "--workpath",
        str(work_dir),
        "--specpath",
        str(work_dir),
        str(ROOT / "main.py"),
    ]

    print(f"Empacotando Flappy Bird para {os_name} ({mode_flag})...")
    subprocess.check_call(cmd)

    if os_name == "mac":
        output = dist_dir / "flappy" / "flappy"
    elif os_name == "windows":
        output = dist_dir / "flappy.exe"
    else:
        output = dist_dir / "flappy"
    print(f"\nPronto! Executável gerado em: {output}")


if __name__ == "__main__":
    main()
