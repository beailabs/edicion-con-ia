#!/usr/bin/env python3
"""Crea un proyecto de gráficos desde una plantilla, con la marca ya dentro.

    herramientas/py herramientas/nuevo-proyecto.py bloque proyectos/<video>/bloques/<bloque>
    herramientas/py herramientas/nuevo-proyecto.py reel   proyectos/<video>/reels/<reel>

bloque = 16:9 (plantillas/bloque-16x9) · reel = 9:16 (plantillas/reel-9x16).
El nombre del proyecto es el de la carpeta (minúsculas y guiones). No pisa un
proyecto que ya tenga index.html.
"""
import json, os, shutil, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import importlib.util
spec = importlib.util.spec_from_file_location("marca", os.path.join(os.path.dirname(os.path.abspath(__file__)), "aplicar-marca.py"))
marca = importlib.util.module_from_spec(spec); spec.loader.exec_module(marca)

RAIZ = marca.RAIZ
TIPOS = {"bloque": "bloque-16x9", "reel": "reel-9x16"}

if len(sys.argv) != 3 or sys.argv[1] not in TIPOS:
    sys.exit(__doc__)
tipo, dest = sys.argv[1], os.path.abspath(sys.argv[2])
nombre = os.path.basename(dest)
if os.path.exists(os.path.join(dest, "index.html")):
    sys.exit(f"{dest} ya tiene index.html: no lo piso")
os.makedirs(dest, exist_ok=True)
for d in ("assets/fonts", "renders", "trabajo"):
    os.makedirs(os.path.join(dest, d), exist_ok=True)
src = os.path.join(RAIZ, "plantillas", TIPOS[tipo])
for f in os.listdir(src):
    if not os.path.exists(os.path.join(dest, f)):
        shutil.copy2(os.path.join(src, f), dest)
h = open(os.path.join(dest, "index.html"), encoding="utf-8").read().replace("{{NOMBRE}}", nombre)
open(os.path.join(dest, "index.html"), "w", encoding="utf-8").write(h)
json.dump({"id": nombre, "name": nombre}, open(os.path.join(dest, "meta.json"), "w"))
marca.aplica(dest)
print(f"proyecto {tipo} listo: {dest}")
