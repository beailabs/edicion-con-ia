# Hooks de reels (9:16)

Tres estilos de gancho para los primeros segundos. Los colores salen de
`marca/tokens.css`; el CSS está en `hooks.css` y la plantilla del reel ya lo
lleva dentro (el lint de HyperFrames exige los estilos en el propio proyecto).
Cuál es tu estilo por defecto lo decides en el onboarding (`config/proceso.md`).

| | Cuándo |
|---|---|
| **A** · Editorial sin caja | Por defecto, con la persona a cámara: velo que baja desde arriba, línea pequeña y la clave grande con trazo de rotulador |
| **B** · Tarjeta clara | Respaldo: si la A no se lee (el hook cae encima de un gráfico, un plano partido o un fondo recargado) |
| **C** · Rotulador | Más energía, estilo nativo de TikTok/Reels |

Siempre dos líneas: arriba la frase de entrada (pequeña) y abajo **la clave**
(grande): la palabra o el sintagma que engancha. El cuerpo se ajusta solo con
`ajusta()` de la plantilla para que ninguna línea se salga.

## A
```html
<div class="clip capa" id="e1" data-start="0.0" data-duration="4.0" data-track-index="3">
  <div class="velo" id="e1-velo"></div>
  <div class="hookA"><span class="a1" id="e1-0">La frase de entrada</span><span class="a2" id="e1-1"><span class="mk" id="e1-mk">la clave</span></span></div>
</div>
```
```js
tl.fromTo("#e1-velo", {opacity:0}, {opacity:1,duration:.3,ease:"power2.out"}, 0);
tl.fromTo("#e1-0", {opacity:0,y:18}, {opacity:1,y:0,duration:.32,ease:"expo.out"}, 0.04);
tl.fromTo("#e1-1", {opacity:0,y:26}, {opacity:1,y:0,duration:.36,ease:"expo.out"}, 0.14);
tl.fromTo("#e1-mk", {backgroundSize:"0% 34%"}, {backgroundSize:"100% 34%",duration:.42,ease:"power3.inOut"}, 0.34); // el trazo se dibuja
tl.fromTo("#e1 .hookA, #e1-velo", {opacity:1}, {opacity:0,duration:.25,ease:"power2.in",immediateRender:false}, 4.0 - 0.25);
```

## B
El mismo marcado y la misma animación que la A, cambiando dos clases:
`<div class="velo no" id="e1-velo">` y `<div class="hookA hookB">`. La tarjeta
y su texto aparecen juntos: nunca una tarjeta vacía esperando.

## C
```html
<div class="clip capa" id="e1" data-start="0.0" data-duration="4.0" data-track-index="3">
  <div class="hookC"><span class="c1" id="e1-0">¿La pregunta</span><span class="c2" id="e1-1"><span>que engancha?</span></span></div>
</div>
```
```js
tl.fromTo("#e1-0", {opacity:0,y:18}, {opacity:1,y:0,duration:.32,ease:"expo.out"}, 0.04);
tl.fromTo("#e1-1", {opacity:0,scale:.6,rotation:-8}, {opacity:1,scale:1,rotation:-2.5,duration:.4,ease:"back.out(2)"}, 0.16);
tl.fromTo("#e1 .hookC", {opacity:1}, {opacity:0,duration:.25,ease:"power2.in",immediateRender:false}, 4.0 - 0.25);
```
