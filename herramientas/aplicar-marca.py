#!/usr/bin/env python3
"""Copia la marca (marca/) dentro de uno o varios proyectos.

    herramientas/py herramientas/aplicar-marca.py <carpeta del proyecto | index.html> [...]

- Reescribe el bloque /* MARCA:INICIO */ … /* MARCA:FIN */ del <style> con
  marca/fuentes.css + marca/tokens.css (el lint de HyperFrames exige que los
  estilos y las fuentes estén dentro del propio proyecto).
- Copia marca/fonts/*.woff2 a assets/fonts/ y el logo (marca/logo.png o .svg) a assets/.
Úsalo cada vez que cambie la marca: los colores nunca se editan a mano en un proyecto.
"""
import glob, os, re, shutil, sys

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
M = os.path.join(RAIZ, "marca")


def bloque():
    fuentes = open(os.path.join(M, "fuentes.css"), encoding="utf-8").read().strip()
    tokens = open(os.path.join(M, "tokens.css"), encoding="utf-8").read().strip()
    return f"/* MARCA:INICIO — lo escribe herramientas/aplicar-marca.py desde marca/. No lo edites aquí. */\n{fuentes}\n{tokens}\n/* MARCA:FIN */"


def logo():
    for ext in ("png", "svg", "webp"):
        p = os.path.join(M, f"logo.{ext}")
        if os.path.exists(p):
            return p
    return None


def aplica_html(html_path, b=None):
    h = open(html_path, encoding="utf-8").read()
    nuevo, n = re.subn(r"/\* MARCA:INICIO.*?/\* MARCA:FIN \*/", lambda m: b or bloque(), h, flags=re.S)
    if n != 1:
        sys.exit(f"{html_path}: no encuentro el bloque /* MARCA:INICIO */ … /* MARCA:FIN */")
    open(html_path, "w", encoding="utf-8").write(nuevo)


def aplica(destino):
    d = destino if os.path.isdir(destino) else os.path.dirname(os.path.abspath(destino))
    html = os.path.join(d, "index.html") if os.path.isdir(destino) else destino
    aplica_html(html)
    os.makedirs(os.path.join(d, "assets", "fonts"), exist_ok=True)
    for f in glob.glob(os.path.join(M, "fonts", "*.woff2")):
        shutil.copy2(f, os.path.join(d, "assets", "fonts"))
    l = logo()
    if l:
        ext = os.path.splitext(l)[1]
        shutil.copy2(l, os.path.join(d, "assets", "logo" + ext))
        if ext != ".png":   # las plantillas apuntan a assets/logo.png
            h = open(html, encoding="utf-8").read().replace("assets/logo.png", "assets/logo" + ext)
            open(html, "w", encoding="utf-8").write(h)
    else:
        # relleno transparente de 2x2 para que el render no falle; se sustituye al añadir el logo
        import base64
        png = base64.b64decode("iVBORw0KGgoAAAANSUhEUgAAAAIAAAACCAYAAABytg0kAAAACXBIWXMAAAABAAAAAQBPJcTWAAAADklEQVR4nGNkgAIWGAMAAEgABlBgD6cAAAAASUVORK5CYII=")
        open(os.path.join(d, "assets", "logo.png"), "wb").write(png)
        print("  aviso: no hay marca/logo.png (ni .svg): va un logo transparente hasta que lo añadas")
    print(f"marca aplicada → {html}")


if __name__ == "__main__":
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    for x in sys.argv[1:]:
        aplica(x)
