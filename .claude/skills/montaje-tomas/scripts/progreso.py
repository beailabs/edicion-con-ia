#!/usr/bin/env python3
"""Barra de progreso de los renders de montar.py, en vivo.

    herramientas/py progreso.py proyectos/<video>
    herramientas/py progreso.py <carpeta del vídeo> --una    (una sola foto, sin refrescar)

Lee trabajo/edl-*.json y renders/*.log: el avance de cada bloque es la parte
del material de su lista de cortes que ya está montada. Se cierra sola cuando
aparece renders/cadena.ok. Ctrl+C para salir antes.
"""
import glob, json, os, re, sys, time

V = os.path.abspath(os.path.expanduser(sys.argv[1] if len(sys.argv) > 1 else "."))
ANCHO = 32


def avance(edl, log):
    e = json.load(open(edl))
    cortes = e.get("cortes") or [[t["fuente"], t["s"], t["e"]] for t in e.get("trozos", []) if not t.get("borrado")]
    if not cortes:
        return 0.0, "sin cortes", None
    total = sum(c[2] - c[1] for c in cortes)
    if not os.path.exists(log):
        return 0.0, "en cola", None
    txt = open(log).read()
    if re.search(r"^fin 0", txt, re.M):
        dur = re.search(r"→ .*?([\d.]+)s", txt)
        return 1.0, "verificado ✓", dur and float(dur.group(1))
    if re.search(r"^fin ", txt, re.M):
        return 1.0, "revisar ✗", None
    if "→" in txt:
        return 0.99, "verificando…", None
    ult = re.findall(r"^\s*[\d.]+s\s+(\S+)\s+([\d.]+)-", txt, re.M)
    if not ult:
        return 0.0, "empezando…", None
    fuente, s = ult[-1][0], float(ult[-1][1])
    hecho = 0.0
    for c in cortes:
        if c[0] == fuente and c[1] - 1 <= s <= c[2] + 1:
            hecho += max(0.0, s - c[1]); break
        hecho += c[2] - c[1]
    return min(0.98, hecho / total), "montando", None


def pinta():
    lineas = []
    for edl in sorted(glob.glob(os.path.join(V, "trabajo", "edl-b*.json"))):
        b = os.path.basename(edl)[4:-5]
        p, estado, dur = avance(edl, os.path.join(V, "renders", b + ".log"))
        lleno = int(p * ANCHO)
        extra = f" · {int(dur // 60)}:{int(dur % 60):02d}" if dur else ""
        lineas.append(f"  {b:8s} [{'█' * lleno}{'░' * (ANCHO - lleno)}] {p * 100:5.1f}%  {estado}{extra}")
    return "\n".join(lineas)


if "--una" in sys.argv:
    print(pinta()); sys.exit()
n = 0
try:
    while True:
        txt = pinta()
        if n:
            sys.stdout.write(f"\033[{n}F")
        sys.stdout.write(txt + "\033[K\n"); sys.stdout.flush()
        n = txt.count("\n") + 1
        if os.path.exists(os.path.join(V, "renders", "cadena.ok")):
            print("  Todo montado."); break
        time.sleep(2)
except KeyboardInterrupt:
    print()
