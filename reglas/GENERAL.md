# Reglas generales (técnicas)

Valen para todos los formatos. Casi todas salieron de un fallo real: si una
parece exagerada, es porque sin ella se rompió algo. Las de criterio
(qué dibujar, dónde) están en `VIDEO-LARGO.md` y `REELS.md`.

## 1. El metraje nunca entra en el navegador

Chrome decodifica el `<video>` con otra conversión de color y **oscurece la
imagen ~6 niveles RGB**. No hay opción que lo evite. Los colores del DOM, en
cambio, salen exactos. Por eso:

1. El `index.html` lleva el vídeo **solo para previsualizar**.
2. Los scripts de construcción derivan una gemela sin `<video>`/`<audio>` y con
   fondo transparente (`background: #000;` → `transparent`), y la renderizan a
   ProRes 4444 **con alfa** (`--format mov`; `png-sequence` pierde el alfa).
3. ffmpeg compone la capa sobre el original en una sola pasada.

## 2. La imagen y el audio no se tocan

- Ni color, ni LUT, ni normalizar, ni **reducción de ruido** (cambia la voz y
  se nota al instante). Solo se tocan si la persona lo pide.
- El audio va con `-c:a copy` siempre que se pueda: bit a bit el original. La
  única excepción es PCM dentro de MP4 → AAC 320k.
- La música y los efectos **se suman** al final (`mezclar-audio.py`); la voz
  queda igual.

## 3. Unir clips sin desfase

`concat -c copy` del audio arrastra el relleno de arranque AAC (~48 ms por
clip): con muchos clips el final va segundos tarde. `unir-clips.sh` rehace el
audio clip a clip recortado a `fotogramas × 1600` muestras (a 30 fps y 48 kHz)
y comprueba que cuadran. **Si no cuadran, no se sigue.**

## 4. Transcripción

- faster-whisper con el vocabulario de `config/vocabulario.txt`.
- **Sin VAD para elegir tomas**: el VAD se come las tomas repetidas.
- **Leerla entera.** El error caro suena bien ("a la gente" por "al agente").
  Se auditan palabras de duración absurda (> 0,9 s: se comió un tramo),
  probabilidad baja y huecos.
- Whisper alucina en los silencios ("Gracias.", la misma frase ×40).
- Las correcciones van en un fichero (`arreglos.txt`, `correcciones.js`), nunca
  a mano en la salida; si cambian el sentido, se enseñan.
- Las uniones de un montaje se revisan aparte (ventana de ~3 s por corte):
  Whisper fusiona los arranques repetidos y la transcripción entera no los ve.

## 5. Montaje

- Bordes de corte por **energía del audio**, no por los tiempos de Whisper
  (que acaban las palabras antes que la voz).
- Umbral de voz automático por grabación (`herramientas/ajustes.py`); si el
  micro tiene puerta de ruido o la sala es ruidosa y falla, `umbral_voz_db` fijo.
- Ningún corte encima de la voz: `verificar-cortes.py` sale limpio o no se entrega.
- Cámara HDR de móvil → SDR: en Mac la conversión de macOS (`avconvert`, copia en `cache/sdr/`), `zscale` + tonemap en Windows y Linux; girada según sus metadatos (o `camara_giro`).
- Grabaciones de pantalla VFR: fotogramas sueltos con `-ss`, no `fps=` en lote.

## 6. GSAP y HyperFrames

- Timeline en pausa en `window.__timelines["main"]`.
- `fromTo` con **todas** las propiedades en origen y destino, e
  `immediateRender: false`; si no, al saltar atrás en el render no se aplica.
- Solo se animan **opacidad y transform**. El lint rechaza `height`, `margin`…
  Una tarjeta que crece se abre con dos `gsap.set` (0 y alto real).
- El estado oculto inicial va en el marcado (`style="opacity:0"`), no con un
  `set` en 0.
- `rotateX`/`rotateY` sin padre con `perspective` quedan planos:
  `transformPerspective` en el `fromTo`.
- Contadores y movimientos que dependen de varias palabras: **un solo tween de
  progreso** con `onUpdate` que calcula el estado desde el tiempo (seek-safe).
  Partículas con semilla fija (mulberry32), nunca `Math.random` al pintar.
- Trazos que se dibujan: `stroke-dasharray="100 200"` con `pathLength=100`, no
  `"100"` (deja un punto visible todo el vídeo con `linecap: round`). Para
  comprobarlo, el alfa de la capa en un instante sin gráficos debe ser negro.
- Salidas: cada pieza sale desde su opacidad real (no hacer saltar a 1 lo atenuado).
- `data-duration` = duración real (fotogramas / 30). La composición final con
  `-fps_mode cfr -r 30`.
- Fuentes con `@font-face` a ficheros del proyecto (`assets/fonts/`); nada de
  `<link>` a fuentes externas. Siempre con fallback (`"Mono", monospace`).
- Clases con nombre propio de cada pieza: las genéricas (`.ok`, `.lab`) chocan.
- Al derivar un proyecto de otro, **borrar sus tiempos y subtítulos**: el
  check no ve que sean los del anterior.

## 7. Comprobar

- `hyperframes check` no basta: **mirar los snapshots** uno a uno, entre la
  primera y la segunda pieza de cada gráfico (ahí se ven los huecos).
- Después del render: fotogramas iguales, audio igual o sin desfase, ni un
  fotograma negro, color comparado **solo donde no hay gráfico**, y la hoja de
  cortes fotograma a fotograma.
- Lo que no salió como se pidió se dice con la cifra (el cuerpo real del
  texto, el desfase medido), nunca se arregla en silencio.

## 8. Multiplataforma

- Python siempre con `herramientas/py` (elige el `.venv` de cada sistema y fuerza UTF-8).
- Nada de comandos solo de Mac en los scripts (`md5`, `open`, `rsync`): sus equivalentes están en `herramientas/` (`hash-audio.py`, `abrir.py`, `copiar.py`).
- En las listas de `concat` de ffmpeg, rutas relativas: el ffmpeg de Windows no entiende las de Git Bash (`/c/Users/...`).
- Nada de `-pattern_type glob` en ffmpeg (no existe en Windows): secuencias numeradas.

## 9. Privacidad

Chats, correos, nombres de clientes, rutas del ordenador, contraseñas que se
cuelen en una grabación: se señalan con su tiempo y, si dice que sí, se
desenfocan (`desenfocar.txt`) solo mientras se ven, con bordes a medio fotograma.

## Reglas aprendidas

<!-- Claude añade aquí lo que la persona pida, con fecha y vídeo: "AAAA-MM-DD (vídeo): regla". -->
