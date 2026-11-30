---
name: postpro-video
description: "Paso 3 del flujo - edición de un bloque del vídeo largo 16:9 con motion graphics (HyperFrames + GSAP), efectos de sonido y música, sobre el montaje ya aprobado o sobre clips propios. En dos pasos con la persona en medio - propuesta (une, transcribe, mide la cara, las manos y la mirada, y propone qué va en cada tramo) y montaje (escribe la composición con la marca, la verifica, compone la capa o el vídeo final y mezcla el audio). Úsala cuando diga \"edita el bloque\", \"ponle gráficos\", \"motion graphics\", \"añade música\", \"efectos de sonido\", \"vamos con la intro\", o con /editar. No es para 9:16 (pasar-a-reel)."
---

# Edición 16:9: motion graphics, efectos y música

Se trabaja **bloque a bloque**. Cada bloque vive en
`proyectos/<video>/bloques/<bloque>/` y sale con su capa de gráficos (con
alfa) o el vídeo compuesto, más la mezcla de audio. La imagen y la voz no se
tocan nunca: los gráficos van encima y la música por debajo.

## Antes de nada: el criterio

Lee **`reglas/VIDEO-LARGO.md`** (qué va encima y qué no, la regla de la
mirada, geometría, estilo) y **`reglas/GENERAL.md`** (lo técnico), y
**`marca/MARCA.md`**. Para dibujar, **`reglas/ESQUEMAS.md`**. Para el oficio
de HyperFrames y GSAP, la skill `hyperframes` (la instala `setup.sh`).
Esta skill es el procedimiento; esos ficheros son el criterio, y mandan ellos.

`S="$RAIZ/.claude/skills/postpro-video/scripts"`, `H="$RAIZ/herramientas"`,
`PY="$RAIZ/herramientas/py"`, `HFV` = `hyperframes` de `config/ajustes.json`.

Se puede entrar aquí sin los pasos 1 y 2: con el bloque montado, con un
vídeo suyo o con clips sueltos. Si no hay proyecto, `nuevo-proyecto.py` lo
crea (nombre del fichero si no da otro). Si el vídeo **no tiene voz**, sáltate
la transcripción (1.3): la propuesta va sobre la imagen (qué gráfico, qué
música, qué efectos en cada tramo) y díselo.

## Paso 1 · Propuesta (y parar)

### 1.1 Proyecto

```bash
cd "$RAIZ"
$H/py $H/nuevo-proyecto.py bloque proyectos/<video>/bloques/<bloque>
```

Copia la plantilla 16:9 (tarjeta lateral, término, pantalla completa, marca
sobre grabación), las fuentes y el logo, y mete la marca en el `<style>`.

### 1.2 Unir

```bash
$S/unir-clips.sh <entrada> proyectos/<video>/bloques/<bloque>
```

`<entrada>`: el bloque montado (`proyectos/<video>/editados/<bloque>.mp4`),
un vídeo suyo, o una carpeta de clips numerados (`x-1.mov`, `x-2.mov`…).
Saca `assets/<bloque>-completo.mov` (1080p, PCM) y `cortes.txt` con el primer
fotograma de cada clip, rehaciendo el audio clip a clip. **Comprueba que
fotogramas × 1600 = muestras**; si no cuadra, para.

### 1.3 Transcribir

```bash
$PY $H/transcribir.py proyectos/<video>/bloques/<bloque> --vocab "términos de este bloque"
```

`palabras.json` (`[{w,s,e}]`, lo que lee `datos.js`), `transcript.json` y
`trabajo/transcripcion.txt`. **Léela entera.** Las correcciones van en
`trabajo/arreglos.txt` (`tiempo palabra -> nueva`) y se repasa con
`--arreglos trabajo/arreglos.txt`. Si lee un **prompt** o un texto en cámara,
pídele el texto exacto (`prompts.md`): no se transcribe de oído.

### 1.4 Medir

```bash
$PY $S/medir-clips.py proyectos/<video>/bloques/<bloque> [--mirada-fina 84.3-117.3]
```

Clip a clip: cámara o pantalla, dónde cae la cara, manos en la columna del
gráfico, tramos quietos y la esquina de la webcam en las grabaciones. Deja
`trabajo/clips.tsv` y las hojas `mirada.jpg`, `hoja.jpg` y `mirada-fina-*.jpg`.
**Mira las hojas**: la mirada baja al leer solo se ve ahí.

### 1.5 Decidir y escribir `PROPUESTA.md`

Tramo a tramo, con la transcripción y las hojas delante (`VIDEO-LARGO.md` §
"Qué va encima"): esquema en tarjeta lateral, término, pantalla completa,
plano limpio, marca sobre su grabación. **Cada pieza cae sobre su palabra.**
Y los **efectos de sonido** de cada golpe (entrada de tarjeta, pieza, sello)
y si lleva **música** (`musica_en_video_largo`).

Secciones, siempre las mismas:
1. **Resumen**: duración, fotogramas, comprobación, inicios de cada clip.
2. **Mirada y planos**: tabla tramo · plano · mirada; cara y manos medidas.
3. **Tramo a tramo**: tramo · lo que dice (cita breve) · qué va (cada pieza
   con su palabra y su segundo) · efecto de sonido.
4. **Coordenadas medidas**: webcam por tramo, marcas con x, y, w, h.
5. **Correcciones de Whisper**, con tiempos.
6. **Preguntas**, numeradas, cada una con tu recomendación: capa o compuesto
   (si no está fijado), textos exactos, tramos dudosos, música sí/no y cuál.

**Para aquí.** Resumen + preguntas. Contesta por número
(`/editar <video> <bloque> 1 sí, 2 b…`).

## Paso 2 · Montaje

### 2.1 Composición

Apunta sus decisiones al final de `PROPUESTA.md`. Después:

- `datos.js`: `DURACION`, `INICIOS` (de `cortes.txt`), `K(n)` y `T` con **un
  tiempo por línea y el comentario de su palabra**. Es lo único que se toca
  para retimar.
- `index.html`: `data-duration` exacta (fotogramas / 30) en `#root`, en el
  `<video>` y en el `<audio>`; los `data-start`/`data-duration` de cada clip
  cuadrando con `T`. Usa siempre las **variables de marca** (`var(--acento)`…),
  nunca hex sueltos. Pistas: 0 vídeo, 1 pantallas completas, 2 tarjetas y
  marcas, 3 términos, 9 audio.
- `sfx.txt`: `segundo fichero dB` por golpe (ficheros de la carpeta de sonidos;
  mira cuáles hay con `ls`). Sin efectos, déjalo con los comentarios.

GSAP: timeline en pausa en `window.__timelines["main"]`; `fromTo` con todas
las propiedades en origen y destino e `immediateRender: false`; solo se
animan opacidad y transform (el lint rechaza `height`). Lo demás, en
`reglas/GENERAL.md` § GSAP.

### 2.2 Comprobar antes de renderizar

```bash
cd proyectos/<video>/bloques/<bloque>
npx --yes hyperframes@$HFV check
npx --yes hyperframes@$HFV snapshot --at <entre la pieza 1 y la 2 de cada gráfico>,<cada pantalla completa>
```

**Mira los snapshots uno a uno.** Tarjeta a medias, marca descuadrada, logo
que falta, texto que no cabe: todo eso ha pasado el check alguna vez.

### 2.3 Construir

```bash
$S/construir-capa.sh               # capa:      renders/<bloque>-alfa.mov (ProRes 4444 con alfa)
$S/construir-capa.sh --compuesto   # compuesto: renders/<bloque>-post.mp4
$S/construir-capa.sh --preview     # capa + mp4 rápido para revisar
```

(`HF_RES=4k` para 4K.) El metraje nunca entra en Chrome. Con `desenfocar.txt`
(`inicio fin x y w h`) se desenfocan datos privados; con `quitar.txt`
(`inicio fin`) se quitan tramos, solo si lo pide.

### 2.4 Verificar

```bash
$S/verificar.sh proyectos/<video>/bloques/<bloque>
```

Fotogramas y duración iguales al completo, audio sin desfase, ni un fotograma
negro, color igual donde no hay gráfico, y `trabajo/cortes-post.jpg` con el
fotograma anterior, el del corte y el siguiente de cada corte. **Mírala.**

### 2.5 Efectos y música

Sobre el compuesto ya verificado (la voz queda intacta):

```bash
$PY $S/mezclar-audio.py renders/<bloque>-post.mp4 renders/<bloque>-final.mp4 \
    --musica no|auto|<canción> --sfx sfx.txt
```

La música se coloca `musica_db_bajo_voz` LU por debajo de la voz, con ducking
y fundido final; `auto` rota por `biblioteca/musica` sin repetir la anterior.
Los efectos caen en su segundo (se les recorta el silencio inicial).
**Escúchalo tú primero** en los golpes: si un efecto tapa una palabra, bájalo
o muévelo. Si entrega capa, la música y los efectos van aparte: genera solo
el audio con `--musica` sobre el `-preview.mp4` y entrégale el `.m4a`
(`ffmpeg -i final.mp4 -vn -c:a copy audio.m4a`).

Copia el final a `proyectos/<video>/editados/<bloque>-final.mp4`.

### 2.6 Informar

Ruta del render, qué decidiste y por qué con las cifras medidas (cara,
columna, tiempos de entrada, cuerpo real del texto si no cupo), resultado de
las comprobaciones, la canción y su nivel, y lo que no salió como se pidió con
el número que lo explica. Añade a `PROPUESTA.md` "Lo que cambió al montar".
Lo que le guste de este bloque (un estilo, un tipo de pieza) pásalo a
`reglas/VIDEO-LARGO.md` § Reglas aprendidas, con la fecha.

## Si retoca

Cambia `datos.js` o la pieza, snapshot del momento, reconstruye, verifica,
remezcla. Si reedita el montaje, **pídele la grabación nueva, nunca el
render**: los gráficos van quemados en los píxeles.

## Varios bloques a la vez

Un subagente por bloque con este mismo procedimiento, **de uno en uno** si los
gráficos deben mantener el nivel (en paralelo el estilo se dispersa). El
render final lo verificas tú igualmente.
