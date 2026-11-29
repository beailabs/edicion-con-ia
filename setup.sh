#!/usr/bin/env bash
# Instalación en Mac, Linux, WSL o Windows (Git Bash). Equivale a:
#   herramientas/py herramientas/instalar.py        (Windows: py herramientas\instalar.py)
# --comprobar: solo dice qué falta y cómo instalarlo en este ordenador.
cd "$(dirname "$0")" && exec ./herramientas/py herramientas/instalar.py "$@"
