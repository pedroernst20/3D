#!/usr/bin/env python3
"""Render rápido (mapa de alturas sombreado) de un STL visto desde arriba o desde abajo.
Uso: python3 scripts/03_render_preview.py archivo.stl salida.png [top|bottom] [color_base] [color_relieve] [z_cambio]
"""
import sys, struct
import numpy as np
from PIL import Image

def load_stl(p):
    data = open(p, "rb").read()
    if data[:5] == b"solid" and b"facet" in data[:300]:
        v = [list(map(float, l.split()[1:4])) for l in data.decode().splitlines() if l.strip().startswith("vertex")]
        return np.array(v).reshape(-1, 3, 3)
    n = struct.unpack("<I", data[80:84])[0]
    a = np.frombuffer(data[84:84 + n * 50], dtype=np.dtype([("n", "<3f4"), ("v", "<9f4"), ("a", "<u2")]))
    return a["v"].reshape(-1, 3, 3).astype(float)

def heightmap(tris, res, view):
    if view == "bottom":   # mirar desde abajo: espejar X y usar -Z
        tris = tris.copy(); tris[:, :, 0] *= -1; tris[:, :, 2] *= -1
    lo = tris.reshape(-1, 3).min(0); hi = tris.reshape(-1, 3).max(0)
    pad = 2.0
    W = int((hi[0] - lo[0] + 2 * pad) / res); H = int((hi[1] - lo[1] + 2 * pad) / res)
    zb = np.full((H, W), -np.inf)
    P = (tris[:, :, :2] - (lo[:2] - pad)) / res
    Z = tris[:, :, 2]
    for t in range(len(tris)):
        (x0, y0), (x1, y1), (x2, y2) = P[t]
        xmin, xmax = int(max(min(x0, x1, x2), 0)), int(min(max(x0, x1, x2) + 1, W - 1))
        ymin, ymax = int(max(min(y0, y1, y2), 0)), int(min(max(y0, y1, y2) + 1, H - 1))
        if xmax < xmin or ymax < ymin: continue
        d = (y1 - y2) * (x0 - x2) + (x2 - x1) * (y0 - y2)
        if abs(d) < 1e-12: continue
        xs, ys = np.meshgrid(np.arange(xmin, xmax + 1) + .5, np.arange(ymin, ymax + 1) + .5)
        l0 = ((y1 - y2) * (xs - x2) + (x2 - x1) * (ys - y2)) / d
        l1 = ((y2 - y0) * (xs - x2) + (x0 - x2) * (ys - y2)) / d
        l2 = 1 - l0 - l1
        m = (l0 >= -1e-9) & (l1 >= -1e-9) & (l2 >= -1e-9)
        if not m.any(): continue
        z = l0 * Z[t, 0] + l1 * Z[t, 1] + l2 * Z[t, 2]
        sub = zb[ymin:ymax + 1, xmin:xmax + 1]
        np.maximum(sub, np.where(m, z, -np.inf), out=sub)
    return zb[::-1]   # fila 0 = arriba

def shade(zb, res, c_base, c_rel, zc, zmin):
    mask = np.isfinite(zb)
    z = np.where(mask, zb, zmin)
    gy, gx = np.gradient(z, res)
    nx, ny, nz = -gx, gy, np.ones_like(z)
    n = np.sqrt(nx**2 + ny**2 + nz**2); nx, ny, nz = nx / n, ny / n, nz / n
    L = np.array([-0.5, 0.6, 0.62]); L /= np.linalg.norm(L)
    lam = np.clip(nx * L[0] + ny * L[1] + nz * L[2], 0, 1)
    col = np.where((zb > zc + 1e-3)[..., None], np.array(c_rel, float), np.array(c_base, float))
    img = col * (0.35 + 0.65 * lam)[..., None]
    img[~mask] = (245, 245, 245)
    return Image.fromarray(np.clip(img, 0, 255).astype(np.uint8))

if __name__ == "__main__":
    src, dst = sys.argv[1], sys.argv[2]
    view = sys.argv[3] if len(sys.argv) > 3 else "top"
    hexc = lambda h: tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))
    cb = hexc(sys.argv[4]) if len(sys.argv) > 4 else (235, 235, 230)
    cr = hexc(sys.argv[5]) if len(sys.argv) > 5 else (40, 40, 45)
    zc = float(sys.argv[6]) if len(sys.argv) > 6 else 1e9
    tris = load_stl(src)
    res = 0.04
    zb = heightmap(tris, res, view)
    zmin = np.nanmin(np.where(np.isfinite(zb), zb, np.nan))
    if view == "bottom": zc = 1e9
    shade(zb, res, cb, cr, zc, zmin).save(dst)
    print("ok", dst)


def render_bands(meshes, view, out, res=0.04, eps=1e-3):
    """Varias mallas con color por franja de altura (simula cambios de filamento).
    meshes: lista de (tris, [(z_hasta, (r,g,b)), ...]) en coordenadas originales."""
    allv = np.vstack([t.reshape(-1, 3) for t, _ in meshes])
    # una malla falsa con 2 triángulos en las esquinas para fijar el mismo encuadre en todas
    lo, hi = allv.min(0), allv.max(0)
    frame = np.array([[[lo[0], lo[1], -1e3], [lo[0], lo[1], -1e3], [lo[0], lo[1], -1e3]],
                      [[hi[0], hi[1], -1e3], [hi[0], hi[1], -1e3], [hi[0], hi[1], -1e3]]])
    zbs = []
    for t, _ in meshes:
        zb = heightmap(np.vstack([t, frame if view == "top" else frame * [1, 1, -1]]), res, view)
        zb[zb <= -999] = -np.inf; zbs.append(zb)
    Z = np.stack(zbs); idx = np.argmax(Z, 0); zb = np.max(Z, 0)
    mask = np.isfinite(zb)
    zs = np.where(mask, zb, 0.0)
    zorig = zs - eps if view == "top" else -zs + eps
    col = np.zeros(zb.shape + (3,))
    for k, (_, bands) in enumerate(meshes):
        sel = idx == k
        prev = -np.inf
        for zmax, c in bands:
            m = sel & (zorig >= prev) & (zorig < zmax); col[m] = c; prev = zmax
    zmin = zs[mask].min()
    z = np.where(mask, zs, zmin)
    gy, gx = np.gradient(z, res)
    nx, ny, nz = -gx, gy, np.ones_like(z)
    n = np.sqrt(nx**2 + ny**2 + nz**2)
    L = np.array([-0.5, 0.6, 0.62]); L /= np.linalg.norm(L)
    lam = np.clip((nx * L[0] + ny * L[1] + nz * L[2]) / n, 0, 1)
    img = col * (0.35 + 0.65 * lam)[..., None]
    img[~mask] = (245, 245, 245)
    Image.fromarray(np.clip(img, 0, 255).astype(np.uint8)).save(out)
    print("ok", out)


def render_iso(tris, out, az=-35, el=35, res=0.08, color=(225, 120, 60)):
    """Vista en perspectiva ortográfica: gira la malla y la mira desde arriba."""
    a, e = np.radians(az), np.radians(el)
    Rz = np.array([[np.cos(a), -np.sin(a), 0], [np.sin(a), np.cos(a), 0], [0, 0, 1]])
    Rx = np.array([[1, 0, 0], [0, np.cos(e - np.pi / 2), -np.sin(e - np.pi / 2)], [0, np.sin(e - np.pi / 2), np.cos(e - np.pi / 2)]])
    t = tris @ (Rx @ Rz).T
    render_bands([(t, [(1e9, color)])], "top", out, res=res)
