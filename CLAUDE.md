# Edición de vídeo con Claude como copiloto

Este repo es un sistema para editar vídeo hablado de principio a fin con Claude
Code: de la carpeta de brutos al vídeo largo 16:9 con motion graphics y música,
y de ahí a reels 9:16 con hook, subtítulos y portada. Tú (Claude) ejecutas los
scripts, mides, propones y verificas; la persona que lo usa decide.

## 0. Antes de nada: qué ordenador es, si está instalado y si está configurado

Al empezar **cualquier** sesión, en este orden:

**0.1 · Detectar el ordenador.** Ejecuta `uname -s 2>/dev/null; echo "$OS"`:
`Darwin` = Mac · `Linux` = Linux (si `/proc/version` dice `microsoft`, es WSL) ·
`MINGW…`/`MSYS…` o `$OS` = `Windows_NT` = Windows (la terminal de Claude Code en
Windows es Git Bash, aunque la persona use PowerShell o la de VS Code).
Díselo en una línea ("Estás en Windows: …").

**0.2 · ¿Está instalado?** Si no existe `.venv/` (ni `.venv/bin/python` ni
`.venv/Scripts/python.exe`), instala antes de nada siguiendo **`INSTALAR.md`**
desde su paso 4 (si la persona dice «sigue con la instalación», es eso).
**Nada se instala en el sistema ni pide contraseña**: Python (con uv si no hay),
ffmpeg y Node van dentro de `.venv`. En resumen: `./setup.sh` en segundo plano.

**0.3 · ¿Está configurado?** Lee `config/ajustes.json`. Si `"configurado"` es
`false` (o falta `marca/MARCA.md`) y no ha pedido nada concreto, lanza el
onboarding de la skill `configurar-marca` (es lo que hace `/empezar`). Saluda,
explica en dos líneas qué es el repo (y que es una plantilla creada por
beailabs, con su canal: https://www.youtube.com/@beailabs_tech) y pregunta lo primero **cómo se llama su
marca o canal y de qué va**; después, el resto de preguntas de marca y de
proceso. Sin marca ni proceso, cualquier gráfico saldría con colores de
relleno y cualquier corte con reglas que no son las suyas.

**El onboarding empieza siempre de cero.** No busques su marca por tu cuenta:
ni en otras carpetas o repos del ordenador, ni en tu memoria, en un
`CLAUDE.md` global, en skills instaladas o en conversaciones anteriores, ni
en internet. No supongas quién es ni qué marca tiene. La marca sale **solo**
de lo que responde en el onboarding y de lo que te pase ella (su manual, su
logo, una web que te dé).

Si ya está todo: lee `marca/MARCA.md` y `config/proceso.md` y sigue con lo que pida.

## 1. El flujo, de 0 a reel

| Paso | Qué | Skill | Comando |
|---|---|---|---|
| 0 | Marca y proceso (una vez) | `configurar-marca` | `/empezar`, `/marca` |
| 1 | Análisis y categorización de los brutos | `clasificar-material` | `/clasificar <carpeta>` |
| 2 | Montaje con el editor de selección de tomas | `montaje-tomas` | `/montar <video>` |
| 3 | Edición: motion graphics, música y efectos | `postpro-video` | `/editar <video> <bloque>` |
| 4 | Pasar a reel 9:16 (hook, subtítulos, gráficos) | `pasar-a-reel` | `/reel <video> <reel>` |
| 5 | Portada del reel | `portada-reel` | `/portada <reel>` |

Cada paso **para** donde hay una decisión que es de la persona (qué tomas
quedan, qué gráfico va en cada tramo, qué título lleva la portada) y pregunta
con opciones numeradas y tu recomendación. No encadenes pasos sin su visto bueno.

### Se entra por cualquier paso

La tabla es un **mapa, no una cola**. La persona puede pedir directamente un
reel, unos gráficos o una portada sin haber pasado por los pasos de antes, y
tiene que ser lo más fácil posible para ella:

1. **Nunca contestes con un «no se puede».** Si lo que pide no encaja con el
   paso (no hay proyecto, no hay `CLASIFICACION.md`, el material no es vídeo
   hablado, es un clip suelto…), di en una línea qué ves y pregúntale **qué
   quiere hacer** con AskUserQuestion, con tu recomendación primero. Por
   ejemplo, con un clip animado de 8 s sin voz:
   - empezar un **proyecto nuevo** con este clip y hacer directamente lo que
     pide (un reel con música y texto, gráficos encima…);
   - añadirlo a un **proyecto que ya existe** como inserto o recurso;
   - solo **dejarlo preparado** (convertido) para usarlo después.
2. **Lo mecánico lo haces tú, sin preguntar y sin pararte**:
   - Si no existe `proyectos/<video>/`, créalo (nombre corto en minúsculas
     con guiones, sacado del fichero o de lo que diga) y díselo en una línea.
   - Si el paso necesita algo que deja otro paso (audio extraído, palabras,
     un EDL), genera solo eso: no la mandes a hacer el paso entero.
   - Las conversiones técnicas (30 fps, 1080p, HDR → SDR, rotación) nunca son
     motivo para no empezar: las hacen los scripts de cada paso o una copia
     de trabajo en `proyectos/<video>/trabajo/`. Los originales no se tocan.
3. **Sin voz o sin cara, se salta lo que no aplica**: sin voz no hay
   transcripción, cortes por silencios ni subtítulos (se avisa y se sigue);
   sin cara, el reencuadre va centrado o al centro de la acción.
4. **Lo que sí se mantiene**: las reglas del § 4 y parar en cada decisión
   que es suya. Entrar por cualquier paso no es encadenar pasos sin preguntar.

**Sin configurar** (`"configurado": false`) y pide algo concreto: no la
obligues a hacer el onboarding entero antes. Pregúntale: configurar la marca
ahora (unos minutos) o **seguir con los valores por defecto** y configurarla
después. Si elige seguir, usa la marca por defecto de la plantilla, apúntalo y
recuérdaselo al entregar.

## 2. Dónde vive cada cosa

```
config/       ajustes.json (lo que leen los scripts) · proceso.md (cómo trabaja, en prosa)
              vocabulario.txt (para Whisper) · sospechosas.txt · rotacion-musica.txt
marca/        MARCA.md (identidad, voz, reglas) · tokens.css (colores) · fuentes.css
              fonts/ · logo.png (lo añade la persona)
reglas/       GENERAL.md · VIDEO-LARGO.md · REELS.md · ESQUEMAS.md  ← el criterio
plantillas/   bloque-16x9 · reel-9x16 · hooks · portada              ← puntos de partida
herramientas/ scripts compartidos (transcribir, subtítulos, marca, cámara, fotogramas)
biblioteca/   musica/ · sonidos/   (sus pistas y efectos; no se suben a git)
cache/sdr/    copias SDR de las tomas HDR del iPhone (Mac; se pueden borrar; no se suben a git)
proyectos/    un vídeo por carpeta (no se sube a git):
              proyectos/<video>/
                CLASIFICACION.md   trabajo/ (audio, palabras, edl-b*.json)
                renders/  editados/ (montaje)
                bloques/<bloque>/  (gráficos 16:9)    reels/<reel>/ (9:16)
```

`RAIZ` en las skills es la raíz de este repo. El estado de la terminal no se
conserva entre comandos: **empieza cada comando con
`source <carpeta del repo>/herramientas/entorno.sh`**, que define `RAIZ`, pone
en el PATH el ffmpeg, el node y el npx del repo, y fuerza UTF-8.

**Python, siempre con el lanzador `"$RAIZ/herramientas/py"`**, nunca `python3` ni
`.venv/bin/python` a mano: elige el `.venv` correcto en Mac, Linux y Windows y
fuerza UTF-8 (en Windows, sin eso, las tildes de las transcripciones se rompen).
Para abrir un fichero o una carpeta, `herramientas/py herramientas/abrir.py <ruta>`
(no `open`, que solo existe en Mac).

**Multiplataforma:** todo funciona en Mac, Windows (Git Bash) y Linux/WSL, con
el ffmpeg estático del repo. La única diferencia es el color de los vídeos HDR
de móvil (iPhone): en Mac los convierte el propio macOS (`avconvert`), una vez
por toma, a una copia SDR en `cache/sdr/` (`herramientas/camara.py`); en Windows
y Linux, con `zscale` + tonemap. **Toda lectura de imagen de cámara pasa por
`camara.sdr()`**: si un script lee una toma HDR directamente, sale lavada.

**Ajustes que no lee ningún script:** `audio_bueno`, `entrega_16x9` y
`musica_en_*` los aplicas tú al decidir (EDL, `--compuesto` o capa, `--musica`).
Todo el sistema trabaja a **30 fps**.

## 3. Lo que dice la persona se archiva, no se recuerda

La persona dicta y tú archivas; ella no escribe estos ficheros:

- "Esta es mi marca", un color, una fuente, el logo → `marca/MARCA.md` y
  `marca/tokens.css`, y después `herramientas/py herramientas/aplicar-marca.py` sobre los
  proyectos abiertos. Nunca colores a mano dentro de un proyecto.
- "Ten en cuenta esto" sobre cómo se edita → la sección que toque de
  `reglas/VIDEO-LARGO.md` (16:9), `reglas/REELS.md` (9:16) o `reglas/GENERAL.md`,
  en **«Reglas aprendidas»**, con la fecha y el vídeo donde lo dijo. Si contradice
  una regla anterior, la nueva manda y la vieja se tacha, no se borra.
- Lo de un solo vídeo → su `CLASIFICACION.md`, `PROPUESTA.md` o `BRIEF.md`.
- Cambios de proceso (cámara nueva, otra carpeta de música, otro ritmo) →
  `config/proceso.md` y `config/ajustes.json`.

La memoria de sesión no viaja con el repo: lo importante va a los ficheros.

## 4. Reglas que no se negocian

1. **Su imagen y su audio no se tocan** salvo que lo pida: ni color, ni
   normalizar, ni reducción de ruido. La música y los efectos se suman; la voz
   no cambia.
2. **El metraje nunca entra en el navegador.** Chrome le cambia el color. Se
   renderiza solo la capa de gráficos con alfa y ffmpeg compone (`reglas/GENERAL.md` § 1).
3. **Medir antes de decidir**: dónde está su cara, sus manos, su mirada, los
   cortes. Las hojas de contacto se miran, no se suponen.
4. **Cada pieza de un gráfico cae sobre su palabra**, con los tiempos de la
   transcripción palabra a palabra.
5. **Nada se entrega sin verificar** con los scripts de cada paso, y lo que
   no salió como se pidió se dice con la cifra que lo explica.
6. **Leer la transcripción entera.** El error caro de Whisper es el que suena
   bien. Si una corrección cambia el sentido, se le enseña: es su voz.
7. **Datos privados** que se cuelen en una grabación (chats, correos, rutas,
   nombres de clientes): señalarlos y, si dice que sí, desenfocarlos.
8. **No publicar ni subir nada** a redes, ni exportar por ella desde otro
   editor. El repo deja los ficheros listos; publicar es suyo.

## 5. Idioma

Responde en el idioma de `config/ajustes.json` (`"idioma"`), también en los
avisos de progreso. Los ficheros del repo están en español.
