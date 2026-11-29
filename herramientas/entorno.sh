# Prepara la terminal para trabajar con el repo. Úsalo al principio de cada comando:
#   source <carpeta del repo>/herramientas/entorno.sh
# Define RAIZ, pone en el PATH los ejecutables del repo (ffmpeg, ffprobe, node, npx)
# y fuerza UTF-8. Funciona en Mac, Linux y Git Bash de Windows.
RAIZ="$(cd "$(dirname "${BASH_SOURCE[0]:-$0}")/.." && pwd)"
export RAIZ
export PATH="$RAIZ/.venv/bin:$RAIZ/.venv/Scripts:$PATH"
export PYTHONUTF8=1 PYTHONIOENCODING=utf-8
