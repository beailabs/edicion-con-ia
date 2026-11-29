/*
 * Tiempos del bloque. Es lo ÚNICO que se toca para retimar.
 * Un tiempo por línea, con el comentario de la palabra sobre la que cae
 * (sale de palabras.json). Si un tiempo viene de un brief y no de la voz,
 * anótalo: "brief: X".
 * INICIOS: primer fotograma de cada clip (cortes.txt de unir-clips.sh).
 * K(n): instante del corte n, para que un gráfico entre o salga "en su corte".
 */
window.DATOS = {
  DURACION: 20.0,           // = data-duration de index.html (fotogramas / 30)
  INICIOS: [0, 300],        // cortes.txt
  T: {
    tarjeta: 1.2,           // "tres"   — entra la tarjeta lateral
    pieza1: 1.8,            // "uno"
    pieza2: 2.6,            // "dos"
    pieza3: 3.4,            // "tres"
    tarjetaSale: 6.0,       // cambia de tema: sale en seco
    termino: 7.0,           // nombra el término
    terminoSale: 10.5,
    completa: 10.0,         // K(2): corte a pantalla completa
    completaSale: 15.0,
    marca: 16.0,            // marca sobre su grabación (tramo quieto)
    marcaSale: 19.0
  }
};
window.DATOS.K = function (n) { return window.DATOS.INICIOS[n - 1] / 30 - 0.005; };
