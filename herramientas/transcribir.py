#!/usr/bin/env python3
"""Transcribe el completo palabra a palabra y audita lo que Whisper rompe.

    herramientas/py herramientas/transcribir.py <proyecto> [--vocab "..."]
        [--modelo medium|large-v3] [--sin-vad] [--arreglos trabajo/arreglos.txt]

Lee assets/<proyecto>-completo.mov (o --video, p. ej. la base de un reel) y escribe:
    palabras.json                 [{w,s,e}]  lo que leen datos.js y la propuesta
    transcript.json               formato de los subtítulos (build-subtitulos.mjs)
    trabajo/palabras-whisper.json lo que dijo Whisper, sin tocar
    trabajo/transcripcion.txt     por segmentos, para leerla ENTERA

Los tiempos de palabra no son un extra: cada pieza de un grafico entra sobre
la palabra que la nombra. Transcribe siempre sobre el completo ya unido con
unir-clips.sh (audio rehecho clip a clip); sobre un concat a pelo los tiempos
salen atrasados.

--arreglos: un fichero con una correccion por linea, "tiempo palabra -> nueva".
    28.98 Chaggpt -> ChatGPT
    87.32 verte -> abierto
    9.10 no lo -> nos          (varias palabras -> una)
    22.36 eh ->                (nueva vacia: se borra)
    12.50 delmismo -> del mismo   (con espacios: se parte repartiendo el tiempo)
Se aplican a palabras.json y transcript.json; el bruto se conserva. Lista las
correcciones en la propuesta: si cambia el sentido, hay que enseñárselo a quien habla.
El vocabulario del canal sale de config/vocabulario.txt; --vocab añade el de este vídeo.
"""
import argparse, json, os, pathlib, subprocess, sys, tempfile

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from ajustes import ajustes, prompt_whisper  # noqa: E402
AJ = ajustes()


def a_wav(entrada):
    tmp = pathlib.Path(tempfile.mkdtemp()) / "audio.wav"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(entrada), "-vn", "-ac", "1", "-ar", "16000",
                    "-c:a", "pcm_s16le", str(tmp)], check=True)
    return tmp


def lee_arreglos(ruta):
    out = []
    for ln in pathlib.Path(ruta).read_text(encoding="utf-8").splitlines():
        ln = ln.split("#")[0].strip()
        if not ln or "->" not in ln: continue
        izq, der = ln.split("->", 1)
        partes = izq.split()
        out.append((float(partes[0]), partes[1:], der.strip()))
    return out


def aplica(palabras, arreglos):
    """palabras: [{w,s,e,p}] ordenadas. Casa por tiempo (+-0,35 s) y texto."""
    def limpio(t): return t.strip().strip(".,;:!?¿¡\"'«»()").lower()
    hechas = []
    for t, viejas, nueva in arreglos:
        n = len(viejas)
        idx = None
        for i in range(len(palabras) - n + 1):
            if abs(palabras[i]["s"] - t) <= 0.35 and all(limpio(palabras[i + k]["w"]) == limpio(viejas[k]) for k in range(n)):
                idx = i; break
        if idx is None:
            print(f"  ✗ arreglo sin casar: {t} {' '.join(viejas)!r}"); continue
        s, e = palabras[idx]["s"], palabras[idx + n - 1]["e"]
        trozos = nueva.split()
        nuevas = []
        if trozos:
            paso = (e - s) / len(trozos)
            nuevas = [{"w": tr, "s": round(s + k * paso, 3), "e": round(s + (k + 1) * paso, 3), "p": 1.0}
                      for k, tr in enumerate(trozos)]
        palabras[idx:idx + n] = nuevas
        hechas.append((t, " ".join(viejas), nueva))
    return hechas


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("proyecto")
    ap.add_argument("--video", default=None)
    ap.add_argument("--vocab", default="")
    ap.add_argument("--modelo", default="medium",
                    help="medium respeta el vocabulario tecnico; small lo destroza; large-v3 si se come el arranque")
    ap.add_argument("--sin-vad", action="store_true", help="sin filtro de voz (si se come tramos o tomas repetidas)")
    ap.add_argument("--arreglos", default=None)
    a = ap.parse_args()

    try:
        from faster_whisper import WhisperModel
    except ImportError:
        sys.exit("falta faster-whisper: usa herramientas/py")

    proy = pathlib.Path(a.proyecto).resolve()
    (proy / "trabajo").mkdir(parents=True, exist_ok=True)
    video = pathlib.Path(a.video) if a.video else next(iter(sorted(proy.glob("assets/*-completo.mov")) +
                                                          sorted(proy.glob("assets/*-base.mov"))), None)
    if not video or not video.exists():
        sys.exit("no encuentro assets/*-completo.mov ni assets/*-base.mov; pasa --video")

    wav = a_wav(video)
    m = WhisperModel(a.modelo, device="cpu", compute_type="int8", cpu_threads=os.cpu_count())
    it, info = m.transcribe(str(wav), language=AJ.get("idioma", "es"), beam_size=5, vad_filter=not a.sin_vad,
                            vad_parameters=dict(min_silence_duration_ms=500),
                            initial_prompt=prompt_whisper(a.vocab),
                            condition_on_previous_text=False, word_timestamps=True)
    segs, palabras = [], []
    for s in it:
        segs.append({"start": round(s.start, 2), "end": round(s.end, 2), "text": s.text.strip()})
        for w in (s.words or []):
            palabras.append({"w": w.word.strip(), "s": round(w.start, 3), "e": round(w.end, 3), "p": round(w.probability, 3)})
        print(f"{s.start:7.2f}-{s.end:7.2f}  {s.text.strip()}", flush=True)

    (proy / "trabajo/palabras-whisper.json").write_text(json.dumps(palabras, ensure_ascii=False), encoding="utf-8")
    (proy / "trabajo/transcripcion.txt").write_text(
        "\n".join(f"{s['start']:7.2f}  {s['text']}" for s in segs) + "\n", encoding="utf-8")

    hechas = aplica(palabras, lee_arreglos(a.arreglos)) if a.arreglos else []

    (proy / "palabras.json").write_text(
        json.dumps([{"w": p["w"], "s": p["s"], "e": p["e"]} for p in palabras], ensure_ascii=False), encoding="utf-8")
    (proy / "transcript.json").write_text(json.dumps({
        "language": info.language, "segments": segs,
        "words": [{"word": " " + p["w"], "start": p["s"], "end": p["e"], "prob": p["p"]} for p in palabras]},
        ensure_ascii=False, indent=1), encoding="utf-8")

    print(f"\n{len(segs)} segmentos · {len(palabras)} palabras -> palabras.json, transcript.json, trabajo/")
    if hechas:
        print("\n== arreglos aplicados ==")
        for t, v, n in hechas: print(f"  {t:7.2f}  {v!r} -> {n!r}")

    print("\n== auditoria ==")
    largas = [w for w in palabras if w["e"] - w["s"] > 0.9]
    print("  duracion absurda (>0,9 s): " + (", ".join(f"{w['s']:.2f} {w['w']!r} ({w['e']-w['s']:.2f} s)" for w in largas) or "ninguna"))
    if largas: print("    -> puede haberse comido un tramo. Retranscribelo suelto con --sin-vad y empalma.")
    flojas = [w for w in palabras if w["p"] < 0.5]
    print("  probabilidad baja (<0,5): " + (", ".join(f"{w['s']:.2f} {w['w']!r}" for w in flojas) or "ninguna"))
    huecos = [(x["e"], y["s"], y["w"]) for x, y in zip(palabras, palabras[1:]) if y["s"] - x["e"] > 0.8]
    print("  huecos >0,8 s: " + (", ".join(f"{p:.2f}->{q:.2f} antes de {w!r}" for p, q, w in huecos) or "ninguno"))
    # errores típicos de Whisper en español; añade los tuyos en config/sospechosas.txt
    sospechosas = ["a la gente", "una gente", "la guía", "chaggpt"]
    ps = pathlib.Path(__file__).resolve().parent.parent / "config" / "sospechosas.txt"
    if ps.exists():
        sospechosas += [l.split("#")[0].strip().lower() for l in ps.read_text(encoding="utf-8").splitlines() if l.split("#")[0].strip()]
    texto = " ".join(p["w"].lower() for p in palabras)
    vistas = [s for s in sospechosas if s in texto]
    print("  sospechosas habituales: " + (", ".join(vistas) or "ninguna"))
    print("\n  Lee trabajo/transcripcion.txt ENTERA: el error caro suena bien ('a la gente' por 'al agente').")
    import shutil; shutil.rmtree(wav.parent, ignore_errors=True)


if __name__ == "__main__":
    main()
