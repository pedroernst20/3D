#!/usr/bin/env python3
"""Arma una cama con 14 llaveros (filas alternadas de 4 y 3, orejitas en los huecos) para 220x220 mm.
Uso: python3 scripts/04_armar_cama.py entrada.stl salida.stl [alto_tirita]
 alto_tirita (mm): agrega en la esquina libre de atrás a la izquierda una tirita de ese alto, para purgar ahí el color nuevo.
 Va última en el STL (12 triángulos): 07_armar_gcode_llavero.py la busca ahí.
"""
import sys, struct, importlib.util
from pathlib import Path
import numpy as np
spec = importlib.util.spec_from_file_location("r", Path(__file__).with_name("03_render_preview.py"))
r = importlib.util.module_from_spec(spec); spec.loader.exec_module(r)

PITCH_X, PITCH_Y, BED = 54.0, 50.0, 220.0
TIRITA = (5.0, 172.0), (13.0, 212.0)   # esquina de atrás a la izquierda
src, dst = sys.argv[1], sys.argv[2]
t = r.load_stl(src)
lo = t.reshape(-1, 3).min(0); hi = t.reshape(-1, 3).max(0)
t = t - np.array([(lo[0] + hi[0]) / 2, lo[1] + 25.0, lo[2]])   # centro del medallón en (0,0), z desde 0
pos = []
for row in range(4):
    n, x0 = (4, 25.0) if row % 2 == 0 else (3, 25.0 + PITCH_X / 2)
    pos += [(x0 + i * PITCH_X, 25.0 + row * PITCH_Y) for i in range(n)]
pos = np.array(pos)
allt = np.concatenate([t + [x, y, 0] for x, y in pos])
v = allt.reshape(-1, 3); lo, hi = v.min(0), v.max(0)
allt += [(BED - (hi[0] - lo[0])) / 2 - lo[0], (BED - (hi[1] - lo[1])) / 2 - lo[1], 0]
v = allt.reshape(-1, 3); lo, hi = v.min(0), v.max(0)
print(f"{len(pos)} llaveros, ocupan {hi[0]-lo[0]:.1f} x {hi[1]-lo[1]:.1f} mm, margen x {lo[0]:.1f} y {lo[1]:.1f} mm")
if len(sys.argv) > 3:
    (x0, y0), (x1, y1), h = TIRITA[0], TIRITA[1], float(sys.argv[3])
    d = np.hypot(*(np.maximum(np.maximum([x0, y0] - v[:, :2], v[:, :2] - [x1, y1]), 0)).T).min()
    assert d > 5, f"la tirita queda a {d:.1f} mm de un llavero"
    P = np.array([[x0, y0, 0], [x1, y0, 0], [x1, y1, 0], [x0, y1, 0], [x0, y0, h], [x1, y0, h], [x1, y1, h], [x0, y1, h]])
    F = [(0, 2, 1), (0, 3, 2), (4, 5, 6), (4, 6, 7), (0, 1, 5), (0, 5, 4), (1, 2, 6), (1, 6, 5), (2, 3, 7), (2, 7, 6), (3, 0, 4), (3, 4, 7)]
    allt = np.concatenate([allt, P[np.array(F)]]); print(f"tirita de purga a {d:.1f} mm del llavero mas cercano")
n = np.cross(allt[:, 1] - allt[:, 0], allt[:, 2] - allt[:, 0]); n /= np.linalg.norm(n, axis=1)[:, None] + 1e-12
rec = np.zeros(len(allt), dtype=np.dtype([("n", "<3f4"), ("v", "<9f4"), ("a", "<u2")]))
rec["n"] = n; rec["v"] = allt.reshape(-1, 9)
with open(dst, "wb") as f:
    f.write(b"cama 14 llaveros".ljust(80, b" ")); f.write(struct.pack("<I", len(allt))); f.write(rec.tobytes())
print("ok", dst)
