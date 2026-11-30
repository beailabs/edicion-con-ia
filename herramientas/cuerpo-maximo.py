#!/usr/bin/env python3
"""Cuanto cuerpo de letra entra de verdad en un ancho dado.

    herramientas/py herramientas/cuerpo-maximo.py --fuente Archivo-900 --ancho 900 "Primera línea del hook" "la clave"
    herramientas/py herramientas/cuerpo-maximo.py --fuente Archivo-700 --ancho 741 --tracking 0.14 --caja 120 "EVENTO"

Existe porque el punto 6 de REELS.md dice que las cotas de altura de mayuscula
que pide un brief **casi nunca caben**, y que hay que ajustar al maximo que
entre y **reportar la cifra real**. Sin medir antes se acaba prometiendo un
1/16 del alto y entregando un 1/31 sin decirlo.

Mide sobre los .woff2 del propio proyecto sumando anchos de avance. **Es una
estimacion, no la cifra final**: el navegador aplica kerning y decide el ajuste
sobre el ancho sin tracking, asi que el resultado real cae entre los dos limites
que imprime el script. Sirve para decidir un tamano y para saber si una cota
pedida es imposible.

La cifra que se reporta se mide **sobre el render**, contando filas de
pixeles de una mayuscula en un snapshot:

    ffmpeg -v error -y -ss <t> -i renders/<x>-post.mp4 -frames:v 1 /tmp/f.png
    # y contar las filas con tinta oscura en la franja de esa letra

  --tracking   letter-spacing en em (el de los rotulos del canal es -0.02)
  --caja       alto de la caja en px, si el texto va dentro de una
  --apoyo      alto que se lleva una linea de apoyo dentro de esa caja

Necesita fontTools: herramientas/py (lo instala setup.sh)
"""
import argparse, pathlib, sys

CAP_DEFECTO = 0.7             # si la fuente no trae sCapHeight en su OS/2
ALTO_REEL = 1920


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("textos", nargs="+")
    ap.add_argument("--fuente", default="Archivo-900",
                    help="nombre del .woff2 sin extension, en assets/fonts/")
    ap.add_argument("--fonts", default="assets/fonts", help="carpeta de fuentes del proyecto")
    ap.add_argument("--ancho", type=float, required=True, help="ancho util en px")
    ap.add_argument("--tracking", type=float, default=0.0, help="letter-spacing en em")
    ap.add_argument("--caja", type=float, default=0, help="alto de la caja contenedora en px")
    ap.add_argument("--apoyo", type=float, default=0, help="px que se lleva la linea de apoyo")
    ap.add_argument("--interlinea", type=float, default=1.15)
    a = ap.parse_args()

    try:
        from fontTools.ttLib import TTFont
    except ImportError:
        sys.exit("falta fontTools. Usa herramientas/py")

    ruta = pathlib.Path(a.fonts) / f"{a.fuente}.woff2"
    if not ruta.exists():
        sys.exit(f"no encuentro {ruta}. Pasa --fonts con la carpeta del proyecto.")
    f = TTFont(ruta)
    upm, hm, cm = f["head"].unitsPerEm, f["hmtx"], f.getBestCmap()
    cap = getattr(f["OS/2"], "sCapHeight", None)
    cap = cap / upm if cap else CAP_DEFECTO

    def em(t, tracking):
        ancho = sum(hm[cm[ord(c)]][0] for c in t if ord(c) in cm) / upm
        return ancho + tracking * len(t)

    print(f"fuente {a.fuente} · ancho util {a.ancho:.0f} px · tracking {a.tracking} em")
    con_t, sin_t = None, None
    for t in a.textos:
        wc, ws = em(t, a.tracking), em(t, 0.0)
        cc, cs = a.ancho / wc, a.ancho / ws
        con_t = cc if con_t is None else min(con_t, cc)
        sin_t = cs if sin_t is None else min(sin_t, cs)
        print(f"  {ws:6.2f} em sin tracking · {wc:6.2f} em con tracking   \"{t}\"")

    if abs(a.tracking) > 1e-9:
        print(f"\nlimite por ANCHO: entre {min(con_t, sin_t):.0f} y {max(con_t, sin_t):.0f} px.")
        print("  El ayudante `ajusta()` del reel mide SIN tracking y luego el CSS lo")
        print("  aplica, asi que el cuerpo real cae dentro de esa horquilla.")
    else:
        print(f"\nlimite por ANCHO: {sin_t:.0f} px (lo marca la linea mas larga)")
    por_ancho = min(con_t, sin_t)
    limite = por_ancho
    if a.caja:
        hueco = a.caja - a.apoyo
        por_alto = hueco / a.interlinea
        print(f"limite por ALTO:  {por_alto:.0f} px "
              f"(caja {a.caja:.0f} - apoyo {a.apoyo:.0f}, interlinea {a.interlinea})")
        limite = min(limite, por_alto)

    cuerpo = int(limite)
    altura = cuerpo * cap
    print(f"\n-> cuerpo maximo (estimacion prudente): {cuerpo} px")
    print(f"   altura de mayuscula ~{altura:.0f} px = ~1/{ALTO_REEL/altura:.0f} del alto del reel")
    print("   Si un brief pide una cota bastante mayor que esta, no cabe: dilo con el")
    print("   numero. La cifra que se reporta se mide despues sobre el render.")


if __name__ == "__main__":
    main()
