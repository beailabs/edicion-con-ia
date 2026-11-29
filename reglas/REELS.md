# Reels 9:16 — criterio

Valores **por defecto**; lo que diga la persona (en `config/proceso.md` o en
«Reglas aprendidas» abajo) manda. Lo técnico, en `GENERAL.md`.

## 1. La pieza base no se toca

Ni color, ni audio, ni montaje. Lo único que se añade son gráficos encima,
y al final música y efectos por debajo de la voz.

## 2. La cara, siempre en el centro

Al pasar de 16:9 a 9:16 **no se recorta al centro a ciegas**: se mide la cara
(`caras.py`) y se recorta fijo por tramo en la mediana de su cara.
Comprobación: en la base, cx ≈ 540. Nada de bandas, rellenos desenfocados ni
punch-in. **Los gráficos del 16:9 no se recortan: se rehacen** para el hueco
vertical (mismo texto, colores y animaciones).

## 3. La regla de la mirada

Donde no mira a cámara (mira el portátil, lee), va **pantalla completa** con
lo que mira. Se detecta recortando su cara cada 0,3–0,5 s y mirándolo; los
bordes del tramo suelen coincidir con cortes.

## 4. Geometría (lienzo 1080×1920)

| Zona | Dónde |
|---|---|
| Hook y tarjetas | arriba, desde y ≈ 96–150, **por encima de donde empieza su pelo** (medirlo en cada reel) |
| Subtítulos | y 1337–1520 |
| Logo | abajo a la derecha, `bottom: 214px`, ancho 220 (según `MARCA.md`) |
| Plano partido | gráfico arriba (y 60–680), ella grande abajo (y 830–1920), subtítulos en la costura |

Abajo del todo, la interfaz de las redes tapa: nada importante por debajo de y ≈ 1600.

## 5. Qué va escrito y qué va dibujado

- **Nada de rótulos que repitan lo que dice**: para eso están los subtítulos.
- En su lugar, **esquemas dibujados, sin texto dentro** (`ESQUEMAS.md`): una
  estructura, un antes y un después, lo que queda fuera.
- **Excepción 1: cuando señala** ("esto de aquí", "mira") o mira al hueco del
  gráfico: ahí sí va el rótulo o la imagen de lo que señala, donde señala.
- **Excepción 2: los términos.** Cuando nombra un concepto o un producto, el
  término va arriba en caja de acento, tal como se escribe, mientras habla de él.
- **Cámara limpia es una opción**: tres gráficos buenos valen más que siete de relleno.
- **Nunca una tarjeta vacía esperando** su contenido; los esquemas van sueltos,
  sin caja.
- Si la narración se refiere a algo en pantalla ("te devolvería esto"), el
  gráfico es obligatorio.

## 6. El hook

- Desde el fotograma 1, sobre la persona: **sin pantalla inicial**.
- Dos líneas: entrada pequeña + **la clave** grande. Entra en < 0,8 s.
- Estilo por defecto en `MARCA.md` (A, B o C de `plantillas/hooks/`). Si cae
  encima de un gráfico y no se lee, el de respaldo (B).

## 7. Subtítulos

- Máximo 4 palabras por línea y 2 líneas, cortando por sintagma.
- Estilo de `MARCA.md` (por defecto: sin caja, contorno de `--tinta`, términos
  en el acento). Sin emojis ni animación palabra a palabra salvo que lo pida.
- Whisper falla: revisarlos siempre. Las correcciones en `correcciones.js`.

## 8. Ritmo, música y efectos

- Dentro de una frase, las pausas naturales (≤ 0,35 s); entre frases, sin aire.
- Música baja, con ducking, rotando la biblioteca (sin repetir la del reel anterior).
- Pocos efectos (3–4: entrada de demo, momento clave, vuelta a cara), a tiempo.
- Entrega en AAC 320k (el PCM suena raro en algunos reproductores).

## 9. Formatos de reel

La pantalla dividida (demo arriba, persona abajo) es un **formato**, no el
plano por defecto. Otros: a cámara con insertos cortos, respuesta a un
comentario (pegatina arriba), green screen (la noticia arriba). La persona
sale siempre en plano salvo en pantallas completas.

## 10. Si reedita

Pedirle siempre su vídeo base, nunca el render. Si solo cambia el audio, la
pista en `assets/audio-*.m4a`.

## Reglas aprendidas

<!-- Claude añade aquí lo que la persona pida, con fecha y vídeo: "AAAA-MM-DD (vídeo): regla". -->
