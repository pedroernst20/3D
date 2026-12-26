#!/usr/bin/env python3
"""Paso 1: pasa el logo (JPG) a vectores imprimibles.

- Escala x2 para contornos más suaves.
- Engrosa las líneas (dilatación) para que ninguna quede por debajo de ~0,5 mm
  al tamaño final del llavero (las originales quedaban en ~0,35 mm).
- Vectoriza con potrace y guarda build/logo.geojson.
Uso:  python3 scripts/01_vectorizar_logo.py
"""
import subprocess
from pathlib import Path
import numpy as np
from PIL import Image
from scipy import ndimage as ndi

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / "Untitled.jpg"
BUILD = ROOT / "build"
UPSCALE = 2
DILATE_PX = 16         # px de la imagen x2 (15,8 µm/px): trazos de ~0,7–0,9 mm = 2 pasadas de 0,4 (con 9 px quedaban de 0,5 y salían ondulados)

MM_PX = 45.0 / 2847      # mm por píxel de la imagen x2 a tamaño final
HUECO_MM = 0.8         # huecos del logo original más angostos que esto no se achican

BUILD.mkdir(exist_ok=True)
im = Image.open(SRC).convert("L")
im = im.resize((im.width * UPSCALE, im.height * UPSCALE), Image.LANCZOS)
ink = np.array(im) < 128
orig = ink
ink = ndi.distance_transform_edt(~orig) <= DILATE_PX
# Los huecos chicos (las "A": 0,56 mm) se cerraban al engrosar: esos quedan con su tamaño original.
# Los poros que aparecen al engrosar (no estaban en el logo) se tapan.
lab, n = ndi.label(~orig)
d = ndi.distance_transform_edt(~orig)
for i in range(1, n + 1):
    if i != lab[0, 0] and 0.4 < 2 * d[lab == i].max() * MM_PX < HUECO_MM:
        ink &= lab != i
lab, n = ndi.label(~ink)
for i in range(1, n + 1):
    if (lab == i).sum() * MM_PX ** 2 < 0.1: ink |= lab == i
Image.fromarray(~ink).convert("1").save(BUILD / "logo.pbm")   # PBM: negro = tinta
subprocess.run(["potrace", "-b", "geojson", "-t", "20", "-a", "1.0", "-O", "0.2",
                str(BUILD / "logo.pbm"), "-o", str(BUILD / "logo.geojson")], check=True)
print("OK ->", BUILD / "logo.geojson")

# --- simplificación Douglas-Peucker (menos aristas = booleanas mucho más rápidas en FreeCAD) ---
import json
EPS_PX = 0.4   # ≈0,006 mm a tamaño final: invisible en la impresión

def dp(pts, eps):
    pts = np.asarray(pts, float)
    keep = np.zeros(len(pts), bool); keep[0] = keep[-1] = True
    stack = [(0, len(pts) - 1)]
    while stack:
        i, j = stack.pop()
        if j <= i + 1: continue
        a, b = pts[i], pts[j]; seg = b - a; L = np.hypot(*seg)
        q = pts[i + 1:j] - a
        d = np.abs(seg[0] * q[:, 1] - seg[1] * q[:, 0]) / L if L > 0 else np.hypot(q[:, 0], q[:, 1])
        k = int(np.argmax(d))
        if d[k] > eps:
            keep[i + 1 + k] = True; stack += [(i, i + 1 + k), (i + 1 + k, j)]
    return pts[keep]

g = json.load(open(BUILD / "logo.geojson"))
polys, n0, n1 = [], 0, 0
for ft in g["features"]:
    rings = []
    for ring in ft["geometry"]["coordinates"]:
        r = np.asarray(ring, float)
        if np.allclose(r[0], r[-1]): r = r[:-1]
        # cortar el anillo en 2 mitades para que DP funcione con polilíneas cerradas
        h = len(r) // 2
        s = np.vstack([dp(np.vstack([r[:h + 1]]), EPS_PX)[:-1], dp(np.vstack([r[h:], r[:1]]), EPS_PX)[:-1]])
        n0 += len(r); n1 += len(s)
        rings.append(s.tolist())
    polys.append(rings)
json.dump(polys, open(BUILD / "logo_rings.json", "w"))
print(f"puntos: {n0} -> {n1}  ->", BUILD / "logo_rings.json")
