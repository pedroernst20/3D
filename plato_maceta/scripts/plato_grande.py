"""Plato antigoteo con patas para maceta grande de piso. Correr con:  freecad.cmd scripts/plato_grande.py

Maceta: base Ø175 · boca Ø240 · alto 190 mm (con tierra mojada pesa ~8-10 kg).
- Plato como el chico (pared abierta 15°, nervios arriba que levantan la maceta), con el fondo a HF mm del piso.
- Por fuera la pared baja hasta el piso con 12 arcos: quedan 12 patitas y circula aire por abajo.
- Debajo del fondo, barras paralelas cada 20 mm apoyadas en el piso: reparten el peso de la maceta
  (el fondo no trabaja a flexión) y permiten imprimir el fondo como puentes cortos de 18 mm, sin soportes.
  Las barras tienen muescas para que el aire pase de una celda a otra.
"""
import math, os
import FreeCAD as App
import Part, MeshPart
V = App.Vector
ROOT = "/home/pedro/3D/plato_maceta"

POT_BASE_D, POT_TOP_D, POT_H = 175.0, 240.0, 190.0
CLEAR = 4.5           # juego por lado entre la base de la maceta y el piso del plato
HF = 6.0              # altura de las patas (aire entre el fondo y el piso)
H = 24.0              # alto del plato propiamente dicho (desde abajo del fondo hasta el borde)
BASE = 1.44           # fondo: 6 capas de 0,24
WALL = 2.0            # pared (4 perímetros)
SKIRT = 2.4           # espesor de la pollera/patas
ANG = 15.0
F_IN, F_TOP, CH_BOT = 4.0, 0.8, 0.6
# nervios de arriba (donde apoya la maceta)
N_RIB, RIB_W, RIB_H, RIB_R0, RIB_R1 = 8, 2.4, 3.0, 25.0, 82.0
# arcos de la pollera
N_ARC, ARC_W, ARC_CH = 12, 22.0, 6.0   # arcos trapezoidales: costados a 45° y techo plano de 10 mm (puente corto, sin voladizos)
# barras de abajo
BAR_PITCH, BAR_W = 20.0, 2.4
NOTCH_W, NOTCH_H, NOTCH_Y = 10.0, 3.0, (-60.0, 0.0, 60.0)

t = math.tan(math.radians(ANG))
ZF = HF + BASE                                   # cara de arriba del fondo
ZT = HF + H                                      # borde
R0 = POT_BASE_D / 2 + CLEAR
x_in = lambda z: R0 + (z - ZF) * t
x_out = lambda z: x_in(z) + WALL

def rev(pts):
    s = Part.Face(Part.makePolygon(pts + [pts[0]])).revolve(V(0, 0, 0), V(0, 0, 1), 360)
    return s if s.ShapeType == "Solid" else Part.Solid(Part.Shell(s.Faces))

def circ(shape, z, r):
    return [e for e in shape.Edges if isinstance(e.Curve, Part.Circle)
            and abs(e.BoundBox.ZMin - z) < 1e-6 and abs(e.BoundBox.ZMax - z) < 1e-6 and abs(e.Curve.Radius - r) < 1e-3]

# cuerpo: sólido exterior - cavidad de arriba - hueco de abajo (dentro de la pollera)
outer = rev([V(0, 0, 0), V(x_out(0), 0, 0), V(x_out(ZT), 0, ZT), V(0, 0, ZT)])
cav = rev([V(0, 0, ZF), V(R0, 0, ZF), V(x_in(ZT + 1), 0, ZT + 1), V(0, 0, ZT + 1)])
under = rev([V(0, 0, -1), V(x_out(-1) - SKIRT, 0, -1), V(x_out(HF) - SKIRT, 0, HF), V(0, 0, HF)])
p = outer.cut(cav).cut(under)
p = p.makeFillet(F_IN, circ(p, ZF, R0))
p = p.makeFillet(F_TOP, circ(p, ZT, x_in(ZT)) + circ(p, ZT, x_out(ZT)))
p = p.makeChamfer(CH_BOT, circ(p, 0, x_out(0)))

# arcos en la pollera -> patitas
arcs = []
for k in range(N_ARC):
    b = Part.makeBox(ARC_W, 40, HF + 1, V(-ARC_W / 2, -x_out(0) - 15, -1))
    b = b.makeChamfer(ARC_CH, [e for e in b.Edges if abs(e.BoundBox.ZMin - HF) < 1e-6 and abs(e.BoundBox.ZMax - HF) < 1e-6
                             and e.BoundBox.YLength > 1])
    b.rotate(V(0, 0, 0), V(0, 0, 1), (k + 0.5) * 360 / N_ARC)
    arcs.append(b)
p = p.cut(arcs)

# barras de abajo (dentro de la pollera, pegadas a ella y al fondo)
inside = rev([V(0, 0, 0), V(x_out(0) - SKIRT + 0.3, 0, 0), V(x_out(HF) - SKIRT + 0.3, 0, HF + 0.3), V(0, 0, HF + 0.3)])
bars = []
nb = int((x_out(0)) // BAR_PITCH)
for i in range(-nb, nb + 1):
    b = Part.makeBox(BAR_W, 2 * x_out(0), HF + 0.3, V(i * BAR_PITCH - BAR_W / 2, -x_out(0), 0)).common(inside)
    if b.Volume < 1: continue
    b = b.cut([Part.makeBox(BAR_W + 2, NOTCH_W, NOTCH_H + 1, V(i * BAR_PITCH - BAR_W / 2 - 1, y - NOTCH_W / 2, -1)) for y in NOTCH_Y])
    bars.append(b)
p = p.fuse(bars)

# nervios de arriba
ribs = []
for k in range(N_RIB):
    b = Part.makeBox(RIB_R1 - RIB_R0, RIB_W, RIB_H + 0.2, V(RIB_R0, -RIB_W / 2, ZF - 0.2))
    b = b.makeFillet(0.6, [e for e in b.Edges if abs(e.BoundBox.ZMin - (ZF + RIB_H)) < 1e-6 and abs(e.BoundBox.ZMax - (ZF + RIB_H)) < 1e-6])
    b.rotate(V(0, 0, 0), V(0, 0, 1), 22.5 + k * 360 / N_RIB)
    ribs.append(b)
p = p.fuse(ribs).removeSplitter()

# chequeos
z_pot = ZF + RIB_H
r_pot = POT_BASE_D / 2 + (ZT - z_pot) * (POT_TOP_D - POT_BASE_D) / 2 / POT_H
cap = sum(math.pi * x_in(ZF + (i + .5) * 0.1) ** 2 * 0.1 for i in range(int((ZT - ZF) / 0.1))) / 1e6
print(f"en el borde: maceta r={r_pot:.1f}, plato r={x_in(ZT):.1f} (juego {x_in(ZT) - r_pot:.1f} mm) · capacidad {cap:.2f} l "
      f"· bajo la maceta {math.pi * R0**2 * RIB_H / 1e6:.2f} l · {len(bars)} barras")
os.makedirs(ROOT + "/stl", exist_ok=True)
m = MeshPart.meshFromShape(Shape=p, LinearDeflection=0.03, AngularDeflection=0.1, Relative=False)
m.write(ROOT + "/stl/plato_grande.stl"); bb = p.BoundBox
print(f"OK stl/plato_grande.stl {bb.XLength:.1f} x {bb.YLength:.1f} x {bb.ZLength:.1f} mm  vol={p.Volume/1000:.1f} cm3  "
      f"valido={p.isValid()} solid={m.isSolid()} nonmanifold={m.hasNonManifolds()}", flush=True)
