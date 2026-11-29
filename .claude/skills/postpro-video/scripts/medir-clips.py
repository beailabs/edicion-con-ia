#!/usr/bin/env python3
"""Mide el completo clip a clip antes de proponer nada.

    herramientas/py medir-clips.py <proyecto>
        [--mirada-fina 84.3-117.3 ...]   recortes de cara cada 0,5 s en esos tramos

Lee assets/<proyecto>-completo.mov y cortes.txt (de unir-clips.sh). Saca lo que,
si no se mide, se acaba adivinando mal y hay que corregir:

  1. Clip a clip: camara o grabacion de pantalla (luminancia + piel en la zona
     de la cara). Las diapositivas oscuras dan luminancia de camara: por eso se
     mira tambien la piel, y aun asi hay que comprobar los dudosos.
  2. Donde cae su cara en los clips de camara (x en 1920). Sus briefs dicen
     "tercio izquierdo" y esta centrada: la columna libre se mide, no se asume.
  3. Manos en la columna del grafico (x 1340-1860, y < 640).
  4. En los clips de pantalla: tramos quietos (las marcas solo van ahi; sus
     grabaciones traen zooms y scroll) y en que esquina esta su webcam.
  5. Hojas en trabajo/: mirada.jpg (cara al principio, mitad y final de cada
     clip de camara), hoja.jpg (1 fotograma/s) y mirada-fina-*.jpg. HAY QUE
     MIRARLAS: la mirada baja al leer un prompt no se ve en numeros.

Escribe trabajo/clips.tsv con todo. Necesita numpy (el .venv del repo).
"""
import argparse, json, pathlib, shutil, subprocess, sys, tempfile
import numpy as np

W, H = 1920, 1080
SW, SH = 320, 180            # escala de analisis (1/6)
F = W // SW
CARA = (600, 1320, 0, 540)   # zona donde suele estar su cara, en 1920x1080
COLUMNA = (1340, 1860, 0, 640)


def ff(*args, binario="ffmpeg"):
    return subprocess.run([binario, *args], capture_output=True)


def ficha(v):
    out = ff("-v", "error", "-select_streams", "v:0", "-count_packets",
             "-show_entries", "stream=codec_name,width,height,r_frame_rate,nb_read_packets",
             "-show_entries", "format=duration", "-of", "default=nw=1", str(v), binario="ffprobe").stdout.decode()
    d = dict(l.split("=", 1) for l in out.strip().splitlines() if "=" in l)
    a, b = d["r_frame_rate"].split("/")
    d["fps"] = int(a) / int(b)
    return d


def piel(rgb):
    """Piel en YCbCr + regla RGB. Solo RGB se traga la pared y los cuadros."""
    r, g, b = rgb[..., 0].astype(float), rgb[..., 1].astype(float), rgb[..., 2].astype(float)
    cb = 128 - 0.168736 * r - 0.331264 * g + 0.5 * b
    cr = 128 + 0.5 * r - 0.418688 * g - 0.081312 * b
    mx, mn = np.maximum(np.maximum(r, g), b), np.minimum(np.minimum(r, g), b)
    return (cr > 138) & (cr < 172) & (cb > 80) & (cb < 123) & (r > 95) & (r > g + 20) & (mx - mn > 25)


def tramo_denso(cols):
    """Region contigua alrededor del maximo con al menos la mitad de su densidad:
    la cara, no la pared ni un codo suelto."""
    if cols.max() <= 0: return None
    c = np.convolve(cols, np.ones(5) / 5, mode="same")
    i = int(np.argmax(c)); umbral = c[i] * 0.4
    a = i
    while a > 0 and c[a - 1] >= umbral: a -= 1
    b = i
    while b < len(c) - 1 and c[b + 1] >= umbral: b += 1
    return a, b


def decodifica(v, pix, fps=None):
    """Itera fotogramas a SWxSH como arrays. pix: gray o rgb24."""
    vf = f"scale={SW}:{SH}" + (f",fps={fps}" if fps else "")
    canales = 1 if pix == "gray" else 3
    p = subprocess.Popen(["ffmpeg", "-v", "error", "-i", str(v), "-vf", vf, "-f", "rawvideo", "-pix_fmt", pix, "-"],
                         stdout=subprocess.PIPE)
    n = SW * SH * canales
    while True:
        buf = p.stdout.read(n)
        if len(buf) < n: break
        a = np.frombuffer(buf, dtype=np.uint8)
        yield a.reshape(SH, SW) if canales == 1 else a.reshape(SH, SW, 3)
    p.wait()


def tramos(idx, fps, hueco=0.5, minimo=0.0):
    """Agrupa indices (en una rejilla de `fps`) en tramos (ini, fin) en segundos."""
    out, ini, prev = [], None, None
    for i in idx:
        t = i / fps
        if ini is None: ini = t
        elif t - prev > hueco: out.append((ini, prev + 1 / fps)); ini = t
        prev = t
    if ini is not None: out.append((ini, prev + 1 / fps))
    return [(a, b) for a, b in out if b - a >= minimo]


def z(zona):
    x0, x1, y0, y1 = zona
    return slice(y0 // F, y1 // F), slice(x0 // F, x1 // F)


def hoja_tiles(v, momentos, destino, crop, ancho, cols):
    tmp = pathlib.Path(tempfile.mkdtemp())
    for k, t in enumerate(momentos):
        ff("-v", "error", "-y", "-ss", f"{t:.3f}", "-i", str(v), "-frames:v", "1",
           "-vf", f"{crop},scale={ancho}:-1", "-q:v", "3", str(tmp / f"g_{k:04d}.jpg"))
    n = len(list(tmp.glob("g_*.jpg")))
    if n:
        ff("-y", "-v", "error", "-pattern_type", "glob", "-i", str(tmp / "g_*.jpg"),
           "-filter_complex", f"tile={cols}x{-(-n // cols)}:margin=4:padding=4", "-frames:v", "1", str(destino))
    shutil.rmtree(tmp, ignore_errors=True)
    return n


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("proyecto")
    ap.add_argument("--video", default=None)
    ap.add_argument("--mirada-fina", nargs="*", default=[], help="tramos a-b en segundos, cara cada 0,5 s")
    a = ap.parse_args()
    proy = pathlib.Path(a.proyecto).resolve()
    trabajo = proy / "trabajo"; trabajo.mkdir(exist_ok=True)
    v = pathlib.Path(a.video) if a.video else next(iter(sorted(proy.glob("assets/*-completo.mov"))), None)
    if not v or not v.exists(): sys.exit("no encuentro assets/*-completo.mov; pasa --video")
    cortes = proy / "cortes.txt"
    if not cortes.exists(): sys.exit("falta cortes.txt (unir-clips.sh)")

    d = ficha(v); fps = d["fps"]; nf = int(d["nb_read_packets"]); dur = nf / fps
    print(f"== {v.name}: {dur:.3f} s · {nf} fotogramas · {d['width']}x{d['height']} {d['codec_name']} · {fps:g} fps")
    ini = {}
    for ln in cortes.read_text().split("\n"):
        p = ln.split()
        if len(p) == 2: ini[p[0]] = int(p[1])
    fin = ini.pop("FIN", nf)
    inicios = [ini[k] for k in sorted(ini, key=int)] + [fin]
    nclips = len(inicios) - 1
    print(f"   {nclips} clips (cortes.txt)")

    # ---- pasada 1: gris a fps nativo -> luminancia y movimiento por fotograma ----
    lum = np.zeros(nf); mov = np.zeros(nf); prev = None
    for i, g in enumerate(decodifica(v, "gray")):
        if i >= nf: break
        lum[i] = g.mean()
        if prev is not None: mov[i] = np.abs(g.astype(int) - prev.astype(int)).mean()
        prev = g
    # ---- pasada 2: rgb a 2 fps -> piel ----
    PF = 2
    pz = []   # por fotograma (2 fps): piel en zona cara, en columna, en 4 esquinas, columnas con piel arriba
    for rgb in decodifica(v, "rgb24", fps=PF):
        s = piel(rgb)
        yc, xc = z(CARA); yk, xk = z(COLUMNA)
        esquinas = [s[:60, :107].mean(), s[:60, -107:].mean(), s[-60:, :107].mean(), s[-60:, -107:].mean()]
        pz.append((s[yc, xc].mean(), s[yk, xk].mean(), esquinas, s[:90, :].sum(axis=0)))

    def pz_rango(t0, t1):
        return pz[int(t0 * PF): max(int(t0 * PF) + 1, int(t1 * PF))]

    filas = []
    caras = []
    print("\n== clip a clip")
    print("   n    inicio   fin    dur   clase     lum  piel%  cara x      detalle")
    for k in range(nclips):
        f0, f1 = inicios[k], inicios[k + 1]
        t0, t1 = f0 / fps, f1 / fps
        l = lum[f0:f1].mean() if f1 > f0 else 0
        seg = pz_rango(t0, t1)
        pc = np.mean([s[0] for s in seg]) if seg else 0
        # Mucha piel en la zona de la cara = camara. Poca = pantalla. En medio
        # decide la luminancia (camara ~155, pantalla ~230) y se avisa: en
        # caso-uso-2 tres grabaciones con una foto dentro daban 2-7 % de piel.
        duda = ""
        if pc > 0.08: clase = "camara"
        elif pc < 0.02: clase = "pantalla"
        else:
            clase = "camara" if l < 200 else "pantalla"
            duda = "⚠ piel en pantalla (foto o webcam grande): comprobar"
        if clase == "pantalla" and l < 190 and not duda: duda = "⚠ oscura: ¿diapositiva o camara?"
        if clase == "camara" and l > 200: duda = "⚠ camara muy clara: comprobar"
        detalle = ""
        cara = ""
        if clase == "camara":
            td = tramo_denso(np.sum([s[3] for s in seg], axis=0)) if seg else None
            if td:
                x0, x1 = td[0] * F, (td[1] + 1) * F
                cara = f"{x0}-{x1}"; caras.append((x0, x1))
            manos = tramos([int(t0 * PF) + j for j, s in enumerate(seg) if s[1] > 0.02], PF)
            if manos: detalle = "manos en columna: " + " ".join(f"{p:.1f}-{q:.1f}" for p, q in manos)
        else:
            quietos = tramos([f for f in range(f0, f1 - 1) if mov[f] <= 1.0], fps, hueco=0.15, minimo=0.5)
            quietos = [(round(p, 2), round(q, 2)) for p, q in quietos]
            esq = np.mean([s[2] for s in seg], axis=0) if seg else np.zeros(4)
            nombres = ["arriba-izq", "arriba-dcha", "abajo-izq", "abajo-dcha"]
            cam = nombres[int(np.argmax(esq))] if esq.max() > 0.03 else "sin webcam visible"
            detalle = f"webcam {cam} · quieto: " + (" ".join(f"{p:.2f}-{q:.2f}" for p, q in quietos) or "nunca (zoom/scroll)")
        print(f"   {k+1:3d}  {t0:7.2f} {t1:7.2f} {t1-t0:6.2f}  {clase:8s} {l:5.0f} {pc*100:5.1f}  {cara:10s}  {detalle} {duda}")
        filas.append(dict(n=k + 1, inicio=round(t0, 3), fin=round(t1, 3), clase=clase, lum=round(float(l), 1),
                          piel=round(float(pc) * 100, 1), cara=cara, detalle=detalle, duda=duda))
    (trabajo / "clips.tsv").write_text("\n".join(
        "\t".join(str(r[c]) for c in ("n", "inicio", "fin", "clase", "lum", "piel", "cara", "detalle", "duda")) for r in filas) + "\n")

    if caras:
        xa, xb = min(c[0] for c in caras), max(c[1] for c in caras)
        print(f"\n== su cara, en todos los clips de camara: x {xa}-{xb}")
        print(f"   columna derecha libre desde x≈{min(1340, xb + 60)}. La estandar es 1340-1860, y < 640 (manos).")

    # ---- hojas ----
    cam = [r for r in filas if r["clase"] == "camara"]
    if cam:
        moms = []
        for r in cam:
            dcl = r["fin"] - r["inicio"]
            moms += [r["inicio"] + min(0.3, dcl / 3), (r["inicio"] + r["fin"]) / 2, r["fin"] - min(0.3, dcl / 3)]
        xa = max(0, min(c[0] for c in caras) - 60); ancho = min(W - xa, max(c[1] for c in caras) - xa + 120)
        hoja_tiles(v, moms, trabajo / "mirada.jpg", f"crop={ancho}:600:{xa}:0", 150, 12)
        print(f"\n== trabajo/mirada.jpg: 3 recortes por clip de camara (principio, mitad, final), 4 clips por fila.")
        print("   orden de los clips: " + " ".join(str(r["n"]) for r in cam))
    for tr in a.mirada_fina:
        p, q = (float(x) for x in tr.split("-"))
        moms = [p + i * 0.5 for i in range(int((q - p) / 0.5) + 1)]
        xa = max(0, min(c[0] for c in caras) - 60) if caras else 600; ancho = 800
        dest = trabajo / f"mirada-fina-{p:.0f}-{q:.0f}.jpg"
        hoja_tiles(v, moms, dest, f"crop={ancho}:600:{xa}:0", 150, 12)
        print(f"== {dest.name}: cara cada 0,5 s de {p} a {q} (12 por fila = 6 s por fila)")
    n = hoja_tiles(v, list(range(1, int(dur) + 1)), trabajo / "hoja.jpg", "crop=1920:1080:0:0", 192, 10)
    print(f"== trabajo/hoja.jpg: 1 fotograma/s ({n}), 10 por fila. MIRALA.")


if __name__ == "__main__":
    main()
