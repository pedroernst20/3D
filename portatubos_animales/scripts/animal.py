#!/usr/bin/env python3
"""Portatubos de ensayo con forma de animal, estilo low-poly (diseño propio).

Uso:  .venv/bin/python scripts/animal.py perro|gato [--agujero 14.6] [--caras 900] [--prof 28]

1. El animal se "esculpe" con formas suaves (elipsoides y cápsulas) unidas como arcilla (SDF con unión suave).
2. Se saca la superficie (marching cubes) y se simplifica a pocas caras: ese es el look low-poly.
3. Base plana (corte en z) y agujeros para los tubos (cilindros verticales con fondo).
Salida: stl/portatubos_<animal>.stl y preview/<animal>_*.png
Unidades: mm. X = hacia adelante (cabeza), Y = costado, Z = arriba. La base apoya en z = 0.
"""
import argparse, math, os, sys
import numpy as np
from skimage import measure
import fast_simplification
import manifold3d as mf
import trimesh

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

# ----------------------------- SDF -----------------------------
def rot(rx=0, ry=0, rz=0):
    rx, ry, rz = np.radians([rx, ry, rz])
    X = np.array([[1, 0, 0], [0, math.cos(rx), -math.sin(rx)], [0, math.sin(rx), math.cos(rx)]])
    Y = np.array([[math.cos(ry), 0, math.sin(ry)], [0, 1, 0], [-math.sin(ry), 0, math.cos(ry)]])
    Z = np.array([[math.cos(rz), -math.sin(rz), 0], [math.sin(rz), math.cos(rz), 0], [0, 0, 1]])
    return Z @ Y @ X

def elipsoide(c, r, R=None):
    c, r = np.asarray(c, float), np.asarray(r, float)
    def f(p):
        q = p - c
        if R is not None:
            q = q @ R          # a coordenadas locales (R ortogonal: q_local = R^T q)
        q = q / r
        k0 = np.linalg.norm(q, axis=-1); k1 = np.linalg.norm(q / r, axis=-1)
        return k0 * (k0 - 1.0) / np.maximum(k1, 1e-9)
    return f

def capsula(a, b, ra, rb=None):
    """Cápsula (o cono redondeado) entre a y b con radios ra -> rb."""
    a, b = np.asarray(a, float), np.asarray(b, float)
    rb = ra if rb is None else rb
    ba = b - a; L2 = ba @ ba
    def f(p):
        pa = p - a
        h = np.clip((pa @ ba) / L2, 0, 1)
        return np.linalg.norm(pa - h[..., None] * ba, axis=-1) - (ra + (rb - ra) * h)
    return f

def cadena(pts, r0, r1=None):
    """Varias cápsulas seguidas (cola, patas)."""
    r1 = r0 if r1 is None else r1
    n = len(pts) - 1
    segs = [capsula(pts[i], pts[i + 1], r0 + (r1 - r0) * i / n, r0 + (r1 - r0) * (i + 1) / n) for i in range(n)]
    def f(p):
        return np.min([s(p) for s in segs], axis=0)
    return f

def smin(a, b, k):
    h = np.clip(0.5 + 0.5 * (b - a) / k, 0, 1)
    return b * (1 - h) + a * h - k * h * (1 - h)

def smax(a, b, k):
    return -smin(-a, -b, k)

def armar(partes):
    """partes: lista de (sdf, k) = unión suave con lo anterior, o (sdf, k, 'resta') = se lo saca (hueco)."""
    def f(p):
        d = partes[0][0](p)
        for parte in partes[1:]:
            g, k = parte[0], parte[1]
            if len(parte) > 2 and parte[2] == "resta":
                d = smax(d, -g(p), k) if k > 0 else np.maximum(d, -g(p))
            else:
                d = smin(d, g(p), k) if k > 0 else np.minimum(d, g(p))
        return d
    return f

# ----------------------------- animales -----------------------------
def perro():
    """Perro echado, patas de adelante estiradas, cabeza levantada mirando al frente, orejas caídas."""
    P = []
    P.append((elipsoide((-2, 0, 22), (50, 22, 22)), 0))                       # cuerpo
    P.append((elipsoide((-4, 0, 1), (48, 21, 8)), 8))                         # apoyo contra el piso
    P.append((elipsoide((30, 0, 27), (22, 21, 24)), 10))                      # pecho / hombros
    for s in (-1, 1):
        P.append((elipsoide((-30, s * 13, 18), (25, 12, 18), rot(rz=s * 8)), 8))   # muslos
        P.append((cadena([(-36, s * 21, 5), (-20, s * 24, 4.5), (-4, s * 23, 4)], 5.5, 4.8), 5))  # patas traseras recogidas
        P.append((cadena([(32, s * 11, 14), (52, s * 11.5, 7), (70, s * 11.5, 5)], 7.5, 6.0), 6))  # patas delanteras
        P.append((elipsoide((73, s * 11.5, 5), (9, 7, 5)), 3))                # manos
    P.append((capsula((36, 0, 32), (52, 0, 50), 14, 12), 10))                # cuello
    P.append((elipsoide((58, 0, 58), (15, 13, 14)), 8))                       # cabeza
    P.append((capsula((64, 0, 55), (82, 0, 51), 8.5, 6.5), 6))                # hocico
    P.append((elipsoide((85, 0, 53), (3.5, 4.5, 3.5)), 2))                    # nariz
    for s in (-1, 1):
        P.append((elipsoide((54, s * 13.5, 51), (7.5, 3.2, 12), rot(rx=s * 12, ry=12)), 3))   # orejas caídas
    P.append((cadena([(-48, 0, 16), (-58, 6, 8), (-58, 22, 4.5), (-46, 32, 4)], 5, 3.8), 6))  # cola
    # --- detalles ---
    for s_ in (-1, 1):
        P.append((elipsoide((66, s_ * 6.5, 63), (5, 4, 2.6), rot(ry=-15)), 2.5))          # arco de la ceja
        P.append((elipsoide((63, s_ * 8, 51), (8, 5, 6.5)), 4))                         # cachete
        P.append((elipsoide((-31, s_ * 19, 21), (17, 6, 13), rot(rz=s_ * 8)), 4))       # muslo marcado
        for dy in (-3.4, 0, 3.4):                                                       # deditos
            P.append((elipsoide((80.5, s_ * 11.5 + dy, 4.2), (3.2, 1.9, 3.4)), 1.0))
        P.append((elipsoide((89, s_ * 2, 53.5), (2, 1.4, 1.6)), 0.6, "resta"))          # narinas
    P.append((elipsoide((76, 0, 46.5), (9, 6, 3)), 3))                                  # mandíbula
    P.append((elipsoide((40, 0, 22), (12, 14, 14)), 6))                                 # pecho abultado
    huecos = [(-24, 0), (-2, 0), (20, 0)]                                     # 3 tubos en el lomo
    return armar(P), huecos, ((-72, 95), (-45, 45), (-3, 80))

def gato():
    """Gato durmiendo hecho bollito: cuerpo redondo, cabeza grande apoyada sobre las manos adelante a la izquierda,
    cadera marcada atrás a la derecha y la cola gruesa rodeando el frente, pegada al cuerpo.
    La cabeza se arma en sus propios ejes: u = hacia donde mira la cara, v = de costado (orejas, cachetes, manos)."""
    H = np.array([-36.0, -14.0, 19.0])
    PHI = 210.0                                            # la cara mira adelante a la izquierda
    u = np.array([math.cos(math.radians(PHI)), math.sin(math.radians(PHI)), 0])
    v = np.array([-u[1], u[0], 0])
    R = rot(rz=PHI)                                        # eje x local = u
    def cab(a, b, z):
        return tuple(H + a * u + b * v + np.array([0, 0, z]))
    P = []
    P.append((elipsoide((8, 4, 22), (48, 31, 26)), 0))                          # cuerpo
    P.append((elipsoide((30, 16, 21), (24, 19, 20), rot(rz=-20)), 10))          # cadera de atrás
    P.append((elipsoide((8, 4, 1), (46, 30, 9)), 9))                            # apoyo: el cuerpo se aplasta contra el piso
    P.append((elipsoide(tuple(H), (18, 19.5, 17), R), 9))                       # cabeza
    P.append((elipsoide(cab(13.5, 0, -5), (8, 8.5, 6.5), R), 4))                # trompita
    P.append((cadena([(46, 10, 9), (46, -12, 7), (30, -30, 6.5), (4, -38, 6.5), (-20, -38, 6), (-34, -40, 5.5)], 7.5, 5.5), 6))  # cola
    for s_ in (-1, 1):
        P.append((capsula(cab(-3, s_ * 8.5, 11), cab(-5, s_ * 12.5, 27), 7.5, 1.4), 2.5))            # orejas
        P.append((elipsoide(cab(16, s_ * 7.5, -13.5), (11, 7, 6), R), 4))                            # manos
        for dy in (-2.8, 0, 2.8):                                                                    # deditos
            P.append((elipsoide(cab(26, s_ * 7.5 + dy, -14.2), (2.6, 1.7, 3.2), R), 0.8))
        P.append((elipsoide(cab(8, s_ * 12, -5), (7, 9, 7), R), 4))                                  # cachetes esponjosos
        P.append((elipsoide(cab(18.5, s_ * 3.2, -4), (3.2, 3.4, 2.8), R), 1.5))                      # almohadillas de la trompa
    # hueco de la oreja: una cápsula corrida hacia la cara que corta la oreja casi en ángulo recto,
    # así el borde del hueco queda romo (antes el corte era rasante y dejaba un filo de 0,55 mm)
    OA, OB, OR0, OR1 = np.array([-3, 8.5, 11.0]), np.array([-5, 12.5, 27.0]), 7.5, 1.4   # la oreja, en (u, v, z)
    T0, T1, HR0, HR1, F = HUECO_OREJA
    for s_ in (-1, 1):
        ext = []
        for t, hr in ((T0, HR0), (T1, HR1)):
            a_, b_, z_ = OA + t * (OB - OA)
            R_ = OR0 + t * (OR1 - OR0)
            ext.append(cab(a_ + F * math.hypot(R_, hr), s_ * b_, z_))
        P.append((capsula(ext[0], ext[1], HR0, HR1), 1.0, "resta"))
    P.append((elipsoide(cab(19.5, 0, 0.5), (2.4, 3.4, 2.2), R), 1.2))           # naricita
    P.append((elipsoide((20, -27, 6), (13, 6.5, 6), rot(rz=10)), 4))            # patita de atrás asomando
    P.append((elipsoide((-14, 4, 37), (14, 13, 5)), 6))                          # omóplatos
    huecos = [(-21, 3), (-2, 5), (17, 7), (36, 9)]                               # 4 tubos en el lomo, 19 mm entre centros
    return armar(P), huecos, ((-80, 70), (-58, 45), (-3, 60))

HUECO_OREJA = (0.12, 0.78, 3.4, 0.9, 0.92)   # desde, hasta (fracción de la oreja), radio abajo, radio arriba, corrimiento
ANIMALES = dict(perro=perro, gato=gato)

# ----------------------------- malla -----------------------------
def superficie(f, caja, res):
    (x0, x1), (y0, y1), (z0, z1) = caja
    xs = np.arange(x0, x1 + res, res); ys = np.arange(y0, y1 + res, res); zs = np.arange(z0, z1 + res, res)
    X, Y, Z = np.meshgrid(xs, ys, zs, indexing="ij")
    p = np.stack([X, Y, Z], axis=-1).reshape(-1, 3)
    d = np.concatenate([f(p[i:i + 400000]) for i in range(0, len(p), 400000)])
    d = np.maximum(d, -p[:, 2])                      # base plana en z = 0
    vol = d.reshape(X.shape)
    for ax in range(3):                              # la caja tiene que quedar afuera
        assert (np.take(vol, 0, ax) > 0).all() and (np.take(vol, -1, ax) > 0).all(), f"la caja corta al animal (eje {ax})"
    v, t, _, _ = measure.marching_cubes(vol, 0.0, spacing=(res, res, res))
    return v + [x0, y0, z0], t

def a_manifold(v, t):
    m = mf.Mesh(vert_properties=np.asarray(v, np.float32), tri_verts=np.asarray(t, np.uint32))
    M = mf.Manifold(m)
    assert M.status() == mf.Error.NoError, M.status()
    return M

def de_manifold(M):
    m = M.to_mesh()
    return np.asarray(m.vert_properties)[:, :3], np.asarray(m.tri_verts)

def pared_minima(f, huecos, r, prof, ztop):
    """Pared más fina (forma lisa) alrededor de cada agujero: desde 1,5 mm abajo del punto más bajo de la boca
    (el lomo es inclinado, la boca no es plana) hasta el fondo."""
    out = []
    for (x, y), zt in zip(huecos, ztop):
        a = np.linspace(0, 2 * np.pi, 72, endpoint=False)
        zs = np.linspace(0, zt + 5, 600)
        bajo = min(zs[np.where(f(np.stack([np.full_like(zs, x + (r + 0.3) * np.cos(t)), np.full_like(zs, y + (r + 0.3) * np.sin(t)), zs], 1)) < 0)[0].max()]
                   for t in a[::4])
        zz = np.linspace(zt - prof, bajo - 1.5, 14)
        A, Zz = np.meshgrid(a, zz)
        p = np.stack([x + r * np.cos(A).ravel(), y + r * np.sin(A).ravel(), Zz.ravel()], axis=1)
        fondo = np.stack([x + np.linspace(-r, r, 9), np.full(9, y), np.full(9, zt - prof)], axis=1)
        out.append((min(-f(p).max(), -f(fondo).max()), zt - bajo))
    return out

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("animal", choices=ANIMALES)
    ap.add_argument("--agujero", type=float, default=14.6, help="diámetro del agujero (tubo de 13-14 mm: 14.6)")
    ap.add_argument("--prof", type=float, default=28.0, help="profundidad del agujero")
    ap.add_argument("--caras", type=int, default=1100, help="caras del low-poly (menos = más facetado)")
    ap.add_argument("--res", type=float, default=0.8)
    ap.add_argument("--escala", type=float, default=1.0)
    a = ap.parse_args()

    f, huecos, caja = ANIMALES[a.animal]()
    v, t = superficie(f, caja, a.res)
    print(f"superficie lisa: {len(t)} triángulos")
    v2, t2 = fast_simplification.simplify(v.astype(np.float32), t.astype(np.int64), target_reduction=1 - a.caras / len(t))
    print(f"low-poly: {len(t2)} triángulos")
    M = a_manifold(v2, t2)
    # base perfectamente plana: corto 0,4 mm abajo y bajo todo a z = 0
    M = M ^ mf.Manifold.cube((1000, 1000, 1000)).translate((-500, -500, 0.4))
    M = M.translate((0, 0, -0.4))

    # agujeros: la boca a la altura del lomo en ese punto (forma lisa)
    r = a.agujero / 2
    ztop = []
    for x, y in huecos:
        zs = np.linspace(0, caja[2][1], 2000)
        d = f(np.stack([np.full_like(zs, x), np.full_like(zs, y), zs], axis=1))
        ztop.append(zs[np.where(d < 0)[0].max()] - 0.4)
    cil = [mf.Manifold.cylinder(a.prof + 40, r, r, 64).translate((x, y, zt - a.prof)) for (x, y), zt in zip(huecos, ztop)]
    for c in cil:
        M = M - c
    paredes = pared_minima(f, huecos, r, a.prof, [z + 0.4 for z in ztop])
    if a.escala != 1:
        M = M.scale((a.escala,) * 3)

    v3, t3 = de_manifold(M)
    tm = trimesh.Trimesh(v3, t3, process=True)
    # voladizos: caras que miran para abajo con más de 50° (sin contar la base)
    n = tm.face_normals; c = tm.triangles_center
    vol_ = (n[:, 2] < -np.cos(np.radians(50))) & (c[:, 2] > 0.5)
    print(f"  voladizo > 50°: {tm.area_faces[vol_].sum():.0f} mm2 en {vol_.sum()} caras"
          + (f", la más alta a z={c[vol_, 2].max():.0f}" if vol_.any() else ""))
    np.save(f"{ROOT}/build/{a.animal}_voladizo.npy", c[vol_])
    os.makedirs(f"{ROOT}/stl", exist_ok=True)
    out = f"{ROOT}/stl/portatubos_{a.animal}.stl"
    tm.export(out)
    bb = tm.bounds
    vol = tm.volume
    print(f"{out}\n  {bb[1][0]-bb[0][0]:.0f} x {bb[1][1]-bb[0][1]:.0f} x {bb[1][2]-bb[0][2]:.0f} mm, "
          f"estanco={tm.is_watertight}, volumen {vol/1000:.0f} cm3 (macizo ~{vol*1.24e-3:.0f} g)")
    print("  bocas de los tubos a z =", ", ".join(f"{z:.1f}" for z in ztop),
          "| fondo a z =", ", ".join(f"{z - a.prof:.1f}" for z in ztop))
    print("  pared mínima alrededor de cada agujero (forma lisa):", ", ".join(f"{p:.1f} mm" for p, _ in paredes),
          "| desnivel de la boca:", ", ".join(f"{d:.1f}" for _, d in paredes))
    np.save(f"{ROOT}/build/{a.animal}_huecos.npy", np.array([(x, y, zt) for (x, y), zt in zip(huecos, ztop)]))

if __name__ == "__main__":
    main()
