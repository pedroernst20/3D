#!/usr/bin/env python3
"""Vista previa y controles de impresión de los dijes de un pedido.

Uso: python3 scripts/vista.py stl/muestras            (genera preview/muestras/*.png y hoja.png)

Controles (sobre un mapa de alturas de 0,02 mm):
  - relieve de adelante con trazos más finos que 0,6 mm (la boquilla de 0,4 no los hace bien)
  - huecos blancos entre relieves más finos que 0,5 mm (se tapan)
  - grabado de atrás con trazos más finos que 0,6 mm
"""
import importlib.util, os, sys
from concurrent.futures import ProcessPoolExecutor
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from scipy import ndimage

spec = importlib.util.spec_from_file_location("render", "/home/pedro/3D/nutrinatvet/llaveros/scripts/03_render_preview.py")
R = importlib.util.module_from_spec(spec); spec.loader.exec_module(R)

T = 2.4
RES = 0.02
BLANCO, NEGRO = (236, 236, 230), (38, 38, 42)

def disco(r_mm):
    r = int(round(r_mm / RES))
    y, x = np.ogrid[-r:r + 1, -r:r + 1]
    return x * x + y * y <= r * r

def fino(mask, w_mm):
    """Fracción de la máscara que se pierde con una apertura de ancho w (trazos más finos que w)."""
    if mask.sum() == 0:
        return 0.0
    ab = ndimage.binary_opening(mask, structure=disco(w_mm / 2))
    return 100.0 * (mask & ~ab).sum() / mask.sum()

def anchos(mask):
    """Ancho de los trazos (mm) en la línea media: percentil 5 y mediana."""
    if mask.sum() == 0:
        return (0.0, 0.0)
    edt = ndimage.distance_transform_edt(mask)
    cresta = mask & (edt >= ndimage.maximum_filter(edt, size=3)) & (edt > 3)
    w = 2 * edt[cresta] * RES
    return (float(np.percentile(w, 5)), float(np.median(w))) if w.size else (0.0, 0.0)

def islitas(grab, pieza):
    """Partes blancas sueltas de la primera capa rodeadas por grabado (las 'columnitas' del 6, 9, 0...)."""
    blanco = pieza & ~grab
    lab, n = ndimage.label(blanco)
    if n <= 1:
        return []
    areas = ndimage.sum(blanco, lab, range(1, n + 1)) * RES * RES
    grande = int(np.argmax(areas)) + 1
    out = []
    for i in range(1, n + 1):
        if i == grande:
            continue
        m = lab == i
        edt = ndimage.distance_transform_edt(m)
        out.append((float(areas[i - 1]), float(2 * edt.max() * RES)))
    return out

def aclarar(img):
    """El sombreado deja las caras planas al ~75 %: llevar el plano a su color real (el fondo queda blanco)."""
    a = np.asarray(img).astype(float)
    fondo = (a == 245).all(axis=2)
    a = np.clip(a / 0.75, 0, 255); a[fondo] = 255
    return Image.fromarray(a.astype(np.uint8))

def uno(path):
    tris = R.load_stl(path)
    nombre = os.path.splitext(os.path.basename(path))[0]
    zt = R.heightmap(tris, RES, "top")
    zb = R.heightmap(tris, RES, "bottom")     # z negativa: -0 = cara de cama
    zmin_t = np.nanmin(np.where(np.isfinite(zt), zt, np.nan))
    cb, cr = (NEGRO, BLANCO) if nombre.endswith("_negro") else (BLANCO, NEGRO)
    front = aclarar(R.shade(zt, RES, cb, cr, T + 1e-3, zmin_t))
    # atrás: lo grabado un poco más oscuro (en la pieza real es sombra blanca sobre blanco)
    cg, cf = ((20, 20, 22), (70, 70, 76)) if nombre.endswith("_negro") else ((170, 170, 166), BLANCO)
    back = aclarar(R.shade(zb, RES, cg, cf, -0.3, np.nanmin(np.where(np.isfinite(zb), zb, np.nan))))
    pieza = np.isfinite(zt)
    rel = zt > T + 0.3
    blanco = pieza & ~rel
    # huecos blancos finos: blanco rodeado de relieve (no contar el borde exterior de la pieza)
    cerrado = ndimage.binary_closing(rel, structure=disco(0.25)) & ~rel
    tapado = 100.0 * (cerrado & blanco).sum() / max(blanco.sum(), 1)
    grab = np.isfinite(zb) & (zb < -0.3)      # visto desde abajo, lo grabado queda "abajo" (z > 0,3)
    out = dict(nombre=nombre, blanco_tapado=tapado, rel_w=anchos(rel), grab_w=anchos(grab),
               islas=islitas(grab, np.isfinite(zb)))
    d = os.path.dirname(path).replace("/stl/", "/preview/")
    os.makedirs(d, exist_ok=True)
    front.save("%s/%s_frente.png" % (d, nombre)); back.save("%s/%s_atras.png" % (d, nombre))
    out["frente"] = "%s/%s_frente.png" % (d, nombre); out["atras"] = "%s/%s_atras.png" % (d, nombre)
    return out

def hoja(res, dst, escala=12):
    """Hoja con frente y dorso de cada dije a escala (escala px por mm)."""
    try:
        font = ImageFont.truetype("/home/pedro/3D/nutrinatvet/dijes/fuentes/Sniglet-ExtraBold.ttf", 26)
    except Exception:
        font = ImageFont.load_default()
    celdas = []
    for r in res:
        f = Image.open(r["frente"]); b = Image.open(r["atras"])
        k = escala * RES
        f = f.resize((int(f.width * k), int(f.height * k)), Image.LANCZOS)
        b = b.resize((int(b.width * k), int(b.height * k)), Image.LANCZOS)
        celdas.append((r["nombre"], f, b))
    cw = max(f.width + b.width for _, f, b in celdas) + 60
    ch = max(max(f.height, b.height) for _, f, b in celdas) + 70
    cols = 3
    filas = (len(celdas) + cols - 1) // cols
    img = Image.new("RGB", (cols * cw, filas * ch), (255, 255, 255))
    dr = ImageDraw.Draw(img)
    for i, (n, f, b) in enumerate(celdas):
        x0, y0 = (i % cols) * cw + 20, (i // cols) * ch + 10
        dr.text((x0, y0), n.replace("_", " "), fill=(60, 60, 60), font=font)
        img.paste(f, (x0, y0 + 45)); img.paste(b, (x0 + f.width + 20, y0 + 45))
    img.save(dst)

if __name__ == "__main__":
    d = sys.argv[1].rstrip("/")
    stls = sorted(os.path.join(d, f) for f in os.listdir(d) if f.endswith(".stl"))
    with ProcessPoolExecutor(max_workers=min(6, os.cpu_count() or 2)) as ex:
        res = list(ex.map(uno, stls))
    for r in res:
        av = []
        if r["rel_w"][0] < 0.6: av.append("relieve con trazos finos")
        if r["blanco_tapado"] > 0.5: av.append("huecos blancos finos %.1f%%" % r["blanco_tapado"])
        if r["grab_w"][0] and r["grab_w"][0] < 0.6: av.append("grabado con trazos finos")
        chicas = [a for a in r["islas"] if a[1] < 1.0]
        if chicas: av.append("%d islitas de menos de 1 mm" % len(chicas))
        print("%-26s trazo relieve %.2f/%.2f  grabado %.2f/%.2f mm  islitas %d (mín %.2f mm)  %s" % (
            r["nombre"], *r["rel_w"], *r["grab_w"], len(r["islas"]),
            min([a[1] for a in r["islas"]], default=0), "; ".join(av) or "ok"))
    dst = d.replace("/stl/", "/preview/") + "/hoja.png"
    hoja(res, dst)
    print("hoja:", dst)
