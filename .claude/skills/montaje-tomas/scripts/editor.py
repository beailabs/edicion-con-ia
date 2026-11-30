#!/usr/bin/env python3
"""Editor local de selección de tomas: ver los trozos de cada bloque, quedarse
con unas tomas y borrar otras, cambiar el plano (cara / cuadradito / pantalla),
recortar, cortar, previsualizar y renderizar.

    "$RAIZ/herramientas/py" editor.py proyectos/<video> [puerto] [--sin-abrir]
    → abre http://localhost:8765

Cada bloque sale de trabajo/edl-<bloque>.json (los nombres de bloque empiezan
por "b": edl-b01.json, edl-b02-intro.json…), con los trozos que calcula
montar.trozos() (sin silencios y con el plano automático). Lo que cambias en el
editor se guarda en trabajo/ediciones/<bloque>.json y manda sobre el cálculo.
"Renderizar" monta esa lista exacta con montar.py, la verifica y deja el mp4 en
proyectos/<video>/editados/. Todo en local: nada sale de tu ordenador.
"""
import glob, json, os, re, shutil, subprocess, sys, threading, webbrowser
from http.server import ThreadingHTTPServer, BaseHTTPRequestHandler
from urllib.parse import urlparse, parse_qs, unquote

ARGS = [a for a in sys.argv[1:] if not a.startswith("--")]
V = os.path.abspath(os.path.expanduser(ARGS[0] if ARGS else "."))
PUERTO = int(ARGS[1]) if len(ARGS) > 1 else 8765
TRABAJO = os.path.join(V, "trabajo")
AQUI = os.path.dirname(os.path.abspath(__file__))
os.chdir(TRABAJO)
sys.path.insert(0, AQUI)
import montar  # noqa: E402  (lee palabras/ y audio/ de la carpeta actual)

PY = sys.executable
ED = os.path.join(TRABAJO, "ediciones"); os.makedirs(ED, exist_ok=True)
MINI = os.path.join(TRABAJO, "miniaturas"); os.makedirs(MINI, exist_ok=True)
PROXY = os.path.join(TRABAJO, "proxies"); os.makedirs(PROXY, exist_ok=True)
PROXIES = {"hechos": 0, "total": 0}
RENDERS = {}   # bloque -> {"estado", "log", "total"}


def edl(bloque):
    return json.load(open(os.path.join(TRABAJO, f"edl-{bloque}.json")))


def bloques():
    return sorted(os.path.basename(p)[4:-5] for p in glob.glob(os.path.join(TRABAJO, "edl-b*.json")))


def carpeta(e):
    return os.path.expanduser(e["carpeta"])


def palabras(fuente):
    p = os.path.join(TRABAJO, "palabras", fuente + ".fw.json")
    return json.load(open(p)) if os.path.exists(p) else []


def calcular(bloque):
    """Trozos con las reglas de montar.py (lo mismo que se renderizaría)."""
    e = edl(bloque); montar.PEL = carpeta(e)
    out, ultimo = [], None
    for corte in e["cortes"]:
        fuente, a, b, plano = corte[:4]
        f = e["fuentes"][fuente]
        lista = ([(a, b, plano)] if "entero" in corte[4:]
                 else montar.trozos(fuente, a, b, plano, solo_audio="audio" in corte[4:]))
        for s, en, pl in lista:
            # solo si de verdad se pisan: si un trozo se movió de sitio a propósito
            # (un coste dicho más tarde), lo que viene detrás NO se descarta
            if ultimo and ultimo[0] == fuente and ultimo[2] <= s < ultimo[1]:
                s = ultimo[1]
                if en - s < 1 / 30:
                    continue
            ultimo = (fuente, en, s)
            if pl in ("cara", "pip") and (f.get("cam") is None or s - f["d"] < 0):
                pl = "pantalla"
            out.append(dict(fuente=fuente, s=round(s, 3), e=round(en, 3), plano=pl, borrado=False,
                            entero="entero" in corte[4:]))
    return out


def trozos(bloque):
    p = os.path.join(ED, bloque + ".json")
    if os.path.exists(p):
        return json.load(open(p))["trozos"], True
    return calcular(bloque), False


def con_texto(lista):
    cache = {}
    for t in lista:
        W = cache.setdefault(t["fuente"], palabras(t["fuente"]))
        # palabra que cae mayormente dentro del trozo (Whisper corre los bordes)
        t["texto"] = " ".join(w["w"] for w in W if (w["s"] + w["e"]) / 2 > t["s"] - 0.1 and (w["s"] + w["e"]) / 2 < t["e"] + 0.1)
    return lista


def miniatura(bloque, fuente, s, plano):
    e = edl(bloque); f = e["fuentes"][fuente]
    nombre = f"{fuente}_{s:.2f}_{plano}.jpg"
    out = os.path.join(MINI, nombre)
    if not os.path.exists(out):
        t = s + 0.3
        if plano == "cara" and f.get("cam"):
            montar.PEL = carpeta(e); src = montar.sdr(montar.buscar(f["cam"]))
            opc, filtro = montar.entrada_cam(src, 1920, 1080)
            subprocess.run(["ffmpeg", "-v", "error", "-y", *opc, "-ss", f"{max(0, t - f.get('d', 0)):.2f}", "-i", src,
                            "-frames:v", "1", "-vf", filtro + ",scale=320:180", out], capture_output=True)
        else:
            montar.PEL = carpeta(e)
            subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", f"{t:.2f}", "-i", montar.nombre_pantalla(fuente),
                            "-frames:v", "1", "-vf", "scale=320:180", out], capture_output=True)
    return out


def proxy(tipo, nombre):
    return os.path.join(PROXY, f"{tipo}-{nombre}.mp4")


def hacer_proxies():
    """Copias ligeras para la vista previa (saltan rápido: un fotograma clave cada
    0,5 s). Cámara ya en SDR y girada, las dos a 1920x1080. El render usa siempre los originales."""
    trabajos = {}
    for b in bloques():
        e = edl(b)
        for fuente, f in e["fuentes"].items():
            montar.PEL = carpeta(e)
            trabajos[("pantalla", fuente)] = montar.nombre_pantalla(fuente)
            if f.get("cam"):
                trabajos[("cam", f["cam"])] = montar.buscar(f["cam"])
    PROXIES["total"] = len(trabajos)
    # primero las de los bloques más cortos para que el editor vaya ágil cuanto antes
    for (tipo, nombre), src in sorted(trabajos.items(), key=lambda kv: os.path.getsize(kv[1])):
        out = proxy(tipo, nombre)
        if not os.path.exists(out):
            # temporal propio de este proceso: si hay dos editores a la vez (un
            # reinicio a medias), nunca escriben en el mismo fichero
            tmp = f"{out}.{os.getpid()}.tmp.mp4"
            venc = (["-c:v", "h264_videotoolbox", "-b:v", "8M"] if montar.MAC
                    else ["-c:v", "libx264", "-preset", "veryfast", "-crf", "23"])
            if tipo == "pantalla" and not montar.info(src)["hdr"]:
                cmd = ["ffmpeg", "-v", "error", "-y", "-i", src, "-vf", "fps=30,scale=1920:1080",
                       *venc, "-g", "15", "-c:a", "aac", "-b:a", "128k", "-movflags", "+faststart", tmp]
            else:
                if tipo == "cam":
                    src = montar.sdr(src)
                opc, filtro = montar.entrada_cam(src, 1920, 1080)
                cmd = ["ffmpeg", "-v", "error", "-y", *opc, "-i", src, "-vf", filtro + ",fps=30",
                       *(["-an"] if tipo == "cam" else ["-c:a", "aac", "-b:a", "128k"]),
                       *venc, "-g", "15", "-movflags", "+faststart", tmp]
            ok = subprocess.run(cmd, capture_output=True).returncode == 0
            # solo vale si se lee entera sin un error (una copia dañada congela la vista previa)
            if ok and not subprocess.run(["ffmpeg", "-v", "error", "-i", tmp, "-f", "null", "-"],
                                         capture_output=True, text=True).stderr.strip():
                os.replace(tmp, out)
            elif os.path.exists(tmp):
                os.remove(tmp)
        PROXIES["hechos"] += 1


def renderizar(bloque):
    lista, _ = trozos(bloque)
    e = edl(bloque)
    plan = dict(carpeta=e["carpeta"], fuentes=e["fuentes"], uhd=e.get("uhd", montar.AJ.get("uhd", False)),
                cuadradito=e.get("cuadradito", {}),
                trozos=[{k: t[k] for k in ("fuente", "s", "e", "plano", "borrado", "px", "py") if k in t} for t in lista])
    pedl = os.path.join(ED, bloque + ".render.json"); json.dump(plan, open(pedl, "w"), indent=1)
    salida = os.path.join(V, "renders", bloque + ".mp4"); os.makedirs(os.path.dirname(salida), exist_ok=True)
    log = os.path.join(V, "renders", bloque + ".log")
    RENDERS[bloque] = dict(estado="montando", log=log, total=sum(1 for t in lista if not t["borrado"]))
    with open(log, "w") as fh:
        r = subprocess.run([PY, os.path.join(AQUI, "montar.py"), pedl, salida], stdout=fh, stderr=subprocess.STDOUT)
        if r.returncode == 0:
            RENDERS[bloque]["estado"] = "verificando"
            v = subprocess.run([PY, os.path.join(AQUI, "verificar-cortes.py"), salida], stdout=fh, stderr=subprocess.STDOUT)
            fh.write(f"fin {v.returncode}\n")
            dest = os.path.join(V, "editados"); os.makedirs(dest, exist_ok=True)
            shutil.move(salida, os.path.join(dest, bloque + ".mp4"))
            RENDERS[bloque]["estado"] = "listo" if v.returncode == 0 else "listo (revisar avisos)"
            RENDERS[bloque]["destino"] = os.path.join(dest, bloque + ".mp4")
        else:
            fh.write("fin 1\n"); RENDERS[bloque]["estado"] = "error"


def estado_render(bloque):
    r = RENDERS.get(bloque)
    if not r:
        return dict(estado="")
    hechos = 0
    if os.path.exists(r["log"]):
        hechos = len(re.findall(r"^\s*[\d.]+s\s+\S+", open(r["log"]).read(), re.M))
    avisos = []
    if os.path.exists(r["log"]):
        avisos = [l.strip() for l in open(r["log"]) if "CORTE CON VOZ" in l or "blanco: [" in l and "[]" not in l]
    return dict(estado=r["estado"], hechos=hechos, total=r["total"], destino=r.get("destino"), avisos=avisos)


class H(BaseHTTPRequestHandler):
    def log_message(self, *a):
        pass

    def json(self, obj, code=200):
        b = json.dumps(obj, ensure_ascii=False).encode()
        self.send_response(code); self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(b))); self.end_headers(); self.wfile.write(b)

    def fichero(self, path, tipo):
        tam = os.path.getsize(path); rango = self.headers.get("Range")
        ini, fin = 0, tam - 1
        if rango:
            m = re.match(r"bytes=(\d*)-(\d*)", rango)
            if m.group(1): ini = int(m.group(1))
            if m.group(2): fin = min(int(m.group(2)), tam - 1)
            self.send_response(206); self.send_header("Content-Range", f"bytes {ini}-{fin}/{tam}")
        else:
            self.send_response(200)
        self.send_header("Content-Type", tipo); self.send_header("Accept-Ranges", "bytes")
        self.send_header("Content-Length", str(fin - ini + 1)); self.end_headers()
        with open(path, "rb") as fh:
            fh.seek(ini); quedan = fin - ini + 1
            try:
                while quedan > 0:
                    trozo = fh.read(min(1 << 20, quedan))
                    if not trozo: break
                    self.wfile.write(trozo); quedan -= len(trozo)
            except (BrokenPipeError, ConnectionResetError):
                pass

    def do_GET(self):
        u = urlparse(self.path); q = {k: v[0] for k, v in parse_qs(u.query).items()}
        try:
            if u.path == "/":
                return self.fichero(os.path.join(AQUI, "editor.html"), "text/html; charset=utf-8")
            if u.path == "/api/bloques":
                return self.json([dict(id=b, editado=os.path.exists(os.path.join(ED, b + ".json")))
                                  for b in bloques()])
            if u.path == "/api/bloque":
                b = q["b"]; lista, editado = trozos(b); e = edl(b)
                return self.json(dict(trozos=con_texto(lista), editado=editado, fuentes=e["fuentes"],
                                      cuadradito=dict(PW=montar.PW, PH=montar.PH, PX=montar.PX, PY=montar.PY,
                                                      CW=montar.CW, CH=montar.CH, CY=montar.CY)))
            if u.path == "/api/miniatura":
                p = miniatura(q["b"], q["fuente"], float(q["s"]), q["plano"])
                return self.fichero(p, "image/jpeg") if os.path.exists(p) else self.json({}, 404)
            if u.path == "/api/render":
                return self.json(estado_render(q["b"]))
            if u.path == "/api/onda":   # nivel del audio bueno cada 10 ms (dB sobre 1 LSB)
                db, _ = montar.energia(q["fuente"])
                return self.json([int(x) for x in db])
            if u.path == "/api/proxies":
                return self.json(PROXIES)
            if u.path.startswith("/media/"):
                _, _, tipo, b, nombre = u.path.split("/", 4)
                e = edl(b); nombre = unquote(nombre)
                if os.path.exists(proxy(tipo, nombre)):
                    return self.fichero(proxy(tipo, nombre), "video/mp4")
                montar.PEL = carpeta(e); p = montar.buscar(nombre)
                return self.fichero(p, "video/quicktime" if p.lower().endswith(".mov") else "video/mp4")
        except Exception as ex:  # noqa: BLE001
            return self.json(dict(error=str(ex)), 500)
        self.json({}, 404)

    def do_POST(self):
        u = urlparse(self.path); q = {k: v[0] for k, v in parse_qs(u.query).items()}
        cuerpo = json.loads(self.rfile.read(int(self.headers.get("Content-Length", 0))) or b"{}")
        b = q.get("b")
        if u.path == "/api/guardar":
            lista = [{k: t[k] for k in ("fuente", "s", "e", "plano", "borrado", "entero", "nuevo", "px", "py") if k in t}
                     for t in cuerpo["trozos"]]
            json.dump(dict(trozos=lista), open(os.path.join(ED, b + ".json"), "w"), indent=1, ensure_ascii=False)
            return self.json(dict(ok=True))
        if u.path == "/api/textos":   # texto de trozos nuevos (tras cortar uno en dos)
            return self.json(con_texto(cuerpo["trozos"]))
        if u.path == "/api/restablecer":
            p = os.path.join(ED, b + ".json")
            if os.path.exists(p): os.remove(p)
            return self.json(dict(ok=True))
        if u.path == "/api/renderizar":
            if RENDERS.get(b, {}).get("estado") in ("montando", "verificando"):
                return self.json(dict(ok=False, error="ya se está renderizando"))
            threading.Thread(target=renderizar, args=(b,), daemon=True).start()
            return self.json(dict(ok=True))
        self.json({}, 404)


if __name__ == "__main__":
    threading.Thread(target=hacer_proxies, daemon=True).start()
    srv = ThreadingHTTPServer(("127.0.0.1", PUERTO), H)
    url = f"http://localhost:{PUERTO}"
    print(f"Editor en {url}  (Ctrl+C para cerrarlo)")
    if "--sin-abrir" not in sys.argv:
        threading.Timer(0.8, lambda: webbrowser.open(url)).start()
    srv.serve_forever()
