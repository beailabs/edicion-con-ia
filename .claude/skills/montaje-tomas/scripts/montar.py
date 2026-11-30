#!/usr/bin/env python3
"""Monta un tramo de una grabación en bruto a partir de una lista de cortes (EDL).
Sirve para cámara + grabación de pantalla (multicámara) y para solo cámara.
Se lanza DESDE la carpeta trabajo/ del vídeo:

    cd proyectos/<video>/trabajo && "$RAIZ/herramientas/py" <skill>/scripts/montar.py edl-b01.json ../renders/b01.mp4

edl.json:
  {"carpeta": "<carpeta de los brutos>",
   "fuentes": {"<base>": {"cam": "<base de la cámara>" | null, "d": 3.161, "cx": 960}, ...},
   "cortes":  [["<base>", inicio, fin, "cara"|"pip"|"pantalla"|"auto"(, "entero" | "audio")], ...]}

  <base> = la FUENTE DEL AUDIO BUENO: el nombre del fichero sin extensión y con
  "_" en vez de espacios. Con multicámara es la grabación de pantalla y "cam" su
  cámara; con solo cámara, la propia cámara: {"IMG_0042": {"cam": "IMG_0042", "d": 0}}
  y todos los cortes en "cara".
  d: desfase de pares.json (clasificar.py), fuente_t = camara_t + d.
  cx: centro horizontal de la persona en la cámara (rejilla de 1920 px), para
  encuadrar el cuadradito y el recorte (mirarlo en un fotograma).
  inicio/fin: tiempos de la FUENTE que acotan la toma elegida.
  "entero": el tramo va completo, sin quitar silencios ni esperas.
  "audio": se corta por la energía del audio, sin usar las palabras (cuando
  Whisper las colocó mal en ese tramo).
  En vez de "cortes" puede llevar "trozos": [{fuente, s, e, plano, borrado}] — la
  lista exacta que guarda editor.py; se monta tal cual, sin recalcular silencios.
  Opcionales: "uhd": true (3840x2160), "cuadradito": {"PW":480, "PH":270, "PX":40, "PY":770}.
Lee audio/<base>.wav y palabras/<base>.fw.json (palabras.py) de la carpeta actual.

- El audio es SIEMPRE el de la fuente; la cámara va muda (con multicámara).
- Dentro de cada corte se quitan los silencios de más de HUECO s, dejando
  ANTES/DESPUES de aire (config/ajustes.json: silencio_max, aire_antes, aire_despues).
- En "pip"/"pantalla" NO se cortan los silencios con acción en pantalla
  (clics, menús, escribir): se mide el cambio entre fotogramas y esos tramos
  se conservan. Un spinner o el cursor solo no cuentan (UMBRAL de píxeles).
- Cámara HDR (HLG / Dolby Vision del móvil) → SDR bt709: en Mac, la copia que
  hace macOS (avconvert, herramientas/camara.py); en Windows/Linux, zscale. Girada según sus metadatos. Sin HDR, decodificación normal.
"""
import glob, json, os, subprocess, sys, tempfile

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", "..", "herramientas"))
from ajustes import ajustes, umbral_voz  # noqa: E402
from camara import MAC, info, sdr, entrada_cam  # noqa: E402,F401  (editor.py los usa como montar.*)

AJ = ajustes()
HUECO, ANTES, DESPUES = AJ["silencio_max"], AJ["aire_antes"], AJ["aire_despues"]
UMBRAL = 40          # píxeles cambiados (de 160x90) para contar como acción
ACT_ANTES, ACT_DESPUES, JUNTAR = 0.1, 0.2, 0.08
ESPERA, BORDE_ESPERA = 2.5, 1.0   # acción sin voz más larga = espera: corte seco
CALMA = 5.0                       # plano auto: s hablando sin acción para pasar a cara
# plano auto: si dice esto, está enseñando la pantalla aunque no se mueva (ajústalo a tu idioma)
SENALA = [" aquí ", " veis ", " ves ", " mira ", " mirad ", " fíjate ", " fijaos ", " pantalla ", " le damos ",
          " vemos ", " tenemos ", " tendríamos ", " nos venimos ", " te vienes ", " este ", " esta ", " estas ", " estos "]
COLA_MAX, ARRANQUE_MAX = 0.6, 0.4  # cuánto puede alargarse un borde de voz más allá de Whisper
FPS = int(AJ.get("fps", 30))
PEL = None   # carpeta de la grabación: la fija main() desde el EDL
AQUI = os.getcwd()
# cuadradito (picture in picture): 16:9, abajo a la izquierda (rejilla 1920x1080)
PW, PH, PX, PY, RADIO, BORDE = 480, 270, 40, 1080 - 270 - 40, 26, 4
# encuadre dentro del cuadradito: plano abierto, con margen (recorte de la cámara a 1920x1080)
CW, CH, CY = 1600, 900, 180
VIDEO = (".mov", ".mp4", ".m4v", ".MOV", ".MP4")


def buscar(base):
    """Fichero de los brutos cuyo nombre (sin extensión, '_' por espacios) es base."""
    for ext in VIDEO:
        for nombre in (base, base.replace("_", " ")):
            p = os.path.join(PEL, nombre + ext)
            if os.path.exists(p):
                return p
    for p in glob.glob(os.path.join(PEL, "*")):
        if os.path.splitext(os.path.basename(p))[0].replace(" ", "_") == base and p.endswith(VIDEO):
            return p
    raise SystemExit(f"no encuentro {base} en {PEL}")


nombre_pantalla = buscar   # nombre antiguo, lo usa editor.py


def actividad(base):
    """Píxeles cambiados por décima de segundo en la grabación de pantalla (cacheado)."""
    import numpy as np
    cache = os.path.join(AQUI, "palabras", base + ".act.npy")
    if os.path.exists(cache):
        return np.load(cache)
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", buscar(base), "-vf",
                          "fps=10,scale=160:90,format=gray", "-f", "rawvideo", "-"],
                         capture_output=True, check=True).stdout
    f = np.frombuffer(raw, np.uint8).reshape(-1, 90, 160).astype(np.int16)
    a = np.concatenate([[0], (np.abs(np.diff(f, axis=0)) > 12).sum(axis=(1, 2))])
    os.makedirs(os.path.dirname(cache), exist_ok=True)
    np.save(cache, a)
    return a


_ENERGIA = {}


def energia(base):
    """dB por ventana de 10 ms del audio bueno y su umbral de voz (ajustes.umbral_voz)."""
    if base not in _ENERGIA:
        import numpy as np, wave
        with wave.open(os.path.join(AQUI, "audio", base + ".wav")) as w:
            x = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(float)
        n = len(x) // 160
        db = 20 * np.log10(np.sqrt((x[:n * 160].reshape(n, 160) ** 2).mean(1)) + 1)
        _ENERGIA[base] = (db, umbral_voz(db))
    return _ENERGIA[base]


def borde_fin(db, thr, e):
    """Primer instante tras e en que hay 80 ms seguidos por debajo del umbral."""
    i, lim = int(e * 100), min(len(db) - 8, int((e + COLA_MAX) * 100))
    while i < lim and db[i:i + 8].max() >= thr:
        i += 1
    return i / 100


def borde_ini(db, thr, s):
    """Último instante antes de s con 60 ms seguidos por debajo del umbral."""
    i, lim = int(s * 100), max(6, int((s - ARRANQUE_MAX) * 100))
    while i > lim and db[i - 6:i].max() >= thr:
        i -= 1
    return i / 100


def trozos(base, a, b, plano="cara", solo_audio=False):
    """Tramos que se quedan dentro de [a, b], con su plano: [(s, e, plano), ...].

    - La voz se parte por el audio real: cualquier silencio > HUECO fuera.
    - Si se ve la pantalla, la acción en pantalla sin voz se conserva (clics,
      menús), pero si dura más de ESPERA s es una espera (generando, cargando):
      corte seco, quedan BORDE_ESPERA s al principio y al final.
    - plano "auto": cara cuando lleva >= CALMA s hablando sin acción en
      pantalla; si no, pip (el plano lo decide lo que hay que ver)."""
    import numpy as np
    if solo_audio:
        # Whisper colocó mal las palabras de este tramo: manda el audio
        todas = W = [dict(w="", s=a, e=b)]
    else:
        todas = json.load(open(os.path.join(AQUI, "palabras", base + ".fw.json")))
        W = [w for w in todas if w["s"] >= a - 0.05 and w["e"] <= b + 0.05]
    lo, hi = max(0.0, a - ARRANQUE_MAX - ANTES), b + COLA_MAX + DESPUES
    # los bordes no se meten en la palabra de fuera de la selección cuando va
    # pegada sin silencio ("Fakes y mi vídeo..."). Si hay silencio real, manda
    # el silencio: los tiempos de Whisper a veces están corridos.
    if W:
        db0, thr0 = energia(base)
        prev = [w["e"] for w in todas if w["e"] <= W[0]["s"] and w not in W]
        sig = [w["s"] for w in todas if w["s"] >= W[-1]["e"] and w not in W]
        if prev and borde_ini(db0, thr0, W[0]["s"]) <= W[0]["s"] - ARRANQUE_MAX + 0.01:
            lo = max(lo, prev[-1] + 0.02)
        if sig and borde_fin(db0, thr0, W[-1]["e"]) >= W[-1]["e"] + COLA_MAX - 0.01:
            hi = min(hi, sig[0] - 0.02)
    n = int((hi - lo) * 100) + 1
    voz = np.zeros(n, bool)
    if W:
        db, thr = energia(base)
        i0 = int(borde_ini(db, thr, W[0]["s"]) * 100); i1 = int(borde_fin(db, thr, W[-1]["e"]) * 100)
        on = db[i0:i1] >= thr
        k = 0
        while k < len(on):
            if not on[k]:
                k += 1; continue
            j = k
            while j < len(on) and (on[j] or on[j:j + int(HUECO * 100) + 1].any()):
                j += 1
            if j - k >= 6:  # >60 ms: no un chasquido
                s0 = int(((i0 + k) / 100 - ANTES - lo) * 100); e0 = int(((i0 + j) / 100 + DESPUES - lo) * 100)
                voz[max(0, s0):max(0, e0)] = True
            k = j
    accion = np.zeros(n, bool)
    act = actividad(base) if plano != "cara" else None
    if act is not None:
        for k in range(int(a * 10), min(len(act), int(b * 10) + 1)):
            if act[k] >= UMBRAL:
                s0 = int((k / 10 - ACT_ANTES - lo) * 100); e0 = int((k / 10 + 0.1 + ACT_DESPUES - lo) * 100)
                accion[max(0, s0):max(0, e0)] = True
        # esperas: acción sin voz demasiado larga -> corte seco
        sola = accion & ~voz
        k = 0
        while k < n:
            if sola[k]:
                j = k
                while j < n and sola[j]:
                    j += 1
                if (j - k) / 100 > ESPERA:
                    accion[k + int(BORDE_ESPERA * 100):j - int(BORDE_ESPERA * 100)] = False
                k = j
            else:
                k += 1
    queda = (voz | accion)[:max(0, int((hi - lo) * 100))]
    n = len(queda)
    # entre dos frases, como mucho ESPERA s de acción sin voz EN TOTAL (aunque
    # sean varias acciones cortas seguidas): quedan los primeros BORDE_ESPERA s
    # de acción (qué hace) y los últimos (qué sale). Ritmo: sin silencios.
    v = voz[:n]
    k = 0
    while k < n:
        if v[k]:
            k += 1; continue
        j = k
        while j < n and not v[j]:
            j += 1
        idx = np.flatnonzero(queda[k:j]) + k        # acción conservada en este hueco
        if len(idx) / 100 > ESPERA:
            borde = int(BORDE_ESPERA * 100)
            queda[idx[borde:len(idx) - borde]] = False
        k = j
    tramos, k = [], 0
    while k < n:
        if queda[k]:
            j = k
            while j < n and (queda[j] or (j + int(JUNTAR * 100) < n and queda[j:j + int(JUNTAR * 100)].any())):
                j += 1
            tramos.append([lo + k / 100, lo + j / 100]); k = j
        else:
            k += 1
    if plano != "auto":
        return [(s, e, plano) for s, e in tramos]
    # auto: rachas de voz sin acción en pantalla de CALMA s o más -> cara
    tiene_acc = []
    for s, e in tramos:
        seg = act[int(s * 10):int(e * 10) + 1]
        dice = " ".join(w["w"].lower().strip(".,¿?¡!") for w in W if s <= w["s"] < e)
        tiene_acc.append(bool(len(seg) and seg.max() >= UMBRAL)
                         or any(p in f" {dice} " for p in SENALA))
    planos = ["pip"] * len(tramos); k = 0
    while k < len(tramos):
        if tiene_acc[k]:
            k += 1; continue
        j = k
        while j < len(tramos) and not tiene_acc[j]:
            j += 1
        if sum(e - s for s, e in tramos[k:j]) >= CALMA:
            planos[k:j] = ["cara"] * (j - k)
        k = j
    return [(s, e, p) for (s, e), p in zip(tramos, planos)]


def mascaras(tmp):
    """PNG de la máscara redondeada y de la placa del borde del cuadradito."""
    m = os.path.join(tmp, "mascara.png"); p = os.path.join(tmp, "placa.png")
    PW, PH, RADIO, BORDE = (x * E for x in (globals()["PW"], globals()["PH"], globals()["RADIO"], globals()["BORDE"]))
    r = RADIO
    expr = (f"if(gt(abs(X-W/2+0.5),W/2-{r})*gt(abs(Y-H/2+0.5),H/2-{r}),"
            f"if(lte(hypot(abs(X-W/2+0.5)-(W/2-{r}),abs(Y-H/2+0.5)-(H/2-{r})),{r}),255,0),255)")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i", f"color=black:s={PW}x{PH}",
                    "-vf", f"format=gray,geq=lum='{expr}'", "-frames:v", "1", m], check=True)
    W2, H2, r2 = PW + 2 * BORDE, PH + 2 * BORDE, RADIO + BORDE
    expr2 = expr.replace(str(r), str(r2))
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i", f"color=white:s={W2}x{H2}",
                    "-vf", f"format=rgba,geq=r=255:g=255:b=255:a='{expr2}'", "-frames:v", "1", p], check=True)
    return m, p


# 4K ("uhd": true en el EDL): todo a 3840x2160. Las medidas del cuadradito (PW, CW, cx…)
# siguen en la rejilla de 1920 y se multiplican por E.
E = 1


def render_trozo(i, fuente, cam, d, s, e, plano, tmp, masc, cx=960, fundir_ini=True, fundir_fin=True, px=None, py=None):
    n = max(1, round((e - s) * FPS)); dur = n / FPS
    out = os.path.join(tmp, f"t{i:04d}.mkv")
    pan = buscar(fuente)
    args = ["ffmpeg", "-v", "error", "-y", "-ss", f"{s:.4f}", "-t", f"{dur + 0.5:.4f}", "-i", pan]
    W, H = 1920 * E, 1080 * E
    if plano in ("cara", "pip"):
        cs = s - d
        if cs < 0:
            raise SystemExit(f"{fuente} {s:.2f}: la cámara aún no grababa (cam {cs:.2f})")
        ruta_cam = sdr(buscar(cam))          # HDR en Mac: la copia SDR de macOS (el audio sale de [0])
        opc, cam_f = entrada_cam(ruta_cam, W, H)
        args += [*opc, "-ss", f"{cs:.4f}", "-t", f"{dur + 0.5:.4f}", "-i", ruta_cam]
    pan_f = f"scale={W}:{H}:flags=lanczos,format=yuv420p"
    # posición del cuadradito: la del editor (px/py, rejilla de 1920) o la de siempre
    PW, PH, PX, PY, BORDE, CW, CH, CY = (v * E for v in (globals()["PW"], globals()["PH"],
                                                         globals()["PX"] if px is None else round(px),
                                                         globals()["PY"] if py is None else round(py),
                                                         globals()["BORDE"], globals()["CW"], globals()["CH"], globals()["CY"]))
    cx = cx * E
    if plano == "cara":
        fc = f"[1:v]{cam_f},fps={FPS},setsar=1,format=yuv420p[v]"
    elif plano == "pantalla":
        fc = f"[0:v]setpts=PTS-STARTPTS,fps={FPS},{pan_f},setsar=1[v]"
    else:
        args += ["-i", masc[0], "-i", masc[1]]
        fc = (f"[0:v]setpts=PTS-STARTPTS,fps={FPS},{pan_f},setsar=1[bg];"
              f"[1:v]{cam_f},fps={FPS},crop={CW}:{CH}:{min(W - CW, max(0, cx - CW // 2))}:{CY},scale={PW}:{PH},format=yuva420p[c];"
              f"[2:v]format=gray,scale={PW}:{PH}[m];[c][m]alphamerge[cr];"
              f"[bg][3:v]overlay={PX - BORDE}:{PY - BORDE}[b1];[b1][cr]overlay={PX}:{PY}:format=auto:eof_action=repeat:repeatlast=1,format=yuv420p[v]")
    fc += (f";[0:a]asetpts=PTS-STARTPTS,aresample=48000,aformat=channel_layouts=stereo,atrim=0:{dur:.6f},"
           + ("afade=t=in:d=0.01," if fundir_ini else "")
           + (f"afade=t=out:st={max(0, dur - 0.015):.6f}:d=0.015," if fundir_fin else "")
           + f"apad=whole_dur={dur:.6f}[a]")
    args += ["-filter_complex", fc, "-map", "[v]", "-map", "[a]", "-frames:v", str(n),
             "-c:v", "libx264", "-preset", "medium", "-crf", "16", "-pix_fmt", "yuv420p",
             "-color_primaries", "bt709", "-color_trc", "bt709", "-colorspace", "bt709",
             "-c:a", "pcm_s16le", "-t", f"{dur:.6f}", out]
    subprocess.run(args, check=True)
    return out, dur


def main():
    global PEL, E, PW, PH, PX, PY
    edl = json.load(open(sys.argv[1])); salida = sys.argv[2]
    PEL = os.path.expanduser(edl["carpeta"]); E = 2 if edl.get("uhd", AJ.get("uhd")) else 1
    q = edl.get("cuadradito", {})
    PW, PH, PX, PY = (q.get(k, globals()[k]) for k in ("PW", "PH", "PX", "PY"))
    tmp = tempfile.mkdtemp(dir=AQUI, prefix="render-")
    masc = mascaras(tmp)
    lista, t, mapa, plan = [], 0.0, [], []
    ultimo = fin_real = None
    i = 0
    # "trozos": lista exacta (la guarda el editor) -> se monta tal cual
    cortes = edl.get("cortes") or [[x["fuente"], x["s"], x["e"], x["plano"], "entero",
                                    {k: x[k] for k in ("px", "py") if x.get(k) is not None}]
                                   for x in edl["trozos"] if not x.get("borrado")]
    for corte in cortes:
        fuente, a, b, plano = corte[:4]
        pos = next((x for x in corte[4:] if isinstance(x, dict)), {})
        f = edl["fuentes"][fuente]
        lista_t = ([(a, b, plano)] if "entero" in corte[4:]
                   else trozos(fuente, a, b, plano, solo_audio="audio" in corte[4:]))
        for s, e, pl in lista_t:
            # nunca repetir audio: si este trozo empieza antes de que acabe el
            # anterior de la misma grabación, empieza donde acabó aquel.
            # Solo si de verdad se pisan: un trozo movido de sitio a propósito se respeta.
            if ultimo and ultimo[0] == fuente and ultimo[2] <= s < ultimo[1]:
                s = ultimo[1]
                if e - s < 1 / FPS:
                    continue
            ultimo = (fuente, e, s)
            if pl in ("cara", "pip") and (f.get("cam") is None or s - f.get("d", 0) < 0):
                pl = "pantalla"   # no hay cámara (o aún no grababa)
            if f.get("cam") == fuente:
                pl = "cara"       # solo cámara: no hay pantalla que enseñar
            plan.append([fuente, s, e, pl, f, pos])
    # trozos seguidos de la misma grabación (un corte en el editor para cambiar
    # de plano a mitad de frase): el audio sigue sin fundido ni hueco
    for k, (fuente, s, e, pl, f, pos) in enumerate(plan):
        pegado_ant = k > 0 and plan[k - 1][0] == fuente and abs(plan[k - 1][2] - s) < 0.005
        pegado_sig = k + 1 < len(plan) and plan[k + 1][0] == fuente and abs(plan[k + 1][1] - e) < 0.005
        if pegado_ant:
            s = fin_real   # empieza donde de verdad acabó el anterior (redondeo a fotogramas)
        out, dur = render_trozo(i, fuente, f.get("cam"), f.get("d", 0), s, e, pl, tmp, masc, f.get("cx", 960),
                                fundir_ini=not pegado_ant, fundir_fin=not pegado_sig,
                                px=pos.get("px"), py=pos.get("py"))
        fin_real = s + dur
        lista.append(out); mapa.append(dict(salida=round(t, 3), fuente=fuente, s=round(s, 3), e=round(e, 3), plano=pl,
                                            px=pos.get("px", PX), py=pos.get("py", PY)))
        print(f"{t:7.2f}s  {fuente} {s:7.2f}-{e:7.2f}  {pl}", flush=True)
        t += dur; i += 1
    with open(os.path.join(tmp, "lista.txt"), "w") as fh:
        fh.writelines(f"file '{p}'\n" for p in lista)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", os.path.join(tmp, "lista.txt"),
                    "-c:v", "copy", "-c:a", "aac", "-b:a", "256k", "-movflags", "+faststart", salida], check=True)
    json.dump(mapa, open(os.path.splitext(salida)[0] + ".mapa.json", "w"), indent=1)
    import shutil
    shutil.rmtree(tmp, ignore_errors=True)
    print(f"→ {salida}  {t:.2f}s  ({len(lista)} trozos)")


if __name__ == "__main__":
    main()
