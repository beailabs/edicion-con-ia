"""Leer la cámara bien: girada según sus metadatos y, si es HDR (HLG / Dolby
Vision de un móvil), pasada a SDR bt709 con la conversión de Apple.

    from camara import info, sdr, entrada_cam
    src = sdr("IMG_0042.MOV")                 # en Mac, la copia SDR de una toma HDR
    opc, filtro = entrada_cam(src, 1920, 1080)
    ffmpeg [opc] -i src -vf filtro ...

HDR en Mac: la convierte macOS (avconvert, AVFoundation), una vez por toma, a
una copia H.264 SDR ya girada en cache/sdr/ (la misma conversión que hace el
Mac al exportar). No se usa scale_vt de VideoToolbox: hasta ffmpeg 7.0 acepta
las opciones de color pero no convierte, y la toma sale lavada.
HDR en Windows / Linux: zscale + tonemap en el propio filtro.
"""
import hashlib, json, os, re, shutil, subprocess, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from sistema import MAC, RAIZ  # noqa: E402
_INFO = {}
CACHE_SDR = os.path.join(RAIZ, "cache", "sdr")


def info(path):
    """Rotación, HDR y tamaño de un vídeo (cacheado)."""
    if path not in _INFO:
        j = json.loads(subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-print_format", "json",
                                       "-show_streams", path], capture_output=True, check=True).stdout)["streams"][0]
        rot = 0
        for sd in j.get("side_data_list", []):
            rot = int(sd.get("rotation", rot) or 0)
        rot = int(j.get("tags", {}).get("rotate", rot) or rot)
        _INFO[path] = dict(rot=rot % 360, w=j["width"], h=j["height"],
                           hdr=j.get("color_transfer") in ("arib-std-b67", "smpte2084"))
    return _INFO[path]


def _giro_forzado():
    """config/ajustes.json "camara_giro": auto (metadatos) | cclock | clock | 180 | no.
    Para móviles grabados de lado que guardan la imagen sin metadatos de rotación."""
    try:
        sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
        from ajustes import ajustes
        return str(ajustes().get("camara_giro", "auto"))
    except Exception:  # noqa: BLE001
        return "auto"


def sdr(path):
    """Ruta que hay que leer para la imagen de esta toma.

    En Mac, si es HDR: una copia SDR bt709 hecha por macOS (avconvert), girada y
    a la misma resolución, guardada en cache/sdr/ y reutilizada. El audio se
    sigue leyendo del original. En el resto de casos, la ruta tal cual."""
    if not (MAC and info(path)["hdr"]) or os.environ.get("EDICION_SIN_AVCONVERT") or not shutil.which("avconvert"):
        return path
    st = os.stat(path)
    clave = hashlib.sha1(f"{os.path.abspath(path)}|{st.st_size}|{int(st.st_mtime)}".encode()).hexdigest()[:10]
    base = re.sub(r"[^\w.-]+", "_", os.path.splitext(os.path.basename(path))[0])
    out = os.path.join(CACHE_SDR, f"{base}-{clave}.mov")
    if os.path.exists(out):
        return out
    os.makedirs(CACHE_SDR, exist_ok=True)
    tmp = f"{out}.{os.getpid()}.tmp.mov"
    print(f"HDR → SDR con macOS: {os.path.basename(path)} (una vez por toma; tarda ~1/3 de lo que dura)",
          file=sys.stderr, flush=True)
    r = subprocess.run(["avconvert", "--source", path, "--preset", "PresetHighestQuality", "--output", tmp,
                        "--replace"], capture_output=True, text=True)
    if r.returncode == 0 and os.path.exists(tmp) and not info(tmp)["hdr"]:
        os.replace(tmp, out)
        return out
    if os.path.exists(tmp):
        os.remove(tmp)
    print(f"AVISO: avconvert no ha podido convertir {os.path.basename(path)}: {(r.stderr or r.stdout)[-300:]}",
          file=sys.stderr)
    return path


def _ffmpeg_version():
    try:
        v = subprocess.run(["ffmpeg", "-version"], capture_output=True, text=True).stdout
        m = re.search(r"version n?(\d+)\.(\d+)", v)
        return (int(m.group(1)), int(m.group(2))) if m else (0, 0)
    except OSError:
        return (0, 0)


def entrada_cam(path, W, H):
    """(opciones de entrada, filtro) para leer la cámara como imagen W x H en SDR bt709.

    Gira según los metadatos (o "camara_giro" de los ajustes), escala conservando
    la proporción hasta cubrir el lienzo y recorta lo que sobra (centrado).
    Pásale la ruta de sdr(): en Mac una toma HDR ya llega convertida. Si aun así
    llega HDR (sin avconvert), scale_vt solo con ffmpeg ≥ 7.1; si no, zscale."""
    i = info(path)
    giro = _giro_forzado()
    rot = {"cclock": 90, "clock": 270, "180": 180, "no": 0}.get(giro, i["rot"])
    girada = rot in (90, 270)
    rw, rh = (i["h"], i["w"]) if girada else (i["w"], i["h"])          # tamaño ya girado
    f = max(W / rw, H / rh)
    ew, eh = max(W, round(rw * f / 2) * 2), max(H, round(rh * f / 2) * 2)
    recorte = f"crop={W}:{H}:{(ew - W) // 2}:{(eh - H) // 2}"
    trans = {90: ",transpose=cclock", 270: ",transpose=clock", 180: ",hflip,vflip"}.get(rot, "")
    if i["hdr"] and MAC and not os.environ.get("EDICION_SIN_VT") and _ffmpeg_version() >= (7, 1):
        sw, sh = (eh, ew) if girada else (ew, eh)
        return (["-hwaccel", "videotoolbox", "-hwaccel_output_format", "videotoolbox_vld"],
                f"scale_vt=w={sw}:h={sh}:color_matrix=bt709:color_primaries=bt709:color_transfer=bt709,"
                f"hwdownload,format=p010le,format=yuv420p{trans},{recorte},setpts=PTS-STARTPTS")
    tono = ""
    if i["hdr"]:
        from sistema import ffmpeg_tiene
        if ffmpeg_tiene("zscale") and ffmpeg_tiene("tonemap"):
            # Windows / Linux (y Mac sin avconvert ni ffmpeg ≥ 7.1): HDR (HLG o PQ) → SDR bt709. hable + npl 100 + saturación 0,7: medido contra la conversión de Apple sobre dos clips de iPhone (error medio 5,7 de 255)
            tono = ("zscale=t=linear:npl=100,format=gbrpf32le,zscale=p=bt709,tonemap=tonemap=hable:desat=0,"
                    "zscale=t=bt709:m=bt709:r=tv,format=yuv420p,eq=saturation=0.7,")
        else:
            print(f"AVISO: {os.path.basename(path)} es HDR y este ffmpeg no tiene zscale: el color saldrá lavado",
                  file=sys.stderr)
    # sin hwaccel ffmpeg ya gira según los metadatos; si el giro es forzado, se gira a mano
    pre = ""
    if giro in ("cclock", "clock", "180"):
        pre = trans.lstrip(",") + ","
    return (["-noautorotate"] if pre else [],
            f"{pre}{tono}scale={ew}:{eh},{recorte},format=yuv420p,setpts=PTS-STARTPTS")


if __name__ == "__main__":
    # herramientas/py herramientas/camara.py <vídeo>  → imprime la ruta que hay que leer para su imagen
    if len(sys.argv) != 2:
        sys.exit("uso: camara.py <vídeo>")
    print(sdr(sys.argv[1]))
