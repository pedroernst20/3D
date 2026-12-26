#!/usr/bin/env python3
"""Vista 3D sombreada (caras planas, como low-poly) de un STL, con los tubos puestos.
Uso: .venv/bin/python scripts/render3d.py stl/portatubos_perro.stl preview/perro [color_hex] [azim1,azim2,...]
"""
import sys, os
import numpy as np
import trimesh
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from mpl_toolkits.mplot3d.art3d import Poly3DCollection

def tubo(x, y, z0, largo=75.0, r=6.5, n=20):
    """Tubo (vidrio) + tapa de color, como triángulos."""
    a = np.linspace(0, 2 * np.pi, n + 1)
    caras, cols = [], []
    for i in range(n):
        for (za, zb, rr, c) in ((z0 - 25, z0 + largo - 25 - 12, r, (0.86, 0.9, 0.95)),
                                (z0 + largo - 25 - 12, z0 + largo - 25, r + 0.8, (0.45, 0.35, 0.85))):
            p = [(x + rr * np.cos(a[i]), y + rr * np.sin(a[i]), za), (x + rr * np.cos(a[i + 1]), y + rr * np.sin(a[i + 1]), za),
                 (x + rr * np.cos(a[i + 1]), y + rr * np.sin(a[i + 1]), zb), (x + rr * np.cos(a[i]), y + rr * np.sin(a[i]), zb)]
            caras.append(p); cols.append(c)
    return caras, cols

def render(stl, dst, color=(0.95, 0.95, 0.93), azims=(-55, 35), elev=18, huecos=None, zoom=None):
    m = trimesh.load(stl)
    tri = m.vertices[m.faces]
    n = m.face_normals
    for az in azims:
        fig = plt.figure(figsize=(8, 6), dpi=130)
        ax = fig.add_subplot(111, projection="3d")
        # luz que viene de arriba, del lado de la cámara
        azr, elr = np.radians(az), np.radians(elev)
        cam = np.array([np.cos(elr) * np.cos(azr), np.cos(elr) * np.sin(azr), np.sin(elr)])
        luz = cam + np.array([0.3, -0.4, 1.2]); luz /= np.linalg.norm(luz)
        lam = np.clip(n @ luz, 0, 1)
        fc = np.clip(np.array(color)[None, :] * (0.38 + 0.62 * lam[:, None]), 0, 1)
        caras, cols = list(tri), list(fc)
        if huecos is not None:
            for x, y, z in huecos:
                c2, k2 = tubo(x, y, z)
                caras += c2; cols += k2
        pc = Poly3DCollection(caras, facecolors=cols, edgecolors="none", linewidths=0)
        ax.add_collection3d(pc)
        lo, hi = m.bounds
        hi = hi.copy(); hi[2] = max(hi[2], (huecos[:, 2].max() + 55) if huecos is not None else hi[2])
        c = (lo + hi) / 2; s = (hi - lo).max() / 2
        if zoom:                               # (cx, cy, cz, radio): primer plano
            c = np.array(zoom[:3]); s = zoom[3]
            ax.set_xlim(c[0] - s, c[0] + s); ax.set_ylim(c[1] - s, c[1] + s); ax.set_zlim(c[2] - s, c[2] + s)
        else:
            ax.set_xlim(c[0] - s, c[0] + s); ax.set_ylim(c[1] - s, c[1] + s); ax.set_zlim(0, 2 * s)
        ax.set_box_aspect((1, 1, 1)); ax.view_init(elev=elev, azim=az); ax.set_axis_off()
        fig.subplots_adjust(0, 0, 1, 1)
        out = f"{dst}_{az}.png"
        fig.savefig(out, facecolor="white"); plt.close(fig)
        print("ok", out)

if __name__ == "__main__":
    stl, dst = sys.argv[1], sys.argv[2]
    col = tuple(int(sys.argv[3][i:i + 2], 16) / 255 for i in (0, 2, 4)) if len(sys.argv) > 3 else (0.95, 0.95, 0.93)
    az = tuple(float(v) for v in sys.argv[4].split(",")) if len(sys.argv) > 4 else (-55, 35)
    nombre = os.path.basename(stl).replace("portatubos_", "").replace(".stl", "")
    h = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(stl))), "build", nombre + "_huecos.npy")
    zoom = tuple(float(v) for v in sys.argv[5].split(",")) if len(sys.argv) > 5 else None
    render(stl, dst, col, az, huecos=None if zoom else (np.load(h) if os.path.exists(h) else None), zoom=zoom)
