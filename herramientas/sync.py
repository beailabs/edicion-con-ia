#!/usr/bin/env python3
"""Desfase de audio entre la fuente y el render, por correlacion del PCM.

    herramientas/py sync.py fuente.mov salida.mp4

Imprime el desfase en muestras (48 kHz) en varias ventanas repartidas por el
video. Cero o +-1 es lo normal; +-2400 (50 ms) ya se nota en un corte seco.
Necesita numpy (el .venv del repo)."""
import subprocess, sys
import numpy as np


def pcm(path):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", path, "-vn", "-ac", "1", "-ar", "48000",
                          "-f", "s16le", "-"], capture_output=True, check=True).stdout
    return np.frombuffer(raw, dtype=np.int16).astype(np.float64)


a, b = pcm(sys.argv[1]), pcm(sys.argv[2])
dur = min(len(a), len(b)) / 48000
print(f"muestras fuente {len(a)} · salida {len(b)} · diferencia {len(b)-len(a):+d} ({(len(b)-len(a))/48:.1f} ms)")
n, m = 4 * 48000, 4800
puntos = [t for t in (3, dur * 0.25, dur * 0.5, dur * 0.75, dur - 6) if 0 < t < dur - 5]
res = []
for t in puntos:
    i = int(t * 48000)
    if i - m < 0 or i + n + m > min(len(a), len(b)): continue
    x, y = a[i:i + n], b[i - m:i + n + m]
    if np.abs(x).max() < 50: continue   # silencio: no hay nada que correlar
    lag = int(np.argmax(np.correlate(y, x, mode="valid"))) - m
    res.append(lag)
    print(f"t={t:6.1f}s  desfase {lag:+d} muestras ({lag/48:+.1f} ms)")
print("DESFASES", res)
sys.exit(0 if res and max(abs(r) for r in res) <= 48 else 1)
