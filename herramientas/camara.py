"""Leer la cámara bien: girada según sus metadatos y, si es HDR (HLG / Dolby
Vision de un móvil), pasada a SDR bt709 con la conversión de Apple.

    from camara import info, entrada_cam
    opc, filtro = entrada_cam("IMG_0042.MOV", 1920, 1080)
    ffmpeg [opc] -i IMG_0042.MOV -vf filtro ...
"""
import json, os, subprocess, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from sistema import MAC  # noqa: E402
_INFO = {}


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


def entrada_cam(path, W, H):
    """(opciones de entrada, filtro) para leer la cámara como imagen W x H en SDR bt709.

    Gira según los metadatos (o "camara_giro" de los ajustes), escala conservando
    la proporción hasta cubrir el lienzo y recorta lo que sobra (centrado).
    HDR en macOS: VideoToolbox (scale_vt) hace la conversión de Apple, la que
    coincide con lo que se ve en el Mac."""
    i = info(path)
    giro = _giro_forzado()
    rot = {"cclock": 90, "clock": 270, "180": 180, "no": 0}.get(giro, i["rot"])
    girada = rot in (90, 270)
    rw, rh = (i["h"], i["w"]) if girada else (i["w"], i["h"])          # tamaño ya girado
    f = max(W / rw, H / rh)
    ew, eh = max(W, round(rw * f / 2) * 2), max(H, round(rh * f / 2) * 2)
    recorte = f"crop={W}:{H}:{(ew - W) // 2}:{(eh - H) // 2}"
    trans = {90: ",transpose=cclock", 270: ",transpose=clock", 180: ",hflip,vflip"}.get(rot, "")
    if i["hdr"] and MAC and not os.environ.get("EDICION_SIN_VT"):
        sw, sh = (eh, ew) if girada else (ew, eh)
        return (["-hwaccel", "videotoolbox", "-hwaccel_output_format", "videotoolbox_vld"],
                f"scale_vt=w={sw}:h={sh}:color_matrix=bt709:color_primaries=bt709:color_transfer=bt709,"
                f"hwdownload,format=p010le,format=yuv420p{trans},{recorte},setpts=PTS-STARTPTS")
    tono = ""
    if i["hdr"]:
        from sistema import ffmpeg_tiene
        if ffmpeg_tiene("zscale") and ffmpeg_tiene("tonemap"):
            # Windows / Linux: HDR (HLG o PQ) → SDR bt709. hable + npl 100 + saturación 0,7: medido contra la conversión de Apple sobre dos clips de iPhone (error medio 5,7 de 255)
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
