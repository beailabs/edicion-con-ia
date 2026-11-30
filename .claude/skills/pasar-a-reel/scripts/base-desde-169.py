#!/usr/bin/env python3
"""Monta la BASE 9:16 de un reel sacado de un clip 16:9 (el vídeo largo ya montado).

   cd proyectos/<video>/reels/<reel> && "$RAIZ/herramientas/py" <skill>/scripts/base-desde-169.py   (lee encuadre.json)

encuadre.json:
  {"fuente": "../../editados/b03.mp4", "inicio": 12.4, "dur": 58.54, "fondo": "0x111111" (opcional: --fondo de la marca),
   "tramos": [["cara", a, b, cx],                 # recorte 9:16 FIJO centrado en su cara (cx en px de la fuente)
              ["partido", a, b, [x, y, w, h]],    # su recuadro (px de la fuente) ampliado abajo: y 830-1920;
                                                  #   arriba queda el fondo y el gráfico lo dibuja index.html
              ["partido", a, b, [x, y, w, h], [{"src": [x, y, w, h], "dst": [x, y, ancho]}]],
                                                  #   …o piezas del 16:9 recolocadas arriba (p. ej. la tier list)
              ["vacio", a, b]]}                   # fondo liso: la capa HTML lo dibuja todo (pantalla completa)
  a, b: segundos relativos a «inicio». cx se mide con caras.py (mediana por tramo).

Regla: la cara SIEMPRE en el centro del 9:16; nada de recorte central a ciegas.
Sale assets/<reel>-base.mov (ProRes 422 HQ, bt709) con el audio del clip copiado tal cual (-c:a copy).
"""
import json, os, subprocess, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", "..", "herramientas"))
from ajustes import color_ffmpeg  # noqa: E402
from camara import sdr  # noqa: E402

cfg = json.load(open("encuadre.json"))
FUENTE = os.path.expanduser(cfg["fuente"])
# imagen: en Mac, si la fuente es HDR (un clip de iPhone), la copia SDR de macOS; el audio, del original
VIDEO = sdr(FUENTE)
INI = float(cfg.get("inicio", 0)); DUR = float(cfg["dur"]); BG = cfg.get("fondo", color_ffmpeg("fondo"))
nombre = os.path.basename(os.getcwd())
salida = f"assets/{nombre}-base.mov"

pr = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=width,height",
                     "-of", "csv=p=0", VIDEO], capture_output=True, text=True, check=True).stdout.strip().split(",")
W, H = int(pr[0]), int(pr[1])
CW = int(round(H * 9 / 16 / 2)) * 2           # ancho del recorte 9:16 a altura completa

# Algunos clips traen el vídeo empezando después que el audio (0,1 s o un fotograma).
# Si se hace setpts=PTS-STARTPTS a secas, la imagen se adelanta a la voz. Se rellena ese hueco con el
# primer fotograma para que el tiempo del vídeo sea el del audio.
def _inicio(sel):
    r = subprocess.run(["ffprobe", "-v", "error", "-select_streams", sel, "-show_entries", "stream=start_time",
                        "-of", "csv=p=0", FUENTE], capture_output=True, text=True).stdout.strip().split("\n")[0].rstrip(",")   # los iPhone añaden una columna vacía
    try: return float(r)
    except ValueError: return 0.0
VS = 0.0 if INI else round(max(0.0, _inicio("v:0") - _inicio("a:0")), 4)
relleno = f",tpad=start_duration={VS}:start_mode=clone" if VS > 0 else ""

fc = []; etiquetas = []
tramos = cfg["tramos"]
fc.append(f"[0:v]setpts=PTS-STARTPTS{relleno},split={len(tramos)}" + "".join(f"[s{i}]" for i in range(len(tramos))))
for i, tr in enumerate(tramos):
    tipo, a, b = tr[0], float(tr[1]), float(tr[2]); d = round(b - a, 4)
    cut = f"[s{i}]trim=start={a}:end={b},setpts=PTS-STARTPTS"
    if tipo == "cara":
        x0 = max(0, min(W - CW, int(round(tr[3] - CW / 2))))
        fc.append(f"{cut},crop={CW}:{H}:{x0}:0,scale=1080:1920:flags=lanczos,setsar=1,fps=30[v{i}]")
    elif tipo == "partido":
        x, y, w, h = [int(round(v)) for v in tr[3]]
        piezas = tr[4] if len(tr) > 4 else []
        fc.append(f"{cut},split={1 + len(piezas)}[c{i}]" + "".join(f"[c{i}_{k}]" for k in range(len(piezas))))
        fc.append(f"[c{i}]crop={w}:{h}:{x}:{y},scale=1080:1090:flags=lanczos,setsar=1,fps=30[p{i}]")
        fc.append(f"color=c={BG}:s=1080x1920:r=30:d={d}[bg{i}]")
        fc.append(f"[bg{i}][p{i}]overlay=0:830:shortest=1,setsar=1[q{i}_0]")
        for k, pz in enumerate(piezas):
            sx, sy, sw, sh = [int(round(v)) for v in pz["src"]]; dx, dy, dw = pz["dst"]
            dh = int(round(dw * sh / sw / 2)) * 2
            fc.append(f"[c{i}_{k}]crop={sw}:{sh}:{sx}:{sy},scale={int(dw)}:{dh}:flags=lanczos,setsar=1,fps=30[z{i}_{k}]")
            fc.append(f"[q{i}_{k}][z{i}_{k}]overlay={int(dx)}:{int(dy)}:shortest=1[q{i}_{k+1}]")
        fc.append(f"[q{i}_{len(piezas)}]null[v{i}]")
    elif tipo == "vacio":
        fc.append(f"{cut},nullsink")
        fc.append(f"color=c={BG}:s=1080x1920:r=30:d={d},setsar=1[v{i}]")
    else:
        sys.exit(f"tipo de tramo desconocido: {tipo}")
    etiquetas.append(f"[v{i}]")
fc.append("".join(etiquetas) + f"concat=n={len(tramos)}:v=1:a=0[v]")

os.makedirs("assets", exist_ok=True)
# OJO: con inicio 0 NO se pasa -ss/-t de entrada. Un «-ss 0» con -c:a copy desplaza el audio unas
# muestras (el relleno AAC se gestiona distinto) y deja de ser bit a bit el del clip.
corte = ["-ss", str(INI), "-t", str(DUR)] if INI else []
entrada = corte + ["-i", VIDEO] + ((corte + ["-i", FUENTE]) if VIDEO != FUENTE else [])
# solo la primera pista de audio: los iPhone graban otra de audio espacial que ffmpeg no lee
AUDIO = "1:a:0" if VIDEO != FUENTE else "0:a:0"
cmd = ["ffmpeg", "-v", "error", "-y", *entrada,
       "-filter_complex", ";".join(fc), "-map", "[v]", "-map", AUDIO,
       "-t", str(DUR), "-c:v", "prores_ks", "-profile:v", "3", "-pix_fmt", "yuv422p10le",
       "-color_primaries", "bt709", "-color_trc", "bt709", "-colorspace", "bt709",
       # con inicio 0 el audio va bit a bit; si se recorta el arranque, -c:a copy cortaría por paquete AAC
       # (hasta 21 ms de desfase), así que se recodifica una vez a AAC 320k, sincronizado al fotograma.
       *(["-c:a", "copy"] if INI == 0 else ["-c:a", "aac", "-b:a", "320k"]), salida]
r = subprocess.run(cmd, capture_output=True, text=True)
if r.returncode:
    print(r.stderr[-2000:]); sys.exit(1)
print("base:", salida)
for tr in tramos:
    print("  ", tr[0], tr[1], "→", tr[2], tr[3] if len(tr) > 3 else "")
