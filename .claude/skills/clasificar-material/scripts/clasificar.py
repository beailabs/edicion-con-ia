#!/usr/bin/env python3
"""Primer paso de un montaje en bruto: inventario, audios, parejas y desfases.

    cd proyectos/<video>/trabajo && "$RAIZ/herramientas/py" "$RAIZ/.claude/skills/clasificar-material/scripts/clasificar.py" "<carpeta de brutos>" [--transcribir]

Escribe en la carpeta actual:
  audio/<base>.wav          16 kHz mono de cada vídeo (base: nombre sin extensión, "_" por espacios)
  inventario.json           cada fichero: tipo, inicio (UTC), duración, resolución, HDR, rotación
  pares.json                cada cámara → su pantalla y desfase  (pantalla_t = camara_t + d)
  transcripcion/todo.txt    con --transcribir: transcripción rápida (faster-whisper, SIN VAD: el VAD
                            se come las tomas repetidas) de las fuentes con audio bueno, con las
                            repeticiones en bucle de Whisper colapsadas (x N)
Imprime la tabla para la clasificación.

Qué es cámara y qué es pantalla: config/ajustes.json ("camara_patron" y
"pantalla_patron", expresiones regulares sobre el nombre del fichero). Si no
casa ninguno: cámara si trae metadatos de Apple o HDR; pantalla si el nombre
empieza por una fecha y tiene audio.

Si NO hay grabaciones de pantalla (solo cámara), cada cámara es su propia
fuente: su audio es el bueno y va en pares.json con "pan": null.

Cómo empareja: por hora de grabación (los relojes difieren ~2 s), y el desfase
por correlación de la envolvente en d0 ± 40 s, afinado a muestra en varias
ventanas de 6 s (mediana). Si las ventanas no coinciden (dispersión > 20 ms),
o la correlación real del pico es baja (< 0,3), se marca DUDOSO: comprobarlo
antes de montar. Entre varias pantallas candidatas gana la de mayor correlación.
"""
import glob, json, os, re, subprocess, sys, warnings, wave
from datetime import datetime
import numpy as np

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", "..", "herramientas"))
from ajustes import ajustes, prompt_whisper  # noqa: E402

warnings.filterwarnings("ignore", category=RuntimeWarning)  # ventanas vacías en clips sin pareja

SR = 16000
VIDEO = (".mov", ".mp4", ".m4v")
IMAGEN = (".png", ".jpg", ".jpeg", ".webp", ".gif")
AJ = ajustes()


def base(p):
    return os.path.splitext(os.path.basename(p))[0].replace(" ", "_")


def probe(p):
    j = json.loads(subprocess.run(["ffprobe", "-v", "error", "-print_format", "json", "-show_format",
                                   "-show_streams", p], capture_output=True, check=True).stdout)
    v = next((s for s in j["streams"] if s["codec_type"] == "video"), None)
    a = any(s["codec_type"] == "audio" for s in j["streams"])
    tags = j["format"].get("tags", {})
    ini = tags.get("creation_time")
    rot = 0
    for sd in (v or {}).get("side_data_list", []):
        rot = sd.get("rotation", rot)
    ini_ts = ini and datetime.fromisoformat(ini.replace("Z", "+00:00")).timestamp()
    if ini_ts is None:  # capturas sin creation_time: hora local del nombre "YYYY-MM-DD HH-MM-SS"
        try:
            ini_ts = datetime.strptime(os.path.basename(p)[:19], "%Y-%m-%d %H-%M-%S").timestamp()
        except ValueError:
            pass
    if ini_ts is None:  # sin metadatos ni fecha en el nombre: la hora del fichero (≈ fin de la grabación)
        ini_ts = os.path.getmtime(p) - float(j["format"]["duration"])
    return dict(fichero=os.path.basename(p), base=base(p), dur=float(j["format"]["duration"]),
                ancho=v and v["width"], alto=v and v["height"], fps=v and v.get("r_frame_rate"),
                hdr=bool(v and v.get("color_transfer") in ("arib-std-b67", "smpte2084")),
                rot=rot, audio=a, apple="com.apple.quicktime.make" in tags,
                inicio=ini_ts)


def tipo(x):
    f = x["fichero"]
    if f.lower().endswith(IMAGEN):
        return "imagen"
    if AJ.get("camara_patron") and re.search(AJ["camara_patron"], f):
        return "camara"
    if AJ.get("pantalla_patron") and re.search(AJ["pantalla_patron"], f) and x.get("audio"):
        return "pantalla"
    if x.get("apple") or x.get("hdr"):
        return "camara"
    if f[:4].isdigit() and x.get("audio"):
        return "pantalla"
    return "otro"


def lee(p):
    with wave.open(p) as w:
        return np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float32)


def env(x, hop=160):
    n = len(x) // hop
    return np.log1p(np.abs(x[:n * hop]).reshape(n, hop).mean(1))


def desfase(xc, xp, d0, ancho=40):
    """pantalla_t = camara_t + d, buscando en d0 ± ancho s."""
    ec, ep = env(xc), env(xp)
    a, b = ep - ep.mean(), ec - ec.mean()
    n = 1 << int(np.ceil(np.log2(len(a) + len(b))))
    cc = np.fft.irfft(np.fft.rfft(a, n) * np.conj(np.fft.rfft(b, n)), n)
    lags = np.arange(int((d0 - ancho) * 100), int((d0 + ancho) * 100))
    ov = np.minimum(len(ep), lags + len(ec)) - np.maximum(0, lags)
    v = np.where(ov > 0.5 * min(len(ec), len(ep)), cc[lags % n] / np.maximum(ov, 1), -np.inf)
    d = lags[int(np.argmax(v))] / 100
    # afinar a muestra en las ventanas donde más se habla, dentro del solape
    # (con margen de ±1 s para buscar); 6 s, o 3 s si el clip es corto
    L = (6 if len(xc) > 20 * SR else 3) * SR
    t0, t1 = max(0.5, 1.2 - d), min(len(xc) / SR - L / SR, len(xp) / SR - d - L / SR - 1.2)
    paso = L / SR / 2
    cand = [t0 + k * paso for k in range(int(max(0, t1 - t0) / paso) + 1)]
    vent = sorted(cand, key=lambda s: -np.abs(xc[int(s * SR):int(s * SR) + L]).mean())[:8]
    res = []
    picos = []
    for t in vent:
        i = int(t * SR); x = xc[i:i + L]
        lo, hi = max(0, int((t + d - 1) * SR)), min(len(xp), int((t + d + 1) * SR) + L)
        if len(x) < L or np.abs(x).max() < 300 or hi - lo < len(x) + SR // 2:
            continue
        y = xp[lo:hi]; x = (x - x.mean()) / (x.std() + 1e-9)
        m = 1 << int(np.ceil(np.log2(len(y) + len(x))))
        c = np.fft.irfft(np.fft.rfft(y, m) * np.conj(np.fft.rfft(x, m)), m)[:len(y) - len(x)]
        e = np.sqrt(np.convolve(y * y, np.ones(len(x)), "valid")[:len(c)])
        e = np.maximum(e, 0.1 * np.median(e) + 1)  # su pantalla tiene silencio digital: no dividir entre 0
        k = int(np.argmax(c / e))
        res.append((lo + k - i) / SR); picos.append(float((c / e)[k] / np.sqrt(len(x))))
    if not res:
        return d, None, 0
    med = float(np.median(res))
    buenos = [r for r in res if abs(r - med) < 0.02]
    # calidad = correlación real (0-1) de las ventanas que coinciden
    calidad = float(np.median([p for r, p in zip(res, picos) if abs(r - med) < 0.02]))
    return round(med, 4), round(len(buenos) / len(res), 2), round(calidad, 2)


def brillo(p, dur):
    out = []
    for k in (0.2, 0.5, 0.8):
        raw = subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{dur * k:.2f}", "-i", p, "-frames:v", "1",
                              "-vf", "scale=32:18,format=gray", "-f", "rawvideo", "-"], capture_output=True).stdout
        out.append(int(np.frombuffer(raw, np.uint8).mean()) if raw else -1)
    return out


def transcribir(bases):
    """Transcripción rápida para clasificar: segmentos con su minuto, sin VAD."""
    os.makedirs("transcripcion", exist_ok=True)
    pend = [b for b in bases if not os.path.exists(f"transcripcion/{b}.json")]
    if pend:
        from faster_whisper import WhisperModel
        m = WhisperModel(AJ["modelo_whisper"], device="cpu", compute_type="int8", cpu_threads=os.cpu_count())
        for b in pend:
            segs, _ = m.transcribe(f"audio/{b}.wav", language=AJ.get("idioma", "es"), beam_size=1,
                                   vad_filter=False, initial_prompt=prompt_whisper())
            json.dump([dict(s=round(s.start, 2), e=round(s.end, 2), t=s.text.strip()) for s in segs],
                      open(f"transcripcion/{b}.json", "w"), ensure_ascii=False)
            print("  transcrito", b, flush=True)
    with open("transcripcion/todo.txt", "w") as fh:
        for b in bases:
            p = f"transcripcion/{b}.json"
            if not os.path.exists(p):
                continue
            fh.write(f"\n===== {b}\n"); prev, n = None, 0
            for s in json.load(open(p)):
                x = s["t"]
                if x == prev:
                    n += 1; continue
                if n:
                    fh.write(f"   (x{n + 1})\n")
                n, prev = 0, x
                fh.write(f"{int(s['s'] // 60):02d}:{int(s['s'] % 60):02d} {x}\n")


def main():
    carpeta = os.path.expanduser(sys.argv[1])
    os.makedirs("audio", exist_ok=True)
    ficheros = sorted(p for p in glob.glob(os.path.join(carpeta, "*"))
                      if p.lower().endswith(VIDEO + IMAGEN))
    inv = []
    for p in ficheros:
        x = probe(p) if not p.lower().endswith(IMAGEN) else dict(fichero=os.path.basename(p), base=base(p))
        x["tipo"] = tipo(x) if "dur" in x else "imagen"
        if x["tipo"] in ("camara", "pantalla") and x["audio"]:
            w = f"audio/{x['base']}.wav"
            if not os.path.exists(w):
                subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", p, "-map", "0:a:0", "-ac", "1",
                                "-ar", str(SR), w], check=True)
        if x["tipo"] == "pantalla":
            x["brillo"] = brillo(p, x["dur"])
        inv.append(x)
    json.dump(inv, open("inventario.json", "w"), indent=1, ensure_ascii=False)

    cams = [x for x in inv if x["tipo"] == "camara"]
    pans = [x for x in inv if x["tipo"] == "pantalla"]
    P = {x["base"]: lee(f"audio/{x['base']}.wav") for x in pans}
    pares = []
    for c in cams:
        xc = lee(f"audio/{c['base']}.wav")
        cand = [p for p in pans if p["inicio"] < c["inicio"] + c["dur"] + 5 and p["inicio"] + p["dur"] > c["inicio"] - 5]
        mejor = None
        for p in cand:
            d0 = c["inicio"] - p["inicio"]
            d, conf, cal = desfase(xc, P[p["base"]], d0)
            if conf is not None and (mejor is None or cal > mejor[3]):
                mejor = (p, d, conf, cal)
        if (mejor is None or mejor[3] < 0.3) and len(xc) >= 3 * SR:
            # las horas no ayudan (relojes distintos, ficheros copiados): se busca por audio en todas
            for p in pans:
                xp = P[p["base"]]
                d, conf, cal = desfase(xc, xp, (len(xp) - len(xc)) / 2 / SR, (len(xp) + len(xc)) / 2 / SR + 5)
                if conf is not None and (mejor is None or cal > mejor[3]):
                    mejor = (p, d, conf, cal)
        if mejor is None or len(xc) < 3 * SR:
            pares.append(dict(cam=c["base"], fichero_cam=c["fichero"], pan=None, nota="solo cámara (sin pantalla o demasiado corta)"))
            continue
        p, d, conf, cal = mejor
        sol = min(c["dur"], p["dur"] - d) - max(0, -d)
        pares.append(dict(cam=c["base"], fichero_cam=c["fichero"], pan=p["base"], fichero_pan=p["fichero"],
                          d=d, confianza=conf, correlacion=cal, solape=round(sol, 1), dur_cam=round(c["dur"], 1),
                          nota="DUDOSO: comprobar" if conf < 0.6 or cal < 0.3 else ""))
    json.dump(pares, open("pares.json", "w"), indent=1, ensure_ascii=False)

    print(f"{len(cams)} cámaras · {len(pans)} pantallas · "
          f"{sum(x['tipo'] == 'imagen' for x in inv)} imágenes · otros: {[x['fichero'] for x in inv if x['tipo'] == 'otro']}")
    if any(c.get("hdr") for c in cams):
        print("cámara en HDR (HLG/Dolby Vision): se pasa a SDR al montar (en Mac con macOS, una vez por toma, en cache/sdr/)")
    if not pans:
        print("no hay grabaciones de pantalla: cada cámara es su propia fuente (su audio es el bueno)")
    for x in pares:
        if x["pan"]:
            print(f"  {x['cam']:10s} → {x['pan']:22s} d={x['d']:+8.3f}s  conf {x['confianza']:.2f} corr {x['correlacion']:.2f}  "
                  f"solape {x['solape']:6.1f}/{x['dur_cam']:6.1f}s  {x['nota']}")
        else:
            print(f"  {x['cam']:10s} → {x['nota']}")
    sin = sorted({p["base"] for p in pans} - {x["pan"] for x in pares})
    print("pantallas sin cámara:", sin or "ninguna")
    print("pantallas en negro (brillo 0 → solo audio; mirar también si enseña un guion o datos privados):",
          [p["base"] for p in pans if min(p["brillo"]) < 5])
    if "--transcribir" in sys.argv:
        transcribir([p["base"] for p in pans] + [x["cam"] for x in pares if not x["pan"]])
        print("transcripción rápida → transcripcion/todo.txt (léela ENTERA)")


if __name__ == "__main__":
    main()
