#!/usr/bin/env python3
"""Abre un fichero, una carpeta o una URL con la aplicación del sistema (Mac, Windows o Linux).
    herramientas/py herramientas/abrir.py <ruta | url>"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from sistema import abrir  # noqa: E402
for x in sys.argv[1:]:
    abrir(x if x.startswith("http") else os.path.abspath(x))
