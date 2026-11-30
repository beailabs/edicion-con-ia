---
name: pasar-a-reel
description: "Paso 4 del flujo - convierte un tramo del vídeo largo (o un vídeo vertical propio) en un reel/short 9:16 con la cara siempre centrada, hook en los primeros segundos, subtítulos palabra a palabra, términos y esquemas dibujados encima, música y efectos, verificado. Úsala cuando la persona diga \"sácame reels\", \"pásalo a reel\", \"hazme un short de esto\", \"monta este reel\", \"ponle subtítulos\", \"el hook\", o pase un vídeo vertical, o con /reel. También para retocar un reel (otro hook, rehacer subtítulos, cambiar la música). La portada es la skill portada-reel."
---

# Pasar a reel 9:16

Un reel sale de una de dos fuentes:
- **Un tramo del vídeo largo 16:9** ya montado (`proyectos/<video>/editados/`):
  se reencuadra a 9:16 con la cara en el centro y los gráficos se **rehacen**
  para el formato vertical (no se recortan).
- **Un vídeo vertical** ya montado (por la persona, o grabado aparte): se
  usa tal cual.

Lee **`reglas/REELS.md`** antes de tocar nada (la regla de la mirada, la
geometría, qué va escrito y qué va dibujado, el hook) y `marca/MARCA.md`.
Para dibujar, `reglas/ESQUEMAS.md`.

`S="$RAIZ/.claude/skills/pasar-a-reel/scripts"`, `H="$RAIZ/herramientas"`, `HFV` = `hyperframes` de `config/ajustes.json`,
`P="$RAIZ/.claude/skills/postpro-video/scripts"`, `PY="$RAIZ/herramientas/py"`.

## 0. Elegir los tramos (si pide "sácame reels")

Con la transcripción del bloque o del vídeo (`palabras.json`), propón 3-6
tramos de 20-70 s que **funcionen solos**: empiezan con una afirmación o un
problema entendible sin contexto y se cierran con una idea completa. Tabla:
prioridad · rango · duración · titular / idea autónoma · por qué funciona.
Evita los arranques que solo prometen ("en este vídeo vamos a ver…").
**Para y deja que elija.**

## 1. Proyecto y base

```bash
cd "$RAIZ"
$H/py $H/nuevo-proyecto.py reel proyectos/<video>/reels/<reel>
cd proyectos/<video>/reels/<reel>
```

**Desde un 16:9**: mide dónde está la cara y monta la base.

```bash
$PY $S/caras.py <fuente 16:9> 0.5 > trabajo/caras.json     # cx de la cara cada 0,5 s
```

Escribe `encuadre.json` (formato en la cabecera de `base-desde-169.py`):
`fuente`, `inicio`, `dur` y los `tramos` — `cara` (recorte 9:16 fijo centrado
en la mediana de su cara en ese tramo), `partido` (su recuadro abajo y arriba
el gráfico), `vacio` (pantalla completa que dibuja la capa).

```bash
$PY $S/base-desde-169.py          # → assets/<reel>-base.mov (audio copiado tal cual)
$PY $S/caras.py assets/<reel>-base.mov 1 | $PY -c "import json,sys; c=[x[1] for x in json.load(sys.stdin)['caras'] if x[1]]; print('cx mediana', sorted(c)[len(c)//2])"
```

La cara tiene que salir en **cx ≈ 540**. Si no, corrige el `cx` del tramo.

**Desde un vertical**: si ya es 1080×1920 a 30 fps y no es HDR (los de iPhone suelen serlo), cópialo a
`assets/<reel>-base.mov` (o `.mp4`). Si no, hazle la base con
`base-desde-169.py` y un solo tramo `["cara", 0, <dur>, <ancho/2>]`: lo pasa a
1080×1920 y 30 fps etiquetado en bt709 (si es HDR, en Mac con la conversión de macOS). Es una conversión técnica: no se pregunta.

**Desde cualquier otro clip** (horizontal suelto, cuadrado, una animación
generada): también vale, por el mismo camino. Si no hay proyecto, créalo con
el nombre del fichero. **La base, siempre con `base-desde-169.py`**, nunca con
un ffmpeg a mano: sin las etiquetas de color bt709, `verificar-reel.sh` da un
desvío de color de ~2 niveles y falla. Si `caras.py` no encuentra cara, el
`cx` del tramo es el centro de la acción (míralo en una hoja; si no se mueve
de sitio, el centro del clip). Si la fuente es más pequeña que 1080 de ancho
tras el recorte (un 720p da un 9:16 de 405 px), se amplía y pierde nitidez:
díselo. Si **no tiene voz**, sáltate «3. Transcribir» y «6. Subtítulos»: el
hook va escrito y la música lleva el ritmo; díselo.

## 2. Medir

```bash
$PY $S/medir-metraje.py assets/<reel>-base.mov --salida trabajo
```

Ficha, cortes de escena, **dónde empieza su pelo** (techo de la zona útil para
tarjetas), manos en la zona del gráfico y una hoja de contactos. **Mírala**:
es lo único que detecta que un tramo no es cámara sino una captura de pantalla
(encima de una captura suya no va ninguna tarjeta).

## 3. Transcribir

```bash
$PY $H/transcribir.py . --video assets/<reel>-base.mov --vocab "términos de este reel"
```

**Léela entera.** Revisa también **las uniones** de la base: transcribe una
ventana de ~3 s alrededor de cada corte (Whisper fusiona los arranques
repetidos, "en un, en un", y la transcripción entera no lo ve). Si aparece,
se corrige el corte, no el subtítulo.

## 4. Decidir la estructura

Con la transcripción, la hoja y `REELS.md`, tramo a tramo, por este orden de
preferencia:
1. **Un esquema dibujado**, si hay una estructura, un contraste o una ausencia
   que el dibujo diga mejor que la voz (`ESQUEMAS.md`).
2. **Pantalla completa**, si no mira a cámara (regla de la mirada) o si lo pide.
3. **El término** en pantalla, si nombra un concepto o un producto.
4. **Nada**: cámara limpia también es una decisión, y da ritmo.

El **hook** va siempre, sobre la persona, desde el fotograma 1 (estilo por
defecto en `marca/MARCA.md`): una línea pequeña + la clave grande. Ningún
rótulo repite lo que dice (para eso están los subtítulos), salvo cuando
**señala** ("esto de aquí") o **nombra un término**.

**Cada pieza cae sobre su palabra** (`palabras.json`).

## 5. Composición

En `index.html`: `data-duration` exacta de la base en `#root`, `<video>` y
`<audio>`; quita las piezas de ejemplo que no uses; usa solo variables de
marca. Pistas: 0 vídeo, 1 pantalla completa, 2 tarjetas y esquemas, 3 hook y
términos, 4 subtítulos, 9 audio.

Para saber qué cuerpo de letra cabe de verdad:

```bash
$PY $H/cuerpo-maximo.py --fonts assets/fonts --fuente Archivo-900 --ancho 900 "la clave"
$PY $H/cuerpo-maximo.py --fonts assets/fonts --fuente Archivo-700 --ancho 860 "La frase de entrada"   # hook A: va en la píldora
```

Si el cuerpo pedido no cabe, ajusta al máximo y **di la cifra real**.

## 6. Subtítulos

```bash
node $H/build-subtitulos.mjs        # transcript.json + correcciones.js → subtitulos.html
$H/py $H/inserta-subtitulos.py    # los mete en index.html (idempotente)
```

Máximo 4 palabras por línea y 2 líneas, cortando por sintagma. Si un corte
queda feo, **añade una coma** en `correcciones.js` (no toques el troceador:
es compartido). Para resaltar términos, envuélvelos en
`<span class="clave">…</span>` en `subtitulos.html` antes de insertar.

## 7. Comprobar, construir, verificar

```bash
npx --yes hyperframes@$HFV check
npx --yes hyperframes@$HFV snapshot --at <entre pieza y pieza de cada gráfico>
$S/construir-reel.sh               # → renders/<reel>-post.mp4
$S/verificar-reel.sh .             # audio bit a bit, sin negros, color igual
```

**Mira los snapshots uno a uno** (el check no ve subtítulos de otro reel, una
tarjeta vacía esperando su contenido ni un esquema que se sale del `viewBox`).

## 8. Música y efectos

Si `musica_en_reels` es true (o lo pide), y con 3-4 efectos en los golpes
(entrada de una demo, el momento clave, la vuelta a cara) en `sfx.txt`:

```bash
$PY $P/mezclar-audio.py renders/<reel>-post.mp4 renders/<reel>.mp4 --musica auto --sfx sfx.txt
```

Entrega: `proyectos/<video>/reels/<reel>/renders/<reel>.mp4` (AAC 320k, lo
que mejor suena en las redes). Nombre limpio, sin versión.

## 9. Dejarlo escrito

`BRIEF.md` del reel: la fuente y su rango, la cara medida, la línea del pelo,
la estructura con los tiempos de cada pieza, las correcciones de Whisper, la
canción, y **lo que hubo que rehacer y por qué**. Lo que valga para todos los
reels, a `reglas/REELS.md` § Reglas aprendidas, con fecha.

El siguiente paso es la portada: `/portada <reel>`.

## Si reedita

Pídele siempre su vídeo base, nunca el render (lleva gráficos y subtítulos
quemados). Si solo cambia el audio, basta con la pista en `assets/audio-*.m4a`.
