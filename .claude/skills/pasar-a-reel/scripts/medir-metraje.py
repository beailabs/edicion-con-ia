#!/usr/bin/env python3
"""Mide el vídeo de un reel antes de decidir nada.

    herramientas/py medir-metraje.py <ruta.mov> [--salida DIR]

Saca de una pasada las cuatro cosas que condicionan la estructura y que, si no
se miden, se acaban adivinando mal:

  1. Ficha tecnica: duracion, frames, codec, tamano.
  2. Cortes de escena. Los graficos se apoyan en SUS cortes; ademas, un corte
     puede separar camara de una captura de pantalla que ya estaba metida en el
     montaje.
  3. Donde empieza su pelo (detecta pelo oscuro; si es claro, mirarlo en la hoja), en varios momentos. Es el techo de la zona util
     para tarjetas y esquemas, y cambia con el encuadre: se ha visto de 26 %
     a 34 % en la misma pieza.
  4. Si alguna mano entra en la zona del grafico. Importa por dos motivos: un
     gesto sostenido hacia arriba habilita poner texto (punto 5 de REELS.md),
     y un gesto que cruza por donde va el grafico obliga a moverlo, porque
     si no el dibujo se pinta encima de su mano.

Escribe ademas una hoja de contactos de todo el reel. **Hay que mirarla**: es
lo unico que detecta que un tramo no es camara sino una captura suya.

Sin dependencias de Python: solo ffmpeg/ffprobe.
"""
import argparse, json, pathlib, shutil, subprocess, sys, tempfile

W, H = 1080, 1920            # lienzo del reel
ZONA_GRAFICO = 500           # y hasta donde miramos manos, en el lienzo 1080x1920


def ff(*args, binario="ffmpeg"):
    return subprocess.run([binario, *args], capture_output=True)


def ficha(v):
    # -select_streams v:0, si no las claves del stream de audio pisan a las del video
    campos = "stream=codec_name,width,height,r_frame_rate,nb_frames"
    out = ff("-v", "error", "-select_streams", "v:0", "-show_entries", campos,
             "-show_entries", "format=duration,size",
             "-of", "default=nw=1", str(v), binario="ffprobe").stdout.decode()
    return dict(l.split("=", 1) for l in out.strip().splitlines() if "=" in l)


def cortes(v, umbral=0.20):
    out = ff("-v", "error", "-i", str(v),
             "-vf", f"select='gt(scene,{umbral})',metadata=print:file=-",
             "-an", "-f", "null", "-").stderr.decode()
    out += ff("-v", "error", "-i", str(v),
              "-vf", f"select='gt(scene,{umbral})',metadata=print:file=-",
              "-an", "-f", "null", "-").stdout.decode()
    ts = []
    for linea in out.splitlines():
        if "pts_time:" in linea:
            try: ts.append(round(float(linea.split("pts_time:")[1].split()[0]), 3))
            except ValueError: pass
    # los zooms y scrolls dentro de una captura disparan muchos cortes seguidos;
    # se agrupan para quedarnos con el borde real
    fuera = []
    for t in sorted(set(ts)):
        if not fuera or t - fuera[-1] > 0.6: fuera.append(t)
    return fuera


def gris(v, t, filtro):
    return ff("-v", "error", "-ss", str(t), "-i", str(v), "-frames:v", "1",
              "-vf", filtro, "-f", "rawvideo", "-pix_fmt", "gray", "-").stdout


def linea_del_pelo(v, momentos):
    """Primera fila, de arriba abajo, con pelo oscuro en la banda central."""
    fuera = []
    for t in momentos:
        raw = gris(v, t, f"scale={W}:{H}")
        if len(raw) < W * H:
            fuera.append((t, None)); continue
        y = None
        for fila in range(0, 1100):
            banda = raw[fila * W + 380: fila * W + 700]
            if sum(1 for px in banda if px < 95) > 90: y = fila; break
        fuera.append((t, y))
    return fuera


def manos_en_zona(v, dur, fps=4):
    """Busca piel en la banda y 0..ZONA_GRAFICO a lo largo de toda la pieza."""
    ancho, alto = 270, round(ZONA_GRAFICO * 270 / W)
    raw = ff("-v", "error", "-i", str(v),
             "-vf", f"scale=270:{round(H*270/W)},crop={ancho}:{alto}:0:0,fps={fps}",
             "-f", "rawvideo", "-pix_fmt", "rgb24", "-").stdout
    paso = 3 * 7                      # muestreo: 1 de cada 7 pixeles
    porcuadro = ancho * alto * 3
    muestras = len(range(0, porcuadro, paso))
    umbral = muestras * 0.012
    activos = []
    for i in range(len(raw) // porcuadro):
        f = raw[i * porcuadro:(i + 1) * porcuadro]
        piel = 0
        for p in range(0, porcuadro, paso):
            r, g, b = f[p], f[p + 1], f[p + 2]
            if r > 95 and g > 40 and b > 20 and r > g + 15 and g > b and max(r, g, b) - min(r, g, b) > 15:
                piel += 1
        if piel > umbral: activos.append(i / fps)
    tramos, ini, prev = [], None, None
    for t in activos:
        if ini is None: ini = t
        elif t - prev > 0.5: tramos.append((ini, prev)); ini = t
        prev = t
    if ini is not None: tramos.append((ini, prev))
    return [(a, b + 1 / fps) for a, b in tramos]


def hoja(v, dur, destino):
    tmp = pathlib.Path(tempfile.mkdtemp())
    n = int(dur)
    for t in range(1, n + 1):
        ff("-v", "error", "-y", "-ss", str(t), "-i", str(v), "-frames:v", "1",
           "-vf", "scale=170:-1", "-q:v", "3", str(tmp / f"g_{t:03d}.jpg"))
    cols = 10 if n > 40 else 8
    ff("-y", "-v", "error", "-pattern_type", "glob", "-i", str(tmp / "g_*.jpg"),
       "-filter_complex", f"tile={cols}x{-(-n//cols)}:margin=3:padding=3",
       "-frames:v", "1", str(destino))
    shutil.rmtree(tmp, ignore_errors=True)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("video")
    ap.add_argument("--salida", default=None, help="donde dejar la hoja de contactos")
    a = ap.parse_args()
    v = pathlib.Path(a.video)
    if not v.exists(): sys.exit(f"no existe: {v}")
    salida = pathlib.Path(a.salida) if a.salida else v.parent
    salida.mkdir(parents=True, exist_ok=True)

    d = ficha(v)
    dur = float(d.get("duration", 0))
    print(f"== {v.name}")
    print(f"   {dur:.3f} s · {d.get('nb_frames','?')} frames · {d.get('width')}x{d.get('height')} "
          f"{d.get('codec_name')} · {int(d.get('size',0))/1e6:.0f} MB")
    print(f"   data-duration=\"{dur:.3f}\"".rstrip("0").rstrip(".") if dur else "")

    c = cortes(v)
    print(f"\n== cortes de escena ({len(c)})")
    print("   " + (" · ".join(f"{t:.2f}" for t in c) if c else "ninguno"))
    print("   Mira un fotograma a cada lado de cada corte: puede separar camara")
    print("   de una captura de pantalla que ya estaba metida en el montaje.")

    momentos = [round(dur * f, 2) for f in (0.03, 0.2, 0.4, 0.6, 0.8, 0.97)]
    print("\n== donde empieza su pelo (techo de la zona util)")
    peor = None
    for t, y in linea_del_pelo(v, momentos):
        pct = f"{y/H*100:.1f} %" if y else "?"
        print(f"   t={t:6.2f}  y={y if y else '?':>5}  ({pct})")
        if y and (peor is None or y < peor): peor = y
    if peor:
        print(f"   -> el encuadre mas cerrado deja libre hasta y={peor}. "
              f"Deja al menos 40 px: el grafico no deberia pasar de y={peor-40}.")

    print("\n== manos en la zona del grafico (y 0-500)")
    tramos = manos_en_zona(v, dur)
    if not tramos:
        print("   ninguna. No aplica la excepcion de 'habla señalando arriba'.")
    else:
        for x, y in tramos:
            aviso = "  <- aspaviento, no cuenta" if y - x < 0.6 else "  <- mirar: puede ser un señalar sostenido"
            print(f"   {x:6.2f} -> {y:6.2f}  ({y-x:.2f} s){aviso}")
        print("   Un gesto que cruza por donde va el grafico obliga a moverlo.")

    h = salida / f"hoja-{v.stem}.jpg"
    hoja(v, dur, h)
    print(f"\n== hoja de contactos: {h}")
    print("   MIRALA. Es lo unico que detecta que un tramo no es camara sino")
    print("   una captura de pantalla suya, y ahi no va ninguna tarjeta encima.")


if __name__ == "__main__":
    main()
