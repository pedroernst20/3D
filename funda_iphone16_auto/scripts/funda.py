#!/usr/bin/env python3
"""Funda iPhone 16 (PLA, a presión) + cabezal magnético para auto con rótula estándar de 17 mm.
Uso: ../nutrinatvet/portatubos_animales/.venv/bin/python scripts/funda.py
Cotas del teléfono: plano oficial de Apple "iPhone 16 Dimensional Drawings" (mm).
Ejes: X = ancho visto de FRENTE, Y = alto (0 abajo), Z hacia la pantalla; Z=0 es el vidrio trasero."""
import os
import numpy as np, trimesh
from scipy.interpolate import PchipInterpolator
from manifold3d import Manifold, CrossSection, JoinType
AQUI = os.path.dirname(os.path.abspath(__file__)); STL = os.path.join(AQUI, "..", "stl")

# ---------- parámetros ----------
W, L, T = 71.63, 147.64, 7.81        # iPhone 16
HOLG   = 0.20    # holgura por lado (si queda floja 0.12, si no entra 0.30)
PARED  = 1.20    # pared lateral (3 líneas de 0,4)
FONDO  = 1.60    # espalda
BORDE  = 0.80    # cuánto sobresale la pared por encima de la pantalla
LABIO  = 0.40    # cuánto pisa la pestaña al teléfono
D_VENT = 60.0    # ventana para el cabezal
D_CAB  = 58.8    # diámetro del cabezal
D_ANILLO = 56.6  # alojamiento del anillo de imanes (anillos comerciales: 54 a 56 mm)
H_ANILLO = 2.4   # alto disponible para el anillo
PIEL   = 0.60    # plástico entre imán y teléfono
TAPA   = 2.40
CX, CY = W / 2, L - 73.82            # centro MagSafe
N = 128

# ---------- contorno real (perfil de esquina de Apple) ----------
_a = np.array([0, .04, .59, 2.29, 5.24, 9.06, 13.21, 17.40])
_s = np.linspace(0, 1, 8); _t = np.linspace(0, 1, 49)
ex, ey = PchipInterpolator(_s, _a)(_t), PchipInterpolator(_s, _a[::-1])(_t)
def contorno():
    e = np.c_[ex, ey]                                    # esquina inferior izquierda, de arriba hacia la derecha
    p = [e, np.c_[W - ex, ey][::-1], np.c_[W - ex, L - ey], np.c_[ex, L - ey][::-1]]
    return CrossSection([np.vstack(p)])
C0 = contorno()
def off(d): return C0.offset(d, JoinType.Round, 2.0, N) if d else C0
def losa(cs, z0, z1): return cs.extrude(z1 - z0).translate((0, 0, z0))
def tronco(d0, z0, d1, z1, e=1e-3):
    return Manifold.batch_hull([losa(off(d0), z0, z0 + e), losa(off(d1), z1 - e, z1)])
def caja(x0, x1, y0, y1, z0, z1): return Manifold.cube((x1 - x0, y1 - y0, z1 - z0)).translate((x0, y0, z0))
def cil(d, z0, z1, d2=None): return Manifold.cylinder(z1 - z0, d / 2, (d2 or d) / 2, N).translate((0, 0, z0))
def circ(x, y, r): return CrossSection.circle(r, N).translate((x, y))
def x_atras(x): return W - x                              # cotas de la vista trasera -> vista de frente

def recorte_camara():
    r, h = 12.5, 0.5
    x0, x1, y0, y1 = 1.09, 26.16, 1.25, 43.72
    pts = [circ(x_atras(x), L - y, r + h) for x in (x0 + r, x1 - r) for y in (y0 + r, y1 - r)]
    return CrossSection.batch_hull(pts + [circ(x_atras(30.01), L - 22.48, 6.0)]) ^ off(-0.3)

def muesca(lado, c, medio, z):
    """Abertura en la pared, abierta hacia la pantalla y con extremos inclinados. c = distancia desde arriba."""
    y, z1 = L - c, T + BORDE + 1
    a = medio + (z1 - z) * 0.45
    pol = CrossSection([np.array([[y - medio, z], [y + medio, z], [y + a, z1], [y - a, z1]])])
    m = pol.extrude(6).transform(np.array([[0, 0, 1, 0], [1, 0, 0, 0], [0, 1, 0, 0]], float))
    return m.translate((-4.5 if lado == "izq" else W - 1.5, 0, 0))

def funda():
    zt, e = T + BORDE, HOLG + PARED
    cuerpo = tronco(e - .8, -FONDO, e, -FONDO + .8) + losa(off(e), -FONDO + .8, zt)
    raiz = tronco(HOLG - .6, 0, HOLG, .6)                 # chaflán interno que refuerza la base de la pared
    lisa = raiz + losa(off(HOLG), .6, zt + 1)
    z0 = T / 2 + 3.0; z1 = z0 + HOLG + LABIO; z2 = z1 + HOLG + LABIO
    conl = raiz + losa(off(HOLG), .6, z0) + tronco(HOLG, z0, -LABIO, z1) + tronco(-LABIO, z1, HOLG, z2) \
         + losa(off(HOLG), z2 - 1e-3, zt + 1)
    # pestañas sólo en tramos rectos que flexionan
    zonas = [caja(-3, 6, L - 124, L - 78, -1, 20), caja(W - 6, W + 3, L - 80, L - 69, -1, 20),
             caja(W - 6, W + 3, L - 126, L - 114, -1, 20), caja(W - 6, W + 3, L - 42, L - 28, -1, 20),
             caja(CX - 12, CX + 12, L - 6, L + 3, -1, 20)]
    z = zonas[0]
    for q in zonas[1:]: z += q
    m = cuerpo - ((conl ^ z) + (lisa - z))
    m -= losa(recorte_camara(), -FONDO - 1, 1)
    m -= cil(D_VENT, -FONDO - 1, 1).translate((CX, CY, 0))
    m -= cil(D_VENT + 1.2, -FONDO - .01, -FONDO + .6, D_VENT).translate((CX, CY, 0))   # guía de entrada
    m -= muesca("izq", (34.08 - 3.45 + 62.43 + 5.60) / 2, (62.43 + 5.60 - 34.08 + 3.45) / 2 + 1.2, 1.5)  # acción + volumen
    m -= muesca("der", 55.33, 8.85 + 1.2, 1.5)            # encendido
    m -= muesca("der", 96.23, 12.5, 0.0)                  # Control de Cámara (zona libre de Apple: 25 mm)
    # USB-C + parlantes + micrófonos
    m -= caja(17.8, W - 13.4, -4, 3, 0.4, 20)
    return m

def cabezal():
    h = PIEL + H_ANILLO + TAPA
    m = cil(D_CAB - 1.2, 0, .6, D_CAB) + cil(D_CAB, .6, h)
    m -= cil(D_ANILLO, PIEL, h + 1)
    return m + (cil(43, PIEL - .01, PIEL + H_ANILLO) - cil(40.6, 0, 9))   # aro que apoya la tapa

def tapa_rotula():
    m = cil(D_ANILLO - .4, 0, TAPA)
    m += cil(20, TAPA - .01, TAPA + 4.5, 12) + cil(12, TAPA + 4.4, TAPA + 11)
    bola = Manifold.sphere(8.5, N).translate((0, 0, TAPA + 4.5 + 3 + 6.48))
    return m + bola

# ---------- iPhone virtual para comprobar ----------
def iphone():
    prof = [(-3.905, .95), (-3.77, .81), (-3.5, .40), (-3.09, .13), (-2.61, .02), (-2.12, 0), (2.12, 0), (2.61, .02), (3.09, .13), (3.5, .40), (3.77, .81), (3.905, .95)]
    m = Manifold.batch_hull([losa(off(-i), T / 2 + z - (1e-3 if z > 0 else 0), T / 2 + z + (0 if z > 0 else 1e-3)) for z, i in prof])
    r = 12.5
    b = CrossSection.batch_hull([circ(x_atras(x), L - y, r) for x in (1.09 + r, 26.16 - r) for y in (1.25 + r, 43.72 - r)])
    m += losa(b ^ off(-.95), -1.85, .1)
    for y in (13.62, 31.34): m += losa(circ(x_atras(13.62), L - y, 8), -3.48, 0)
    def boton(x, c, s): return caja(x, x + .9, L - c - s, L - c + s, T / 2 - 1.33, T / 2 + 1.33)
    for c, s in ((34.08, 3.45), (48.23, 5.6), (62.43, 5.6)): m += boton(-.45, c, s)
    return m + boton(W - .45, 55.33, 8.85)

def guardar(m, nombre):
    g = m.to_mesh(); t = trimesh.Trimesh(g.vert_properties[:, :3], g.tri_verts, process=True)
    t.apply_translation((0, 0, -t.bounds[0][2])); t.export(os.path.join(STL, nombre + ".stl"))
    print(f"{nombre}: {np.round(t.extents,1)} mm | cerrado={t.is_watertight} | piezas={len(m.decompose())} | {m.volume()*1.24e-3:.1f} g macizo")

if __name__ == "__main__":
    f, c, r, i = funda(), cabezal(), tapa_rotula(), iphone()
    guardar(f, "funda_iphone16"); guardar(c, "cabezal_magnetico"); guardar(r, "tapa_rotula_17mm")
    print("choque funda/teléfono (mm3):", round((f ^ i).volume(), 4))
    cab = c.mirror((0, 0, 1)).translate((CX, CY, 0))
    cab = c.rotate((180, 0, 0)).translate((CX, CY, 0))
    print("choque cabezal/funda:", round((cab ^ f).volume(), 4), "| cabezal/teléfono:", round((cab ^ i).volume(), 4))
    for d in (.3, .6, 1.0):
        print(f"  teléfono levantado {d} mm -> interferencia con pestañas {((f ^ i.translate((0,0,d))).volume()):.2f} mm3")
    print("choque tapa/cabezal:", round((r.translate((0, 0, PIEL + H_ANILLO)) ^ c).volume(), 4))
