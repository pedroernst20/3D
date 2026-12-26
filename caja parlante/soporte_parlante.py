# Soporte para parlante 6.5" — una sola pieza, el parlante se apoya desde arriba.
# Correr:  freecad.cmd soporte_parlante.py
# Medidas en mm. Se imprime parado tal como sale (base sobre la cama), sin soportes:
# el apoyo interno del aro es un cono a 45 grados.

import os
import FreeCAD as App
import Part, MeshPart

OUT = os.path.dirname(os.path.abspath(__file__))

# ---------------- Parlante (medido) ----------------
D_ARO      = 168.4    # diametro exterior del aro
ALTO_PARL  = 66.5     # alto maximo total

# ---------------- Soporte ----------------
D_EXT      = 176.0    # diametro exterior
T_PARED    = 3.0
T_ARO      = 4.0      # espesor del apoyo en el borde del calado
D_CALADO   = 140.0    # agujero por donde pasa la canasta (VERIFICAR)
LUZ_IMAN   = 8.0      # espacio entre el iman y la mesa
Z_APOYO    = ALTO_PARL + LUZ_IMAN   # altura de la cara donde apoya el aro = 74.5

# Borde que centra el parlante (0 para sacarlo)
LABIO_ALTO = 2.5
JUEGO_ARO  = 0.8      # holgura radial alrededor del aro del parlante

# Huecos para cables (arcos en la base)
N_ARCOS    = 2
ARCO_AN    = 26.0
ARCO_ALTO  = 18.0

Z = App.Vector(0, 0, 1)
X = App.Vector(1, 0, 0)
O = App.Vector(0, 0, 0)
R_EXT = D_EXT / 2
R_INT = R_EXT - T_PARED
R_CAL = D_CALADO / 2
R_LABIO = D_ARO / 2 + JUEGO_ARO


def cil(r, z0, h):
    return Part.makeCylinder(r, h, App.Vector(0, 0, z0), Z)


H = Z_APOYO + LABIO_ALTO
s = cil(R_EXT, 0, H)

# interior: cilindro + cono a 45 grados que forma el apoyo
z_cono = Z_APOYO - T_ARO - (R_INT - R_CAL)
s = s.cut(cil(R_INT, -1, z_cono + 1.01))
s = s.cut(Part.makeCone(R_INT, R_CAL, R_INT - R_CAL, App.Vector(0, 0, z_cono), Z))
s = s.cut(cil(R_CAL, z_cono, H))

# hueco del aro del parlante (deja el borde que lo centra)
if LABIO_ALTO > 0:
    s = s.cut(cil(R_LABIO, Z_APOYO, H))

# arcos en la base: forma de gota truncada para imprimir sin soporte
r = ARCO_AN / 2
zc = ARCO_ALTO - r
largo = R_EXT + 5
for i in range(N_ARCOS):
    circ = Part.makeCylinder(r, largo, App.Vector(0, 0, zc), X)
    rect = Part.makeBox(largo, 2 * r, zc + 1, App.Vector(0, -r, -1))
    rombo = Part.makeBox(largo, 2 * r, 2 * r, App.Vector(0, -r, -r))
    rombo.rotate(O, X, 45)
    rombo.translate(App.Vector(0, 0, zc))
    techo = Part.makeBox(largo, 4 * r, zc + r + 1, App.Vector(0, -2 * r, -1))
    arco = circ.fuse(rect).fuse(rombo.common(techo))
    arco.rotate(O, Z, 360.0 / N_ARCOS * i)
    s = s.cut(arco)

# chaflanes: base (pata de elefante) y entrada del borde
ab = [e for e in s.Edges if hasattr(e.Curve, "Radius")
      and abs(e.Curve.Radius - R_EXT) < 1e-3 and abs(e.BoundBox.ZMax) < 1e-6]
s = s.makeChamfer(0.6, ab)
if LABIO_ALTO > 0:
    ar = [e for e in s.Edges if hasattr(e.Curve, "Radius")
          and abs(e.Curve.Radius - R_LABIO) < 1e-3 and abs(e.BoundBox.ZMin - H) < 1e-6]
    s = s.makeChamfer(1.0, ar)
s = s.removeSplitter()

# ================= CHEQUEOS =================
bb = s.optimalBoundingBox()
print(f"soporte: valido={s.isValid()} solidos={len(s.Solids)} vol={s.Volume/1000:.1f} cm3 "
      f"bbox={bb.XLength:.1f} x {bb.YLength:.1f} x {bb.ZLength:.1f}")
print(f"apoyo a z={Z_APOYO}, cono desde z={z_cono}, luz iman-mesa={LUZ_IMAN}")

m = MeshPart.meshFromShape(Shape=s, LinearDeflection=0.05, AngularDeflection=0.2)
print(f"malla: triangulos={m.CountFacets} solido={m.isSolid()} "
      f"nonmanifold={m.hasNonManifolds()} autointerseccion={m.hasSelfIntersections()}")
m.write(os.path.join(OUT, "soporte_parlante.stl"))
s.exportStep(os.path.join(OUT, "soporte_parlante.step"))
print("listo")
