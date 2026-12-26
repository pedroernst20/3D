"""Centro de masa y ángulo de vuelco de un vaso (STL, parado como en uso). Uso: python3 estabilidad.py vaso.stl"""
import sys, importlib.util, numpy as np
spec = importlib.util.spec_from_file_location('r', '/home/pedro/3D/nutrinatvet/gradilla_tubos/scripts/render.py')
r = importlib.util.module_from_spec(spec); spec.loader.exec_module(r)
for p in sys.argv[1:]:
    t = r.load_stl(p); a, b, c = t[:, 0], t[:, 1], t[:, 2]
    v = np.einsum('ij,ij->i', a, np.cross(b, c)) / 6.0           # volumen con signo de cada tetraedro
    V = v.sum(); com = (v[:, None] * (a + b + c) / 4).sum(0) / V
    pts = t.reshape(-1, 3); foot = pts[pts[:, 2] < 0.05]          # contorno de apoyo
    x0, x1, y0, y1 = foot[:, 0].min(), foot[:, 0].max(), foot[:, 1].min(), foot[:, 1].max()
    h = com[2] - pts[:, 2].min()
    ang = lambda d: np.degrees(np.arctan2(d, h))
    print(f"{p.split('/')[-1]:22s} masa {abs(V) / 1000 * 1.24:4.1f} g | apoyo {x1 - x0:.0f} x {y1 - y0:.0f} mm | CM a {h:.0f} mm de altura | "
          f"vuelca a: adelante {ang(com[1] - y0):.0f}°, atrás {ang(y1 - com[1]):.0f}°, costado {ang(x1 - com[0]):.0f}°")
