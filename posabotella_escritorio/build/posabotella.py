"""Posabotella giratorio bajo escritorio (diseño propio).
Placa atornillada a la cara de abajo del escalón del borde, perno vertical,
brazo con vaso que gira 180°: afuera (botella al costado del escritorio) /
adentro (vaso guardado bajo el tablero). Arandela enchavetada + tornillo
regula la dureza del giro.
Uso: python posabotella.py  -> escribe stl/ y devuelve chequeos."""
import math, sys, json
import numpy as np
import manifold3d as mf
import trimesh

M = mf.Manifold
OUT = sys.argv[1] if len(sys.argv) > 1 else "/home/pedro/3D/posabotella_escritorio/stl"

# ---------------- medidas (mm) ----------------
D_BOT = 81.8          # botella medida en la goma
HOLG = 1.35           # juego radial botella-vaso
R_IN = D_BOT / 2 + HOLG
PARED = 3.2
R_OUT = R_IN + PARED
PISO = 3.0
PROF = 50.0           # profundidad útil del vaso
H_CUERPO = PISO + PROF          # 53: borde del vaso / tope del cuerpo
H_BRAZO = H_CUERPO + 4.0        # 57: tope del buje (roza la placa)
L = 68.0              # perno -> centro del vaso
R_PERNO = 10.0
R_BUJE = 10.3
R_MANG = 16.0
SECTOR_FRENTE = 72.0  # semiángulo del buje alto (lado vaso)

ESCALON_ANCHO = 31.8
ESCALON_ALTO = 19.0
PLACA_L, PLACA_W, PLACA_T = 90.0, 28.0, 7.0
TORN_X = 32.0
TORN_D, AVELL_D = 4.4, 8.8
PILOTO_D, PILOTO_PROF = 2.8, 24.0

TOPE_R0, TOPE_R1, TOPE_SEMI, TOPE_H = 9.5, 15.3, 18.0, 3.5
APRIETE = 0.4         # el perno es 0.4 más corto que el buje: el tornillo aprieta el brazo
HEX_AF, HEX_H = 12.0, 3.0
AR_R, AR_T, AR_HEX_AF, AR_HEX_P = 17.0, 6.0, 12.4, 3.4

SEG = 160

def circ(r, c=(0, 0), z=0.0, n=SEG):
    a = np.linspace(0, 2 * np.pi, n, endpoint=False)
    return np.c_[c[0] + r * np.cos(a), c[1] + r * np.sin(a), np.full(n, z)]

def hull(*pts):
    return M.hull_points(np.vstack(pts))

def sector2d(r0, r1, a_c, semi, n=48):
    a = np.radians(np.linspace(a_c - semi, a_c + semi, n))
    pts = [(r1 * math.cos(t), r1 * math.sin(t)) for t in a] + \
          [(r0 * math.cos(t), r0 * math.sin(t)) for t in a[::-1]]
    return mf.CrossSection([pts])

def cil(r, z0, z1, c=(0, 0), r_top=None, n=SEG):
    return M.cylinder(z1 - z0, r, r if r_top is None else r_top, n).translate((c[0], c[1], z0))

# ---------------- brazo + vaso (orientación de impresión = local) ----------------
def brazo():
    C = (0, L)
    def gota(z, ins):
        return [circ(R_OUT - ins, C, z), circ(R_MANG - ins, (0, 0), z, 96)]
    cuerpo = hull(*gota(0, 0.6), *gota(0.6, 0), *gota(H_CUERPO - 1.0, 0), *gota(H_CUERPO, 1.0))
    # buje alto: sector de frente (hacia el vaso = +Y = 90° matemático)
    jefe = sector2d(R_BUJE, R_MANG, 90, SECTOR_FRENTE).extrude(H_BRAZO - H_CUERPO + 0.01).translate((0, 0, H_CUERPO - 0.01))
    b = cuerpo + jefe
    # interior del vaso + chaflán de entrada
    b -= cil(R_IN, PISO, H_CUERPO + 1, C)
    b -= cil(R_IN, H_CUERPO - 1.5, H_CUERPO + 0.02, C, r_top=R_IN + 1.52)
    # agujeros del piso (más liviano, no junta polvo)
    b -= cil(11.0, -1, PISO + 1, C, n=96)
    for k in range(8):
        a = 2 * math.pi * k / 8 + math.pi / 8
        b -= cil(5.5, -1, PISO + 1, (C[0] + 23.5 * math.cos(a), C[1] + 23.5 * math.sin(a)), n=64)
    # buje del perno
    b -= cil(R_BUJE, -1, H_BRAZO + 1, n=128)
    b -= cil(R_BUJE + 0.5, -0.01, 0.5, r_top=R_BUJE, n=128)
    b -= cil(R_BUJE, H_BRAZO - 1.0, H_BRAZO + 0.02, r_top=R_BUJE + 1.02, n=128)
    return b

# ---------------- soporte (placa + perno), impresión: cara del escritorio abajo ----------------
def soporte():
    def rect(z, ins):
        r = 6.0 - ins
        cs = [(PLACA_L / 2 - 6, PLACA_W / 2 - 6), (-PLACA_L / 2 + 6, PLACA_W / 2 - 6),
              (PLACA_L / 2 - 6, -PLACA_W / 2 + 6), (-PLACA_L / 2 + 6, -PLACA_W / 2 + 6)]
        return [circ(r, c, z, 48) for c in cs]
    placa = hull(*rect(0, 0.4), *rect(0.4, 0), *rect(PLACA_T - 1.0, 0), *rect(PLACA_T, 1.0))
    z_hombro = PLACA_T + (H_BRAZO - APRIETE)
    perno = hull(circ(R_PERNO, z=PLACA_T - 0.1, n=128), circ(R_PERNO, z=z_hombro - 0.5, n=128),
                 circ(R_PERNO - 0.5, z=z_hombro, n=128))
    filete = cil(R_PERNO + 1.0, PLACA_T - 0.1, PLACA_T + 1.0, r_top=R_PERNO, n=128)
    hexa = M.cylinder(HEX_H, HEX_AF / 2 / math.cos(math.pi / 6), HEX_AF / 2 / math.cos(math.pi / 6), 6).translate((0, 0, z_hombro - 0.01))
    # tope: hacia -x (180° matemático)
    tope = sector2d(TOPE_R0, TOPE_R1, 180, TOPE_SEMI).extrude(TOPE_H + 0.1).translate((0, 0, PLACA_T - 0.1))
    s = placa + perno + filete + hexa + tope
    s -= cil(PILOTO_D / 2, z_hombro + HEX_H - PILOTO_PROF, z_hombro + HEX_H + 1, n=48)
    for x in (-TORN_X, TORN_X):
        s -= cil(TORN_D / 2, -1, PLACA_T + 1, (x, 0), n=48)
        s -= cil(TORN_D / 2, PLACA_T - (AVELL_D - TORN_D) / 2, PLACA_T + 0.02, (x, 0), r_top=AVELL_D / 2 + 0.02, n=64)
    return s, z_hombro

# ---------------- arandela (impresión: avellanado abajo) ----------------
def arandela():
    a = hull(circ(AR_R - 0.6, z=0), circ(AR_R, z=0.6), circ(AR_R, z=AR_T - 0.6), circ(AR_R - 0.6, z=AR_T))
    a -= cil(2.25, -1, AR_T + 1, n=48)
    a -= cil(AVELL_D / 2, -0.02, (AVELL_D / 2 - 2.25), r_top=2.25, n=64)
    rc = AR_HEX_AF / 2 / math.cos(math.pi / 6)
    a -= M.cylinder(AR_HEX_P + 0.02, rc, rc, 6).translate((0, 0, AR_T - AR_HEX_P))
    return a

# ---------------- montaje (marco del escritorio) ----------------
# x a lo largo del borde, y hacia afuera (+y fuera del escritorio), z=0 cara de abajo del escalón
PIV = (0.0, -ESCALON_ANCHO / 2)
TABLERO = 22.0   # supuesto, solo para el dibujo

def montar(sop, br, ar, theta):
    S = sop.rotate((180, 0, 0)).translate((PIV[0], PIV[1], 0))
    B = br.rotate((0, 0, -theta)).translate((PIV[0], PIV[1], -PLACA_T - H_BRAZO))
    A = ar.translate((PIV[0], PIV[1], -PLACA_T - H_BRAZO - AR_T))
    cx, cy = PIV[0] + L * math.sin(math.radians(theta)), PIV[1] + L * math.cos(math.radians(theta))
    bot = cil(D_BOT / 2, 0, 270, (cx, cy)).translate((0, 0, -PLACA_T - H_BRAZO + PISO))
    return S, B, A, bot

def escritorio():
    esc = M.cube((800, ESCALON_ANCHO, ESCALON_ALTO)).translate((-400, -ESCALON_ANCHO, 0))
    tab = M.cube((800, 700, TABLERO)).translate((-400, -700, ESCALON_ALTO))
    return esc + tab

def a_trimesh(m):
    g = m.to_mesh()
    return trimesh.Trimesh(np.asarray(g.vert_properties)[:, :3], np.asarray(g.tri_verts), process=True)

if __name__ == "__main__":
    br = brazo(); sop, zh = soporte(); ar = arandela()
    res = {}
    for nom, m in (("brazo_vaso", br), ("soporte_placa_perno", sop), ("arandela", ar)):
        t = a_trimesh(m)
        t.export(f"{OUT}/{nom}.stl")
        res[nom] = dict(estanco=bool(t.is_watertight), vol_cm3=round(t.volume / 1000, 2),
                        caja=[round(v, 1) for v in (t.bounds[1] - t.bounds[0])], genus=m.genus())
    esc = escritorio()
    choques = {}
    for th in (-4, -1, 0, 45, 90, 135, 180, 181, 184):
        S, B, A, bot = montar(sop, br, ar, th)
        choques[th] = dict(brazo_soporte=round((B ^ S).volume(), 2), brazo_arandela=round((B ^ A).volume(), 2),
                           brazo_mueble=round((B ^ esc).volume(), 2), soporte_mueble=round((S ^ esc).volume(), 2))
        if th in (0,):
            choques[th]["botella_mueble"] = round((bot ^ esc).volume(), 2)
            choques[th]["botella_vaso"] = round((bot ^ B).volume(), 2)
            choques[th]["margen_botella_borde"] = round(PIV[1] + L - D_BOT / 2, 1)
    res["choques_mm3"] = choques
    res["piso_vaso_bajo_escalon"] = PLACA_T + H_BRAZO - PISO
    res["arandela_hombro"] = dict(hombro=-zh, arandela_tope=-(PLACA_T + H_BRAZO))
    print(json.dumps(res, indent=1))
