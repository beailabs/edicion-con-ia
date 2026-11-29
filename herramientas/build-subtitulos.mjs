#!/usr/bin/env node
// Agrupa transcript.json (palabra a palabra) en cues de subtitulo y escribe
// subtitulos.json + subtitulos.html (markup estatico para index.html).
//
// Reglas del brief: max 4 palabras por linea, max 2 lineas, sin emojis,
// sin resaltados, sin animacion palabra a palabra.
//
// Estrategia: trocear primero por puntuacion (sintagmas), empaquetar sintagmas
// enteros en cues, y partir la linea por el mejor punto -- no por la mitad.

import { readFileSync, writeFileSync, existsSync } from "node:fs";
import { pathToFileURL } from "node:url";

// Correcciones propias del reel, en ./correcciones.js del directorio actual.
// Formato de cada entrada:  [tiempo | null, de, a]
//   de = "palabra"            -> una sola palabra
//   de = ["pal1","pal2",...]  -> un tramo de palabras consecutivas
//   a  = "texto"              -> las reemplaza a todas por una (fusion)
//   a  = ["t1","t2",...]      -> reemplazo uno a uno
//   a  = ""                   -> borra la palabra
//   un valor con espacios se parte en varias repartiendo el tramo de tiempo
// El tiempo es opcional: si es null, casa en cualquier punto del video.
let ARREGLOS = [];
if (existsSync("correcciones.js")) {
  ({ ARREGLOS } = await import(pathToFileURL(process.cwd() + "/correcciones.js").href));
}

const MAX_PALABRAS_LINEA = 4;
const MAX_LINEAS = 2;
const MAX_CUE = MAX_PALABRAS_LINEA * MAX_LINEAS;
const HUECO_MAX = 0.5; // hueco al siguiente cue que se cierra para no parpadear
// Duracion del reel: se lee del data-duration de su index.html, para que el
// script sirva para cualquiera sin tocarlo.
const FIN_VIDEO = (() => {
  const m = readFileSync("index.html", "utf8").match(/data-duration="([0-9.]+)"/);
  if (!m) throw new Error("no encuentro data-duration en index.html");
  return Number(m[1]);
})();

// Palabras que no deben quedarse solas al final de una linea.
const ATADAS = new Set([
  "el","la","los","las","un","una","unos","unas","de","del","al","a","en","con",
  "por","para","que","y","o","su","sus","lo","es","se","no","ya","mi","tu",
]);

const datos = JSON.parse(readFileSync("transcript.json", "utf8"));

// 1. Normalizar y arreglar artefactos claros de Whisper.
const crudas = datos.words
  .map((w) => ({ ...w, word: w.word.trim(), end: Math.min(w.end, FIN_VIDEO) }))
  .filter((w) => w.word && w.start < FIN_VIDEO);
const norm = (p) => p.replace(/[.,:;¿?¡!]+$/, "").toLowerCase();
for (let i = 0; i < crudas.length; i++) {
  for (const [t, de, a] of ARREGLOS) {
    const tramo = Array.isArray(de) ? de : [de];
    if (i + tramo.length > crudas.length) continue;
    if (t !== null && t !== undefined && Math.abs(crudas[i].start - t) >= 0.16) continue;
    const casa = tramo.every((d, k) => norm(crudas[i + k].word) === norm(d));
    if (!casa) continue;
    const ini = crudas[i].start, fin = crudas[i + tramo.length - 1].end;
    const destino = Array.isArray(a) ? a : [a];
    if (!Array.isArray(a) && tramo.length > 1) {
      // fusion: varias palabras en una
      crudas.splice(i, tramo.length, { word: a, start: ini, end: fin });
    } else {
      destino.forEach((nuevo, k) => { crudas[i + k].word = nuevo; });
    }
    break;
  }
}
// un reemplazo a "" borra la palabra; uno con espacios la parte en varias,
// repartiendo su tramo de tiempo, para no romper el limite de palabras por linea.
for (let i = crudas.length - 1; i >= 0; i--) {
  const c = crudas[i];
  if (!c.word) { crudas.splice(i, 1); continue; }
  if (c.word.includes(" ")) {
    const partes = c.word.split(/\s+/);
    const paso = (c.end - c.start) / partes.length;
    crudas.splice(i, 1, ...partes.map((p, k) => ({
      word: p, start: c.start + k * paso, end: c.start + (k + 1) * paso,
    })));
  }
}
const palabras = [];
for (let i = 0; i < crudas.length; i++) {
  const w = crudas[i];
  palabras.push(w);
}

// 2. Trocear en sintagmas por puntuacion.
const FUERTE = /[.?!…]$/;
const SUAVE = /[,;:]$/;
const sintagmas = [];
let actual = [];
for (const w of palabras) {
  actual.push(w);
  if (FUERTE.test(w.word) || SUAVE.test(w.word)) {
    sintagmas.push({ ws: actual, fin: FUERTE.test(w.word) ? "fuerte" : "suave" });
    actual = [];
  }
}
if (actual.length) sintagmas.push({ ws: actual, fin: "fuerte" });

// 3. Partir los sintagmas largos en trozos de <= MAX_CUE, lo mas parejos posible.
const trozos = [];
for (const s of sintagmas) {
  const n = s.ws.length;
  if (n <= MAX_CUE) { trozos.push({ ws: s.ws, fin: s.fin }); continue; }
  const partes = Math.ceil(n / MAX_CUE);
  const tam = Math.ceil(n / partes);
  for (let i = 0; i < n; i += tam) {
    const ws = s.ws.slice(i, i + tam);
    trozos.push({ ws, fin: i + tam >= n ? s.fin : "corte" });
  }
}

// 4. Empaquetar trozos contiguos en cues, sin pasar de MAX_CUE y sin unir
//    a traves de una pausa larga ni de un final de frase fuerte.
const cues = [];
for (const t of trozos) {
  const ult = cues.at(-1);
  const hueco = ult ? t.ws[0].start - ult.ws.at(-1).end : Infinity;
  if (ult && ult.fin !== "fuerte" && ult.ws.length + t.ws.length <= MAX_CUE && hueco < 0.35) {
    ult.ws.push(...t.ws);
    ult.fin = t.fin;
  } else {
    cues.push({ ws: [...t.ws], fin: t.fin });
  }
}

// 5. Repartir en 2 lineas: se elige el corte que mas equilibra en caracteres,
//    penalizando dejar una palabra atada (articulo/preposicion) al final de linea.
function repartir(ws) {
  const txt = ws.map((w) => w.word);
  if (txt.length <= MAX_PALABRAS_LINEA) return [txt.join(" ")];
  let mejor = null;
  const min = Math.max(1, txt.length - MAX_PALABRAS_LINEA);
  const max = Math.min(MAX_PALABRAS_LINEA, txt.length - 1);
  for (let k = min; k <= max; k++) {
    const a = txt.slice(0, k).join(" ");
    const b = txt.slice(k).join(" ");
    let coste = Math.abs(a.length - b.length);
    const previa = txt[k - 1].replace(/[.,;:?!…]$/, "").toLowerCase();
    if (ATADAS.has(previa)) coste += 14;            // no dejar "de" / "que" colgando
    if (SUAVE.test(txt[k - 1])) coste -= 8;          // cortar tras coma sienta bien
    if (!mejor || coste < mejor.coste) mejor = { coste, lineas: [a, b] };
  }
  return mejor.lineas;
}

// 6. Tiempos: sin solapes, cerrando huecos cortos.
const salida = cues.map((c, i) => {
  const start = c.ws[0].start;
  let end = c.ws.at(-1).end;
  const limite = cues[i + 1] ? cues[i + 1].ws[0].start : FIN_VIDEO;
  if (limite - end <= HUECO_MAX) end = limite;
  return {
    id: `sub-${String(i + 1).padStart(2, "0")}`,
    start: Number(start.toFixed(3)),
    duration: Number(Math.min(FIN_VIDEO - start, Math.max(0.25, end - start)).toFixed(3)),
    lineas: repartir(c.ws),
  };
});
salida[0].duration = Number((salida[0].duration + salida[0].start).toFixed(3));
salida[0].start = 0;

writeFileSync("subtitulos.json", JSON.stringify(salida, null, 1));

const esc = (s) => s.replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;");
writeFileSync(
  "subtitulos.html",
  salida
    .map(
      (c) =>
        `      <div class="clip sub" id="${c.id}" data-start="${c.start}" data-duration="${c.duration}" data-track-index="4" data-layout-allow-caption-zone>\n` +
        `        <div class="sub-caja">` +
        c.lineas.map((l) => `<span class="sub-linea">${esc(l)}</span>`).join("") +
        `</div>\n      </div>`,
    )
    .join("\n") + "\n",
);

const lineas = salida.flatMap((c) => c.lineas);
const maxPal = Math.max(...lineas.map((l) => l.split(/\s+/).length));
const larga = lineas.reduce((a, b) => (b.length > a.length ? b : a));
console.log(`${salida.length} cues · ${lineas.length} lineas · max ${maxPal} palabras/linea`);
console.log(`linea mas larga (${larga.length} car): "${larga}"`);
console.log(`cobertura ${salida[0].start}s -> ${(salida.at(-1).start + salida.at(-1).duration).toFixed(3)}s`);
const mal = salida.filter((c, i) => salida[i + 1] && c.start + c.duration > salida[i + 1].start + 1e-6);
console.log(mal.length ? `SOLAPES: ${mal.map((c) => c.id).join(", ")}` : "sin solapes ✓");
const exceso = salida.filter((c) => c.lineas.length > MAX_LINEAS || c.lineas.some((l) => l.split(/\s+/).length > MAX_PALABRAS_LINEA));
console.log(exceso.length ? `FUERA DE REGLA: ${exceso.map((c) => c.id).join(", ")}` : "todas dentro de 4 palabras x 2 lineas ✓");
