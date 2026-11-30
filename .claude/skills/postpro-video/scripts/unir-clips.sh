#!/usr/bin/env bash
# Une los clips numerados en un "completo" 1080p con el audio bien.
#
#   unir-clips.sh <carpeta-de-clips | pieza.mov> <directorio-del-proyecto>
#
# Por que no vale `ffmpeg -f concat -c copy` a secas: cada clip arrastra su
# relleno de arranque AAC (~48 ms) y al final de 70 clips el audio va 2,5 s
# tarde ("se corta la ultima frase", graficos que entran tarde, Whisper
# atrasado). Aqui el video se concatena y el AUDIO SE REHACE CLIP A CLIP,
# recortado exactamente a fotogramas x 1600 muestras. El video sale a 1080p
# con el primer fotograma en t=0 (setpts), porque el concat tambien arrastra
# start_time=0.048 y deja un fotograma suelto en cada corte.
#
# Deja en el proyecto:
#   assets/<proyecto>-completo.mov   H.264 crf 12 bt709 + PCM 48 kHz
#   cortes.txt                       "n primer_fotograma" por clip + "FIN total"
#   trabajo/clips/N.mov              enlaces duros a los clips (sobreviven a que
#                                    se renombre la carpeta "ok …"/"wip …")
#   trabajo/clips.txt                N -> fichero original
# Y comprueba que fotogramas x 1600 == muestras de audio. Si no, para.
set -euo pipefail
# entorno del repo: RAIZ, y ffmpeg/node del .venv antes que los del sistema
source "$(cd "$(dirname "$0")/../../../.." && pwd)/herramientas/entorno.sh"
PY="$RAIZ/herramientas/py"

ORIGEN="${1:?carpeta de clips o pieza .mov}"
PROY="${2:?directorio del proyecto}"
mkdir -p "$PROY/assets" "$PROY/trabajo/clips" "$PROY/trabajo/wav"
PROY="$(cd "$PROY" && pwd)"
NOMBRE="$(basename "$PROY")"

# ---- 1. lista de clips en orden numerico ----
: > "$PROY/trabajo/clips.txt"
if [ -f "$ORIGEN" ]; then
  LISTA=("$ORIGEN")
else
  # "lo que sea-N.mov": ordena por N. Sin numero, por nombre.
  # (bash 3.2 de macOS: sin mapfile)
  LISTA=()
  while IFS= read -r f; do LISTA+=("$f"); done < <(find "$ORIGEN" -maxdepth 1 \( -iname "*.mov" -o -iname "*.mp4" \) \
    | awk '{ n=$0; sub(/\.[^.]*$/,"",n); m=match(n,/[0-9]+$/); printf "%012d\t%s\n", (m?substr(n,m):0), $0 }' \
    | sort -k1,1n -k2 | cut -f2-)
fi
[ "${#LISTA[@]}" -gt 0 ] || { echo "ERROR: no hay clips en $ORIGEN"; exit 1; }
echo "== ${#LISTA[@]} clips"

FPS_RAW="$(ffprobe -v error -select_streams v:0 -show_entries stream=r_frame_rate -of default=nw=1:nk=1 "${LISTA[0]}" | head -1)"
FPS="$("$PY" -c "import sys; a,b=sys.argv[1].split('/'); print(round(int(a)/int(b)))" "$FPS_RAW")"
SPF=$((48000 / FPS))   # muestras por fotograma: 1600 a 30 fps
[ "$FPS" = "30" ] || echo "   AVISO: los clips van a $FPS fps, no a 30. El canal es a 30."

# ---- 2. enlaces, cortes y audio clip a clip ----
: > "$PROY/cortes.txt"; : > "$PROY/trabajo/vlist.txt"; : > "$PROY/trabajo/alist.txt"
acc=0; i=0
for c in "${LISTA[@]}"; do
  i=$((i+1))
  dst="$PROY/trabajo/clips/$i.mov"
  rm -f "$dst"; ln "$c" "$dst" 2>/dev/null || cp "$c" "$dst"
  printf '%d\t%s\n' "$i" "$c" >> "$PROY/trabajo/clips.txt"
  # imagen: en Mac, si el clip es HDR (iPhone), la copia SDR de macOS (herramientas/camara.py);
  # el audio sigue saliendo del original
  vsrc="$("$PY" "$RAIZ/herramientas/camara.py" "$c")"
  vdst="clips/$i.mov"
  if [ "$vsrc" != "$c" ]; then
    rm -f "$PROY/trabajo/clips/$i.sdr.mov"; ln "$vsrc" "$PROY/trabajo/clips/$i.sdr.mov" 2>/dev/null || cp "$vsrc" "$PROY/trabajo/clips/$i.sdr.mov"
    vdst="clips/$i.sdr.mov"
  fi
  nf=$(ffprobe -v error -select_streams v:0 -count_packets -show_entries stream=nb_read_packets -of default=nw=1:nk=1 "$PROY/trabajo/$vdst" | head -1)
  echo "$i $acc" >> "$PROY/cortes.txt"
  ffmpeg -v error -y -i "$dst" -vn -af "aresample=48000,apad,atrim=end_sample=$((nf*SPF))" \
    -ac 2 -c:a pcm_s16le "$PROY/trabajo/wav/$i.wav"
  # rutas relativas a la lista (las absolutas de Git Bash no las entiende el ffmpeg de Windows)
  echo "file '$vdst'" >> "$PROY/trabajo/vlist.txt"
  echo "file 'wav/$i.wav'" >> "$PROY/trabajo/alist.txt"
  acc=$((acc+nf))
  printf '   %3d  %6d fot.  %s\n' "$i" "$nf" "$(basename "$c")"
done
echo "FIN $acc" >> "$PROY/cortes.txt"

# ---- 3. concat ----
SALIDA="$PROY/assets/$NOMBRE-completo.mov"
ffmpeg -v error -y -f concat -safe 0 -i "$PROY/trabajo/alist.txt" -c copy "$PROY/trabajo/audio.wav"
ffmpeg -v error -y -f concat -safe 0 -i "$PROY/trabajo/vlist.txt" -i "$PROY/trabajo/audio.wav" \
  -map 0:v:0 -map 1:a:0 \
  -vf "scale=1920:1080:flags=lanczos,setsar=1,setpts=N/$FPS/TB" -fps_mode passthrough \
  -c:v libx264 -preset medium -crf 12 -pix_fmt yuv420p \
  -color_primaries bt709 -color_trc bt709 -colorspace bt709 -c:a pcm_s16le "$SALIDA"

# ---- 4. comprobar: fotogramas x SPF == muestras ----
NF_OUT=$(ffprobe -v error -select_streams v:0 -count_packets -show_entries stream=nb_read_packets -of default=nw=1:nk=1 "$SALIDA" | head -1)
NS_OUT=$(ffprobe -v error -select_streams a:0 -show_entries stream=duration_ts -of csv=p=0 "$SALIDA")
DUR=$("$PY" -c "print(f'{$NF_OUT/$FPS:.3f}')")
echo
echo "== $SALIDA"
echo "   fotogramas: $NF_OUT (esperados $acc) · muestras: $NS_OUT (esperadas $((acc*SPF))) · $DUR s"
if [ "$NF_OUT" != "$acc" ] || [ "$NS_OUT" != "$((acc*SPF))" ]; then
  echo "   ✗ NO CUADRAN. No transcribas sobre esto: saldria todo desfasado."; exit 1
fi
echo "   ✓ cuadran al fotograma.  data-duration=\"$DUR\"  DURACION: $DUR"
echo "   cortes.txt: primer fotograma de cada clip. K(n) = INICIOS[n-1]/$FPS - 0.005"
