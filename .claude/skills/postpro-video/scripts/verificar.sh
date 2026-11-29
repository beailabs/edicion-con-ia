#!/usr/bin/env bash
# Comprueba la capa y/o el compuesto de un bloque 16:9 contra su completo.
#
#   verificar.sh <directorio-del-proyecto>
#
# Nada de esto lo hace `hyperframes check`:
#   capa  (renders/<p>-alfa.mov):   tiene alfa y los mismos fotogramas que el completo
#   compuesto (renders/<p>-post.mp4):
#     1. mismos fotogramas y duracion que el completo
#     2. audio sin desfase (correlacion por tramos; md5 si el original ya era AAC)
#     3. ni un fotograma negro
#     4. color comparado SOLO donde no hay grafico (franja de su camara, x 400-1300
#        y 560-1000); los tramos de pantalla completa se descartan solos
#     5. hoja con el fotograma anterior, el del corte y el siguiente, para cada
#        corte de cortes.txt: trabajo/cortes-post.jpg. MIRARLA: un fotograma
#        suelto de la grabacion entre una imagen y su cara se ve ahi y solo ahi.
set -euo pipefail
# entorno del repo: RAIZ, y ffmpeg/node del .venv antes que los del sistema
source "$(cd "$(dirname "$0")/../../../.." && pwd)/herramientas/entorno.sh"
PY="$RAIZ/herramientas/py"
AQUI="$(cd "$(dirname "$0")" && pwd)"
D="$(cd "${1:-.}" && pwd)"; N="$(basename "$D")"
FUENTE="$(ls "$D"/assets/*-completo.mov 2>/dev/null | head -1 || ls "$D"/assets/*.mov | head -1)"
CAPA="$D/renders/$N-alfa.mov"; POST="$D/renders/$N-post.mp4"
[ -f "$FUENTE" ] || { echo "no encuentro el completo en assets/"; exit 1; }
echo "completo: $FUENTE"
fallos=0
fot() { ffprobe -v error -select_streams v:0 -count_packets -show_entries stream=nb_read_packets -of csv=p=0 "$1"; }
NF=$(fot "$FUENTE")

if [ -f "$CAPA" ]; then
  echo; echo "== capa: $CAPA"
  PIX=$(ffprobe -v error -select_streams v:0 -show_entries stream=pix_fmt -of csv=p=0 "$CAPA")
  NC=$(fot "$CAPA")
  echo "   pix_fmt $PIX · fotogramas $NC (completo $NF)"
  echo "$PIX" | grep -q yuva || { echo "   ✗ sin alfa"; fallos=$((fallos+1)); }
  [ "$NC" = "$NF" ] || { echo "   ✗ no coinciden los fotogramas"; fallos=$((fallos+1)); }
fi

if [ -f "$POST" ]; then
  echo; echo "== compuesto: $POST"
  NP=$(fot "$POST")
  echo "   fotogramas $NP (completo $NF)"
  [ "$NP" = "$NF" ] || { echo "   ✗ no coinciden los fotogramas"; fallos=$((fallos+1)); }

  echo; echo "== audio"
  if ffprobe -v error -select_streams a:0 -show_entries stream=codec_name -of csv=p=0 "$FUENTE" | grep -q pcm; then
    "$PY" "$RAIZ/herramientas/sync.py" "$FUENTE" "$POST" | sed 's/^/   /' || { echo "   ✗ desfase de audio"; fallos=$((fallos+1)); }
  else
    A=$("$PY" "$RAIZ/herramientas/hash-audio.py" "$FUENTE")
    B=$("$PY" "$RAIZ/herramientas/hash-audio.py" "$POST")
    if [ "$A" = "$B" ]; then echo "   identico bit a bit ✓"; else echo "   ✗ distinto ($A / $B)"; fallos=$((fallos+1)); fi
  fi

  echo; echo "== fotogramas negros"
  NEG=$(ffmpeg -v error -i "$POST" -vf "blackdetect=d=0.02:pic_th=0.90:pix_th=0.06" -an -f null - 2>&1 | grep -c black_start || true)
  if [ "$NEG" = "0" ]; then echo "   ninguno ✓"; else echo "   ✗ $NEG tramos"; fallos=$((fallos+1)); fi

  echo; echo "== color, solo donde no hay grafico (x 400-1300, y 560-1000)"
  DUR=$(ffprobe -v error -show_entries format=duration -of csv=p=0 "$POST")
  med() { ffmpeg -v error -ss "$2" -i "$1" -frames:v 1 -vf "crop=900:440:400:560,format=yuv420p,signalstats,metadata=print:file=-" -an -f null - 2>/dev/null | grep -m1 YAVG | sed 's/.*=//'; }
  peor=0
  for Fr in 0.05 0.2 0.35 0.5 0.65 0.8 0.95; do
    T=$("$PY" -c "print(round($DUR*$Fr,2))")
    O=$(med "$FUENTE" "$T"); P=$(med "$POST" "$T")
    Dv=$("$PY" -c "print(f'{abs(float(\"${P:-0}\")-float(\"${O:-0}\")):.3f}')")
    if "$PY" -c "import sys; sys.exit(0 if float('$Dv')>20 else 1)"; then
      printf "   t=%7.2f  orig %-8s post %-8s  pantalla completa, no comparable\n" "$T" "$O" "$P"
    else
      printf "   t=%7.2f  orig %-8s post %-8s  desvio %s\n" "$T" "$O" "$P" "$Dv"
      peor=$("$PY" -c "print(max($peor,$Dv))")
    fi
  done
  echo "   desvio maximo en metraje: $peor (por debajo de 0,5 es x264; por encima, el metraje entro en Chrome)"
  "$PY" -c "import sys; sys.exit(0 if $peor<=0.5 else 1)" || fallos=$((fallos+1))

  if [ -f "$D/cortes.txt" ]; then
    # Una llamada por corte (un select con 200 eq() revienta el parser de ffmpeg).
    mkdir -p "$D/trabajo"; TMPC="$(mktemp -d)"
    NCUT=0
    while read -r k f0; do
      case "$k" in FIN|"") continue;; esac; [ "$f0" -gt 0 ] || continue
      NCUT=$((NCUT+1))
      ffmpeg -v error -y -ss "$("$PY" -c "print(($f0-1)/30)")" -i "$POST" -frames:v 3 -vf "scale=192:-1" -q:v 3 "$TMPC/c_$(printf %03d $NCUT)_%d.jpg"
    done < "$D/cortes.txt"
    if [ "$NCUT" -gt 0 ]; then
      # en secuencia numerada: el -pattern_type glob de ffmpeg no existe en Windows
      k=0; for j in $(ls "$TMPC"/c_*.jpg | sort); do k=$((k+1)); mv "$j" "$TMPC/s_$(printf %05d $k).jpg"; done
      ffmpeg -v error -y -i "$TMPC/s_%05d.jpg" \
        -filter_complex "tile=15x$(( (NCUT*3+14)/15 )):margin=4:padding=4" -frames:v 1 "$D/trabajo/cortes-post.jpg"
      echo; echo "== trabajo/cortes-post.jpg: por cada corte, el fotograma anterior | el del corte | el siguiente (5 cortes por fila, $NCUT cortes)."
      echo "   MIRALA: ahi se ve el fotograma suelto entre una imagen y su cara."
    fi
    rm -rf "$TMPC"
  fi
fi

[ -f "$CAPA" ] || [ -f "$POST" ] || { echo "no hay renders/$N-alfa.mov ni renders/$N-post.mp4"; exit 1; }
echo; if [ "$fallos" = "0" ]; then echo "todo en orden."; else echo "$fallos comprobacion(es) fallidas."; exit 1; fi
