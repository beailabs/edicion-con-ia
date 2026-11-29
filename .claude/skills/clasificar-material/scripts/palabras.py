"""Palabras con tiempos precisos (faster-whisper turbo) para elegir tomas y cortar.

    cd proyectos/<video>/trabajo && "$RAIZ/herramientas/py" <skill>/scripts/palabras.py <base>... [--vocab "..."] [--sin-vad]

Lee audio/<base>.wav, escribe palabras/<base>.fw.json [{w,s,e}]. ~5x tiempo real
en un Mac con Apple Silicon. Los bordes de palabra de Whisper acaban antes que la
voz: montar.py los corrige con la energía del audio, no los uses tal cual para cortar.
El vocabulario sale de config/vocabulario.txt; --vocab añade términos de este vídeo.
--sin-vad: si el VAD se salta un tramo con voz (pasa con tomas repetidas seguidas)."""
import sys, json, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", "..", "herramientas"))
from ajustes import ajustes, prompt_whisper  # noqa: E402
args = [a for a in sys.argv[1:]]
vocab = ""
if "--vocab" in args:
    i = args.index("--vocab"); vocab = args[i + 1]; del args[i:i + 2]
vad = "--sin-vad" not in args
args = [a for a in args if a != "--sin-vad"]
os.makedirs("palabras", exist_ok=True)
from faster_whisper import WhisperModel
AJ = ajustes()
m = WhisperModel(AJ["modelo_whisper"], device="cpu", compute_type="int8", cpu_threads=os.cpu_count())
for b in args:
    segs, _ = m.transcribe(f"audio/{b}.wav", language=AJ.get("idioma", "es"), beam_size=5, word_timestamps=True,
        vad_filter=vad, vad_parameters=dict(min_silence_duration_ms=300),
        initial_prompt=prompt_whisper(vocab))
    W = [dict(w=w.word.strip(), s=round(w.start, 3), e=round(w.end, 3)) for s in segs for w in s.words]
    json.dump(W, open(f"palabras/{b}.fw.json", "w"), ensure_ascii=False)
    print(b, len(W), flush=True)
