"""Paso 2: genera los llaveros en FreeCAD (correr con:  freecad.cmd scripts/02_generar_llavero.py)

Unidades: mm. Cara superior (+Z) = lado del logo.
Genera dos variantes:
  A) 1 pieza  : logo + aro en relieve arriba (cambio de color), teléfono grabado (hundido) en la cara de la cama.
  B) 2 piezas : dos mitades impresas con el relieve hacia arriba, se pegan espalda con espalda.
"""
import json, math, os, sys, time
import FreeCAD as App
import Part, Mesh, MeshPart

ROOT = "/home/pedro/3D/nutrinatvet/llaveros"
BUILD = ROOT + "/build"
OUT = ROOT + "/stl"
FONT = BUILD + "/LiberationSans-Bold.ttf"
V = App.Vector

# ----------------------------- parámetros -----------------------------
R = 25.0            # radio del medallón (Ø50)
TAB_R = 5.5         # radio de la oreja del aro
TAB_Y = 28.0        # centro de la oreja / agujero
HOLE_D = 4.5        # agujero para la argolla
FILLET = 3.0        # redondeo de la unión medallón-oreja
LOGO_D = 45.0       # diámetro exterior del logo
RIM_W = 1.3         # ancho del aro perimetral en relieve
RELIEF = 0.6        # altura del relieve (logo, aro, texto en 2 piezas). 0,6 = 3 capas: menos viajes = menos hilos

T_ONE = 3.0         # espesor base, versión 1 pieza
DEBOSS = 0.6        # profundidad del grabado del teléfono (cara de cama)
DEBOSS_1C = 1.0     # versión "1 solo cambio de color": grabado más profundo = más sombra, se lee mejor sin color

T_HALF = 1.6        # espesor base de cada mitad, versión 2 piezas
DOWEL_D = 1.95      # agujeros para clavijas de filamento 1,75
DOWEL_DEPTH = 0.8
DOWELS = [(-14.0, -10.0), (14.0, -10.0)]   # simétricos: coinciden al dar vuelta la mitad

LINE1, LINE2 = "351", "632-5796"
H1, H2 = 5.5, 6.5   # alto de los números (línea 1 y 2)
Y1, Y2 = 0.5, -9.5  # centro vertical de cada línea
MAXW2 = 37.0        # ancho máximo de la línea 2
PAW_Y, PAW_S = 10.5, 1.0

# --- variante 1 pieza + tapa encastrable con el número en relieve ---
LABEL_W, LABEL_H, LABEL_R, LABEL_Y = 42.0, 19.0, 6.0, -4.5   # placa (vista desde el lado teléfono)
INS_PLATE = 0.8     # espesor de la placa de la tapa
INS_NUM = 0.8       # alto de los números sobre la placa
POCKET = INS_PLATE + INS_NUM   # profundidad del bolsillo: números al ras con el borde
FIT = 0.15          # juego por lado entre tapa y bolsillo
INS_CHAMFER = 0.3   # chaflán en el borde de abajo de la tapa (entra más fácil, compensa pata de elefante)
DEBOSS_T = 0.8      # profundidad de huella y surco en esta variante (= altura del 1er cambio de color)
H1T, H2T, GAP_T, MAXW2_T = 5.5, 6.5, 2.3, 36.0
PAW_Y_T = 13.0

LIN_DEFL = 0.01
EXPORT_STEP = False   # el STEP del logo tarda ~6 min; no hace falta para imprimir
T0 = time.time()
def log(*a):
    print("[%5.0fs]" % (time.time() - T0), *a); sys.stdout.flush()

# ----------------------------- helpers -----------------------------
def circle_face(r, cx=0.0, cy=0.0):
    return Part.Face(Part.Wire(Part.makeCircle(r, V(cx, cy, 0))))

def ellipse_face(a, b, cx, cy, ang_deg=0.0):
    e = Part.Ellipse(V(0, 0, 0), a, b) if a >= b else Part.Ellipse(V(0, 0, 0), b, a)
    f = Part.Face(Part.Wire(e.toShape()))
    if b > a:
        f.rotate(V(0, 0, 0), V(0, 0, 1), 90)
    f.rotate(V(0, 0, 0), V(0, 0, 1), ang_deg)
    f.translate(V(cx, cy, 0))
    return f

def outline_face():
    """Silueta: medallón + oreja, con la unión redondeada (closing por offsets)."""
    u = circle_face(R).fuse(circle_face(TAB_R, 0, TAB_Y)).removeSplitter()
    f = u.Faces[0]
    f = f.makeOffset2D(FILLET, join=0).makeOffset2D(-FILLET, join=0)
    return f.Faces[0] if hasattr(f, "Faces") else f

def ring_face(r_out, r_in):
    return circle_face(r_out).cut(circle_face(r_in))

def logo_faces():
    polys = json.load(open(BUILD + "/logo_rings.json"))   # generado por 01_vectorizar_logo.py
    pts = [p for rings in polys for ring in rings for p in ring]
    xs = [p[0] for p in pts]; ys = [p[1] for p in pts]
    cx, cy = (min(xs) + max(xs)) / 2, (min(ys) + max(ys)) / 2
    s = LOGO_D / max(max(xs) - min(xs), max(ys) - min(ys))
    faces = []
    for rings in polys:
        wires = []
        for ring in rings:
            p = [V((x - cx) * s, (y - cy) * s, 0) for x, y in ring]
            if (p[0] - p[-1]).Length > 1e-9:
                p.append(p[0])
            # quitar puntos repetidos
            q = [p[0]]
            for v in p[1:]:
                if (v - q[-1]).Length > 1e-6:
                    q.append(v)
            if (q[0] - q[-1]).Length > 1e-6:
                q.append(q[0])
            wires.append(Part.makePolygon(q))
        faces.append(Part.makeFace(wires, "Part::FaceMakerBullseye"))
    return faces

def text_faces(txt, height, max_w=None):
    """Caras del texto centradas en (0,0); 'height' = alto real de los dígitos."""
    try:
        chars = Part.makeWireString(txt, FONT, 10.0, 0.0)
    except TypeError:
        chars = Part.makeWireString(txt, os.path.dirname(FONT) + "/", os.path.basename(FONT), 10.0, 0.0)
    faces = [Part.makeFace(ws, "Part::FaceMakerBullseye") for ws in chars if ws]
    comp = Part.makeCompound(faces)
    bb = comp.BoundBox
    s = height / bb.YLength
    if max_w and bb.XLength * s > max_w:
        s = max_w / bb.XLength
    m = App.Matrix(); m.scale(s, s, 1)
    comp = comp.transformGeometry(m)
    bb = comp.BoundBox
    comp.translate(V(-(bb.XMin + bb.XMax) / 2, -(bb.YMin + bb.YMax) / 2, 0))
    return comp

def paw_faces(cx, cy, k=1.0):
    fs = [ellipse_face(3.3 * k, 2.6 * k, cx, cy - 1.2 * k)]                # almohadilla
    for dx, dy, ang in [(-3.6, 1.9, 25), (-1.3, 3.9, 8), (1.3, 3.9, -8), (3.6, 1.9, -25)]:
        fs.append(ellipse_face(1.05 * k, 1.45 * k, cx + dx * k, cy + dy * k, ang))
    return fs

def back_art():
    """Arte del lado teléfono (tal como se LEE), centrado en el medallón."""
    t1 = text_faces(LINE1, H1); t1.translate(V(0, Y1, 0))
    t2 = text_faces(LINE2, H2, MAXW2); t2.translate(V(0, Y2, 0))
    return list(t1.Faces) + list(t2.Faces) + paw_faces(0, PAW_Y, PAW_S)

def prism(faces, z0, h):
    out = []
    for f in faces:
        f = f.copy(); f.translate(V(0, 0, z0))
        out.append(f.extrude(V(0, 0, h)))
    return out

def fuse_all(base, parts):
    r = base.fuse(parts) if parts else base
    try:
        r = r.removeSplitter()
    except Exception:
        pass
    return r

def mirror_x(shape):
    return shape.mirror(V(0, 0, 0), V(1, 0, 0))

def export(shape, path):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    m = MeshPart.meshFromShape(Shape=shape, LinearDeflection=LIN_DEFL, AngularDeflection=0.15, Relative=False)
    m.write(path)
    log("  %-45s tri=%7d solid=%s nonmanifold=%s vol=%.0f mm3" % (
        os.path.relpath(path, ROOT), m.CountFacets, m.isSolid(), m.hasNonManifolds(), shape.Volume))

# ----------------------------- geometría -----------------------------
log("silueta...")
OUTL = outline_face()
HOLE = circle_face(HOLE_D / 2, 0, TAB_Y)
OUTL_H = OUTL.cut(HOLE).Faces[0]
bb = OUTL_H.BoundBox
log("  tamaño total: %.1f x %.1f mm" % (bb.XLength, bb.YLength))

log("logo...")
LOGO = logo_faces()
RIM = ring_face(R, R - RIM_W).Faces
FRONT = LOGO + list(RIM)

log("lado teléfono...")
BACK = back_art()
GROOVE = ring_face(R - 1.0, R - 2.0).Faces     # surco perimetral en la cara de cama

# ---------- A) una pieza ----------
log("A) 1 pieza")
base1 = OUTL_H.extrude(V(0, 0, T_ONE))
cut_back = [mirror_x(f).extrude(V(0, 0, DEBOSS)) for f in BACK + GROOVE]   # espejado: se lee bien al dar vuelta
base1 = base1.cut(Part.makeCompound(cut_back))
relief1 = prism(FRONT, T_ONE, RELIEF)
one = fuse_all(base1, relief1)
export(one, OUT + "/1_pieza/llavero_1pieza.stl")
one1c = fuse_all(OUTL_H.extrude(V(0, 0, T_ONE)).cut(Part.makeCompound(
    [mirror_x(f).extrude(V(0, 0, DEBOSS_1C)) for f in BACK + GROOVE])), relief1)
export(one1c, OUT + "/1_pieza/llavero_1cambio.stl")
export(base1, OUT + "/1_pieza/multicolor/cuerpo.stl")
export(fuse_all(relief1[0], relief1[1:]), OUT + "/1_pieza/multicolor/logo_relieve.stl")
if EXPORT_STEP:
    one.exportStep(OUT + "/1_pieza/llavero_1pieza.step")

# ---------- B) dos piezas ----------
log("B) 2 piezas")
dowels = [circle_face(DOWEL_D / 2, x, y).extrude(V(0, 0, DOWEL_DEPTH)) for x, y in DOWELS]
baseH = OUTL_H.extrude(V(0, 0, T_HALF)).cut(Part.makeCompound(dowels))
reliefA = prism(FRONT, T_HALF, RELIEF)
reliefB = prism(BACK + list(RIM), T_HALF, RELIEF)
A = fuse_all(baseH, reliefA)
B = fuse_all(baseH, reliefB)
export(A, OUT + "/2_piezas/A_logo.stl")
export(B, OUT + "/2_piezas/B_telefono.stl")
export(baseH, OUT + "/2_piezas/multicolor/A_y_B_cuerpo.stl")
export(fuse_all(reliefA[0], reliefA[1:]), OUT + "/2_piezas/multicolor/A_logo_relieve.stl")
export(fuse_all(reliefB[0], reliefB[1:]), OUT + "/2_piezas/multicolor/B_telefono_relieve.stl")

# ---------- C) 1 pieza + tapa encastrable ----------
log("C) 1 pieza + tapa")
def rounded_rect(w, h, r, cy=0.0):
    f = Part.Face(Part.makePolygon([V(-w/2 + r, cy - h/2 + r, 0), V(w/2 - r, cy - h/2 + r, 0),
                                    V(w/2 - r, cy + h/2 - r, 0), V(-w/2 + r, cy + h/2 - r, 0),
                                    V(-w/2 + r, cy - h/2 + r, 0)]))
    return f.makeOffset2D(r, join=0)

LABEL = rounded_rect(LABEL_W, LABEL_H, LABEL_R, LABEL_Y)
block = H1T + GAP_T + H2T
yt1 = LABEL_Y + block / 2 - H1T / 2
yt2 = LABEL_Y - block / 2 + H2T / 2
t1 = text_faces(LINE1, H1T); t1.translate(V(0, yt1, 0))
t2 = text_faces(LINE2, H2T, MAXW2_T); t2.translate(V(0, yt2, 0))
DIGITS = list(t1.Faces) + list(t2.Faces)

# control: los números deben quedar dentro de la tapa con >= 1 mm de margen
inner = LABEL.makeOffset2D(-FIT - 1.0, join=0)
fuera = Part.makeCompound(DIGITS).cut(inner)
log("  números fuera del margen: %.3f mm2" % fuera.Area)
log("  distancia tapa-borde del medallón: %.2f mm" % min(R - math.hypot(p.x, p.y) for p in LABEL.OuterWire.discretize(400)))

# tapa (se imprime boca arriba)
ins_face = LABEL.makeOffset2D(-FIT, join=0)
plate = ins_face.extrude(V(0, 0, INS_PLATE))
bottom_edges = [e for e in plate.Edges if abs(e.BoundBox.ZMax) < 1e-6]
plate = plate.makeChamfer(INS_CHAMFER, bottom_edges)
tapa = fuse_all(plate, prism(DIGITS, INS_PLATE, INS_NUM))
export(tapa, OUT + "/1_pieza_con_tapa/tapa_numero.stl")

# cuerpo: igual a la versión 1 pieza pero con bolsillo + huella grabada
bodyC = OUTL_H.extrude(V(0, 0, T_ONE))
cuts = [mirror_x(LABEL).extrude(V(0, 0, POCKET))]
cuts += [mirror_x(f).extrude(V(0, 0, DEBOSS_T)) for f in paw_faces(0, PAW_Y_T, PAW_S)]   # sin surco: tocaría la placa
bodyC = bodyC.cut(Part.makeCompound(cuts))
cuerpoC = fuse_all(bodyC, relief1)
export(cuerpoC, OUT + "/1_pieza_con_tapa/cuerpo.stl")

# ensamblado solo para la vista previa (no imprimir)
ens = tapa.copy(); ens.rotate(V(0, 0, 0), V(0, 1, 0), 180); ens.translate(V(0, 0, POCKET))
export(ens, BUILD + "/preview_tapa_ensamblada.stl")
log("  interferencia tapa/cuerpo: %.4f mm3" % ens.common(cuerpoC).Volume)
log("listo")
