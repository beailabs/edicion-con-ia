# Vídeo largo 16:9 — criterio

Qué se dibuja, dónde y cuándo sobre un vídeo hablado horizontal. Son los
valores **por defecto**; lo que diga la persona (en `config/proceso.md` o en
«Reglas aprendidas» abajo) manda. La marca está en `marca/MARCA.md`; lo
técnico, en `GENERAL.md`.

## 1. Qué se entrega

- **Compuesto** 1080p (o 4K) terminado, o **capa** con alfa (ProRes 4444) para
  montarla en su editor. Lo fija `entrega_16x9`; si no, se pregunta por bloque.
- Música y efectos según `config/proceso.md` (`mezclar-audio.py`).

## 2. Medir antes de dibujar

| Qué | Para qué |
|---|---|
| Cámara o pantalla, clip a clip | dónde puede ir una tarjeta y dónde una marca |
| Dónde cae la cara | la columna libre para las tarjetas |
| Las manos | que la tarjeta no se dibuje encima de un gesto |
| La mirada | la regla de la mirada (§ 3) |
| Tramos quietos en sus grabaciones | las marcas solo van en lo quieto |
| Webcam incrustada en sus grabaciones | nada encima |

Si un brief dice "estoy a la izquierda" o da segundos "exactos", se mide igual:
los briefs se equivocan. Se anota `brief: X` en `datos.js`.

**Geometría por defecto** (si la persona está centrada): tarjetas en la
columna derecha, x 1340–1860, y < 640 (abajo suelen ir las manos). Píldora de
sección arriba a la izquierda. Texto suelto sobre la pared no se lee: **todo
sobre tarjeta**.

## 3. La regla de la mirada

**Cuando no mira a cámara (lee un prompt, un texto, mira el portátil), va
pantalla completa** con lo que lee. Es su señal.
- Con el **texto exacto** (que lo pegue ella), nunca de oído.
- Entra y sale **en seco** sobre sus cortes.
- Un plano corto a cámara dentro del tramo (1–4 s) mantiene la pantalla; uno
  largo (> 9 s) corta a ella con tarjeta y vuelve.
- Si no lo lee entero, no va a pantalla completa: solo lo que nombra.

## 4. Qué va encima y qué no

**Menos es más.** Una tarjeta en cada plano satura.
- **Cámara limpia** por defecto en precios, planes, frases de contexto y
  mientras hace una pregunta al espectador.
- **Tarjeta lateral** solo donde explica algo que la voz no transmite: un
  antes/después, una estructura, lo que queda fuera. **Esquemas, no texto**
  (`ESQUEMAS.md`).
- **Término técnico**: caja del término + una línea corta de qué es.
- **Pantalla completa** para un titular, una cita, un prompt (fondo vivo de
  marca: retícula y luces que derivan; logo siempre).
- **Comparativas**: una tarjeta en cada esquina, visibles a la vez.
- **Resumen final**: tarjeta que crece punto a punto.
- Si **cuenta con los dedos**, cada pieza cae en su dedo; si hace un gesto, el
  gráfico va sobre el gesto.
- **Sacar los rótulos en cuanto cambia de tema**, en seco.
- **Nunca una tarjeta vacía esperando** su contenido.

## 5. Estilo de motion graphics

La marca es la base, no una plantilla: piezas con movimiento y personalidad.
- Entradas con profundidad (tarjeta que gira desde `rotateY 55°`, fichas que
  caen girando), salidas rápidas (0,25–0,35 s).
- **Objetos ilustrados** que se transforman, no listas de texto: una maqueta
  de app, una lupa que recorre, una balanza que se inclina, un contador que rueda.
- **Un objeto como hilo del bloque**: que vuelva en varios momentos y se
  cuenten entre sí, mejor que cinco tarjetas sueltas.
- Trazos que se dibujan, sellos que caen con sacudida, lo descartado se apaga.
- 2–3 momentos fuertes por bloque, y el resto limpio.
- **Efectos de sonido** en cada golpe (whoosh en entradas, pop en piezas,
  clic, sello, campana), −12 a −20 dB, cayendo en el fotograma del golpe.
- Las pulsaciones y clics se clavan al **evento de pantalla**, medido a 1/30 s,
  no a la palabra.

## 6. Sobre sus grabaciones de pantalla

- Marcas en `--marca-pantalla`, solo en tramos quietos; se ocultan antes de un scroll.
- No ampliar la grabación con una lupa: si algo debe verse grande, zoom de
  pantalla entera suave (~1,3–1,8×) o el PNG original.
- Una web que enseña va **en movimiento**, nunca congelada.
- Coordenadas medidas sobre recortes a resolución completa; comprobar con snapshot.
- Su webcam incrustada no se tapa.

## 7. Pantallas completas

- Logo siempre, desde el primer fotograma (en las piezas a pantalla completa;
  sobre su cámara, según `MARCA.md`).
- Imágenes ≥ 3–4 s en pantalla; entre dos gráficos, fundido de 0,4 s.
- **Ningún fotograma suelto** de la grabación entre una imagen y su cara: se
  ve en la hoja de cortes.

## 8. Recursos que aporta la persona

Para webs reales, capturas o un vídeo de pantalla suyo. Para ilustrar, vídeos
generados con IA con los prompts que le pases (y en silencio: su audio no se usa).

## Reglas aprendidas

<!-- Claude añade aquí lo que la persona pida, con fecha y vídeo: "AAAA-MM-DD (vídeo): regla". -->
