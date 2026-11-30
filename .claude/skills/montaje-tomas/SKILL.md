---
name: montaje-tomas
description: "Paso 2 del flujo - monta el vídeo desde los brutos ya clasificados - elige tomas, quita silencios sin cortar nunca encima de la voz, alterna cara completa / pantalla con cuadradito / solo pantalla, y abre el editor local de selección de tomas (línea de tiempo con onda, borrar y recuperar tomas, cambiar plano, recortar, cortar, previsualizar, renderizar). Úsala cuando la persona diga \"monta el vídeo\", \"vamos con el montaje\", \"abre el editor\", \"quiero elegir las tomas\", \"renderiza el bloque\", o con /montar. Lo normal es partir del CLASIFICACION.md del paso 1, pero se puede entrar directamente: si no lo hay, prepara solo lo mínimo y monta."
---

# Montaje con el editor de selección de tomas

De la clasificación aprobada a un mp4 por bloque, montado y verificado. La
persona elige las tomas en el editor; tú preparas las listas de cortes,
montas, verificas y le avisas de lo que no cuadre.

## Antes de nada

- Lo normal: `proyectos/<video>/CLASIFICACION.md` con sus **Decisiones**.
  Si no hay, **no la mandes al paso 1**: sigue «Entrar sin el paso 1».
- Lee `reglas/GENERAL.md` § Montaje y `config/proceso.md` (tomas, ritmo, planos).
- Los scripts se lanzan **desde `proyectos/<video>/trabajo/`** con el Python
  del repo. `S="$RAIZ/.claude/skills/montaje-tomas/scripts"`,
  `C="$RAIZ/.claude/skills/clasificar-material/scripts"`, `PY="$RAIZ/herramientas/py"`.

## Entrar sin el paso 1

Si pide montar sin haber clasificado (o sin proyecto), prepara tú lo mínimo,
sin la clasificación completa:

1. Crea `proyectos/<video>/` (nombre del fichero o de la carpeta, en
   minúsculas con guiones) con `trabajo/` y `renders/`, y díselo.
2. Desde `trabajo/`, `clasificar.py "<carpeta de brutos>"` **sin**
   `--transcribir`: deja `audio/`, `inventario.json` y `pares.json`, que es lo
   que leen `palabras.py` y `montar.py`. Si pasa un fichero suelto, crea
   `trabajo/brutos/` con un enlace a él (`ln -s`) y pasa esa carpeta.
3. Sigue con «1. Palabras precisas» y monta todo el material en un solo
   bloque (`b01-<video>`) en orden de grabación, aplicando las reglas de abajo
   (la última toma completa, etc.). Si hay algo que solo ella puede decidir
   (dos tomas sin ganadora clara), pregúntalo.

**Si no es vídeo hablado** (un clip animado, un recurso sin voz), no hay
tomas que elegir ni silencios que quitar: no lo montes por tu cuenta.
Pregúntale qué quiere hacer con él (`CLAUDE.md` § 1, «Se entra por cualquier
paso»): un reel o unos gráficos con él, añadirlo como inserto a otro vídeo
(corte con `"entero"` en su EDL), o solo dejarlo convertido a 30 fps y 1080p.

## Las reglas del montaje (por defecto; `config/proceso.md` manda)

**Audio**
1. El audio bueno sale de UNA fuente por tramo (`audio_bueno`): la grabación
   de pantalla con multicámara, o la propia cámara. La otra va muda y solo
   sirve para sincronizar.
2. Dentro de un trozo el audio es continuo; solo cambia la imagen.
3. Si una cámara no tiene pantalla en un tramo multicámara, ahí no hay audio
   bueno: avisar (suele ser una toma repetida después).

**Tomas**
4. Si repite una frase o un tramo, **vale la última toma completa**. Si la
   última se queda colgando ("…todo lo que…"), se corta en el último punto
   donde la frase está completa. Si no está claro qué es repetición, preguntar.
   (Si en `proceso.md` dice que elige ella, el bloque entra en el editor con
   **todas** las tomas y ella borra las que sobran.)
5. Lo grabado fuera de sitio va donde toca, no donde se grabó.

**Planos** (solo con cámara + pantalla)
6. Tres: **cara** completa · **pip** (pantalla con la persona en el
   cuadradito) · **pantalla** sola (solo si el cuadradito taparía algo).
7. Mientras en pantalla pasa algo que hay que ver → pip. Si lleva ~5 s
   hablando a cámara sin que la pantalla aporte → cara. El plano lo decide lo
   que hay que ver, no el ritmo (`"auto"` lo calcula así).
8. Cuadradito: 16:9, esquinas redondeadas, borde blanco, 480×270, plano
   abierto (que se le vea con margen, no un primer plano), donde menos tape;
   no se mueve dentro de un tramo. Encuadre con `cx` por fuente.
9. Pantallas que no se enseñan: en negro, con su guion o con datos privados
   sin desenfocar → esos tramos a cara.

**Cortes**
10. Ritmo: se quitan los silencios de más de `silencio_max` (0,12 s por
    defecto) dejando `aire_antes` / `aire_despues`.
11. **Ningún corte encima de la voz.** Los bordes se ajustan con la energía
    real del audio (Whisper corta las colas).
12. No se cortan los silencios en los que pasa algo en pantalla (clics,
    menús, escribir). Un spinner o el cursor solo no cuentan.
13. Esperas de carga ("lo enviamos… vamos a ver"): corte seco al resultado,
    sin acelerado ni rótulo de "X min después".

## 1. Palabras precisas

```bash
cd "$RAIZ/proyectos/<video>/trabajo"
$PY $C/palabras.py <base> [<base>…] --vocab "términos de este vídeo"
$PY $C/frases.py <base>          # frases con tiempos, para elegir tomas
```

`<base>` = la fuente del audio bueno de cada tramo (nombre sin extensión,
`_` por espacios). Después busca **voz sin palabras**: tramos > 0,8 s con
energía de voz y sin palabras en `palabras/<base>.fw.json` (el VAD se los
saltó). Si los hay, repite esa fuente con `--sin-vad` o marca el corte `"audio"`.

## 2. Listas de cortes: `trabajo/edl-<bloque>.json`

Una por bloque (`edl-b01-intro.json`…; el editor solo lee los que empiezan por `b`):

```json
{"carpeta": "<carpeta de brutos>",
 "fuentes": {"2026-01-10_10-24-53": {"cam": "IMG_0042", "d": 3.161, "cx": 960}},
 "cortes": [["2026-01-10_10-24-53", 12.40, 58.10, "auto"],
            ["2026-01-10_10-24-53", 75.00, 81.30, "pantalla", "entero"]]}
```

- `fuentes`: cada fuente de audio con su cámara (`cam`), el desfase `d` de
  `pares.json` y `cx` (centro de la persona en la cámara a 1920 px: míralo en
  un fotograma). **Solo cámara**: `{"IMG_0042": {"cam": "IMG_0042", "d": 0, "cx": 960}}`
  y todos los cortes en `"cara"`.
- `cortes`: `[fuente, inicio, fin, plano(, "entero" | "audio")]` en tiempos de
  la fuente. Cada corte acota **una toma elegida**; dentro, `montar.py` quita
  los silencios solo. `"entero"`: sin quitar nada (un vídeo que se reproduce
  sin voz). `"audio"`: cortar por energía, sin fiarse de las palabras.
- Para dejar fuera una palabra suelta, `fin` en el final de la anterior.
- Si la cámara empezó después que la pantalla, ese trozo no puede ir en
  cara/pip: empieza después o usa `"pantalla"`.
- Opcional: `"uhd": true` (4K), `"cuadradito": {"PX": 1400, "PY": 770}`.

## 3. Primero una prueba corta

Monta un bloque corto (el hook + un minuto con cuadradito) y verifícalo:

```bash
$PY $S/montar.py edl-b01-intro.json ../renders/b01-intro.mp4
$PY $S/verificar-cortes.py ../renders/b01-intro.mp4
```

`verificar-cortes.py` **tiene que salir limpio antes de enseñarlo**: 0 cortes
con voz encima, 0 fotogramas con el cuadradito en blanco, 0 congelados en cara,
y los silencios > 0,3 s solo en pantalla con acción. Además mira tú fotogramas
del cuadradito y de un par de cortes. Ábreselo (`herramientas/py herramientas/abrir.py <fichero>`) y ajusta las reglas con
lo que diga (y archívalo en `reglas/GENERAL.md` § Reglas aprendidas).

## 4. El editor de selección de tomas

```bash
cd "$RAIZ" && "$RAIZ/herramientas/py" "$S/editor.py" proyectos/<video>     # → http://localhost:8765
```

Lánzalo en segundo plano. Por cada `trabajo/edl-b*.json` enseña los trozos
que calcula `montar.trozos()` — exactamente lo que se renderizaría — en una
línea de tiempo coloreada por plano, con la onda del audio, y una lista con
lo que dice cada trozo y su miniatura. Explícale lo que puede hacer:

- **borrar o recuperar** trozos (⌫): así se quitan las tomas que sobran;
- cambiar el **plano** (1 cara · 2 cuadradito · 3 pantalla) o ponérselo a los siguientes;
- **recortar** inicio y final de 0,1 en 0,1 s;
- **cortar** un trozo en dos en el cabezal (C o ⌘B), para cambiar de plano a
  mitad de frase (el audio sigue sin hueco);
- mover el **cuadradito** arrastrándolo en el vídeo o con las esquinas;
- **zoom** en la línea de tiempo (+/−, ⌘ + rueda) para cortar entre palabras;
- deshacer / rehacer (⌘Z / ⇧⌘Z); vista previa con audio y cámara sincronizados;
- **Renderizar**: monta esa lista exacta, la verifica y deja el mp4 en
  `proyectos/<video>/editados/<bloque>.mp4`.

Sus cambios se guardan solos en `trabajo/ediciones/<bloque>.json` y mandan
sobre el cálculo; «Restablecer» los descarta. **Si cambias el EDL de un
bloque que ya editó, avísale**: su edición sigue mandando hasta que restablezca.
Si añades una cámara con el editor abierto, reinícialo (las copias ligeras
para la vista previa se hacen al arrancar).

Renders en cadena: `$PY $S/progreso.py proyectos/<video>` enseña la barra.

## 5. Por bloques, con ella

Bloque a bloque: preparas el EDL, ella lo retoca en el editor, renderiza, y
verificas. Al acabar todos, el siguiente paso es la edición con gráficos
(`/editar <video> <bloque>`), que va **encima del montaje aprobado**.

## Lo que ya se rompió (no repetirlo)

| Síntoma | Causa | Arreglo (ya en los scripts) |
|---|---|---|
| Cámara lavada o con otro color | móvil en HDR (HLG / Dolby Vision) | `herramientas/camara.py`: VideoToolbox en Mac, `zscale` + tonemap en Windows/Linux |
| Cámara girada | la decodificación por hardware no autogira, o el móvil grabó de lado sin metadatos | se gira según la rotación; si no hay metadatos, `camara_giro` en los ajustes |
| Destello blanco en el cuadradito al 5.º fotograma | la cámara llega con otro PTS inicial | `setpts=PTS-STARTPTS` en cada entrada + `eof_action=repeat` |
| Cortes que se comen el final de la palabra | Whisper acaba las palabras antes que la voz | bordes por energía, sin limitarlos al `fin` del EDL |
| Pausas que se notan | se partía por huecos de Whisper | se parte por el audio: silencio > `silencio_max` fuera |
| Umbral de voz mal (corta voz o deja ruido) | micro con puerta de ruido vs. sala ruidosa | umbral automático por grabación; si falla, `umbral_voz_db` fijo en ajustes |
| Cuadradito con la persona cortada | cada clip la encuadra distinto | `cx` por fuente, mirado en un fotograma |
| Frase entera que desaparece | el VAD se salta un tramo con voz | buscar voz sin palabras; `--sin-vad` o corte `"audio"` |
| Dos cámaras sobre una misma pantalla | `fuentes` admite una cámara por pantalla | un alias: enlace a la pantalla con sufijo (`…-b.mp4`) + enlaces a su `.wav` y `.fw.json` |
| Vista previa rara tras añadir una fuente | las copias ligeras se hacen al arrancar | reiniciar el editor |
