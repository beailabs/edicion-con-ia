"""Qué ordenador es y dónde está cada cosa en él. Lo usan instalar.py y los scripts.

    from sistema import SO, python_venv, chrome, abrir, ffmpeg_tiene
SO: "mac" | "windows" | "linux" | "wsl"
"""
import os, platform, shutil, subprocess, sys

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def _so():
    if os.environ.get("EDICION_SO") in ("mac", "windows", "linux", "wsl"):   # para pruebas
        return os.environ["EDICION_SO"]
    s = platform.system()
    if s == "Darwin":
        return "mac"
    if s == "Windows" or os.environ.get("MSYSTEM"):          # Python de Windows o Git Bash
        return "windows"
    try:
        if "microsoft" in open("/proc/version").read().lower():
            return "wsl"
    except OSError:
        pass
    return "linux"


SO = _so()
MAC = SO == "mac"


def python_venv():
    for p in (os.path.join(RAIZ, ".venv", "bin", "python"), os.path.join(RAIZ, ".venv", "Scripts", "python.exe")):
        if os.path.exists(p):
            return p
    return None


def bin_venv():
    """Carpeta de ejecutables del .venv (bin/ o Scripts/): ahí van python, node, npx, ffmpeg."""
    for d in (os.path.join(RAIZ, ".venv", "bin"), os.path.join(RAIZ, ".venv", "Scripts")):
        if os.path.isdir(d):
            return d
    return os.path.join(RAIZ, ".venv", "Scripts" if SO == "windows" else "bin")


def chrome_hyperframes():
    """El navegador que descarga HyperFrames para renderizar (~/.cache/hyperframes/chrome)."""
    import glob
    base = os.path.join(os.path.expanduser("~"), ".cache", "hyperframes", "chrome")
    for patron in ("**/chrome-headless-shell", "**/chrome-headless-shell.exe", "**/chrome", "**/chrome.exe"):
        for p in sorted(glob.glob(os.path.join(base, patron), recursive=True), reverse=True):
            if os.path.isfile(p) and os.access(p, os.X_OK):
                return p
    return None


def chrome():
    """Ruta de Chrome / Chromium / Edge (para las portadas), o None."""
    env = os.environ.get("CHROME")
    if env and os.path.exists(env):
        return env
    cand = []
    if SO == "mac":
        cand = ["/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
                "/Applications/Chromium.app/Contents/MacOS/Chromium",
                "/Applications/Microsoft Edge.app/Contents/MacOS/Microsoft Edge"]
    elif SO == "windows":
        for base in (os.environ.get("PROGRAMFILES", r"C:\Program Files"),
                     os.environ.get("PROGRAMFILES(X86)", r"C:\Program Files (x86)"),
                     os.environ.get("LOCALAPPDATA", "")):
            cand += [os.path.join(base, "Google", "Chrome", "Application", "chrome.exe"),
                     os.path.join(base, "Microsoft", "Edge", "Application", "msedge.exe")]
    for c in cand:
        if c and os.path.exists(c):
            return c
    for n in ("google-chrome", "google-chrome-stable", "chromium", "chromium-browser", "chrome", "msedge"):
        if shutil.which(n):
            return shutil.which(n)
    return chrome_hyperframes()


def abrir(ruta):
    """Abre un fichero o una URL con la aplicación del sistema."""
    if ruta.startswith("http"):
        import webbrowser
        return webbrowser.open(ruta)
    if SO == "mac":
        subprocess.run(["open", ruta])
    elif SO == "windows":
        os.startfile(ruta)  # noqa: S606
    elif SO == "wsl" and shutil.which("wslview"):
        subprocess.run(["wslview", ruta])
    else:
        subprocess.run(["xdg-open", ruta])


_FILTROS = None


def ffmpeg_tiene(filtro):
    global _FILTROS
    if _FILTROS is None:
        r = subprocess.run(["ffmpeg", "-hide_banner", "-filters"], capture_output=True, text=True)
        _FILTROS = {l.split()[1] for l in r.stdout.splitlines() if len(l.split()) > 2 and l.startswith(" ")}
    return filtro in _FILTROS


if __name__ == "__main__":
    print(SO)
