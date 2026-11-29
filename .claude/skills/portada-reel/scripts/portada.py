#!/usr/bin/env python3
"""Portada de un reel 9:16: un fotograma de la toma ORIGINAL + título en el estilo del hook,
dentro del recorte 3:4 del perfil de Instagram (y 240-1680). Mac, Windows y Linux.

    herramientas/py <skill>/scripts/portada.py <video> <segundo> "<línea pequeña>" "<clave (líneas con |)>" <salida.png> [cx]
        [--foto <jpg 1080x1920 ya preparado>] [--logo]

Genera también <salida>-control-3x4.jpg con el recorte 3:4 en rojo: MÍRALO antes de entregar.
Usa Chrome, Chromium o Edge si están instalados; si no, el navegador que descarga HyperFrames.
"""
import html, importlib.util, os, shutil, subprocess, sys, tempfile

RAIZ = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", ".."))
sys.path.insert(0, os.path.join(RAIZ, "herramientas"))
from sistema import chrome  # noqa: E402

spec = importlib.util.spec_from_file_location("marca", os.path.join(RAIZ, "herramientas", "aplicar-marca.py"))
marca = importlib.util.module_from_spec(spec); spec.loader.exec_module(marca)

args = sys.argv[1:]
foto = args.pop(args.index("--foto") + 1) if "--foto" in args else None
if "--foto" in args: args.remove("--foto")
con_logo = "--logo" in args or os.environ.get("CON_LOGO")
args = [a for a in args if a != "--logo"]
if len(args) < 5:
    sys.exit(__doc__)
video, segundo, a1, a2, salida = args[:5]
cx = args[5] if len(args) > 5 else None
salida = os.path.abspath(salida)

nav = chrome()
if not nav:
    sys.exit("no encuentro navegador: renderiza antes algo con HyperFrames (descarga el suyo) o pon la ruta en la variable CHROME")

with tempfile.TemporaryDirectory() as w:
    if foto:
        shutil.copy2(foto, os.path.join(w, "foto.jpg"))
    else:
        subprocess.run([sys.executable, os.path.join(RAIZ, "herramientas", "fotograma.py"), video, segundo,
                        os.path.join(w, "foto.jpg"), "1080", "1920", *([cx] if cx else [])],
                       check=True, capture_output=True)
    os.makedirs(os.path.join(w, "assets", "fonts"))
    for f in os.listdir(os.path.join(RAIZ, "marca", "fonts")):
        if f.endswith(".woff2"):
            shutil.copy2(os.path.join(RAIZ, "marca", "fonts", f), os.path.join(w, "assets", "fonts"))
    p = open(os.path.join(RAIZ, "plantillas", "portada", "plantilla.html"), encoding="utf-8").read()
    p = p.replace("{{A1}}", html.escape(a1)).replace("{{A2}}", html.escape(a2))
    if con_logo and marca.logo():
        ext = os.path.splitext(marca.logo())[1]
        shutil.copy2(marca.logo(), os.path.join(w, "logo" + ext))
        p = p.replace("<!--LOGO-->", f'<img class="logo" src="logo{ext}">')
    pagina = os.path.join(w, "p.html")
    open(pagina, "w", encoding="utf-8").write(p)
    marca.aplica_html(pagina)
    url = "file:///" + pagina.replace("\\", "/").lstrip("/")
    modo = [] if "headless-shell" in os.path.basename(nav) else ["--headless=new"]   # el de HyperFrames ya es headless
    subprocess.run([nav, *modo, "--disable-gpu", "--hide-scrollbars", "--force-device-scale-factor=1",
                    "--window-size=1080,1920", "--virtual-time-budget=3000", f"--screenshot={salida}", url],
                   capture_output=True, timeout=120)
if not os.path.exists(salida):
    sys.exit("el navegador no ha generado la imagen")
control = os.path.splitext(salida)[0] + "-control-3x4.jpg"
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", salida, "-vf",
                "scale=540:960,drawbox=y=120:w=540:h=720:color=red:t=3", control], check=True)
print(f"OK: {salida}\n    control 3:4: {control}")
