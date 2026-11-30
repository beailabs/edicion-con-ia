---
name: portada-reel
description: "Paso 5 del flujo - portada (cover / miniatura) de un reel 9:16 para Instagram, TikTok o Shorts - un fotograma de la toma original con buena cara mirando a cámara y un título descriptivo y grande en el estilo del hook de la marca, con título y cara dentro del recorte 3:4 del perfil. Úsala cuando la persona diga \"portada\", \"hazme la portada\", \"cover\", \"miniatura del reel\", \"elige otro fotograma\", o con /portada. Solo genera la imagen; no toca el vídeo. No es para miniaturas 16:9 de YouTube."
---

# Portada de reel 9:16

Se entrega **solo la imagen**: PNG 1080×1920. El reel no se toca.

Vale con cualquier vídeo, aunque no haya reel ni proyecto: si no hay, crea
`proyectos/<video>/` con el nombre del fichero y guarda ahí la portada. Si el
vídeo no tiene cara (una animación, una pantalla), el fotograma es el más
claro y representativo: díselo.

## 1. El fotograma

- Siempre de la **toma de cámara original** (o del vídeo base del reel si no
  hay otra), **nunca del reel montado**: lleva subtítulos y gráficos quemados.
- Lo que busca la persona está en `config/proceso.md` § Portadas. Por
  defecto: **buena cara mirando a cámara**, ojos bien abiertos, sin mano
  delante, sin movimiento; mejor una sonrisa abierta o un gesto expresivo
  que la boca a media palabra.
- Búsqueda en tres pasadas:

```bash
H="$RAIZ/herramientas"
$H/py $H/hoja.py <toma> trabajo/portada-hoja.jpg 0 todo 1          # toda la toma a 1 fps
$H/py $H/hoja.py <toma> trabajo/portada-fino.jpg 112 4 5           # desde 112 s, 4 s, a 5 fps
$H/py $H/fotograma.py <toma> 113.4 trabajo/cara.jpg 1080 1920      # el candidato, a tamaño real
```

  **Los ojos no se ven en las miniaturas**: antes de elegir, mira el candidato
  a tamaño real (o recórtale la cara) y comprueba que no guiña ni entrecierra.
- Si pide «otro fotograma», ofrece el siguiente mejor y di cuál queda de reserva.
- Si la cara no queda centrada en el 9:16, pasa `cx` (centro de la cara en px
  de la imagen escalada) a `fotograma.py` / `portada.py`.

## 2. El título

**No se copia el hook del vídeo.** La portada dice **de qué va el vídeo / qué
se aprende**, más descriptivo y más grande:

| Hook del vídeo (NO) | Título de portada (SÍ) |
|---|---|
| Esto ya se mueve | Anima tu logo / **en 5 minutos** |
| Nadie te lo cuenta | Cómo cobrar más / **sin perder clientes** |

Dos partes: una línea pequeña de contexto y **la clave** grande (la
herramienta o el resultado). La clave puede ir en dos líneas separadas con `|`.
La plantilla encoge el cuerpo solo si una línea pasa de 960 px.

## 3. El recorte 3:4

El perfil de Instagram enseña la portada recortada a 3:4 (y 240–1680 de 1920).
**Título y cara deben caer dentro.** El título empieza en `top: 280px`; la
franja de arriba queda bajo el velo, y es lo esperado.

## 4. Generar y comprobar

```bash
"$RAIZ/herramientas/py" "$RAIZ/.claude/skills/portada-reel/scripts/portada.py" <toma> <segundo> "<línea pequeña>" "<clave|segunda línea>" \
    proyectos/<video>/reels/<reel>/portada.png [cx] [--logo] [--foto <jpg 1080x1920>]
```

(`--logo` añade el logo; `--foto <jpg 1080x1920>` usa un fotograma ya
preparado en vez de sacarlo de la toma.) Genera también `portada-control-3x4.jpg` con el
recorte 3:4 en rojo. **Míralo antes de entregar**: título dentro, cara dentro
y sin tapar, letras legibles a tamaño móvil.

## 5. Entregar

Al responder: qué reel, qué fotograma (toma + segundo), qué título, la ruta,
y el fotograma de reserva. Lo que diga de cómo le gustan las portadas, a
`config/proceso.md` § Portadas.
