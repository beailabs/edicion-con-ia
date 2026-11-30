#!/usr/bin/env python3
"""Un fotograma de un vídeo, en SDR, girado y recortado para cubrir un lienzo.

    herramientas/py herramientas/fotograma.py <video> <segundo> <salida.jpg> [ancho=1080] [alto=1920] [cx]

cx: centro horizontal del recorte en px de la imagen ya escalada (por defecto, el centro).
Para la portada de un reel: fotograma de la toma ORIGINAL de cámara, nunca del
reel montado (lleva subtítulos y gráficos quemados)."""
import os, subprocess, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from camara import info, sdr, entrada_cam  # noqa: E402

v, t, out = sys.argv[1], float(sys.argv[2]), sys.argv[3]
W = int(sys.argv[4]) if len(sys.argv) > 4 else 1080
H = int(sys.argv[5]) if len(sys.argv) > 5 else 1920
v = sdr(v)                                  # HDR en Mac: la copia SDR de macOS
i = info(v)
rw, rh = (i["h"], i["w"]) if i["rot"] in (90, 270) else (i["w"], i["h"])
esc = max(W / rw, H / rh); ew, eh = round(rw * esc / 2) * 2, round(rh * esc / 2) * 2
cx = float(sys.argv[6]) if len(sys.argv) > 6 else ew / 2
x0 = int(max(0, min(ew - W, cx - W / 2)))
opc, filtro = entrada_cam(v, ew, eh)
filtro = filtro.rsplit(",setpts", 1)[0] + f",crop={W}:{H}:{x0}:{(eh - H) // 2}"
subprocess.run(["ffmpeg", "-v", "error", "-y", *opc, "-ss", f"{t:.3f}", "-i", v, "-frames:v", "1",
                "-vf", filtro, "-q:v", "1", out], check=True)
print(out)
