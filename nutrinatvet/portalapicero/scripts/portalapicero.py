"""Portalápices con el logo, mínimo filamento. Correr con:  freecad.cmd scripts/portalapicero.py

Genera:
  stl/portalapicero.stl           -> 1 color: logo en relieve sobre el frente (se imprime parado).
  stl/bicolor/vaso.stl            -> 2 colores: vaso liso con un aro guía en el frente (parado, 1 color).
  stl/bicolor/medalla.stl         -> medalla Ø48 con el logo (acostada, cambio de color en la capa de 1,4 mm).
Vaso en arco (atrás redondo, frente plano, apoyo 70 x 70 mm), pared de 0,8 mm (2 líneas con pico 0,4), base de 1,2 mm.
"""
import json, math, os
import FreeCAD as App
import Part, MeshPart
V = App.Vector
ROOT = "/home/pedro/3D/nutrinatvet/portalapicero"

H, WALL, BASE = 85.0, 0.8, 1.2
R, DF, R_FRONT = 35.0, 35.0, 8.0   # atrás medio círculo R; el frente plano está a DF del centro (apoyo 70 x 70)
# --- 1 color ---
LOGO1, RELIEF1 = 44.0, 0.6
# --- 2 colores ---
MED_R, MED_T, MED_REL, MED_LOGO, MED_RIM = 24.0, 1.2, 0.6, 43.0, 1.2   # medalla (relieve 0,6 = 3 capas: menos viajes = menos hilos)
GUIDE_GAP, GUIDE_W, GUIDE_H = 0.2, 1.0, 0.8                            # aro guía en el vaso
LOGO_Z = H / 2 + 4

polys = json.load(open(ROOT + "/build/logo_rings.json"))
pts = [p for rings in polys for ring in rings for p in ring]
xs = [p[0] for p in pts]; ys = [p[1] for p in pts]
CX, CY = (min(xs) + max(xs)) / 2, (min(ys) + max(ys)) / 2
SPAN = max(max(xs) - min(xs), max(ys) - min(ys))

def logo_faces(diam):
    """Caras del logo en el plano XY, centradas en el origen."""
    s = diam / SPAN; out = []
    for rings in polys:
        wires = []
        for ring in rings:
            q = [V((x - CX) * s, (y - CY) * s, 0) for x, y in ring]; q.append(q[0])
            wires.append(Part.makePolygon(q))
        out.append(Part.makeFace(wires, "Part::FaceMakerBullseye"))
    return out

def ring_face(r_out, r_in):
    return Part.Face(Part.Wire(Part.makeCircle(r_out))).cut(Part.Face(Part.Wire(Part.makeCircle(r_in)))).Faces[0]

def to_front(face, d0, z):
    """Lleva una cara del plano XY al frente plano del vaso (plano y = -d0), mirando hacia -Y."""
    f = face.copy(); f.rotate(V(0, 0, 0), V(1, 0, 0), 90); f.translate(V(0, -d0, z)); return f

def cup():
    """Planta en arco: medio círculo atrás + rectángulo adelante (frente plano a DF), esquinas de adelante redondeadas."""
    d0 = DF
    outer = Part.Face(Part.Wire(Part.makeCircle(R))).fuse(Part.makePlane(2 * R, DF, V(-R, -DF, 0))).removeSplitter().Faces[0]
    outer = outer.makeOffset2D(-R_FRONT, join=0).makeOffset2D(R_FRONT, join=0)
    inner = outer.makeOffset2D(-WALL, join=0)
    c = outer.extrude(V(0, 0, H)).cut(inner.translated(V(0, 0, BASE)).extrude(V(0, 0, H)))
    c = c.makeChamfer(0.4, [e for e in c.Edges if e.BoundBox.ZMax < 1e-6])
    return c, d0

def export(shape, path):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    m = MeshPart.meshFromShape(Shape=shape, LinearDeflection=0.02, AngularDeflection=0.1, Relative=False)
    m.write(path); bb = shape.BoundBox
    print(f"OK {os.path.relpath(path, ROOT):28s} {bb.XLength:5.1f} x {bb.YLength:5.1f} x {bb.ZLength:5.1f} mm  "
          f"vol={shape.Volume/1000:5.2f} cm3  valido={shape.isValid()} solid={m.isSolid()} nonmanifold={m.hasNonManifolds()}", flush=True)

# ---------- 1 color ----------
c1, d1 = cup()
c1 = c1.fuse([to_front(f, d1, LOGO_Z).extrude(V(0, -RELIEF1, 0)) for f in logo_faces(LOGO1)])
export(c1, ROOT + "/stl/portalapicero.stl")

# ---------- 2 colores ----------
g_in = MED_R + GUIDE_GAP
c2, d2 = cup()
c2 = c2.fuse(to_front(ring_face(g_in + GUIDE_W, g_in), d2, LOGO_Z).extrude(V(0, -GUIDE_H, 0)))
export(c2, ROOT + "/stl/bicolor/vaso.stl")

disc = Part.Face(Part.Wire(Part.makeCircle(MED_R))).extrude(V(0, 0, MED_T))
disc = disc.makeChamfer(0.3, [e for e in disc.Edges if e.BoundBox.ZMax < 1e-6])
rel = [f.translated(V(0, 0, MED_T)).extrude(V(0, 0, MED_REL))
       for f in logo_faces(MED_LOGO) + [ring_face(MED_R, MED_R - MED_RIM)]]
export(disc.fuse(rel).removeSplitter(), ROOT + "/stl/bicolor/medalla.stl")

# ---------- 2 colores, todo en una sola impresión ----------
# Vaso parado + medalla acostada en la misma cama: un solo cambio de color en la capa de 1,4 mm.
GAP = 12.0
v = c2.copy(); bv = v.BoundBox; v.translate(V(-bv.XMax - GAP / 2, -bv.Center.y, -bv.ZMin))
md = disc.fuse(rel).removeSplitter(); bm = md.BoundBox; md.translate(V(-bm.XMin + GAP / 2, -bm.Center.y, -bm.ZMin))
export(Part.makeCompound([v, md]), ROOT + "/stl/bicolor/portalapicero_2colores_juntos.stl")
