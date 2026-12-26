"""Generador de dijes para mascotas (correr con:  freecad.cmd scripts/dije.py)

Lee la lista de dijes de pedidos/<archivo>.json (por defecto pedidos/muestras.json; otro archivo con
la variable DIJES_PEDIDO=ruta) y genera un STL por dije en stl/<nombre del json>/.

Cada dije: cuerpo blanco + relieve (nombre, borde, dibujitos) que sale del color del cambio de filamento.
Atrás (cara de la cama): teléfono grabado en espejo, se lee bien al dar vuelta el dije.
Unidades: mm. Cara de adelante = +Z.
"""
import json, math, os, sys, time
import FreeCAD as App
import Part, MeshPart

ROOT = "/home/pedro/3D/nutrinatvet/dijes"
FUENTES = ROOT + "/fuentes"
FONT_FILES = {
    "sniglet": FUENTES + "/Sniglet-ExtraBold.ttf",
    "pacifico": FUENTES + "/Pacifico-Regular.ttf",
    "luckiest": FUENTES + "/LuckiestGuy-Regular.ttf",
    "chewy": FUENTES + "/Chewy-Regular.ttf",
    "lobster": FUENTES + "/Lobster-Regular.ttf",
    "titan": FUENTES + "/TitanOne-Regular.ttf",
    "gothic": "/usr/share/fonts/gsfonts/URWGothic-Demi.otf",
    "numeros": "/home/pedro/3D/nutrinatvet/llaveros/build/LiberationSans-Bold.ttf",   # la del teléfono de los llaveros
    "nimbus": "/usr/share/fonts/gsfonts/NimbusSans-Bold.otf",
    "angosta": "/usr/share/fonts/gsfonts/NimbusSansNarrow-Bold.otf",
}
V = App.Vector

# ----------------------------- parámetros comunes -----------------------------
T = 2.4            # espesor del cuerpo (12 capas de 0,2) -> el cambio de color va en z = 2,4
RELIEF = 0.6       # relieve de adelante (3 capas)
DEBOSS = 0.6       # profundidad del teléfono grabado atrás (3 capas)
RIM_W = 1.0        # ancho del borde en relieve
TAB_R = 4.2        # radio de la orejita del aro
HOLE_D = 3.6       # agujero para la argolla
MARGEN = 0.8       # separación mínima entre el texto y el borde en relieve
K_TEL1, GAP_TEL = 0.85, 1.2   # la característica es 85 % del número; separación entre líneas
LIN_DEFL = 0.01

T0 = time.time()
def log(*a):
    print("[%5.1fs]" % (time.time() - T0), *a); sys.stdout.flush()

# ----------------------------- helpers 2D -----------------------------
def face_of(s):
    """Una sola cara si se puede; si no, un compound de caras (makeOffset2D acepta las dos cosas)."""
    if isinstance(s, Part.Face):
        return s
    fs = s.Faces
    if len(fs) == 1:
        return fs[0]
    return Part.makeCompound(fs)

def circle(r, cx=0.0, cy=0.0):
    return Part.Face(Part.Wire(Part.makeCircle(r, V(cx, cy, 0))))

def ellipse(a, b, cx, cy, ang=0.0):
    e = Part.Ellipse(V(0, 0, 0), max(a, b), min(a, b))
    f = Part.Face(Part.Wire(e.toShape()))
    if b > a:
        f.rotate(V(0, 0, 0), V(0, 0, 1), 90)
    f.rotate(V(0, 0, 0), V(0, 0, 1), ang)
    f.translate(V(cx, cy, 0))
    return f

def poly(pts):
    p = [V(x, y, 0) for x, y in pts]
    return Part.Face(Part.makePolygon(p + [p[0]]))

def union(faces):
    """Unión 2D robusta: extruye, fusiona los sólidos y se queda con la tapa de arriba."""
    sol = [f.extrude(V(0, 0, 1)) for f in faces]
    u = sol[0].fuse(sol[1:]).removeSplitter() if len(sol) > 1 else sol[0]
    tops = [f for f in u.Faces if abs(f.BoundBox.ZMin - 1) < 1e-6 and abs(f.BoundBox.ZMax - 1) < 1e-6]
    out = []
    for f in tops:
        f = f.copy(); f.translate(V(0, 0, -1)); out.append(f)
    return out[0] if len(out) == 1 else Part.makeCompound(out)

def poligonizar(f, flecha=0.005):
    """Misma cara pero con bordes rectos (curvas discretizadas): los offsets de OCC fallan menos."""
    caras = []
    for c in f.Faces:
        wires = []
        for w in [c.OuterWire] + [w for w in c.Wires if not w.isSame(c.OuterWire)]:
            pts = w.discretize(Deflection=flecha)
            q = [pts[0]]
            for v in pts[1:]:
                if (v - q[-1]).Length > 1e-4:
                    q.append(v)
            if (q[0] - q[-1]).Length > 1e-6:
                q.append(q[0])
            wires.append(Part.makePolygon(q))
        caras.append(Part.makeFace(wires, "Part::FaceMakerBullseye"))
    return caras[0] if len(caras) == 1 else Part.makeCompound(caras)

def off(f, d):
    try:
        return face_of(f.makeOffset2D(d, join=0))
    except Exception:
        return face_of(poligonizar(f).makeOffset2D(d, join=0))

def redondear(f, convexo=0.0, concavo=0.0):
    """Redondea puntas (apertura) y rincones (cierre) con offsets."""
    if convexo > 0:
        f = off(off(f, -convexo), convexo)
    if concavo > 0:
        f = off(off(f, concavo), -concavo)
    return f

def rounded_rect(w, h, r, cx=0.0, cy=0.0):
    return off(poly([(cx - w/2 + r, cy - h/2 + r), (cx + w/2 - r, cy - h/2 + r),
                     (cx + w/2 - r, cy + h/2 - r), (cx - w/2 + r, cy + h/2 - r)]), r)

def mirror_x(s):
    return s.mirror(V(0, 0, 0), V(1, 0, 0))

def paw(cx, cy, k=1.0):
    fs = [ellipse(3.3 * k, 2.6 * k, cx, cy - 1.2 * k)]
    for dx, dy, ang in [(-3.6, 1.9, 25), (-1.3, 3.9, 8), (1.3, 3.9, -8), (3.6, 1.9, -25)]:
        fs.append(ellipse(1.05 * k, 1.45 * k, cx + dx * k, cy + dy * k, ang))
    return fs

def heart(cx, cy, k=1.0):
    """Corazón chiquito para decorar (k=1 -> ~10 mm de ancho)."""
    return heart_outline(2.7 * k, 2.3 * k, 5.4 * k, cx, cy)

def heart_outline(r, dx, tip, cx=0.0, cy=0.0):
    """Dos círculos de radio r en (±dx, 0) y punta en (0, -tip)."""
    P = V(0, -tip, 0)
    pts = []
    for s in (1, -1):
        C = V(s * dx, 0, 0)
        d = (C - P).Length
        a = math.asin(r / d)
        u = (C - P); u.normalize()
        rot = -s * a   # la tangente de afuera
        ux = u.x * math.cos(rot) - u.y * math.sin(rot)
        uy = u.x * math.sin(rot) + u.y * math.cos(rot)
        L = d * math.cos(a)
        pts.append((P.x + ux * L, P.y + uy * L))
    f = union([circle(r, -dx, 0), circle(r, dx, 0),
               poly([(0, -tip), pts[0], (dx, 0), (-dx, 0), pts[1]])])
    f.translate(V(cx, cy, 0))
    return f

# ----------------------------- texto -----------------------------
def text_face(txt, font, box_w, box_h, cx, cy):
    """Texto centrado en (cx, cy), lo más grande posible dentro de box_w x box_h."""
    path = FONT_FILES[font]
    chars = Part.makeWireString(txt, path, 10.0, 0.0)
    faces = [Part.makeFace(ws, "Part::FaceMakerBullseye") for ws in chars if ws]
    comp = Part.makeCompound(faces)
    bb = comp.BoundBox
    s = min(box_h / bb.YLength, box_w / bb.XLength)
    m = App.Matrix(); m.scale(s, s, 1)
    comp = comp.transformGeometry(m)
    bb = comp.BoundBox
    comp.translate(V(cx - (bb.XMin + bb.XMax) / 2, cy - (bb.YMin + bb.YMax) / 2, 0))
    fs = comp.Faces
    f = union(fs) if len(fs) > 1 else fs[0]   # letras cursivas se pisan
    return f, comp.BoundBox.YLength

def telefono(tel, caja, fuente="angosta"):
    """Teléfono lo más grande posible dentro de caja = (cx, cy, w, h, lineas).
    2 líneas: característica arriba (un poco más chica) y número abajo, como en los llaveros."""
    cx, cy, w, h = caja[:4]
    lineas = caja[4] if len(caja) > 4 else 2
    partes = tel.split(" ", 1)
    if len(partes) == 2 and lineas == 2:
        l1, l2 = partes
        h2 = (h - GAP_TEL) / (1 + K_TEL1)
        f2, a2 = text_face(l2, fuente, w, h2, 0, 0)
        f1, a1 = text_face(l1, fuente, w, a2 * K_TEL1, 0, 0)
        alto = a1 + GAP_TEL + a2
        f1.translate(V(cx, cy + alto / 2 - a1 / 2, 0))
        f2.translate(V(cx, cy - alto / 2 + a2 / 2, 0))
        return list(f1.Faces) + list(f2.Faces), a2
    f, a = text_face(tel, fuente, w, h, cx, cy)
    return list(f.Faces), a

# ----------------------------- formas -----------------------------
# Cada forma devuelve: silueta (sin agujero), centro del agujero, caja del nombre (cx, cy, w, h),
# decoración extra en relieve, caja del teléfono atrás (cx, cy, w) y si lleva borde en relieve.
def tab(y):
    return circle(TAB_R, 0, y)

def f_circulo():
    R = 15.0; ty = R + 2.6
    sil = redondear(union([circle(R), tab(ty)]), concavo=2.0)
    return dict(sil=sil, hole=(0, ty), nombre=(0, -2.8, 23, 7.5),
                deco=paw(0, 7.8, 0.55), tel=(0, -0.5, 22, 13), borde=True)

def f_hueso():
    lobes = [circle(5.4, sx * 16.5, sy * 4.6) for sx in (-1, 1) for sy in (-1, 1)]
    body = poly([(-16.5, -5), (16.5, -5), (16.5, 5), (-16.5, 5)])
    ty = 8.6
    sil = redondear(union(lobes + [body, tab(ty)]), concavo=2.5)
    return dict(sil=sil, hole=(0, ty), nombre=(0, 0.0, 26, 5.8),
                deco=[], tel=(0, 0.0, 29, 5.2, 1), borde=True)

def f_corazon():
    h = heart_outline(8.6, 7.4, 17.5, 0, 2.5)
    ty = 11.6
    sil = redondear(union([h, tab(ty)]), convexo=1.5, concavo=2.0)
    return dict(sil=sil, hole=(0, ty), nombre=(0, 0.2, 20, 7.0),
                deco=[], tel=(0, 1.8, 18, 11), borde=True)

def f_gato():
    """Cara de gato: cabeza ovalada, orejas en punta, ojos con brillito, nariz, boca en w y bigotes.
    El agujero va en la frente (sin orejita), el nombre abajo."""
    A, B, CY = 15.5, 13.0, -1.0
    def sobre(t):
        return (A * math.cos(math.radians(t)), CY + B * math.sin(math.radians(t)))
    # óvalo como polígono de 240 lados (la elipse de OCC deja una costura que rompe la malla)
    head = poly([(A * math.cos(2 * math.pi * i / 240), CY + B * math.sin(2 * math.pi * i / 240)) for i in range(240)])
    ears = []
    for s_ in (-1, 1):
        (xa, ya), (xb, yb) = sobre(150), sobre(106)
        ears.append(poly([(s_ * -xa, ya), (s_ * -xb, yb), (s_ * 14.2, 20.0)]))
    sil = redondear(union([head] + ears), convexo=1.6, concavo=1.8)
    deco = []
    for e in ears:   # adentro de la oreja
        ie = off(e, -1.7).cut(off(head, 0.9))
        deco.append(redondear(face_of(ie), convexo=0.5))
    for s_ in (-1, 1):
        ojo = ellipse(1.75, 2.35, s_ * 5.9, 2.0)
        ojo = ojo.cut(circle(0.6, s_ * 5.9 + 0.55, 2.9))   # brillito
        deco.append(face_of(ojo))
        for y0, y1 in ((-0.9, -0.1), (-2.5, -3.3)):          # bigotes
            x0, x1 = s_ * 8.9, s_ * 15.6
            dx, dy = x1 - x0, y1 - y0; L = math.hypot(dx, dy); nx, ny = -dy / L * 0.4, dx / L * 0.4
            deco.append(poly([(x0 + nx, y0 + ny), (x1 + nx, y1 + ny), (x1 - nx, y1 - ny), (x0 - nx, y0 - ny)]))
    deco.append(redondear(poly([(-1.7, -0.6), (1.7, -0.6), (0, -2.4)]), convexo=0.45))   # nariz
    for s_ in (-1, 1):   # boca en w: dos medias lunas debajo de la nariz
        aro = circle(1.6, s_ * 1.25, -2.4).cut(circle(0.85, s_ * 1.25, -2.4))
        deco.append(face_of(aro.cut(poly([(-4, -2.4), (4, -2.4), (4, 3), (-4, 3)]))))
    return dict(sil=sil, hole=(0, 7.4), nombre=(0, -8.3, 17, 5.0),
                deco=deco, tel=(0, -2.5, 22, 12), borde=True)

def f_huella():
    pad = ellipse(12.5, 9.5, 0, -6.0)
    toes = [ellipse(3.9, 4.6, -11.8, 5.6, 30), ellipse(4.2, 5.0, -4.6, 10.8, 10),
            ellipse(4.2, 5.0, 4.6, 10.8, -10), ellipse(3.9, 4.6, 11.8, 5.6, -30)]
    web = poly([(-11.8, 5.6), (-4.6, 10.8), (4.6, 10.8), (11.8, 5.6), (8, -6), (-8, -6)])
    ty = 16.8
    sil = redondear(union([pad] + toes + [web, tab(ty)]), concavo=2.0)
    # dibujo de la pata: deditos rellenos + contorno de la almohadilla, nombre adentro
    deco = [off(t, -1.3) for t in toes]
    deco.append(off(pad, -1.0).cut(off(pad, -2.0)))
    return dict(sil=sil, hole=(0, ty), nombre=(0, -6.4, 17, 6.5),
                deco=deco, tel=(0, -6.0, 18, 11), borde=False)

def f_placa():
    ty = 13.6
    sil = redondear(union([rounded_rect(38, 24, 5), tab(ty)]), concavo=2.0)
    return dict(sil=sil, hole=(0, ty), nombre=(0, -0.6, 29, 9.0),
                deco=[], tel=(0, 0, 30, 15), borde=True)

FORMAS = dict(circulo=f_circulo, hueso=f_hueso, corazon=f_corazon,
              gato=f_gato, huella=f_huella, placa=f_placa)

# ----------------------------- armado -----------------------------
def export(shape, path):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    m = MeshPart.meshFromShape(Shape=shape, LinearDeflection=LIN_DEFL, AngularDeflection=0.15, Relative=False)
    m.write(path)
    return m

def armar(d, outdir):
    forma = FORMAS[d["forma"]]()
    nombre = d["nombre"]; fuente = d.get("fuente", "sniglet"); tel = d.get("telefono", "")
    sil = forma["sil"]
    hx, hy = forma["hole"]
    hole = circle(HOLE_D / 2, hx, hy)
    cuerpo2d = sil.cut(hole)
    avisos = []

    # pared alrededor del agujero
    pared = sil.OuterWire.distToShape(hole.OuterWire)[0]
    if pared < 2.0:
        avisos.append("pared del agujero %.2f mm" % pared)

    # relieve de adelante
    rel = []
    if forma["borde"]:
        rel.append(sil.cut(off(sil, -RIM_W)))
        zona = off(sil, -(RIM_W + MARGEN))
    else:
        zona = off(sil, -1.2)
    cx, cy, w, h = d.get("caja_nombre", forma["nombre"])
    nom, alto = text_face(nombre, fuente, w, h, cx, cy)
    rel.append(nom)
    rel += forma["deco"]
    afuera = nom.cut(zona).Area
    if afuera > 0.01:
        avisos.append("nombre fuera del área: %.2f mm2" % afuera)
    if alto < 4.0:
        avisos.append("letras chicas (%.1f mm)" % alto)
    # todo el relieve dentro de la silueta (nada en el aire) y fuera del agujero
    rel = [x for f in rel for x in [f.common(sil).cut(hole)] if x.Area > 1e-3]

    # teléfono atrás
    grabado = []
    if tel:
        grabado, alto_tel = telefono(tel, forma["tel"], d.get("fuente_tel", "angosta"))
        if alto_tel < 4.0:
            avisos.append("teléfono chico (%.1f mm)" % alto_tel)
        fuera_t = Part.makeCompound(grabado).cut(off(sil, -1.5)).Area
        if fuera_t > 0.01:
            avisos.append("teléfono fuera del área: %.2f mm2" % fuera_t)

    base = cuerpo2d.extrude(V(0, 0, T))
    if grabado:
        base = base.cut(Part.makeCompound([mirror_x(f).extrude(V(0, 0, DEBOSS)) for f in grabado]))
    sol = [f.copy() for f in rel]
    for f in sol:
        f.translate(V(0, 0, T))
    solido = base.fuse([f.extrude(V(0, 0, RELIEF)) for f in sol]).removeSplitter()

    archivo = d.get("archivo") or "%s_%s" % (d["forma"], nombre.lower().replace(" ", "_"))
    if d.get("invertido") and not archivo.endswith("_negro"):
        archivo += "_negro"   # cuerpo negro y relieve blanco: arrancar con negro y cambiar a blanco
    path = "%s/%s.stl" % (outdir, archivo)
    m = export(solido, path)
    bb = solido.BoundBox
    log("%-22s %-9s %4.1f x %4.1f x %.1f mm  %4.2f g  nombre %.1f mm  tel %.1f mm  sólido=%s  %s" % (
        archivo, fuente, bb.XLength, bb.YLength, bb.ZLength, solido.Volume * 1.24e-3, alto, alto_tel if tel else 0,
        m.isSolid() and not m.hasNonManifolds(), "; ".join(avisos) or "ok"))
    return path

if __name__ == "__main__" or True:
    pedido = os.environ.get("DIJES_PEDIDO", ROOT + "/pedidos/muestras.json")
    lista = json.load(open(pedido))
    outdir = ROOT + "/stl/" + os.path.splitext(os.path.basename(pedido))[0]
    solo = os.environ.get("DIJES_SOLO")
    for i, d in enumerate(lista):
        if solo is not None and i != int(solo):
            continue
        try:
            armar(d, outdir)
        except Exception as e:
            import traceback
            log("ERROR en %s: %r" % (d, e)); traceback.print_exc(limit=4); sys.stdout.flush()
    log("listo")
