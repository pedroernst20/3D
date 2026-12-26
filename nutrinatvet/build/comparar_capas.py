"""Compara lo que realmente va a trazar la boquilla con el corte exacto del STL, capa por capa.
Uso: python3 comparar_capas.py modelo.stl z1,z2 salida_prefijo a.gcode [b.gcode ...]
 z = altura de la capa (;Z:). Da % del dibujo que falta, % que sobra, material respecto del ideal, viajes con retracción.
Con un prefijo distinto de '-' guarda una imagen: gris = bien, rojo = falta, azul = sobra."""
import sys, re, struct, numpy as np
from PIL import Image, ImageDraw
PX = 0.02   # mm por píxel

def stl(p):
    b = open(p, 'rb').read(); n = struct.unpack('<I', b[80:84])[0]
    return np.frombuffer(b, dtype=np.dtype([('n', '<3f4'), ('v', '<9f4'), ('a', '<u2')]), count=n, offset=84)['v'].reshape(-1, 3, 3).astype(float)

def corte(t, z, lo, W, H):
    d = t[:, :, 2] - z; s = []
    sel = (d.min(1) < 0) & (d.max(1) > 0)
    for tr, dd in zip(t[sel], d[sel]):
        p = []
        for i, j in ((0, 1), (1, 2), (2, 0)):
            if (dd[i] < 0) != (dd[j] < 0): f = dd[i] / (dd[i] - dd[j]); p.append(tr[i, :2] + f * (tr[j, :2] - tr[i, :2]))
        if len(p) == 2: s.append(p)
    s = (np.array(s) - lo) / PX; cr = [[] for _ in range(H)]
    for (x0, y0), (x1, y1) in s:
        if y0 > y1: x0, y0, x1, y1 = x1, y1, x0, y0
        for r in range(max(0, int(np.ceil(y0 - .5))), min(H, int(np.ceil(y1 - .5)))): cr[r].append(x0 + (r + .5 - y0) / (y1 - y0) * (x1 - x0))
    m = np.zeros((H, W), bool)
    for r, c in enumerate(cr):
        c.sort()
        for a, b in zip(c[::2], c[1::2]): m[r, max(0, int(round(a))):int(round(b))] = True
    return m

def capa(g, zc):
    z = typ = None; w = .42; x = y = 0.; segs = []; vol = 0.; ret = 0
    for l in open(g):
        if l[0] == ';':
            if l.startswith(';Z:'): z = float(l[3:])
            elif l.startswith(';TYPE:'): typ = l[6:].strip()
            elif l.startswith(';WIDTH:'): w = float(l[7:])
        elif l.startswith('G1'):
            c = dict((k[0], float(k[1:])) for k in l.split(';')[0].split()[1:]); nx, ny, e = c.get('X', x), c.get('Y', y), c.get('E', 0)
            if z is not None and abs(z - zc) < 1e-3:
                if e < 0 and 'X' not in c: ret += 1
                if e > 0 and ('X' in c or 'Y' in c) and typ != 'Ironing': segs.append((x, y, nx, ny, w)); vol += e * 2.405
            x, y = nx, ny
    return segs, vol, ret

if __name__ == '__main__':
    t = stl(sys.argv[1]); zs = [float(v) for v in sys.argv[2].split(',')]; pre = sys.argv[3]
    v = t.reshape(-1, 3); t = t - [*(v[:, :2].min(0) + v[:, :2].max(0)) / 2, v[:, 2].min()]; m = 1.0
    lo = np.abs(t[:, :, :2]).reshape(-1, 2).max(0) * -1 - m; W, H = (np.ceil(-2 * lo / PX)).astype(int)
    for zc in zs:
        ideal = corte(t, zc - .1, lo, W, H); area = ideal.sum() * PX ** 2; print(f'capa z={zc}: area ideal {area:.1f} mm2')
        for g in sys.argv[4:]:
            segs, vol, ret = capa(g, zc); im = Image.new('1', (W, H)); d = ImageDraw.Draw(im)
            c0 = (110., 110.)
            for x0, y0, x1, y1, w in segs:
                a = [(x0 - c0[0] - lo[0]) / PX, (y0 - c0[1] - lo[1]) / PX, (x1 - c0[0] - lo[0]) / PX, (y1 - c0[1] - lo[1]) / PX]; r = w / 2 / PX
                d.line(a, fill=1, width=int(round(2 * r)))
                for k in (0, 2): d.ellipse([a[k] - r, a[k + 1] - r, a[k] + r, a[k + 1] + r], fill=1)
            real = np.asarray(im); falta, sobra = ideal & ~real, real & ~ideal
            n = g.split('/')[-2] if g.endswith('plate_1.gcode') else g.split('/')[-1]
            print(f'  {n:24s} falta {100*falta.sum()*PX**2/area:5.2f} %  sobra {100*sobra.sum()*PX**2/area:5.2f} %  material {100*vol/(area*.2):6.1f} %  retracciones {ret}')
            if pre != '-':
                o = np.full((H, W, 3), 255, 'uint8'); o[ideal & real] = (95, 95, 95); o[falta] = (230, 30, 30); o[sobra] = (40, 90, 240)
                Image.fromarray(o[::-1]).save(f'{pre}_{n}_{zc}.png')
