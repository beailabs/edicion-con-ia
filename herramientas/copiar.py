#!/usr/bin/env python3
"""Copia una carpeta en otra con exclusiones, siguiendo enlaces (sustituye a rsync,
que no existe en Windows).
    herramientas/py herramientas/copiar.py <origen> <destino> [--excluir patrón ...]
Los patrones son de nombre (fnmatch): "*.mov", "renders", ".*"."""
import fnmatch, os, shutil, sys
args = sys.argv[1:]
src, dst = args[0], args[1]
excl = args[args.index("--excluir") + 1:] if "--excluir" in args else []
def fuera(nombre):
    return any(fnmatch.fnmatch(nombre, p) for p in excl)
for raiz, dirs, ficheros in os.walk(src, followlinks=True):
    dirs[:] = [d for d in dirs if not fuera(d)]
    rel = os.path.relpath(raiz, src)
    os.makedirs(os.path.join(dst, rel), exist_ok=True)
    for f in ficheros:
        if not fuera(f):
            shutil.copy2(os.path.join(raiz, f), os.path.join(dst, rel, f))
