"""Frases de palabras/<base>.fw.json partidas en pausas de más de 0,7 s, con tiempos.
Para elegir tomas.  herramientas/py frases.py <base> [hasta_segundo]"""
import json, sys
b = sys.argv[1]; lim = float(sys.argv[2]) if len(sys.argv) > 2 else 1e9
W = json.load(open(f"palabras/{b}.fw.json")); line = []; t0 = None; prev = None
for x in W:
    if x["s"] > lim: break
    if prev and x["s"] - prev["e"] > 0.7:
        print(f"{t0:7.2f}-{prev['e']:7.2f} | {' '.join(line)}"); line = []; t0 = None
    if t0 is None: t0 = x["s"]
    line.append(x["w"]); prev = x
if line: print(f"{t0:7.2f}-{prev['e']:7.2f} | {' '.join(line)}")
