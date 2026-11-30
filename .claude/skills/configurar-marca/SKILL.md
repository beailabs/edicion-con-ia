---
name: configurar-marca
description: "Onboarding del repo de edición - pregunta por la marca (primero si ya tiene brand book, logo, colores y tipografía, y los usa; si no, la crea: nombre, voz, colores, fuentes, logo, estilo de hook y subtítulos) y por el proceso de grabación y edición (cámara, pantalla, micro, nombres de ficheros, entrega, ritmo, música), y lo archiva en marca/ y config/. Úsala al empezar si config/ajustes.json tiene \"configurado\" false o falta marca/MARCA.md (si pide algo concreto antes, pregúntale si configura ahora o sigue con los valores por defecto), cuando la persona diga \"empezar\", \"configurar\", \"esta es mi marca\", \"cambia mis colores / mi logo / mi fuente\", o cuando cambie cómo graba (otra cámara, otro micro, otra carpeta). Es el paso 0."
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
| `marca/manual/` | su brand book, si tiene (no se sube a git) |
| `config/proceso.md` + `config/ajustes.json` + `config/vocabulario.txt` | cómo graba y cómo quiere que se edite |

## Cómo preguntar

- **Empieza siempre de cero.** No rebusques su marca: nada de mirar otras
  carpetas o repos del ordenador, tu memoria, un `CLAUDE.md` global, skills
  instaladas, conversaciones anteriores ni internet, y no supongas quién es
  aunque creas saberlo. Lo único que cuenta es lo que contesta aquí y lo que
  te pasa ella.
- **Pocas preguntas de cada vez** (AskUserQuestion, 3-4 por tanda, cada una
  con tu recomendación primero). Nunca un formulario de 25 campos.
- **Deduce de lo que te pasa, antes de preguntar.** Si te pasa una web, un logo o un vídeo suyo,
  saca de ahí colores, tipografía y tono y pregúntale solo si lo confirma.
  Si te pasa una carpeta de brutos, mira los nombres de los ficheros
  (`ls`) y sus metadatos (`ffprobe`) para deducir cámara, pantalla, HDR,
  rotación y fps: pregúntale solo lo que no se ve.
- **Todo tiene un valor por defecto razonable** (abajo). Si dice "lo que
  veas", usa el defecto y dilo.

## Lo primero de todo: cómo se llama y de qué va

Antes de cualquier otra pregunta de marca, y **sola**, en texto libre (no
con AskUserQuestion: no hay opciones que darle):

> ¿Cómo se llama tu marca o tu canal, y de qué va? En una o dos frases: de
> qué hablas y para quién.

Espera la respuesta antes de seguir. Todo lo demás (voz, colores, estilo,
vocabulario) se decide a partir de esto. Va a `tema_canal` de los ajustes
(es el contexto que recibe Whisper) y a *Quién es* en `MARCA.md`. Si en la
respuesta ya dice algo de lo que viene después (idioma, formatos, que tiene
manual), apúntalo y no se lo vuelvas a preguntar.

## Tanda 1 · Quién es y qué hace

1. Si de su respuesta no queda claro para quién es, pregúntalo aquí.
2. Idioma de los vídeos y de los textos en pantalla.
3. Voz del copy en pantalla: primera persona del singular ("Sígueme") o del
   plural ("Síguenos"); tono (directo, cercano, técnico, divertido…).
4. Formatos: vídeo largo 16:9, reels/shorts 9:16, o los dos.
5. **¿Tiene ya una marca hecha?** Brand book o manual de marca, logo,
   colores, tipografía (lo detalla la Tanda 2). Si tiene manual, pídeselo ya
   y léelo antes de seguir: de ahí salen también la voz y el tono, y no se
   los vuelves a preguntar.

## Tanda 2 · Cómo se ve

**Primero, qué tiene ya.** Casi todo el mundo llega con algo de marca: no la
crees de cero sin preguntar. Abre la tanda con estas preguntas
(AskUserQuestion), saltando las que ya contestó en la Tanda 1 o resuelve su manual:

- **¿Tienes un brand book o manual de marca?** (PDF, Figma, Canva, Notion, una
  web de marca…). Si sí: «pásamelo», la ruta o el enlace. Es la fuente
  principal y lo de abajo sale de ahí.
- **¿Tienes ya logo?** ¿En qué formatos y versiones (color, blanco, negro,
  solo símbolo)?
- **¿Tienes colores de marca definidos?** (hex, o dónde están).
- **¿Tienes tipografía de marca?** ¿Cuál, y tienes los ficheros?

Según lo que conteste:

- **Tiene brand book** → léelo entero (un PDF con `Read`, por páginas) y saca
  logo, colores, tipografías, tono de voz y sus reglas de uso (área de
  respeto, fondos permitidos, qué no hacer con el logo, combinaciones de
  color). Enséñale un resumen de lo que has sacado y pregúntale **solo lo que
  falte o no esté claro**. Guarda una copia en `marca/manual/` (no se sube a
  git: puede ser confidencial) y anota en `MARCA.md` de dónde sale cada cosa.
- **Tiene piezas sueltas** → pídelas (ficheros, hex, nombres de fuente, su
  web o perfiles) y completa solo lo que falte.
- **No tiene nada** → créala con ella con los puntos de abajo y los defectos.

Su marca **se respeta tal cual**: si trae colores o fuentes, no los
«mejores». Solo derivas lo que falta, y si algo choca con una regla técnica
(contraste, legibilidad sobre vídeo), se lo dices con la cifra y le propones
el arreglo; decide ella.

1. **Logo**: pídele el fichero (SVG o PNG con fondo transparente; si tiene
   versión clara y oscura, las dos: para el vídeo suele ir la clara). Cópialo
   a `marca/logo.png` (o `.svg`). Si solo está dentro del PDF del manual o
   con fondo, pídele el original; si no lo tiene, sigue sin logo y apúntalo.
2. **Colores**: de su manual, sus hex, su web o su logo. Necesitas como
   mínimo: fondo, acento principal y un segundo acento. Del resto (superficie,
   bordes, texto suave, resalte, velo) **derívalos tú** de su paleta y
   enséñaselos. Comprueba el contraste del texto sobre el fondo y sobre el
   acento (≥ 4,5:1); si no llega, díselo y propón el ajuste.
3. **Fuentes**: si tiene tipografía de marca, úsala. Necesitas los `.woff2`
   (o `.ttf`/`.otf`, que conviertes con fontTools) en 400, 700 y un peso
   negro (800-900) para los hooks:
   - Si es de Google Fonts u otra con licencia libre, descárgala tú.
   - Si es de pago, pídele los ficheros de su licencia (no se descargan de
     otro sitio). Si no los tiene, propón la alternativa libre más parecida y
     díselo.
   Ponlas en `marca/fonts/` y reescribe `marca/fuentes.css` y `--fuente` en
   `tokens.css`. Si no tiene tipografía, por defecto Archivo (400/700/900) e
   IBM Plex Mono para código, ya incluidas (licencia OFL en `marca/fonts/`).
   Nada de `<link>` a Google Fonts: el render tiene que ser local.
4. **Estilo**: si el manual lo define, de ahí; si no, sobrio y editorial,
   enérgico estilo TikTok, técnico… Y el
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
   lo pasa a SDR (en Mac con la conversión del propio macOS, `avconvert`; `zscale` de ffmpeg en Windows y Linux): compruébalo con `ffprobe`.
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
   *Origen* (brand book, piezas sueltas o creada aquí) · *Colores* (tabla variable · hex · para qué) · *Tipografía* · *Logo* (fichero,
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
