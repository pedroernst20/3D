#!/usr/bin/env python3
"""Vista sombreada con z-buffer. Genera previews/resumen.png"""
import os, sys, numpy as np, trimesh
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import funda as F
def tri(m): g = m.to_mesh(); return g.vert_properties[:, :3][g.tri_verts].astype(float)
def ver(objs, az, el, px=900):
    a, e = np.radians(az), np.radians(el)
    d = np.array([np.cos(e)*np.cos(a), np.cos(e)*np.sin(a), np.sin(e)]); r = np.array([-np.sin(a), np.cos(a), 0]); u = np.cross(d, r)
    R = np.array([r, u, d]); luz = R.T @ np.array([-.35, .5, .8]); luz /= np.linalg.norm(luz)
    P = [(tri(m) @ R.T, c, tri(m)) for m, c in objs]; al = np.vstack([p.reshape(-1, 3) for p, _, _ in P])
    lo, hi = al.min(0), al.max(0); k = (px-40)/max(hi[:2]-lo[:2]); w, h = ((hi[:2]-lo[:2])*k+40).astype(int)
    Z = np.full((h, w), -1e9); I = np.ones((h, w, 3))
    for p, c, o in P:
        n = np.cross(o[:,1]-o[:,0], o[:,2]-o[:,0]); n /= np.linalg.norm(n, axis=1)[:,None]+1e-12
        s = .35+.65*np.clip(n@luz, 0, 1); q = p.copy(); q[:,:,:2] = (q[:,:,:2]-lo[:2])*k+20
        for t, b in zip(q, s):
            x0, y0 = np.maximum(np.floor(t[:,:2].min(0)).astype(int), 0); x1, y1 = np.ceil(t[:,:2].max(0)).astype(int)+1
            X, Y = np.meshgrid(np.arange(x0, min(x1, w)), np.arange(y0, min(y1, h)))
            A, B, C = t; D = (B[0]-A[0])*(C[1]-A[1])-(C[0]-A[0])*(B[1]-A[1])
            if abs(D) < 1e-9 or X.size == 0: continue
            v = ((X-A[0])*(C[1]-A[1])-(C[0]-A[0])*(Y-A[1]))/D; g = ((B[0]-A[0])*(Y-A[1])-(X-A[0])*(B[1]-A[1]))/D
            z = A[2]+v*(B[2]-A[2])+g*(C[2]-A[2]); ok = (v >= -1e-6)&(g >= -1e-6)&(v+g <= 1+1e-6)&(z > Z[Y, X])
            Z[Y[ok], X[ok]] = z[ok]; I[Y[ok], X[ok]] = np.array(c)*b
    return np.clip(I[::-1], 0, 1)
naranja, gris, neg, azul = (1,.55,.2), (.75,.77,.8), (.3,.32,.36), (.35,.6,.9)
f, c, r, i = F.funda(), F.cabezal(), F.tapa_rotula(), F.iphone()
s = 14
cab = c.rotate((180,0,0)).translate((F.CX,F.CY,-s)); tap = r.rotate((180,0,0)).translate((F.CX,F.CY,-s-F.PIEL-F.H_ANILLO-8))
V = [("Funda, por adentro", ver([(f,naranja)], -70, 50)), ("Con el iPhone, de atrás", ver([(f,naranja),(i,neg)], 90, -89)),
     ("Lado acción / volumen", ver([(f,naranja),(i,neg)], 200, 25)), ("Lado encendido / Control de Cámara", ver([(f,naranja),(i,neg)], -20, 25)),
     ("Despiece: cabezal y tapa con rótula", ver([(f,naranja),(i,neg),(cab,gris),(tap,azul)], -30, -28)), ("Puerto USB-C", ver([(f,naranja),(i,neg)], -90, 12))]
fig, ax = plt.subplots(2, 3, figsize=(17, 12))
for a, (t, im) in zip(ax.flat, V): a.imshow(im); a.set_title(t, fontsize=14); a.axis("off")
fig.tight_layout(); fig.savefig(os.path.join(F.AQUI, "..", "previews", "resumen.png"), dpi=90)
