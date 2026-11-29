#!/usr/bin/env python3
"""Instala todo lo que necesita el repo DENTRO de su carpeta, sin contraseñas ni
permisos de administrador. Mac, Windows (Git Bash / PowerShell), Linux y WSL.

    herramientas/py herramientas/instalar.py --comprobar   # solo dice qué hay y qué se instalará
    herramientas/py herramientas/instalar.py               # instala
Sin Python en el ordenador:  uv run --no-project --python 3.12 herramientas/instalar.py

Qué instala y dónde (todo en la carpeta del repo, se desinstala borrándola):
  .venv/          Python 3.12 con faster-whisper, numpy, fonttools, opencv…,
                  ffmpeg y ffprobe estáticos (con VideoToolbox en Mac y zscale en todos),
                  y Node + npx
  .agents/        las skills de HyperFrames (versión fijada en skills-lock.json)
Y en la caché del usuario: el modelo de Whisper (~1,5 GB) y el navegador que
HyperFrames usa para renderizar (también sirve para las portadas).

Nada toca el sistema: ni Homebrew, ni winget, ni apt, ni sudo.
"""
import json, os, re, shutil, subprocess, sys

for _f in (sys.stdout, sys.stderr):   # Windows: que los ✓ no rompan la consola
    try:
        _f.reconfigure(encoding="utf-8", errors="replace")
    except Exception:  # noqa: BLE001
        pass
os.environ.setdefault("PYTHONUTF8", "1")

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from sistema import RAIZ, SO, bin_venv, chrome, python_venv  # noqa: E402

NOMBRE = {"mac": "macOS", "windows": "Windows", "linux": "Linux", "wsl": "Windows con WSL (Linux)"}
EXE = ".exe" if SO == "windows" else ""


def ejecutar(args, **kw):
    print("  $", " ".join(str(a) for a in args), flush=True)
    return subprocess.run(args, cwd=RAIZ, **kw).returncode == 0


def comprobar():
    print(f"== Ordenador: {NOMBRE[SO]}")
    v = sys.version_info
    print(f"  ✓ python {v.major}.{v.minor} para lanzar el instalador")
    py = python_venv()
    print(f"  {'✓' if py else '·'} entorno del repo (.venv): {'ya existe' if py else 'se creará'}")
    b = bin_venv()
    for prog in ("ffmpeg", "node", "npx"):
        local = b and os.path.exists(os.path.join(b, prog + EXE)) or (b and prog == "npx" and os.path.exists(os.path.join(b, "npx.cmd")))
        print(f"  {'✓' if local else '·'} {prog}: {'dentro del repo' if local else 'se instalará dentro del repo'}")
    ch = chrome()
    print(f"  {'✓' if ch else '·'} navegador para portadas: {ch or 'se usará el de HyperFrames (se descarga al primer render)'}")
    if SO == "wsl":
        print("  ! WSL: trabaja con los vídeos dentro de Linux (~/videos), no en /mnt/c: es mucho más rápido")
    print("\n  Nada de esto necesita contraseña ni permisos de administrador.")
    return True


def uv():
    """uv: crea el Python del repo sin instalar nada en el sistema."""
    for c in (shutil.which("uv"), os.path.expanduser("~/.local/bin/uv" + EXE), os.path.expanduser("~/.cargo/bin/uv" + EXE)):
        if c and os.path.exists(c):
            return c
    return None


def crear_venv():
    if python_venv():
        return python_venv()
    u = uv()
    if u:
        ejecutar([u, "venv", "--python", "3.12", "--seed", ".venv"])
    if not python_venv():
        if sys.version_info < (3, 9):
            sys.exit("hace falta Python 3.9+ o uv. Instala uv (sin administrador):\n"
                     "  Mac/Linux: curl -LsSf https://astral.sh/uv/install.sh | sh\n"
                     '  Windows:   powershell -ExecutionPolicy ByPass -c "irm https://astral.sh/uv/install.ps1 | iex"')
        if not ejecutar([sys.executable, "-m", "venv", ".venv"]):
            sys.exit("no he podido crear .venv. Instala uv (ver arriba) y repite.")
    return python_venv()


def enlazar_ffmpeg(py):
    """Copia ffmpeg y ffprobe estáticos (los descarga static-ffmpeg) a la carpeta de
    ejecutables del .venv, para que estén en el PATH del repo."""
    r = subprocess.run([py, "-c", "import static_ffmpeg.run as r; print('\\n'.join(r.get_or_fetch_platform_executables_else_raise()))"],
                       cwd=RAIZ, capture_output=True, text=True)
    # el paquete escribe su progreso ("Downloading…") en la misma salida: solo valen rutas que existan
    rutas = [l.strip() for l in r.stdout.splitlines() if l.strip() and os.path.isfile(l.strip())][-2:]
    if r.returncode or len(rutas) < 2:
        print(r.stderr[-800:]); sys.exit("no he podido descargar ffmpeg")
    b = bin_venv()
    for basura in os.listdir(b):   # restos de una instalación anterior con este fallo
        if basura.endswith(".zip") or basura.startswith(("darwin_", "linux_", "win32_")):
            os.remove(os.path.join(b, basura))
    for origen in rutas:
        destino = os.path.join(b, os.path.basename(origen))
        if os.path.exists(destino):
            os.remove(destino)
        try:
            os.symlink(origen, destino)
        except (OSError, NotImplementedError):   # Windows sin permiso de enlaces: copia
            shutil.copy2(origen, destino)
    print("  ✓ ffmpeg y ffprobe en", os.path.relpath(b, RAIZ))


def entorno():
    env = dict(os.environ)
    env["PATH"] = bin_venv() + os.pathsep + env.get("PATH", "")
    env["PYTHONUTF8"] = "1"
    return env


def instalar():
    print("\n== Entorno de Python (.venv)")
    py = crear_venv()
    u = uv()
    if u:
        ok = ejecutar([u, "pip", "install", "--python", py, "-q", "-r", "requirements.txt"])
    else:
        ejecutar([py, "-m", "pip", "install", "-q", "--upgrade", "pip"])
        ok = ejecutar([py, "-m", "pip", "install", "-q", "-r", "requirements.txt"])
    if not ok:
        sys.exit("falló la instalación de requirements.txt")
    print("  ✓ faster-whisper, numpy, fonttools, brotli, opencv, Node")

    print("\n== ffmpeg (estático, dentro del repo)")
    enlazar_ffmpeg(py)

    env = entorno()
    npx = shutil.which("npx", path=env["PATH"])
    print("\n== Skills de HyperFrames (heygen-com/hyperframes)")
    if os.path.isdir(os.path.join(RAIZ, ".agents", "skills", "hyperframes")):
        print("  ✓ ya instaladas")
    elif npx and (ejecutar([npx, "--yes", "skills", "experimental_install"], env=env)
                  or ejecutar([npx, "--yes", "skills", "add", "heygen-com/hyperframes", "-y"], env=env)):
        print("  ✓ instaladas")
    else:
        print("  ! no se han podido instalar; prueba: herramientas/py -m nodejs_wheel.npx skills add heygen-com/hyperframes")

    print("\n== Modelo de Whisper (la primera vez descarga ~1,5 GB)")
    ejecutar([py, "-c", "import sys; sys.path.insert(0,'herramientas'); from ajustes import ajustes; "
                        "from faster_whisper import WhisperModel; m=ajustes()['modelo_whisper']; "
                        "WhisperModel(m, device='cpu', compute_type='int8'); print('  ✓', m)"], env=env)

    print("\n== HyperFrames y su navegador")
    sys.path.insert(0, os.path.join(RAIZ, "herramientas"))
    from ajustes import ajustes
    hf = ajustes()["hyperframes"]
    ok = npx and subprocess.run([npx, "--yes", f"hyperframes@{hf}", "--version"], cwd=RAIZ, env=env,
                                capture_output=True).returncode == 0
    print(f"  {'✓' if ok else '!'} hyperframes@{hf}" + ("" if ok else " (se descargará al primer uso)"))

    if SO != "windows":
        for d, _, fs in os.walk(RAIZ):
            if any(x in d for x in (".venv", ".agents", "node_modules", ".git")):
                continue
            for f in fs:
                if f.endswith((".sh", ".py")) or f == "py":
                    p = os.path.join(d, f)
                    os.chmod(p, os.stat(p).st_mode | 0o111)

    p = os.path.join(RAIZ, "config", "ajustes.json")
    texto = open(p, encoding="utf-8").read()
    if '"sistema"' in texto:
        texto = re.sub(r'"sistema":\s*"[^"]*"', f'"sistema": "{SO}"', texto)
    else:
        texto = texto.replace('"configurado":', f'"sistema": "{SO}",\n  "configurado":', 1)
    json.loads(texto)
    open(p, "w", encoding="utf-8").write(texto)
    print(f"\nListo en {NOMBRE[SO]}, todo dentro de {RAIZ}.")
    print("Abre Claude Code en esta carpeta y escribe /empezar")


if __name__ == "__main__":
    comprobar()
    if "--comprobar" not in sys.argv:
        instalar()
