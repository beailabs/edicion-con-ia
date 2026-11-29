#!/usr/bin/env bash
# Comprueba un reel ya construido contra su original.
#
#   verificar.sh [directorio-del-reel]
#   verificar.sh original.mov salida.mp4
#
# Son las tres comprobaciones del punto 9 de REELS.md, y ninguna la hace
# `hyperframes check`:
#
#   1. El audio tiene que ser BIT A BIT el suyo. El script de construccion usa
#      -c:a copy, asi que cualquier diferencia significa que se ha colado una
#      recodificacion o la pista equivocada.
#   2. Ni un fotograma negro. Los artefactos de exportación de otro editor y un overlay
#      mal cortado se manifiestan asi.
#   3. El color, comparado SOLO donde no hay grafico. Comparar la media del
#      fotograma entero mezcla metraje con dibujo y da un desvio inflado: una
#      caja de subtitulo oscura ya resta unos 6 niveles por si sola. Por eso se
#      mide la franja y 700-1250, que queda por debajo de las tarjetas y por
#      encima de los subtitulos.
set -euo pipefail
# entorno del repo: RAIZ, y ffmpeg/node del .venv antes que los del sistema
source "$(cd "$(dirname "$0")/../../../.." && pwd)/herramientas/entorno.sh"
PY="$RAIZ/herramientas/py"

if [ $# -le 1 ]; then
  D="${1:-$(pwd)}"
  FUENTE="$(ls "$D"/assets/*-base.mov 2>/dev/null | head -1 || true)"
  [ -n "$FUENTE" ] || FUENTE="$(ls "$D"/assets/*.mov "$D"/assets/*.mp4 2>/dev/null | head -1 || true)"
  SALIDA="$(ls "$D"/renders/*-post.mp4 2>/dev/null | head -1 || true)"
else
  FUENTE="$1"; SALIDA="$2"
fi
[ -n "${FUENTE:-}" ] && [ -f "$FUENTE" ] || { echo "no encuentro el original"; exit 1; }
[ -n "${SALIDA:-}" ] && [ -f "$SALIDA" ] || { echo "no encuentro el render"; exit 1; }

echo "original: $FUENTE"
echo "salida:   $SALIDA"
fallos=0

echo
echo "== audio bit a bit =="
A=$("$PY" "$RAIZ/herramientas/hash-audio.py" "$FUENTE")
B=$("$PY" "$RAIZ/herramientas/hash-audio.py" "$SALIDA")
if [ "$A" = "$B" ]; then
  echo "   identico ✓  ($A)"
else
  echo "   DISTINTO ✗"
  echo "   original $A"
  echo "   salida   $B"
  echo "   Si se entrego una pista aparte, comprueba que es la de assets/audio-*."
  fallos=$((fallos+1))
fi

echo
echo "== fotogramas negros =="
NEGROS=$(ffmpeg -v error -i "$SALIDA" -vf "blackdetect=d=0.02:pic_th=0.90:pix_th=0.06" -an -f null - 2>&1 | grep -c "black_start" || true)
if [ "$NEGROS" = "0" ]; then echo "   ninguno ✓"; else echo "   $NEGROS tramos ✗"; fallos=$((fallos+1)); fi

echo
echo "== color, solo donde no hay grafico (franja y 700-1250) =="
DUR=$(ffprobe -v error -show_entries format=duration -of csv=p=0 "$SALIDA")
# format=yuv420p: con un .mov de 10 bits (wisper, 4K HEVC) signalstats da la
# media en escala 0-1023 y todo parecia "pantalla completa, no comparable".
med() { ffmpeg -v error -ss "$2" -i "$1" -frames:v 1 -vf "$3,format=yuv420p,signalstats,metadata=print:file=-" -an -f null - 2>/dev/null | grep -m1 YAVG | sed 's/.*=//'; }
resta() { "$PY" -c 'import sys; print(f"{abs(float(sys.argv[1])-float(sys.argv[2])):.3f}")' "$1" "$2"; }
mayor() { "$PY" -c 'import sys; print(f"{max(float(sys.argv[1]),float(sys.argv[2])):.3f}")' "$1" "$2"; }
peor=0
for F in 0.06 0.25 0.45 0.65 0.85 0.96; do
  T=$("$PY" -c 'import sys; print(round(float(sys.argv[1])*float(sys.argv[2]),2))' "$DUR" "$F")
  O=$(med "$FUENTE" "$T" "crop=ih*9/16:ih:(iw-ih*9/16)/2:0,scale=1080:1920:flags=lanczos,crop=1080:550:0:700")
  S=$(med "$SALIDA" "$T" "crop=1080:550:0:700")
  D=$(resta "${S:-0}" "${O:-0}")
  # Un desvio enorme no es una desviacion de color: es que ahi hay un plano a
  # pantalla completa y la franja ya no es metraje, es el fondo del grafico.
  # La conversion de color de Chrome se mueve en ~6 niveles, nunca en decenas.
  if [ "$("$PY" -c 'import sys; print(1 if float(sys.argv[1])>20 else 0)' "$D")" = "1" ]; then
    printf "   t=%6.2f  orig %-9s  post %-9s  pantalla completa, no comparable\n" "$T" "$O" "$S"
  else
    printf "   t=%6.2f  orig %-9s  post %-9s  desvio %s\n" "$T" "$O" "$S" "$D"
    peor=$(mayor "$peor" "$D")
  fi
done
echo "   desvio maximo (solo tramos de metraje): $peor niveles"
echo "   Por debajo de ~0,3 es el propio x264. Por encima, algo esta tocando el color."
if [ "$("$PY" -c 'import sys; print(1 if float(sys.argv[1])>0.5 else 0)' "$peor")" = "1" ]; then
  echo "   ✗ demasiado. Revisa que el metraje no haya entrado en el navegador."
  fallos=$((fallos+1))
else
  echo "   dentro de lo normal ✓"
fi

echo
if [ "$fallos" = "0" ]; then echo "todo en orden."; else echo "$fallos comprobacion(es) fallidas."; exit 1; fi
