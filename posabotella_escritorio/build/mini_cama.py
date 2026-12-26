import sys, re, numpy as np, trimesh
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from mpl_toolkits.mplot3d.art3d import Poly3DCollection
# uso: mini_cama.py gcode png stl...   (ubica cada stl en el centro que Orca le dio)
g = open(sys.argv[1], errors="ignore").read()
fig = plt.figure(figsize=(6, 6)); ax = fig.add_subplot(projection="3d")
LUZ = np.array([0.3, -0.6, 0.75]); LUZ /= np.linalg.norm(LUZ)
# posiciones reales: tomamos el bbox xy de las extrusiones de cada objeto
for i, f in enumerate(sys.argv[3:]):
    t = trimesh.load(f)
    tr = t.vertices[t.faces]; n = t.face_normals
    sh = 0.35 + 0.65 * np.clip(n @ LUZ, 0, 1)
    fc = np.c_[np.clip(sh[:, None] * np.array([0.2, 0.2, 0.23]), 0, 1), np.ones(len(sh))]
    off = np.array([(i - (len(sys.argv) - 4) / 2) * 120, 0, 0])
    ax.add_collection3d(Poly3DCollection(tr + off, facecolors=fc, edgecolors="none"))
ax.set_xlim(-110, 110); ax.set_ylim(-110, 110); ax.set_zlim(0, 80); ax.set_box_aspect((220, 220, 80))
ax.view_init(35, -60); ax.axis("off")
plt.savefig(sys.argv[2], dpi=60, bbox_inches="tight", facecolor="#d8d8d8")
