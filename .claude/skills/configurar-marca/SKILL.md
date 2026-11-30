---
name: configurar-marca
description: "Onboarding del repo de edición - pregunta por la marca (nombre, voz, colores, fuentes, logo, estilo de hook y subtítulos) y por el proceso de grabación y edición (cámara, pantalla, micro, nombres de ficheros, entrega, ritmo, música), y lo archiva en marca/ y config/. Úsala SIEMPRE al empezar si config/ajustes.json tiene \"configurado\" false o falta marca/MARCA.md, cuando la persona diga \"empezar\", \"configurar\", \"esta es mi marca\", \"cambia mis colores / mi logo / mi fuente\", o cuando cambie cómo graba (otra cámara, otro micro, otra carpeta). Es el paso 0: ninguna otra skill edita nada sin esto."
---

# Configurar marca y proceso

El repo no sabe nada de la persona hasta que pasa por aquí. El objetivo es
salir con cinco ficheros rellenos y una prueba visual aprobada:

| Fichero | Qué guarda |
|---|---|
| `marca/MARCA.md` | identidad, voz, qué es sagrado y qué es libre, estilo visual |
| `marca/tokens.css` | los colores (variables CSS que usan todas las plantillas) |
| `marca/fuentes.css` + `marca/fonts/` | las fuentes, servidas en local |
| `marca/logo.png` (o `.svg`) | el logo, con fondo transparente |
| `config/proceso.md` + `config/ajustes.json` + `config/vocabulario.txt` | cómo graba y cómo quiere que se edite |

## Cómo preguntar

- **Pocas preguntas de cada vez** (AskUserQuestion, 3-4 por tanda, cada una
  con tu recomendación primero). Nunca un formulario de 25 campos.
- **Deduce antes de preguntar.** Si te pasa una web, un logo o un vídeo suyo,
  saca de ahí colores, tipografía y tono y pregúntale solo si lo confirma.
  Si te pasa una carpeta de brutos, mira los nombres de los ficheros
  (`ls`) y sus metadatos (`ffprobe`) para deducir cámara, pantalla, HDR,
  rotación y fps: pregúntale solo lo que no se ve.
- **Todo tiene un valor por defecto razonable** (abajo). Si dice "lo que
  veas", usa el defecto y dilo.

## Tanda 1 · Quién es y qué hace

1. Nombre de la marca o del canal, y en una frase de qué va y para quién
   (va a `tema_canal` de los ajustes: es el contexto que recibe Whisper).
2. Idioma de los vídeos y de los textos en pantalla.
3. Voz del copy en pantalla: primera persona del singular ("Sígueme") o del
   plural ("Síguenos"); tono (directo, cercano, técnico, divertido…).
4. Formatos: vídeo largo 16:9, reels/shorts 9:16, o los dos.

## Tanda 2 · Cómo se ve

1. **Logo**: pídele la ruta del fichero (PNG con fondo transparente o SVG).
   Cópialo a `marca/logo.png` (o `.svg`). Si no tiene, sigue sin logo y apúntalo.
2. **Colores**: hex, una web de la que sacarlos, o el logo. Necesitas como
   mínimo: fondo, acento principal y un segundo acento. Del resto (superficie,
   bordes, texto suave, resalte, velo) **derívalos tú** y enséñaselos.
   Comprueba el contraste del texto sobre el fondo y sobre el acento (≥ 4,5:1);
   si no llega, ajusta y díselo.
3. **Fuentes**: por defecto Archivo (400/700/900) e IBM Plex Mono para código,
   ya incluidas (licencia OFL en `marca/fonts/`). Si quiere otra, pídele los
   `.woff2` (o descárgalos de una fuente con licencia libre si te lo pide),
   ponlos en `marca/fonts/` y reescribe `marca/fuentes.css` y `--fuente` en
   `tokens.css`. Nada de `<link>` a Google Fonts: el render tiene que ser local.
4. **Estilo**: sobrio y editorial, enérgico estilo TikTok, técnico… Y el
   **hook por defecto** de los reels: A (etiqueta + titular centrado), B (tarjeta
   clara) o C (rotulador). Enséñale `plantillas/hooks/README.md`.
5. **Subtítulos** de los reels: contorno sin caja (defecto) o caja; si
   resaltar los términos en el color de acento; posición (por defecto, entre
   y 1337 y 1520 del 9:16, por encima de la interfaz de las redes).

## Tanda 3 · Cómo graba

1. ¿Qué graba? Solo cámara (o móvil) · cámara + grabación de pantalla a la vez
   (tutoriales) · pantalla con webcam incrustada · otra cosa.
2. ¿Dónde va el micro bueno? En el ordenador (el audio bueno es el de la
   grabación de pantalla) o en la cámara. Va a `audio_bueno`.
   *Si graba cámara + pantalla pero el micro va a la cámara*, dile que el
   montaje multicámara usa el audio de la pantalla: se monta como solo cámara
   y la pantalla entra como inserto en la edición. Apúntalo en `proceso.md`.
3. ¿Cómo se llaman los ficheros? Mejor: pídele una carpeta de ejemplo y
   mírala. De ahí salen `camara_patron` y `pantalla_patron` (expresiones
   regulares sobre el nombre). Prueba que casan con `herramientas/py -c`.
4. ¿Graba con un móvil en HDR (iPhone: HLG / Dolby Vision)? Si sí, el montaje
   lo pasa a SDR (VideoToolbox en Mac; `zscale` de ffmpeg en Windows y Linux): compruébalo con `ffprobe`.
5. ¿Repite frases cuando se equivoca? Entonces la regla por defecto es **la
   última toma completa**; en el editor se pueden elegir otras.

## Tanda 4 · Cómo quiere el resultado

1. ¿Dónde termina el vídeo? Aquí, compuesto y listo (defecto) · lo termina
   en su editor (CapCut, Premiere, DaVinci, Final Cut) y quiere la **capa
   con alfa** encima. Va a `entrega_16x9`.
2. Resolución: 1080p (defecto) o 4K (`uhd`; tarda ~3 veces más).
3. Ritmo de los cortes: dinámico, sin aire (defecto: silencios > 0,12 s fuera)
   o más natural (0,35 s). Va a `silencio_max`.
4. Música: ¿en el vídeo largo, en los reels, en los dos, en ninguno? ¿Dónde
   tiene sus pistas (libres de derechos) y sus efectos? Por defecto
   `biblioteca/musica` y `biblioteca/sonidos`; si los tiene en otra carpeta,
   pon esa ruta en `musica` / `sonidos`.
5. Vocabulario: nombres propios, marcas y herramientas que dice a menudo (y
   cómo se escriben). Van a `config/vocabulario.txt`.

## Qué escribir

1. `marca/tokens.css`: sustituye los valores, conserva **todos los nombres
   de variable** (las plantillas los usan). Quita el "SIN CONFIGURAR" de la
   cabecera. `--velo` va como `R, G, B` sin alfa.
2. `marca/MARCA.md` con estas secciones: *Quién es* · *Voz y copy* ·
   *Colores* (tabla variable · hex · para qué) · *Tipografía* · *Logo* (fichero,
   dónde va en 16:9 y en 9:16, cuándo no va) · *Estilo de los gráficos* ·
   *Hook y subtítulos* · *Qué es sagrado / qué es libre* · *Reglas aprendidas*
   (vacía, para lo que diga más adelante).
3. `config/proceso.md`: rellena cada sección de la plantilla con sus
   respuestas, en prosa corta. Lo que no aplica, dilo ("no graba pantalla").
4. `config/ajustes.json`: los valores que salen de sus respuestas y
   `"configurado": true`. Valida el JSON (`herramientas/py -m json.tool`).
5. `config/vocabulario.txt`.

## La prueba de marca (obligatoria)

```bash
cd "$RAIZ"
herramientas/py herramientas/nuevo-proyecto.py reel proyectos/_prueba-marca/reels/muestra
cd proyectos/_prueba-marca/reels/muestra
npx --yes hyperframes@<ajustes.hyperframes> snapshot --at 1.5,6,11.5
```

Sin vídeo base el snapshot sale con el fondo negro de previsualización: vale
para ver hook, término, esquema y logo con sus colores. **Mira los snapshots**
y enséñaselos (ábrela con `herramientas/py herramientas/abrir.py snapshots`). Si algo no le
convence, ajusta `tokens.css`, `"$RAIZ/herramientas/py" "$RAIZ/herramientas/aplicar-marca.py" .`
y repite. Al aprobar, borra `proyectos/_prueba-marca`.

## Al terminar

Resume en 6-8 líneas qué ha quedado configurado y cuál es el siguiente paso
(`/clasificar <carpeta de brutos>`). Si faltó algo (logo, fuentes), dilo.

## Si cambia algo más adelante

- Marca: actualiza `marca/` y pasa `aplicar-marca.py` a los proyectos que
  sigan abiertos (pregunta cuáles). Los renders ya entregados no se tocan.
- Proceso: actualiza `config/proceso.md` y `ajustes.json`, con la fecha.
