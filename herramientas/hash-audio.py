#!/usr/bin/env python3
"""Huella del audio de un vídeo (PCM 16 bits), para comprobar que es bit a bit el original.
Sustituye a "ffmpeg … | md5 -q", que solo existe en Mac.
    herramientas/py herramientas/hash-audio.py <video>"""
import hashlib, subprocess, sys
p = subprocess.Popen(["ffmpeg", "-v", "error", "-i", sys.argv[1], "-vn", "-f", "s16le", "-acodec", "pcm_s16le", "-"],
                     stdout=subprocess.PIPE)
h = hashlib.md5()
for trozo in iter(lambda: p.stdout.read(1 << 20), b""):
    h.update(trozo)
p.wait()
print(h.hexdigest())
