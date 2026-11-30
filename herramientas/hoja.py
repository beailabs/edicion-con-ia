#!/usr/bin/env python3
"""Hoja de contacto de un vídeo (SDR, girado), para buscar un gesto o una sonrisa.

    herramientas/py herramientas/hoja.py <video> <salida.jpg> [inicio=0] [duracion=todo] [fps=1] [columnas=8]

Cada miniatura lleva el segundo en el nombre del orden: fila a fila, de izquierda
a derecha, empezando en <inicio> y avanzando 1/fps segundos."""
import math, os, subprocess, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from camara import info, sdr, entrada_cam  # noqa: E402

v, out = sys.argv[1], sys.argv[2]
ss = float(sys.argv[3]) if len(sys.argv) > 3 else 0.0
dur = float(sys.argv[4]) if len(sys.argv) > 4 and sys.argv[4] != "todo" else None
fps = float(sys.argv[5]) if len(sys.argv) > 5 else 1.0
cols = int(sys.argv[6]) if len(sys.argv) > 6 else 8
if dur is None:
    dur = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", v],
                               capture_output=True, text=True).stdout) - ss
n = max(1, int(dur * fps)); filas = math.ceil(n / cols)
v = sdr(v)                                  # HDR en Mac: la copia SDR de macOS
i = info(v); vert = (i["rot"] in (90, 270)) != (i["h"] > i["w"])
W, H = (1080, 1920) if vert else (1920, 1080)
opc, filtro = entrada_cam(v, W, H)
tw = 240 if vert else 320
subprocess.run(["ffmpeg", "-v", "error", "-y", *opc, "-ss", f"{ss:.3f}", "-t", f"{dur:.3f}", "-i", v,
                "-vf", f"{filtro},fps={fps},scale={tw}:-2,tile={cols}x{filas}:margin=4:padding=4",
                "-frames:v", "1", out], check=True)
print(f"{out}: {n} miniaturas, {cols} por fila, desde {ss:.1f} s cada {1 / fps:.2f} s")
