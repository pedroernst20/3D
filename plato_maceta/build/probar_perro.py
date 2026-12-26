import math, FreeCAD as App, Part, MeshPart
V = App.Vector
def disk(cx, cy, r): return Part.Face(Part.Wire(Part.makeCircle(r, V(cx, cy, 0))))
def oval(cx, cy, a, b, ang=0):
    if a < b: a, b, ang = b, a, ang + 90
    f = Part.Face(Part.Wire(Part.Ellipse(V(0, 0, 0), a, b).toShape())); f.rotate(V(0,0,0), V(0,0,1), ang); f.translate(V(cx, cy, 0)); return f
def perro(R=3.8, ex=4.9, ey=-0.9, ea=4.2, eb=1.9, tilt=18, gap=0.7):
    cab = disk(0, 0, R)
    orejas = [oval(s * ex, ey, ea, eb, 90 + s * tilt).cut(disk(0, 0, R + gap)) for s in (-1, 1)]
    cab = cab.cut([disk(-1.45, 0.9, 0.65), disk(1.45, 0.9, 0.65), oval(0, -1.2, 1.15, 0.8)])
    return cab.fuse(orejas).removeSplitter()
vs = [perro(), perro(R=3.6, ex=4.6, ey=-0.4, ea=4.0, eb=1.8, tilt=25), perro(R=3.9, ex=5.0, ey=-1.6, ea=3.6, eb=2.0, tilt=10, gap=0.6)]
sol = []
for i, v in enumerate(vs):
    s = v.extrude(V(0, 0, 1)); s.translate(V(i * 18, 0, 0)); sol.append(s)
    bb = v.BoundBox; print(i, f"{bb.XLength:.1f} x {bb.YLength:.1f}")
MeshPart.meshFromShape(Shape=Part.makeCompound(sol), LinearDeflection=0.01, AngularDeflection=0.1, Relative=False).write("/home/pedro/3D/plato_maceta/build/perros.stl")
