"""Gradilla para 12 tubos de ensayo (2 filas x 6), versión de MÍNIMO FILAMENTO. Correr con:
    freecad.cmd scripts/gradilla.py

Forma de "C" (vista de costado): placa superior con agujeros + pared trasera + base con asientos.
Adelante queda abierta (se ven los tubos). Se imprime ACOSTADA sobre la pared trasera, en una sola pieza:
- sin soportes ni puentes: los agujeros son "gota" (techo a 45°) y los calados son rombos,
- el STL ya sale orientado para imprimir.
Coordenadas de diseño (en uso): X largo, Y profundidad (0 = atrás), Z alto.
"""
import os, math
import FreeCAD as App
import Part, MeshPart
V = App.Vector
ROOT = "/home/pedro/3D/nutrinatvet/gradilla_tubos"

PRESETS = {   # tubo: Ø nominal | d: agujero | pitch: entre centros | H: alto total
    "13mm": dict(tubo=13, d=14.5, pitch=22.0, H=42.0),
    "16mm": dict(tubo=16, d=17.5, pitch=25.0, H=55.0),
    "18mm": dict(tubo=18, d=19.5, pitch=27.0, H=60.0),
}
COLS, ROWS = 6, 2
T_TOP = 2.0      # placa superior
T_BASE = 2.0     # base
T_BACK = 1.6     # pared trasera (va contra la cama)
T_END = 2.0      # laterales
M_BACK, M_FRONT, M_SIDE = 5.0, 6.0, 5.0   # márgenes entre agujeros y bordes
SEAT = 0.6       # Ø del asiento en la base = SEAT * d (el fondo redondo del tubo apoya en el borde)
R_CORNER = 5.0

def teardrop(cx, cy, r, z0, h, cut=1.2):
    """Agujero en gota con la punta hacia +Y (= hacia arriba al imprimir), truncada a cut*r del centro."""
    k = r / math.sqrt(2)
    pl, pr = V(cx - k, cy + k, z0), V(cx + k, cy + k, z0)          # tangentes a 45°
    yt = cy + cut * r
    w = r * math.sqrt(2) - cut * r                                  # medio ancho del techo plano
    arc = Part.Arc(pr, V(cx, cy - r, z0), pl).toShape()            # arco de 270° por abajo
    wire = Part.Wire([arc, Part.makeLine(pl, V(cx - w, yt, z0)), Part.makeLine(V(cx - w, yt, z0), V(cx + w, yt, z0)),
                      Part.makeLine(V(cx + w, yt, z0), pr)])
    return Part.Face(wire).extrude(V(0, 0, h))

def diamond(cx, cy, hd, z0, h):
    return Part.Face(Part.makePolygon([V(cx + hd, cy, z0), V(cx, cy + hd, z0), V(cx - hd, cy, z0),
                                       V(cx, cy - hd, z0), V(cx + hd, cy, z0)])).extrude(V(0, 0, h))

def plate_xy(L, D, r, z0, t):
    """Placa con las esquinas de adelante redondeadas (atrás rectas, pegan a la pared trasera)."""
    b = Part.makeBox(L, D, t, V(0, 0, z0))
    for x in (r, L - r):
        b = b.cut(Part.makeBox(r, r, t, V(x - (r if x == r else 0), D - r, z0)))
        b = b.fuse(Part.makeCylinder(r, t, V(x, D - r, z0)))
    return b.removeSplitter()

def build(p):
    d, P, H = p["d"], p["pitch"], p["H"]
    r = d / 2
    L = 2 * T_END + 2 * M_SIDE + (COLS - 1) * P + d
    D = T_BACK + M_BACK + (ROWS - 1) * P + d + M_FRONT
    xs = [T_END + M_SIDE + r + i * P for i in range(COLS)]
    ys = [T_BACK + M_BACK + r + j * P for j in range(ROWS)]

    top = plate_xy(L, D, R_CORNER, H - T_TOP, T_TOP)
    base = plate_xy(L, D, R_CORNER, 0, T_BASE)
    back = Part.makeBox(L, T_BACK, H, V(0, 0, 0))
    ends = [Part.makeBox(T_END, D - R_CORNER, H, V(x, 0, 0)) for x in (0, L - T_END)]
    body = base.fuse([top, back] + ends)

    cut = []
    for x in xs:
        for y in ys:
            cut.append(teardrop(x, y, r, H - T_TOP - 0.5, T_TOP + 1))            # agujero del tubo
            cut.append(teardrop(x, y, SEAT * r, -0.5, T_BASE + 1))               # asiento
    # rombos de aligerado entre cada 4 agujeros (placa superior y base)
    yc = (ys[0] + ys[1]) / 2
    for a, b in zip(xs, xs[1:]):
        xc = (a + b) / 2
        hd_top = min(P - (r + 1.6) * math.sqrt(2), P / 2)              # deja >= 1,6 mm de pared al agujero
        hd_base = min(P - (SEAT * r + 2.0) * math.sqrt(2), P / 2 - 1)
        cut.append(diamond(xc, yc, hd_top, H - T_TOP - 0.5, T_TOP + 1))
        cut.append(diamond(xc, yc, hd_base, -0.5, T_BASE + 1))
    # ventanas en la pared trasera (va sobre la cama: cualquier forma imprime bien)
    wz0, wz1 = T_BASE + 6, H - T_TOP - 6
    for i in range(COLS):
        x0 = xs[i] - P / 2 + 3 if i > 0 else T_END + 4
        x1 = xs[i] + P / 2 - 3 if i < COLS - 1 else L - T_END - 4
        win = Part.Face(Part.Wire(Part.makePolygon([V(x0, 0, wz0), V(x1, 0, wz0), V(x1, 0, wz1), V(x0, 0, wz1), V(x0, 0, wz0)])))
        box = win.extrude(V(0, T_BACK + 1, 0)); box.translate(V(0, -0.5, 0))
        rr = min(4.0, (x1 - x0) / 2 - 0.1)
        edges = [e for e in box.Edges if abs(e.BoundBox.YMax - e.BoundBox.YMin) > 1]
        cut.append(box.makeFillet(rr, edges))
    # calado en los laterales: "casita" con la punta hacia +Y (arriba al imprimir)
    for x0 in (-0.5, L - T_END - 0.5):
        y0, y1 = T_BACK + 6, D - R_CORNER - 6
        z0, z1 = T_BASE + 6, H - T_TOP - 6
        zm = (z0 + z1) / 2; half = (z1 - z0) / 2
        y_sh = y1 - half                                   # donde arranca la punta a 45°
        pts = [V(x0, y0, z0), V(x0, y_sh, z0), V(x0, y1, zm), V(x0, y_sh, z1), V(x0, y0, z1), V(x0, y0, z0)]
        if y_sh > y0:
            cut.append(Part.Face(Part.makePolygon(pts)).extrude(V(T_END + 1, 0, 0)))
    body = body.cut(Part.makeCompound(cut)).removeSplitter()
    return body, (L, D, H)

def to_print(shape):
    """Acostada sobre la pared trasera: Y de diseño pasa a ser Z de impresión."""
    s = shape.copy()
    s.rotate(V(0, 0, 0), V(1, 0, 0), 90)
    bb = s.BoundBox; s.translate(V(-bb.XMin, -bb.YMin, -bb.ZMin))
    return s

def export(shape, path):
    m = MeshPart.meshFromShape(Shape=shape, LinearDeflection=0.02, AngularDeflection=0.15, Relative=False)
    m.write(path)
    return m

os.makedirs(ROOT + "/stl", exist_ok=True); os.makedirs(ROOT + "/build", exist_ok=True)
for name, p in PRESETS.items():
    s, (L, D, H) = build(p)
    m = export(to_print(s), f"{ROOT}/stl/gradilla_12_tubos_{name}.stl")
    export(s, f"{ROOT}/build/uso_{name}.stl")          # misma pieza parada, solo para las vistas previas
    print(f"[{name}] tubos Ø{p['tubo']} (agujero Ø{p['d']})  {L:.0f} x {D:.0f} x {H:.0f} mm  "
          f"vol={s.Volume/1000:.1f} cm3 (~{s.Volume/1000*1.24:.0f} g macizo)  valido={s.isValid()} "
          f"solid={m.isSolid()} nonmanifold={m.hasNonManifolds()}", flush=True)
