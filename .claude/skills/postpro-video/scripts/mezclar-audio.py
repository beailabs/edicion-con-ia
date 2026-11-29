#!/usr/bin/env python3
"""Música de fondo y efectos de sonido sobre un vídeo ya terminado, sin re-renderizar.

    "$RAIZ/herramientas/py" mezclar-audio.py <entrada.mp4> <salida.mp4>
        [--musica auto | no | <fichero>]   (auto = la siguiente de la rotación)
        [--sfx sfx.txt]                    (por defecto, ./sfx.txt si existe)
        [--musica-db 24]                   (cuántos LU por debajo de la voz va la música)

- La VOZ no se toca: ni nivel, ni ecualización, ni reducción de ruido.
- La música se iguala midiendo sonoridad (EBU R128): se coloca a N LU por
  debajo de la voz (config/ajustes.json: "musica_db_bajo_voz"), con ducking
  (baja sola cuando hablas) y fundido de 1,2 s al final. Si la pista es más
  corta que el vídeo, se repite.
- sfx.txt, una línea por efecto:   <segundo>  <fichero>  [dB]
      1.94  whoosh-suave.mp3  -14
  Ficheros relativos a la carpeta de sonidos (ajustes "sonidos"). Se recorta el
  silencio inicial de cada efecto para que caiga justo en su segundo. Sin dB,
  se usa "sfx_db" de los ajustes.
- La rotación de "auto" se apunta en config/rotacion-musica.txt (la última que
  sonó), para no repetir canción en dos piezas seguidas.
El vídeo se copia tal cual; el audio sale en AAC 320k (lo que mejor suena en
los reproductores de las redes).
"""
import argparse, os, re, subprocess, sys, tempfile

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", "..", "herramientas"))
from ajustes import RAIZ, ajustes, ruta  # noqa: E402

AUDIO = (".mp3", ".wav", ".m4a", ".aac", ".flac", ".ogg", ".aiff")


def lufs(f, t=None):
    a = ["ffmpeg", "-nostdin", "-hide_banner"] + (["-t", str(t)] if t else []) + ["-i", f, "-vn", "-af", "ebur128", "-f", "null", "-"]
    r = subprocess.run(a, capture_output=True, text=True).stderr
    v = re.findall(r"I:\s*(-?[\d.]+) LUFS", r)
    return float(v[-1]) if v else None


def duracion(f):
    return float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", f],
                                capture_output=True, text=True, check=True).stdout)


def siguiente_cancion():
    carpeta = ruta("musica")
    canciones = sorted(f for f in os.listdir(carpeta) if f.lower().endswith(AUDIO)) if os.path.isdir(carpeta) else []
    if not canciones:
        sys.exit(f"no hay canciones en {carpeta}: añade pistas libres de derechos o usa --musica no")
    reg = os.path.join(RAIZ, "config", "rotacion-musica.txt")
    ultima = open(reg).read().strip().splitlines()[-1] if os.path.exists(reg) and open(reg).read().strip() else None
    i = (canciones.index(ultima) + 1) % len(canciones) if ultima in canciones else 0
    with open(reg, "a") as fh:
        fh.write(canciones[i] + "\n")
    return os.path.join(carpeta, canciones[i])


def main():
    AJ = ajustes()
    ap = argparse.ArgumentParser()
    ap.add_argument("entrada"); ap.add_argument("salida")
    ap.add_argument("--musica", default="auto")
    ap.add_argument("--sfx", default="sfx.txt")
    ap.add_argument("--musica-db", type=float, default=float(AJ["musica_db_bajo_voz"]))
    a = ap.parse_args()

    T = duracion(a.entrada)
    voz_lufs = lufs(a.entrada)
    if voz_lufs is None:
        sys.exit("no he podido medir la voz (¿el vídeo no tiene audio?)")

    cancion = None
    if a.musica != "no":
        cancion = siguiente_cancion() if a.musica == "auto" else (
            a.musica if os.path.isabs(os.path.expanduser(a.musica)) or os.path.exists(a.musica)
            else os.path.join(ruta("musica"), a.musica))
        cancion = os.path.expanduser(cancion)
        if not os.path.exists(cancion):
            sys.exit(f"no encuentro la canción {cancion}")

    efectos = []
    if os.path.exists(a.sfx):
        for n, linea in enumerate(open(a.sfx, encoding="utf-8"), 1):
            c = linea.split("#")[0].split()
            if not c:
                continue
            t, f = float(c[0]), c[1]
            db = float(c[2]) if len(c) > 2 else float(AJ["sfx_db"])
            p = f if os.path.isabs(f) else os.path.join(ruta("sonidos"), f)
            if not os.path.exists(p):
                sys.exit(f"{a.sfx}:{n}: no encuentro el efecto {p}")
            efectos.append((t, p, db))

    args = ["ffmpeg", "-nostdin", "-v", "error", "-y", "-i", a.entrada]
    fc, entradas = [], ["[voz]"]
    fc.append("[0:a]aresample=48000,aformat=channel_layouts=stereo,asplit=2[voz][llave]")
    n = 1
    vol_m = None
    if cancion:
        m_lufs = lufs(cancion, 90) or -14.0
        vol_m = 10 ** (((voz_lufs - a.musica_db) - m_lufs) / 20)
        args += ["-stream_loop", "-1", "-i", cancion]
        fc.append(f"[{n}:a]atrim=0:{T:.3f},asetpts=PTS-STARTPTS,aresample=48000,aformat=channel_layouts=stereo,"
                  f"volume={vol_m:.5f},afade=t=out:st={max(0, T - 1.2):.3f}:d=1.2[mus]")
        fc.append("[mus][llave]sidechaincompress=threshold=0.02:ratio=5:attack=15:release=350[musd]")
        entradas.append("[musd]"); n += 1
    else:
        fc.append("[llave]anullsink")
    for k, (t, p, db) in enumerate(efectos):
        args += ["-i", p]; ms = int(t * 1000)
        fc.append(f"[{n}:a]silenceremove=start_periods=1:start_threshold=-50dB,aresample=48000,"
                  f"aformat=channel_layouts=stereo,volume={db}dB,adelay={ms}|{ms}[s{k}]")
        entradas.append(f"[s{k}]"); n += 1
    if len(entradas) == 1:
        sys.exit("ni música ni efectos: no hay nada que mezclar")
    fc.append("".join(entradas) + f"amix=inputs={len(entradas)}:normalize=0:duration=first[a]")
    subprocess.run(args + ["-filter_complex", ";".join(fc), "-map", "0:v", "-map", "[a]", "-c:v", "copy",
                           "-c:a", "aac", "-b:a", "320k", "-movflags", "+faststart", a.salida], check=True)
    print(f"ok {a.salida}")
    print(f"   voz {voz_lufs:.1f} LUFS (sin tocar)")
    if cancion:
        print(f"   música {os.path.basename(cancion)} · volumen {vol_m:.4f} · {a.musica_db:.0f} LU bajo la voz, con ducking")
    print(f"   efectos: {len(efectos)}")


if __name__ == "__main__":
    main()
