#!/usr/bin/env bash
# Capa de gráficos con ALFA para montarla encima en tu editor (16:9 del vídeo largo).
#
#   cd proyectos/<video>/bloques/<bloque> && "$RAIZ/.claude/skills/postpro-video/scripts/construir-capa.sh" [--preview | --compuesto]
#
# index.html lleva la grabación SOLO para previsualizar. Aquí se deriva una
# gemela sin <video>/<audio> y con fondo transparente, y se renderiza a ProRes
# 4444 con alfa: renders/<proyecto>-alfa.mov.  --preview compone además la capa
# sobre la grabación (mp4) para revisarla.
set -euo pipefail
# entorno del repo: RAIZ, y ffmpeg/node del .venv antes que los del sistema
source "$(cd "$(dirname "$0")/../../../.." && pwd)/herramientas/entorno.sh"
PY="$RAIZ/herramientas/py"
HF_VERSION="${HF_VERSION:-$("$PY" -c "import json,sys; sys.path.insert(0,'$RAIZ/herramientas'); from ajustes import ajustes; print(ajustes()['hyperframes'])")}"
HF="npx --yes hyperframes@$HF_VERSION"
[ -f index.html ] || { echo "ERROR: ejecútalo desde el directorio del proyecto"; exit 1; }
NOMBRE="$(basename "$(pwd)")"
FUENTE="$(ls assets/*.mov 2>/dev/null | head -1 || true)"
mkdir -p renders
TMP="$(mktemp -d)"; trap 'rm -rf "$TMP"' EXIT

# Se siguen los enlaces (piezas compartidas): se copian como ficheros.
"$PY" "$RAIZ/herramientas/copiar.py" . "$TMP" --excluir "*.mov" renders snapshots ".*"
printf '{"$schema":"https://hyperframes.heygen.com/schema/hyperframes.json","paths":{"assets":"assets"}}\n' > "$TMP/hyperframes.json"
printf '{"id":"overlay","name":"%s"}\n' "$NOMBRE" > "$TMP/meta.json"
"$PY" - "$TMP/index.html" <<'PY'
import re, sys
h = open('index.html', encoding='utf-8').read()
h = re.sub(r'\s*<!-- (grabación|montaje|su audio)[^>]*-->', '', h)
h = re.sub(r'\s*<video\b[^>]*></video>', '', h)
h = re.sub(r'\s*<audio\b[^>]*></audio>', '', h)
assert '<video' not in h and '<audio' not in h, 'quedan medios en la capa'
assert 'background: #000;' in h, 'no encuentro el fondo negro de la previsualización'
h = h.replace('background: #000;', 'background: transparent;')
h = h.replace('data-composition-id="main"', 'data-composition-id="overlay"')
h = h.replace('window.__timelines["main"]', 'window.__timelines["overlay"]')
open(sys.argv[1], 'w', encoding='utf-8').write(h)
PY

SALIDA="renders/${NOMBRE}-alfa.mov"
# HF_RES=4k: capa a 3840x2160.
# HF_WORKERS=1: captura en streaming. Con varios workers guarda cada fotograma
# en PNG (~8 MB/fotograma con alfa) y puede llenar el disco (decenas de GB).
( cd "$TMP" && $HF render --fps 30 --format mov ${HF_RES:+--resolution $HF_RES} ${HF_WORKERS:+--workers $HF_WORKERS} --output overlay.mov 2>&1 | tail -${HF_LOG:-2} )
PIX=$(ffprobe -v error -select_streams v:0 -show_entries stream=pix_fmt -of csv=p=0 "$TMP/overlay.mov")
echo "$PIX" | grep -q yuva || { echo "ERROR: la capa salió sin alfa ($PIX)"; exit 1; }
mv "$TMP/overlay.mov" "$SALIDA"
echo ">> capa: $SALIDA ($PIX)"
ffprobe -v error -select_streams v:0 -show_entries stream=codec_name,width,height,r_frame_rate,nb_frames -of default=nw=1 "$SALIDA"

if [ "${1:-}" = "--preview" ] && [ -n "$FUENTE" ]; then
  ffmpeg -v error -y -i "$FUENTE" -i "$SALIDA" \
    -filter_complex "[0:v]scale=1920:1080:flags=lanczos,setsar=1[b];[b][1:v]overlay=0:0:format=auto[v]" \
    -map "[v]" -map 0:a? -c:v libx264 -crf 18 -preset medium -pix_fmt yuv420p -c:a copy "renders/${NOMBRE}-preview.mp4"
  echo ">> preview: renders/${NOMBRE}-preview.mp4"
fi

# --compuesto: entregable final ya montado (cuando no se monta en otro editor).
# Una sola pasada, calidad de entrega, audio bit a bit el original.
# Si el proyecto tiene quitar.txt (líneas "inicio fin" en segundos del original,
# # para comentarios), esos tramos se quitan DESPUÉS de componer, así la capa
# sigue en el tiempo del original. Solo entonces el audio se recodifica (AAC
# 320k): al cortar no puede ir con -c:a copy. Únicamente si se pide.
# aresample=async: los clips unidos con concat -c copy traen relleno AAC que se
# solapa (~48 ms por clip); sin resincronizar por pts, el audio sale largo.
# Si el proyecto tiene desenfocar.txt (líneas "inicio fin x y w h", px del
# lienzo 1080p), esa zona de la grabación se desenfoca en ese tramo, debajo de
# la capa. Para datos privados que se cuelan en una grabación de pantalla.
if [ "${1:-}" = "--compuesto" ] && [ -n "$FUENTE" ]; then
  DESENF="$(grep -v '^#' desenfocar.txt 2>/dev/null | awk 'NF==6 {
    printf ";[b]split[b%d][c%d];[c%d]crop=%s:%s:%s:%s,boxblur=24:3[d%d];[b%d][d%d]overlay=%s:%s:enable=%cbetween(t,%s,%s)%c[b]",
      n, n, n, $5, $6, $3, $4, n, n, n, $3, $4, 39, $1, $2, 39; n++ }' || true)"
  [ -n "$DESENF" ] && echo "   desenfocando: $(grep -v '^#' desenfocar.txt | awk 'NF==6' | tr '\n' ' ')"
  BASE="[0:v]scale=1920:1080:flags=lanczos,setsar=1[b]${DESENF};[b][1:v]overlay=0:0:format=auto:eof_action=pass"
  # PCM (clips unidos con el audio rehecho clip a clip) no va en MP4: AAC 320k.
  if ffprobe -v error -select_streams a:0 -show_entries stream=codec_name -of csv=p=0 "$FUENTE" | grep -q pcm; then
    AUDIO_OUT=(-c:a aac -b:a 320k); else AUDIO_OUT=(-c:a copy); fi
  FUERA="$(grep -v '^#' quitar.txt 2>/dev/null | awk 'NF==2 {printf "%sbetween(t,%s,%s)", (n++?"+":""), $1, $2}' || true)"
  if [ -n "$FUERA" ]; then
    echo "   quitando tramos: $FUERA"
    ffmpeg -v error -y -i "$FUENTE" -i "$SALIDA" \
      -filter_complex "${BASE},select='not(${FUERA})',setpts=N/FRAME_RATE/TB[v];[0:a]aresample=async=1000:first_pts=0,aselect='not(${FUERA})',asetpts=N/SR/TB[a]" \
      -map "[v]" -map "[a]" -r 30 -c:v libx264 -preset slow -crf 14 -pix_fmt yuv420p \
      -color_primaries bt709 -color_trc bt709 -colorspace bt709 -color_range tv \
      -c:a aac -b:a 320k -movflags +faststart "renders/${NOMBRE}-post.mp4"
  else
    ffmpeg -v error -y -i "$FUENTE" -i "$SALIDA" \
      -filter_complex "${BASE}[v]" \
      -map "[v]" -map 0:a -r 30 -c:v libx264 -preset slow -crf 14 -pix_fmt yuv420p \
      -color_primaries bt709 -color_trc bt709 -colorspace bt709 -color_range tv \
      ${AUDIO_OUT[@]} -movflags +faststart "renders/${NOMBRE}-post.mp4"
  fi
  echo ">> compuesto: renders/${NOMBRE}-post.mp4"
fi
