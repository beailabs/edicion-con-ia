"""Revisa un render de montar.py: ¿algún corte pisa la voz? ¿el cuadradito sale en blanco?
¿se congela la cámara? ¿cuánto silencio queda?

    "$RAIZ/herramientas/py" verificar-cortes.py ../renders/x.mp4

Sale con código 1 si algo falla. No se enseña un render que no pase."""
import sys, json, subprocess, numpy as np, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", "..", "herramientas"))
from ajustes import umbral_voz  # noqa: E402
v = sys.argv[1]; mapa = json.load(open(os.path.splitext(v)[0] + ".mapa.json"))
raw = subprocess.run(["ffmpeg", "-v", "error", "-i", v, "-vn", "-ac", "1", "-ar", "16000", "-f", "s16le", "-"],
                     capture_output=True, check=True).stdout
x = np.frombuffer(raw, np.int16).astype(float); n = len(x) // 160
db = 20 * np.log10(np.sqrt((x[:n*160].reshape(n, 160) ** 2).mean(1)) + 1)
thr = umbral_voz(db)
print(f"umbral voz {thr} dB")
malos = quitados = 0
for k, c in enumerate(mapa[1:], 1):
    i = int(round(c["salida"] * 100))
    antes, despues = db[max(0, i-2):i].max(), db[i:i+1].max()  # pisa voz si suena en los 20 ms previos o en los 10 ms siguientes
    if antes >= thr or despues >= thr:
        p = mapa[k - 1]
        # corte hecho en el editor dentro de una frase: mismo audio seguido, no hay salto
        if p["fuente"] == c["fuente"] and abs(c["s"] - p["e"]) < 0.05:
            continue
        # misma grabación y salto de < 3 s: es un tartamudeo quitado a propósito
        # entre palabras pegadas (no hay silencio donde cortar). Escucharlo.
        if p["fuente"] == c["fuente"] and 0 < c["s"] - p["e"] < 3:
            quitados += 1
            print(f"  repetición quitada entre palabras pegadas  t={c['salida']:7.2f}  ({c['fuente']} {p['e']:.2f}→{c['s']:.2f})")
            continue
        malos += 1
        print(f"  CORTE CON VOZ  t={c['salida']:7.2f}  antes {antes:5.1f} dB  después {despues:5.1f} dB  ({c['fuente']} {c['s']:.2f})")
print(f"cortes de audio: {len(mapa)-1}, con voz encima: {malos}, repeticiones quitadas sin silencio: {quitados}")
f = subprocess.run(["ffmpeg", "-v", "error", "-i", v, "-vf", "scale=64:36,format=gray", "-f", "rawvideo", "-"],
                   capture_output=True, check=True).stdout
f = np.frombuffer(f, np.uint8).reshape(-1, 36, 64).astype(float)
# zona del cuadradito en cada fotograma: donde se puso en el editor (px/py del mapa,
# rejilla de 1920; 480x270) o la de siempre, abajo a la izquierda. Solo en planos con cuadradito.
fin_m = [c["salida"] for c in mapa[1:]] + [len(f) / 30]
mal = []
for k, c in enumerate(mapa):
    if c.get("plano") != "pip":
        continue
    px, py = c.get("px", 40), c.get("py", 770)
    y0, y1 = int(py / 1080 * 36) + 1, int((py + 270) / 1080 * 36) - 1
    x0, x1 = int(px / 1920 * 64) + 1, int((px + 480) / 1920 * 64) - 1
    for i in range(int(c["salida"] * 30), min(len(f), int(fin_m[k] * 30))):
        if f[i, y0:y1, x0:x1].mean() > 245 and f[i].mean() < 245:
            mal.append(i)
print(f"fotogramas con el cuadradito en blanco: {len(mal)} {[round(i/30,2) for i in mal[:10]]}")

d = np.abs(np.diff(f, axis=0)).mean(axis=(1, 2))
fin = [c["salida"] for c in mapa[1:]] + [len(f) / 30]
tramos_cara = [(c["salida"], fin[k]) for k, c in enumerate(mapa) if c["plano"] == "cara"]
congelados = [i + 1 for i in range(len(d)) if d[i] < 0.05
              and any(a <= (i + 1) / 30 < b for a, b in tramos_cara)]
print(f"fotogramas congelados en planos de cara: {len(congelados)} {[round(i / 30, 2) for i in congelados[:10]]}")
on = db >= thr; huecos = []; k = 0
while k < len(on):
    if not on[k]:
        j = k
        while j < len(on) and not on[j]: j += 1
        huecos.append((k / 100, (j - k) / 100)); k = j
    else:
        k += 1
largos = [(round(a, 1), d_) for a, d_ in huecos[1:-1] if d_ > 0.3]
print(f"silencios de más de 0,3 s: {len(largos)} {largos[:12]}  (solo valen en pantalla con acción)")
sys.exit(1 if malos or mal or congelados else 0)
