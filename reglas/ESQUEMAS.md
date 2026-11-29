# Esquemas: cómo se dibujan y cuáles han funcionado

Léelo cuando toque decidir **qué dibujar** en un tramo, o al escribir el SVG.

- [El patrón técnico](#el-patrón-técnico)
- [Cómo se decide qué dibujar](#cómo-se-decide-qué-dibujar)
- [Vocabulario visual](#vocabulario-visual)
- [Patrones que funcionan](#patrones-que-funcionan)
- [Errores que ya se han cometido](#errores-que-ya-se-han-cometido)

---

## El patrón técnico

Un esquema es **un solo `<svg>` con un `viewBox`**, colocado en absoluto sobre
la imagen, dentro de un `.clip` con sus `data-start` / `data-duration`. Cada
pieza que entra por separado va en un `<g id="...">`, y el timeline las enciende
con `fromTo(opacidad + y)`.

```html
<div class="clip" id="c-loquesea" data-start="13.9" data-duration="3.27" data-track-index="2">
  <svg id="esq-loquesea" class="esq" viewBox="0 0 900 300" fill="none">
    <g id="lq-uno">…</g>
    <g id="lq-dos">…</g>
  </svg>
</div>
```

```css
.esq { position: absolute; left: 60px; width: 960px; }
#esq-loquesea { top: 112px; height: 320px; }
```

```js
tl.fromTo("#lq-uno", DE, ENT, 14.02);   // sobre su palabra
tl.fromTo("#lq-dos", DE, ENT, 15.30);
```

Tres cosas que importan y no son obvias:

- **Sin caja de fondo.** El esquema va suelto sobre la imagen. Así no existe
  ningún recuadro que pueda quedarse vacío esperando a que entre la siguiente
  pieza, que es lo que prohíbe el punto 4 de `REELS.md`. Las formas llevan
  relleno blanco y trazo oscuro, que ya despega sobre casi cualquier fondo.
- **Solo se anima opacidad y transform.** El lint rechaza animar `height`,
  `marginTop` o cualquier propiedad de layout (`gsap_non_transform_motion`):
  se redondean a píxel entero y tiemblan bajo el capturador por fotogramas.
- **El `viewBox` se escala al `width` del CSS.** Piensa el dibujo en
  coordenadas cómodas (900 de ancho) y deja que el CSS lo estire.

### Comprobar que cabe

El ancho del `viewBox` es el límite duro: **cualquier cosa que se salga aparece
cortada, y el check no lo detecta.** Un aro de `r=66` centrado en `cx=870`
dentro de un `viewBox` de 900 se ve partido por la mitad. Repasa a mano que
`cx + r`, `x + width` y los extremos de cada `path` caen dentro.

Abajo manda la línea de subtítulos, **y=1337**, no el 78 % ni ninguna otra
cota: es donde empiezan y no se mueven. Arriba manda la línea del pelo, que
`medir-metraje.py` calcula.

---

## Cómo se decide qué dibujar

La pregunta no es "¿qué pongo aquí?" sino **"¿qué sé yo mirando el dibujo que no
sabría solo oyendo la voz?"**. Si la respuesta es "nada", el tramo va en cámara
limpia — es una opción legítima y da ritmo.

Lo que sí da un buen esquema:

- **Una estructura**: qué contiene a qué, qué va antes de qué.
- **Un contraste**: lo que era y lo que es, lo que sí y lo que no.
- **Una ausencia**: lo que falta, lo que no se ve, lo que queda fuera. Esto es
  lo que mejor funciona y lo que peor hace la voz sola.

---

## Vocabulario visual

Consistente entre piezas, para que se lean sin aprender nada nuevo cada vez.

| Idea | Cómo se dibuja |
|---|---|
| Algo que sí | Círculo lleno `--acento-2` con un visto blanco |
| Algo que no | Aspa `--no`, trazo 7, extremos redondeados |
| Un dato neutro | Punto lleno `--acento-2`, r≈6 |
| Esto ya no pasa | Tachón `--no` de trazo 9-10 cruzando **el grupo entero** |
| Esto no se ve / no se sabe | Trazo discontinuo `--texto-suave` al 50-62 %, `stroke-dasharray` |
| Falta algo | El hueco de la insignia, en discontinuo, sin nada dentro |
| Dentro de / los límites de | Recuadro discontinuo `--acento` que encierra unas piezas y deja otras fuera |
| Un contenido cualquiera | Rejilla de cuadrados `--texto-suave` al 40 %: se lee como "una foto", "un contenido" |
| Una app o ventana | Rect redondeado, barra superior con tres puntos |
| Un chat | Rect redondeado con dos burbujas, una clara y una `--acento-2` |
| Un flujo | Línea `--acento` de trazo 5 con punta de flecha simple |

Los guiones: **`stroke-dasharray` corto sobre radio grande se lee como un
engranaje**, no como un discontinuo. En un círculo de r≈46, usa `24 17`, no
`13 11`.

---

## Patrones que funcionan

### Dentro / fuera
Un recuadro discontinuo (`--acento`) es "la app", "el sistema", "lo que controlas".
Dentro, las piezas que pasan ahí; fuera, lo que queda excluido, apagado o tachado.
El recuadro entra **el último**, sobre la palabra que lo nombra, y reencuadra
todo lo anterior. **Lo que queda fuera es la mitad del mensaje.**

### Lo que se ve y lo que no
Varios orígenes en discontinuo y apagados convergen, por flechas rotas, en un
bloque sólido. Sin interrogantes ni texto: el contraste continuo/discontinuo
dice "esto se ve, esto no".

### El mismo gesto del revés
Dos filas con **la misma composición** (un objeto y, a su derecha, una marca);
en una la fila está tachada, en la otra no. Que la composición se repita es lo
que hace legible que es el mismo gesto invertido. Si las filas no riman, no se entiende.

### Iguales salvo un detalle
Dos objetos idénticos; la única diferencia es una insignia: llena en uno, hueca
y discontinua en el otro, y luego un aro `--no` alrededor del hueco. Dice "no
es lo que enseña, es lo que le falta".

### La cadena que se apaga (pantalla completa)
Varias tarjetas apiladas y conectadas, **visibles y sanas desde el primer
fotograma**: hay que poder leer la cadena entera antes de que caiga nada. Luego
cada eslabón se apaga sobre su palabra (tarjeta al 20 %, su flecha con ella).
Al final, una tarjeta fuera del eje, en el acento, es lo único encendido.

## Errores que ya se han cometido

- **Tabla de dos columnas `elemento | etiqueta`.** Solo
  vale cuando la izquierda es un elemento literal que se está nombrando
  (`{ }` → Llaves). Si no, se lee como un glosario.
- **Dos filas que no riman.** La primera versión del esquema de la vuelta tenía
  las filas descuadradas y la lupa suelta a un lado; no se entendía que eran el
  mismo gesto invertido.
- **Algo que se sale del `viewBox`.** El aro rojo cortado por el borde. Repasa
  `cx + r` y `x + width`.
- **Discontinuo con guiones demasiado cortos**, que se lee como un engranaje.
- **Esquema demasiado pequeño.** Si ocupa un tercio del ancho útil, a tamaño
  teléfono no se lee. Usa los 960 px.
