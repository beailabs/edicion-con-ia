#!/usr/bin/env bash
# Construye un reel 9:16 desde su vídeo base. Idempotente.
#
#   cd proyectos/<video>/reels/<reel> && "$RAIZ/.claude/skills/pasar-a-reel/scripts/construir-reel.sh"
#
# El vídeo base NO se toca: ni color, ni audio, ni montaje.
#
# Fuente (dentro de assets/), por orden de preferencia:
#   assets/*-base.mov   la base 9:16 que monta base-desde-169.py
#   assets/*.mov|*.mp4  un vídeo vertical ya montado (por ti o en otro editor)
#   assets/audio-*.m4a  opcional: una pista de audio aparte que manda sobre la del vídeo.
# La pista de audio se COPIA sin recodificar (-c:a copy): el sonido de la salida
# es bit a bit el del original. La música y los efectos van DESPUÉS, con
# postpro-video/scripts/mezclar-audio.py, sobre renders/<reel>-post.mp4.
#
# POR QUÉ NO ES UN `hyperframes render` Y YA:
# Chrome decodifica el <video> con una conversión de color distinta a la de
# ffmpeg y oscurece la imagen ~6 niveles RGB. Los colores del DOM, en cambio,
# salen exactos. Así que se renderiza SOLO la capa de gráficos con alfa y se
# compone sobre el original en ffmpeg: el metraje nunca entra en el navegador.
set -euo pipefail
# entorno del repo: RAIZ, y ffmpeg/node del .venv antes que los del sistema
source "$(cd "$(dirname "$0")/../../../.." && pwd)/herramientas/entorno.sh"
PY="$RAIZ/herramientas/py"
HF_VERSION="${HF_VERSION:-$("$PY" -c "import sys; sys.path.insert(0,'$RAIZ/herramientas'); from ajustes import ajustes; print(ajustes()['hyperframes'])")}"

PROY="$(pwd)"
NOMBRE="$(basename "$PROY")"
FUENTE="$(ls assets/*-base.mov 2>/dev/null | head -1 || true)"
[ -n "$FUENTE" ] || FUENTE="$(ls assets/*.mov assets/*.mp4 2>/dev/null | grep -v preview | head -1 || true)"

# Reels que usan solo un tramo de su fuente: reel.json {"sourceRange": [inicio, fin], "duration": d}.
RECORTE_INICIO=""; RECORTE_DURACION=""
if [ -f reel.json ]; then
  RECORTE_INICIO="$(node -p "require('./reel.json').sourceRange[0]")"
  RECORTE_DURACION="$(node -p "require('./reel.json').duration")"
fi

AUDIO="$(ls assets/audio-*.m4a assets/audio-*.wav assets/audio-*.aac 2>/dev/null | head -1 || true)"
SALIDA="renders/${NOMBRE}-post.mp4"
TMP="$(mktemp -d)"; trap 'rm -rf "$TMP"' EXIT

[ -n "$FUENTE" ] && [ -f "$FUENTE" ] || { echo "ERROR: no hay vídeo base en assets/"; exit 1; }
[ -f index.html ] || { echo "ERROR: ejecútalo desde la carpeta del reel"; exit 1; }
mkdir -p renders

# ------------------------------------------------- capa de gráficos (alfa)
echo ">> gráficos: derivando la composición con alfa de index.html"
mkdir -p "$TMP/assets"
"$PY" "$RAIZ/herramientas/copiar.py" assets "$TMP/assets" --excluir "$(basename "$FUENTE")" preview.mp4
if [ -d compositions ]; then "$PY" "$RAIZ/herramientas/copiar.py" compositions "$TMP/compositions"; fi
printf '{"$schema":"https://hyperframes.heygen.com/schema/hyperframes.json","paths":{"assets":"assets"}}\n' > "$TMP/hyperframes.json"
printf '{"id":"overlay","name":"overlay"}\n' > "$TMP/meta.json"

"$PY" - "$TMP/index.html" <<'PY'
import re, sys
h = open('index.html', encoding='utf-8').read()
h = re.sub(r'\s*<!-- (grabación|montaje|su audio|base)[^>]*-->', '', h)
h = re.sub(r'\s*<video\b[^>]*></video>', '', h)
h = re.sub(r'\s*<audio\b[^>]*></audio>', '', h)
assert '<video' not in h and '<audio' not in h, 'quedan medios en la capa'
assert 'background: #000;' in h, 'no encuentro "background: #000;" (el fondo de previsualización)'
h = h.replace('background: #000;', 'background: transparent;')
h = h.replace('data-composition-id="main"', 'data-composition-id="overlay"')
h = h.replace('window.__timelines["main"]', 'window.__timelines["overlay"]')
open(sys.argv[1], 'w', encoding='utf-8').write(h)
PY

( cd "$TMP" && npx --yes "hyperframes@$HF_VERSION" render --fps 30 --format mov --output overlay.mov 2>&1 | tail -2 )
ffprobe -v error -select_streams v:0 -show_entries stream=pix_fmt -of csv=p=0 "$TMP/overlay.mov" | grep -q "yuva" \
  || { echo "ERROR: la capa salió sin canal alfa"; exit 1; }

# ------------------------------------------------------------ composición
# Una sola pasada: el original se escala y se codifica UNA vez. Recorte central
# 9:16 antes de escalar: neutro para una fuente vertical; para una horizontal
# conserva el centro (si la cara no está centrada, usa base-desde-169.py).
echo ">> componiendo sobre el original"
if [ -n "$AUDIO" ] && [ -f "$AUDIO" ]; then
  echo "   audio: $AUDIO (pista aparte)"; ENTRADA_AUDIO=(-i "$AUDIO"); MAPA_AUDIO="2:a"
else
  echo "   audio: la pista de $FUENTE"; ENTRADA_AUDIO=(); MAPA_AUDIO="0:a"
fi
# PCM no va en MP4: si la fuente lleva PCM, AAC 320k; si no, copia exacta.
if ffprobe -v error -select_streams a:0 -show_entries stream=codec_name -of csv=p=0 "${AUDIO:-$FUENTE}" | grep -q pcm; then
  AUDIO_OUT=(-c:a aac -b:a 320k); else AUDIO_OUT=(-c:a copy); fi
FILTRO="[0:v]crop=ih*9/16:ih:(iw-ih*9/16)/2:0,scale=1080:1920:flags=lanczos,setsar=1[base];[base][1:v]overlay=0:0:format=auto:eof_action=pass[v]"
# ${A[@]+"${A[@]}"}: un array vacío revienta con set -u en el bash 3.2 de macOS.
if [ -n "$RECORTE_INICIO" ]; then
  echo "   recorte: ${RECORTE_INICIO}s + ${RECORTE_DURACION}s"
  ffmpeg -v error -y -ss "$RECORTE_INICIO" -t "$RECORTE_DURACION" -i "$FUENTE" -i "$TMP/overlay.mov" ${ENTRADA_AUDIO[@]+"${ENTRADA_AUDIO[@]}"} \
    -filter_complex "$FILTRO" -map "[v]" -map "$MAPA_AUDIO" -r 30 -t "$RECORTE_DURACION" \
    -c:v libx264 -preset slow -crf 14 -pix_fmt yuv420p \
    -color_primaries bt709 -color_trc bt709 -colorspace bt709 -color_range tv \
    "${AUDIO_OUT[@]}" -movflags +faststart "$SALIDA"
else
  ffmpeg -v error -y -i "$FUENTE" -i "$TMP/overlay.mov" ${ENTRADA_AUDIO[@]+"${ENTRADA_AUDIO[@]}"} \
    -filter_complex "$FILTRO" -map "[v]" -map "$MAPA_AUDIO" -r 30 \
    -c:v libx264 -preset slow -crf 14 -pix_fmt yuv420p \
    -color_primaries bt709 -color_trc bt709 -colorspace bt709 -color_range tv \
    "${AUDIO_OUT[@]}" -movflags +faststart "$SALIDA"
fi

echo ">> listo: $SALIDA"
ffprobe -v error -select_streams v:0 -count_frames \
  -show_entries stream=width,height,r_frame_rate,nb_read_frames -of default=nw=1 "$SALIDA"
ffprobe -v error -show_entries format=duration,size -of default=nw=1 "$SALIDA"
