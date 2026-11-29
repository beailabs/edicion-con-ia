#!/usr/bin/env python3
"""Mete subtitulos.html dentro de index.html, entre los dos marcadores.
Idempotente: reemplaza siempre el bloque anterior, nunca lo acumula.
   herramientas/py herramientas/inserta-subtitulos.py
"""
import re, pathlib
sub = pathlib.Path("subtitulos.html").read_text(encoding="utf-8").rstrip("\n")
h = pathlib.Path("index.html").read_text(encoding="utf-8")
n = len(re.findall(r'class="clip sub"', sub))
bloque = f"      <!-- SUBTITULOS ({n} cues) — los genera herramientas/build-subtitulos.mjs -->\n{sub}\n      <!-- /SUBTITULOS -->"
nuevo, cuantos = re.subn(
    r"      <!-- SUBTITULOS.*?<!-- /SUBTITULOS -->|      <!-- SUBTITULOS -->",
    lambda m: bloque, h, flags=re.S)
assert cuantos == 1, f"marcadores SUBTITULOS encontrados: {cuantos}"
pathlib.Path("index.html").write_text(nuevo, encoding="utf-8")
print(f"{n} cues metidos en index.html")
