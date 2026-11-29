"""Lo que todos los scripts necesitan saber del repo y de quien lo usa.

    from ajustes import RAIZ, ajustes, vocabulario, color, umbral_voz

- RAIZ: la raíz del repo (donde están config/, marca/, biblioteca/...).
- ajustes(): config/ajustes.json (lo rellena el onboarding, /empezar).
- vocabulario(): config/vocabulario.txt en una línea, para el prompt de Whisper.
- color("fondo"): un color de marca/tokens.css (--fondo), en "#RRGGBB".
- umbral_voz(db): dB a partir de los cuales hay voz, a partir de la grabación.

Cualquier script de .claude/skills/*/scripts lo importa así:
    sys.path.insert(0, <RAIZ>/herramientas)
"""
import json, os, re

AQUI = os.path.dirname(os.path.abspath(__file__))
RAIZ = os.path.dirname(AQUI)

POR_DEFECTO = {
    "configurado": False,
    "idioma": "es",
    "fps": 30,
    "camara_patron": r"^(IMG_|DSC|C\d{4}|GX|GH|MVI_|PXL_|VID_)",
    "pantalla_patron": r"^\d{4}-\d{2}-\d{2}[ _]\d{2}[-.]\d{2}[-.]\d{2}",
    "audio_bueno": "pantalla",
    "camara_giro": "auto",
    "umbral_voz_db": None,
    "silencio_max": 0.12,
    "aire_antes": 0.03,
    "aire_despues": 0.05,
    "uhd": False,
    "entrega_16x9": "compuesto",
    "musica": "biblioteca/musica",
    "sonidos": "biblioteca/sonidos",
    "musica_db_bajo_voz": 24,
    "musica_en_video_largo": False,
    "musica_en_reels": True,
    "sfx_db": -14,
    "hyperframes": "0.8.62",
    "modelo_whisper": "deepdml/faster-whisper-large-v3-turbo-ct2",
}


def ajustes():
    p = os.path.join(RAIZ, "config", "ajustes.json")
    a = dict(POR_DEFECTO)
    if os.path.exists(p):
        a.update({k: v for k, v in json.load(open(p, encoding="utf-8")).items() if not k.startswith("_")})
    return a


def ruta(clave):
    """Ruta de ajustes (relativa a la raíz o absoluta, con ~)."""
    v = os.path.expanduser(str(ajustes()[clave]))
    return v if os.path.isabs(v) else os.path.join(RAIZ, v)


def vocabulario():
    p = os.path.join(RAIZ, "config", "vocabulario.txt")
    if not os.path.exists(p):
        return ""
    lineas = [l.split("#")[0].strip() for l in open(p, encoding="utf-8")]
    return ", ".join(l for l in lineas if l)


def prompt_whisper(extra=""):
    """Contexto inicial para Whisper: tema del canal + vocabulario propio."""
    a = ajustes()
    tema = a.get("tema_canal") or "Vídeo hablado"
    v = ", ".join(x for x in (vocabulario(), extra) if x)
    return f"{tema}. " + (f"Vocabulario: {v}." if v else "")


def tokens():
    p = os.path.join(RAIZ, "marca", "tokens.css")
    if not os.path.exists(p):
        return {}
    return dict(re.findall(r"--([\w-]+)\s*:\s*([^;]+);", open(p, encoding="utf-8").read()))


def color(nombre, defecto="#111111"):
    v = tokens().get(nombre, defecto).strip()
    return v if v.startswith("#") else defecto


def color_ffmpeg(nombre, defecto="#111111"):
    return "0x" + color(nombre, defecto).lstrip("#")[:6]


def umbral_voz(db):
    """Umbral de voz en dB (sobre 1 LSB, ventanas de 10 ms).

    Si config/ajustes.json fija "umbral_voz_db", manda ese. Si no, se calcula
    de la propia grabación: entre el suelo de ruido (percentil 10) y la voz
    (percentil 90), a un tercio del camino. Con un micro con puerta de ruido
    (silencio digital entre frases) sale ~40 dB; con ruido de sala, más alto.
    """
    fijo = ajustes().get("umbral_voz_db")
    if fijo:
        return float(fijo)
    import numpy as np
    db = np.asarray(db, float)
    if not len(db):
        return 40.0
    suelo, voz = np.percentile(db, 10), np.percentile(db, 90)
    return float(max(30.0, suelo + (voz - suelo) / 3))
