---
name: clasificar-material
description: "Paso 1 del flujo - analiza y categoriza una carpeta de brutos de vídeo (clips de cámara o móvil, grabaciones de pantalla, imágenes, vídeos generados): inventario, emparejado cámara/pantalla por audio, transcripción completa, fotogramas, y un CLASIFICACION.md con qué se queda, qué es duda, qué sobra y en qué orden va, antes de montar nada. Úsala cuando la persona pase una carpeta de brutos, diga \"te paso la carpeta\", \"analiza el material\", \"clasifica\", \"qué tengo aquí\", \"organiza los brutos\", o con /clasificar. No monta nada (eso es montaje-tomas)."
---

# Análisis y categorización de los brutos

El trabajo es **entender todo el material antes de cortar nada**: qué hay,
qué va con qué, qué se dice en cada toma, qué está repetido, qué sobra, qué
falta. Sale un `CLASIFICACION.md` que la persona aprueba. Es el camino
recomendado para un vídeo largo con muchos brutos, pero no es obligatorio: si
pide montar o editar directamente, los otros pasos preparan solo lo mínimo.

## Antes de nada

- `config/ajustes.json` con `"configurado": true`. Si no, pregúntale si
  configura la marca ahora o sigue con los valores por defecto (`CLAUDE.md` § 1).
- Lee `config/proceso.md` (cómo graba) y `reglas/GENERAL.md`.
- Si ya existe `proyectos/<video>/CLASIFICACION.md`, el vídeo está a medias:
  léelo y sigue desde donde se quedó.
- **Los brutos no se mueven, ni se renombran, ni se copian.** Se leen de su
  carpeta. (Ocupan mucho, y renombrar rompe las referencias.)

## 1. Montar la carpeta del proyecto y lanzar el análisis

Nombre corto en minúsculas con guiones (de la carpeta o de lo que diga).

```bash
cd "$RAIZ" && V=proyectos/<video> && mkdir -p $V/trabajo $V/renders
cd $V/trabajo
"$RAIZ/herramientas/py" "$RAIZ/.claude/skills/clasificar-material/scripts/clasificar.py" "<carpeta de brutos>" --transcribir
```

Lánzalo en segundo plano si hay más de unos minutos de material: transcribe
todo. Escribe en `trabajo/`:

- `inventario.json` — cada fichero: tipo (cámara / pantalla / imagen / otro),
  hora, duración, resolución, HDR, rotación.
- `pares.json` — cada cámara con su grabación de pantalla y el desfase
  (`pantalla_t = camara_t + d`), por correlación del audio. Sin pantallas, cada
  cámara va sola (`"pan": null`): su audio es el bueno.
- `audio/<base>.wav` y `transcripcion/todo.txt` — transcripción rápida **sin
  VAD** (el VAD se come las tomas repetidas), con los bucles de Whisper
  colapsados (`x N`).

Si el script clasifica mal un fichero (una cámara como "otro"), corrige el
patrón en `config/ajustes.json` (`camara_patron`, `pantalla_patron`) y relanza:
lo ya extraído no se rehace.

## 2. Mirar y leer TODO

- **Lee `todo.txt` entero.** Whisper alucina en los silencios ("Gracias.",
  "Suscríbete", la misma frase ×40): no lo dijo.
- **Mira fotogramas de cada fuente** (no muestrees: todas):
  `"$RAIZ/herramientas/py" "$RAIZ/herramientas/hoja.py" <video> trabajo/hojas/<base>.jpg 0 todo 0.2`
  (un fotograma cada 5 s; para un tramo concreto, inicio, duración y más fps).
  Las grabaciones de pantalla de duración variable (VFR) salen negras con
  `fps=` en lote: si pasa, fotogramas sueltos con `ffmpeg -ss T -i … -frames:v 1`.
- Qué buscar: qué enseña cada pantalla; pantallas en negro (solo grabó
  audio); pantallas que enseñan su guion o notas (no se enseñan: van a
  cámara); **datos privados** (chats, correos, nombres de clientes, rutas,
  contraseñas) con su tiempo, para desenfocar; tomas repetidas y cuál es la
  buena; tramos grabados fuera de orden; recursos sueltos de la carpeta
  (imágenes, vídeos generados, un HTML: saca su texto visible).
- Parejas marcadas `DUDOSO` (correlación < 0,3): compruébalas a mano. Las
  buenas dan 0,3–0,5 y las ventanas coinciden al milisegundo.
- Si tiene un **guion** (Notion, un doc, un .md), pídelo: el orden y lo que
  falta se miden contra él.

## 3. Categorizar

Cada fuente (y cada tramo, si una fuente mezcla cosas) en una de tres:

| Categoría | Qué es |
|---|---|
| **Se queda** | va al montaje; con su bloque, orden y rango (inicio–fin) de la toma buena |
| **Duda** | puede ir o no: toma repetida sin clara ganadora, tramo que no aporta, recurso sin sitio. Con tu recomendación |
| **Sobra** | no va: tomas fallidas, pruebas, silencios largos, pantallas en negro sin audio útil. Con el porqué |

Y agrúpalo en **bloques** (intro, cada sección, CTA, cierre): son las unidades
de montaje y de edición. Nombre `b01-intro`, `b02-<tema>`…

## 4. Escribir `proyectos/<video>/CLASIFICACION.md`

Secciones, siempre las mismas:

1. **Material**: cuántas cámaras, pantallas, imágenes, otros; duración total;
   formato (resolución, fps, HDR); parejas y su calidad.
2. **Orden propuesto**: tabla bloque · fuente (pantalla/cámara) · rango ·
   qué dice (cita breve) · notas. Lo que se mueve de sitio, marcado.
3. **Se queda / Dudas / Sobra**: listas con rangos y el porqué.
4. **Avisos**: datos privados (tiempo y zona), pantallas con su guion, audio
   cortado, cámaras sin pantalla, errores de contenido que dice en voz
   (una cifra, un nombre) para que lo confirme.
5. **Lo que falta** frente al guion, si lo hay.
6. **Preguntas**, numeradas, cada una con tu recomendación. Solo lo que
   cambia el montaje.

## 5. Parar y preguntar

Enséñale el resumen (no el fichero entero) y las preguntas (AskUserQuestion
si son pocas y cerradas). **No montes nada hasta que lo confirme.** Con sus
respuestas, actualiza `CLASIFICACION.md` (sección final "Decisiones", con la
fecha) y dile que el siguiente paso es `/montar <video>`.

## Ordenar la carpeta (solo si lo pide)

Si quiere ver la clasificación en el Finder, **no muevas los brutos**: crea
enlaces duros (no ocupan espacio y el original queda donde estaba):

```
proyectos/<video>/brutos-ordenados/1_se-quedan/b01-intro_CAMARA_IMG_0042.MOV
                                   2_dudas/…   3_sobran/…
```

con `ln <original> <destino>` (si están en otro disco, `ln -s`). El nombre
lleva bloque + descripción + CAMARA/PANTALLA + nombre original.

## Lo que ya se rompió (no repetirlo)

| Síntoma | Causa | Arreglo |
|---|---|---|
| Cámara emparejada con la pantalla equivocada | tomas seguidas con horas solapadas ±5 s | revisar las `DUDOSO`; forzar la pantalla de su hora |
| `zero-size array` | solape muy corto entre cámara y pantalla | ya se saltan las ventanas incompletas |
| Hora `None` en capturas | ficheros sin `creation_time` | la hora sale del nombre `YYYY-MM-DD HH-MM-SS` |
| Pantalla muda a mitad de toma, cámara con voz | se cortó el audio de la grabación | correlación 0: esa toma no tiene audio bueno; buscar la repetida |
| Tomas repetidas que "desaparecen" de la transcripción | VAD | la rápida va sin VAD; las palabras finas (`palabras.py`) con `--sin-vad` si hace falta |
