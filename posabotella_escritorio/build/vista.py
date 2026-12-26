import sys, math, numpy as np
sys.path.insert(0, "/home/pedro/3D/posabotella_escritorio/build")
import posabotella as P
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from mpl_toolkits.mplot3d.art3d import Poly3DCollection

br = P.brazo(); sop, _ = P.soporte(); ar = P.arandela()
def tris(m):
    t = P.a_trimesh(m); return t.vertices[t.faces], t.face_normals
LUZ = np.array([0.4, -0.5, 0.75]); LUZ /= np.linalg.norm(LUZ)
def pinta(ax, m, color, alpha=1.0):
    tr, n = tris(m)
    sh = 0.35 + 0.65 * np.clip(n @ LUZ, 0, 1)
    c = np.array(matplotlib.colors.to_rgb(color))
    fc = np.c_[np.clip(sh[:, None] * c, 0, 1), np.full(len(sh), alpha)]
    ax.add_collection3d(Poly3DCollection(tr, facecolors=fc, edgecolors="none"))

def escena(ax, th, titulo):
    S, B, A, bot = P.montar(sop, br, ar, th)
    esc = P.M.cube((260, P.ESCALON_ANCHO, P.ESCALON_ALTO)).translate((-130, -P.ESCALON_ANCHO, 0))
    tab = P.M.cube((260, 170, P.TABLERO)).translate((-130, -170, P.ESCALON_ALTO))
    pinta(ax, tab, "#b07a4a", 0.35); pinta(ax, esc, "#8a5a33", 0.55)
    pinta(ax, S, "#2a2a2e"); pinta(ax, B, "#2a2a2e"); pinta(ax, A, "#2a2a2e")
    if th == 0:
        pinta(ax, bot.trim_by_plane((0, 0, -1), -120), "#1f3a6e", 0.6)
    ax.set_xlim(-130, 130); ax.set_ylim(-170, 130); ax.set_zlim(-90, 130)
    ax.set_box_aspect((260, 300, 220)); ax.view_init(22, -60); ax.axis("off"); ax.set_title(titulo)

fig = plt.figure(figsize=(15, 7))
escena(fig.add_subplot(1, 2, 1, projection="3d"), 0, "afuera (0°)")
escena(fig.add_subplot(1, 2, 2, projection="3d"), 180, "guardado (180°)")
plt.tight_layout(); plt.savefig("/home/pedro/3D/posabotella_escritorio/preview/montado.png", dpi=90)

fig = plt.figure(figsize=(15, 6))
for i, (m, t, v) in enumerate(((br, "brazo + vaso", (30, -70)), (sop, "placa + perno", (25, -60)), (ar, "arandela", (35, -60)))):
    ax = fig.add_subplot(1, 3, i + 1, projection="3d"); pinta(ax, m, "#3a3a40")
    b = P.a_trimesh(m).bounds; c = b.mean(0); r = (b[1] - b[0]).max() / 2
    ax.set_xlim(c[0] - r, c[0] + r); ax.set_ylim(c[1] - r, c[1] + r); ax.set_zlim(c[2] - r, c[2] + r)
    ax.set_box_aspect((1, 1, 1)); ax.view_init(*v); ax.axis("off"); ax.set_title(t)
plt.tight_layout(); plt.savefig("/home/pedro/3D/posabotella_escritorio/preview/piezas.png", dpi=90)
