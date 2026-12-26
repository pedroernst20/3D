"""Plato antigoteo para maceta cónica. Correr con:  freecad.cmd scripts/plato.py

Maceta: base Ø85,5 · boca Ø115,5 · alto 96,2 mm.
Plato redondo con pared abierta 15° (acompaña la forma de la maceta), fondo de 1,2 mm (6 capas de 0,2)
y 6 nervios radiales de 3 mm que levantan la maceta: el agua corre por debajo y las raíces no quedan en remojo.
Genera stl/plato_maceta.stl (liso) y stl/plato_maceta_deco.stl (con flores, huellitas, perritos y huesos en relieve por fuera).
"""
import math, os
import FreeCAD as App
import Part, MeshPart
V = App.Vector
ROOT = "/home/pedro/3D/plato_maceta"

# --- maceta ---
POT_BASE_D, POT_TOP_D, POT_H = 85.5, 115.5, 96.2
# --- plato ---
CLEAR = 4.75          # juego por lado entre la base de la maceta y el piso del plato
H = 18.0              # alto total
BASE = 1.2            # espesor del fondo
WALL = 2.0            # espesor horizontal de la pared (4 perímetros)
ANG = 15.0            # apertura de la pared respecto de la vertical
F_IN = 3.0            # redondeo interior piso-pared (fácil de limpiar)
F_TOP = 0.8           # redondeo del borde
CH_BOT = 0.5          # chaflán abajo (pata de elefante)
# --- nervios ---
N_RIB, RIB_W, RIB_H = 6, 2.0, 3.0
RIB_R0, RIB_R1 = 14.0, 40.0   # la base de la maceta tiene radio 42,75

t = math.tan(math.radians(ANG))
R0 = POT_BASE_D / 2 + CLEAR                     # radio interior del piso
x_in = lambda z: R0 + (z - BASE) * t            # cara interior de la pared
pts = [V(0, 0, 0), V(x_in(0) + WALL, 0, 0), V(x_in(H) + WALL, 0, H), V(x_in(H), 0, H), V(R0, 0, BASE), V(0, 0, BASE)]
prof = Part.Face(Part.makePolygon(pts + [pts[0]]))
plato = prof.revolve(V(0, 0, 0), V(0, 0, 1), 360)
plato = Part.Solid(Part.Shell(plato.Faces)) if plato.ShapeType != "Solid" else plato

def circ(z, r):
    return [e for e in plato.Edges if isinstance(e.Curve, Part.Circle)
            and abs(e.BoundBox.ZMin - z) < 1e-6 and abs(e.BoundBox.ZMax - z) < 1e-6 and abs(e.Curve.Radius - r) < 1e-3]

plato = plato.makeFillet(F_IN, circ(BASE, R0))
plato = plato.makeFillet(F_TOP, circ(H, x_in(H)) + circ(H, x_in(H) + WALL))
plato = plato.makeChamfer(CH_BOT, circ(0, x_in(0) + WALL))

ribs = []
for k in range(N_RIB):
    b = Part.makeBox(RIB_R1 - RIB_R0, RIB_W, RIB_H + 0.2, V(RIB_R0, -RIB_W / 2, BASE - 0.2))
    b = b.makeFillet(0.6, [e for e in b.Edges if abs(e.BoundBox.ZMin - (BASE + RIB_H)) < 1e-6 and abs(e.BoundBox.ZMax - (BASE + RIB_H)) < 1e-6])
    b.rotate(V(0, 0, 0), V(0, 0, 1), k * 360 / N_RIB)
    ribs.append(b)
plato = plato.fuse(ribs).removeSplitter()

# --- decoración en relieve por fuera: flor, huellita, carita de perro, hueso (x3) ---
REL = 0.8             # altura del relieve (sólo hacia afuera: la pared interior no se toca)
Z_DECO = 9.25         # altura del centro de los dibujos
N_DECO = 12

def disk(cx, cy, r):
    return Part.Face(Part.Wire(Part.makeCircle(r, V(cx, cy, 0))))

def oval(cx, cy, a, b, ang=0):
    """Elipse con semieje a en la dirección ang (grados) y semieje b perpendicular."""
    if a < b: a, b, ang = b, a, ang + 90
    f = Part.Face(Part.Wire(Part.Ellipse(V(0, 0, 0), a, b).toShape()))
    f.rotate(V(0, 0, 0), V(0, 0, 1), ang); f.translate(V(cx, cy, 0)); return f

def join(faces, holes=(), scale=1.0, rot=0):
    s = faces[0].fuse(faces[1:]) if len(faces) > 1 else faces[0]
    if holes: s = s.cut(holes)
    s = s.removeSplitter(); s.scale(scale); s.rotate(V(0, 0, 0), V(0, 0, 1), rot); return s

def flor():
    pet = [oval(3.8 * math.cos(math.radians(90 + 72 * k)), 3.8 * math.sin(math.radians(90 + 72 * k)), 2.4, 1.75, 90 + 72 * k) for k in range(5)]
    return join([disk(0, 0, 1.9)] + pet, [disk(0, 0, 0.8)], 1.05)

def huella():
    pads = [oval(0, -2.1, 3.3, 2.6), oval(-3.9, 1.5, 1.9, 1.35, 115), oval(-1.35, 3.4, 1.9, 1.35, 100),
            oval(1.35, 3.4, 1.9, 1.35, 80), oval(3.9, 1.5, 1.9, 1.35, 65)]
    return join(pads, scale=1.1)

def perro():
    """Cabeza redonda con orejas caídas separadas por una ranura (si se tocan parece un fantasma)."""
    R, GAP = 3.8, 0.7
    orejas = [oval(s * 4.9, -0.9, 4.2, 1.9, 90 + s * 18).cut(disk(0, 0, R + GAP)) for s in (-1, 1)]
    return join([disk(0, 0, R)] + orejas, [disk(-1.45, 0.9, 0.65), disk(1.45, 0.9, 0.65), oval(0, -0.9, 1.35, 0.8)], 1.1)

def hueso():
    b = [Part.makePlane(8.0, 2.4, V(-4.0, -1.2, 0))] + [disk(sx * 4.0, sy * 1.15, 1.6) for sx in (-1, 1) for sy in (-1, 1)]
    return join(b, rot=25)

z0, z1 = 1.5, H - F_TOP - 0.3
x_out = lambda z: x_in(z) + WALL
ring_pts = [V(x_out(z0) - 0.3, 0, z0), V(x_out(z0) + REL, 0, z0), V(x_out(z1) + REL, 0, z1), V(x_out(z1) - 0.3, 0, z1)]
ring = Part.Face(Part.makePolygon(ring_pts + [ring_pts[0]])).revolve(V(0, 0, 0), V(0, 0, 1), 360)
ring = Part.Solid(Part.Shell(ring.Faces)) if ring.ShapeType != "Solid" else ring

plano = plato
motivos = [flor, huella, perro, hueso]
deco = []
for k in range(N_DECO):
    m = motivos[k % len(motivos)]()
    m.rotate(V(0, 0, 0), V(1, 0, 0), 90)          # plano XY -> XZ (mirando hacia -Y)
    m.translate(V(0, 0, Z_DECO))
    p = m.extrude(V(0, -80, 0)).common(ring)       # proyección horizontal sobre la pared
    p.rotate(V(0, 0, 0), V(0, 0, 1), k * 360 / N_DECO)
    deco.append(p)
plato = plato.fuse(deco).removeSplitter()

# --- chequeos ---
z_pot = BASE + RIB_H
r_pot_top_rim = POT_BASE_D / 2 + (H - z_pot) * (POT_TOP_D - POT_BASE_D) / 2 / POT_H
area = math.pi * R0 ** 2
cap = sum(math.pi * x_in(BASE + (i + .5) * 0.1) ** 2 * 0.1 for i in range(int((H - BASE) / 0.1))) / 1000
print(f"maceta apoya a z={z_pot:.1f}; en el borde la maceta tiene r={r_pot_top_rim:.1f} y el plato r={x_in(H):.1f} (juego {x_in(H)-r_pot_top_rim:.1f} mm)")
print(f"agua bajo la maceta (hasta los nervios): {area*RIB_H/1000:.0f} ml · capacidad hasta el borde: {cap:.0f} ml")

os.makedirs(ROOT + "/stl", exist_ok=True)
for shp, name in [(plano, "plato_maceta.stl"), (plato, "plato_maceta_deco.stl")]:
    m = MeshPart.meshFromShape(Shape=shp, LinearDeflection=0.02, AngularDeflection=0.1, Relative=False)
    m.write(ROOT + "/stl/" + name); bb = shp.BoundBox
    print(f"OK stl/{name} {bb.XLength:.1f} x {bb.YLength:.1f} x {bb.ZLength:.1f} mm  vol={shp.Volume/1000:.2f} cm3  "
          f"valido={shp.isValid()} solid={m.isSolid()} nonmanifold={m.hasNonManifolds()}", flush=True)
