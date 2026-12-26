"""Espesor local de pared por rayos (sin rtree): desde el centro de cada cara, hacia adentro, distancia al primer choque.
Uso: espesor.py malla.stl [limite_mm] [x0,x1,y0,y1,z0,z1 para filtrar zona]"""
import sys, numpy as np, trimesh
m = trimesh.load(sys.argv[1]); lim = float(sys.argv[2]) if len(sys.argv) > 2 else 1.2
T = m.triangles; c = m.triangles_center; n = m.face_normals
o = c - n * 1e-3; dr = -n
v0, e1, e2 = T[:, 0], T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]
d = np.full(len(c), np.inf)
for i0 in range(0, len(c), 64):
    O = o[i0:i0 + 64, None]; D = dr[i0:i0 + 64, None]
    p = np.cross(D, e2[None]); det = (e1[None] * p).sum(-1)
    ok = np.abs(det) > 1e-12; inv = np.where(ok, 1 / np.where(ok, det, 1), 0)
    s = O - v0[None]; u = (s * p).sum(-1) * inv
    q = np.cross(s, e1[None]); w = (D * q).sum(-1) * inv; t = (e2[None] * q).sum(-1) * inv
    hit = ok & (u >= 0) & (w >= 0) & (u + w <= 1) & (t > 1e-3)
    F = m.faces; vec = (F[i0:i0 + 64, :, None, None] == F[None, :, None, :]).any((1, 2, 3)) if False else None
    src = F[i0:i0 + 64]
    comparte = (src[:, None, :, None] == F[None, :, None, :]).any((2, 3))   # caras vecinas: no cuentan
    hit &= ~comparte
    d[i0:i0 + 64] = np.where(hit, t, np.inf).min(1)
sel = np.ones(len(c), bool)
if len(sys.argv) > 3:
    x0, x1, y0, y1, z0, z1 = map(float, sys.argv[3].split(','))
    sel = (c[:, 0] > x0) & (c[:, 0] < x1) & (c[:, 1] > y0) & (c[:, 1] < y1) & (c[:, 2] > z0) & (c[:, 2] < z1)
fin = np.where(sel & (d < lim))[0]
print(f"{sel.sum()} caras en la zona, espesor mínimo {d[sel].min():.2f} mm; caras con menos de {lim} mm: {len(fin)}")
for i in fin[np.argsort(d[fin])][:14]:
    print(f"  {d[i]:.2f} mm en ({c[i][0]:.1f}, {c[i][1]:.1f}, {c[i][2]:.1f})")
