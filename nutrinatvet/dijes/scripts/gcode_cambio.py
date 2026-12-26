"""Termina el gcode que sale de Orca: cambio de color con purga afuera de las piezas, planchado y miniatura.
Copia de nutrinatvet/llaveros/scripts/07_armar_gcode_llavero.py con la altura del cambio y los colores como parámetros.
Uso: python3 gcode_cambio.py plate_1.gcode salida.gcode modelo.stl Z_CUERPO [invertido]
  Z_CUERPO: alto del cuerpo (el cambio va en la capa siguiente, Z_CUERPO + 0,2). Dijes: 2.4
  invertido: el cuerpo es negro y el relieve blanco (sólo cambia la temperatura del segundo color y la miniatura)

1. Planchado sólo en el blanco (hasta z=3,0); las letras negras no se planchan.
2. Al empezar la capa de 3,2 mm: M600, 210 °C y una LÍNEA DE PURGA en la cama, adelante y lejos de la pieza.
   Así el primer negro (con restos de blanco y el moquito del cambio) queda ahí y no sobre el llavero.
3. La primera capa negra va a la mitad de velocidad, para que los trazos finos se agarren bien.
4. Miniatura blanca y negra para la pantalla de la KE.

Cama de 14: no hay lugar para purgar a ras de la cama sin que el cabezal pase bajo entre piezas de 3 mm. Si el STL trae la
paredcita de 04_armar_cama.py, el negro se purga con una linea ida y vuelta ARRIBA de ella (z=3,2: no baja nunca entre las piezas).

6. Junta las partes sueltas de cada llavero (ver juntar()).
5. Planchado sin tironeo: saca las retracciones de los saltos cortos (< 8 mm) mientras plancha. Eran ~75 por llavero sobre los
   mismos 18 mm de filamento: lo muerden y el llavero siguiente arranca con falta de material (cara aspera, 2026-12-19).
"""
import base64, io, re, subprocess, sys, tempfile, os
import numpy as np
from PIL import Image
FACTOR = 0.5
Z_BLANCO = float(sys.argv[4]); Z_NEGRO = round(Z_BLANCO + 0.2, 3)
INVERTIDO = len(sys.argv) > 5 and sys.argv[5] == 'invertido'
T_NEGRO = 215 if INVERTIDO else 210          # segundo color: blanco a 215, negro más frío (menos hilos)
C_CUERPO, C_RELIEVE = ((40, 42, 45), (255, 255, 255)) if INVERTIDO else ((255, 255, 255), (40, 42, 45))
PX0, PX1, PY = 60.0, 140.0, 20.0          # línea de purga: X de 60 a 140, Y = 20 y 21,2 (cama 220 x 220)
src, dst, stl = sys.argv[1:4]
tmp = os.path.join(tempfile.mkdtemp(), 'p.gcode')
subprocess.run([sys.executable, '/home/pedro/3D/nutrinatvet/portalapicero/scripts/planchar_solo_hasta.py', src, str(Z_BLANCO), tmp], check=True)
L = open(tmp).read().split('\n')
assert 'M600' not in L and any(l.startswith('M83') for l in L) and any(l.startswith('G90') for l in L)

# Orca a veces hace una parte chica de un llavero (la columnita de adentro de un 6) en una visita aparte, lejos del resto:
# la paso a justo antes de la parte grande del mismo llavero. Cada tramo EXCLUDE_OBJECT_START..END arranca con su propio
# viaje absoluto y termina retraído, así que se puede mover entero.
def juntar(L):
    tr, z, q = [], None, 0                 # tramos: (inicio, fin, nombre, z al empezar, tiene cambio de capa adentro)
    while q < len(L):
        if L[q].startswith(';Z:'): z = L[q][3:]
        if L[q].startswith('EXCLUDE_OBJECT_START'):
            e = q
            while not L[e].startswith('EXCLUDE_OBJECT_END'): e += 1
            cc = any(l.startswith((';LAYER_CHANGE', ';Z:')) for l in L[q:e + 1])
            tr.append((q, e + 1, L[q].split('NAME=')[1].strip(), z, cc))
            for l in L[q:e + 1]:
                if l.startswith(';Z:'): z = l[3:]
            q = e + 1
        else: q += 1
    grupos, g = [], [tr[0]]                 # tramos seguidos (sin nada en el medio) que empiezan en la misma capa
    for a, b in zip(tr, tr[1:]):
        if b[0] == a[1] and b[3] == a[3]: g.append(b)
        else: grupos.append(g); g = [b]
    grupos.append(g)
    nuevo, movidos = {}, 0
    for g in grupos:
        nombres = [t[2] for t in g]
        if len(set(nombres)) == len(nombres): continue
        grande = {}
        for t in g:
            if t[2] not in grande or t[1] - t[0] > grande[t[2]][1] - grande[t[2]][0]: grande[t[2]] = t
        chicos = [t for t in g if t is not grande[t[2]]]
        if any(t[4] for t in chicos): continue                 # nunca muevo un tramo con el cambio de capa adentro
        orden = []
        for t in g:
            if t is grande[t[2]]: orden += [c for c in chicos if c[2] == t[2]] + [t]
        assert sorted(orden) == sorted(g) and orden[-1] == g[-1] or not g[-1][4]
        nuevo[g[0][0]] = (g[-1][1], [l for t in orden for l in L[t[0]:t[1]]]); movidos += len(chicos)
    out, q = [], 0
    while q < len(L):
        if q in nuevo: out += nuevo[q][1]; q = nuevo[q][0]
        else: out.append(L[q]); q += 1
    assert len(out) == len(L) and sorted(out) == sorted(L)
    return out, movidos
L, movidos = juntar(L); print(f'partes sueltas pegadas a su llavero: {movidos}')

# la purga tiene que caer lejos de la pieza
pol = ' '.join(l for l in L if l.startswith('EXCLUDE_OBJECT_DEFINE')); P = np.array(re.findall(r'\[(-?[\d.]+),(-?[\d.]+)\]', pol), float)   # todos los objetos
b = open(stl, 'rb').read(); T = np.frombuffer(b, dtype=np.dtype([('n', '<3f4'), ('v', '<9f4'), ('a', '<u2')]), offset=84)['v'].reshape(-1, 3, 3).astype(float)
todo, ult = T.reshape(-1, 3), T[-12:].reshape(-1, 3)
tirita = len(np.unique(ult.round(3), axis=0)) == 8 and abs(np.ptp(ult[:, 2]) - Z_BLANCO) < 1e-3
if tirita:                                # Orca centra el conjunto en la cama: paso la tirita a coordenadas de la impresora
    corr = 110 - (todo.min(0) + todo.max(0))[:2] / 2
    (tx0, ty0), (tx1, ty1) = ult.min(0)[:2] + corr, ult.max(0)[:2] + corr
else: assert P[:, 1].min() > PY + 15, f'la pieza llega hasta Y={P[:,1].min()}: no hay lugar para la purga'

def zigzag(x0, x1, y0, y1, paso, alto):   # relleno macizo ida y vuelta en Y; E en mm de filamento de 1,75
    n = int(round((x1 - x0) / paso)); xs = x0 + (np.arange(n) + .5) * (x1 - x0) / n; e = (x1 - x0) / n * alto * (y1 - y0 - 2) / 2.405
    out = []
    for q, x in enumerate(xs):
        a, b = (y0 + 1, y1 - 1) if q % 2 == 0 else (y1 - 1, y0 + 1)
        out += [f'G1 X{x:.2f} Y{a:.2f} F3000', f'G1 X{x:.2f} Y{b:.2f} E{e:.4f} F900']
    return out

typ = ''; x = y = 0.; ab = None; borrar = []; nr = 0
for k, l in enumerate(L):                 # saltos cortos del planchado: sin retraer
    if l.startswith(';TYPE:'): typ = l[6:].strip(); ab = None
    elif l.startswith((';LAYER_CHANGE', 'EXCLUDE_OBJECT')): ab = None
    elif l.startswith('G1'):
        c = {q[0]: float(q[1:]) for q in l.split(';')[0].split()[1:]}; x, y, e = c.get('X', x), c.get('Y', y), c.get('E', 0)
        if 'X' not in c and 'Y' not in c and e < 0: ab = (k, x, y) if typ == 'Ironing' else None; nr += typ == 'Ironing'
        elif 'X' not in c and 'Y' not in c and e > 0:
            if ab and np.hypot(x - ab[1], y - ab[2]) < 8: borrar += [ab[0], k]
            ab = None
print(f'retracciones planchando: {nr} -> {nr - len(borrar) // 2}'); borrar = set(borrar); L = [l for k, l in enumerate(L) if k not in borrar]

z = [(k, float(l[3:])) for k, l in enumerate(L) if l.startswith(';Z:')]
i = next(k for k, v in z if abs(v - Z_NEGRO) < 1e-3); fin = next(k for k, v in z if v > Z_NEGRO + 1e-3)
j = next(k for k in range(i, fin) if L[k].startswith('; printing object '))
# en ese punto el filamento está retraído 0,8: la purga arranca des-retrayendo y termina igual de retraída
ret = next(float(l.split()[1][2:]) for l in reversed(L[i:j]) if re.match(r'G1 E-[\d.]+', l))
n = 0
for k in range(j, fin):                   # primera capa negra: mitad de velocidad sólo al extruir
    m = re.match(r'G1 F(\d+)$', L[k].strip())
    if m and int(m[1]) <= 6000: L[k] = f'G1 F{int(int(m[1]) * FACTOR)}'; n += 1
purga = f'''M600
M106 S0 ; sin ventilador: la purga tiene que pegarse a la cama
; purga del negro, lejos de la pieza
G90
M83
G1 Z15 F1200
G1 X{PX0:g} Y{PY:g} F12000
M109 S{T_NEGRO} ; el negro va mas frio: menos hilos
G1 Z0.3 F900
G1 E{ret:g} F2400
G1 X{PX1:g} E14 F900
G1 Y{PY + 1.2:g} F3000
G1 X{PX0:g} E14 F900
G1 E-{ret:g} F2400
G1 X{PX0 - 12:g} F9000 ; limpia la punta
G1 Z15 F1200
M106 S255'''.split('\n')
if tirita:
    zz = zigzag(tx0, tx1, ty0, ty1, .6, .2)           # una linea ida y vuelta
    purga = ['M600', 'M106 S0', '; purga del negro arriba de la tirita', 'G90', 'M83', 'G1 Z15 F1200', zz[0].replace('F3000', 'F12000'),
             f'M109 S{T_NEGRO} ; el negro va mas frio: menos hilos', f'G1 Z{Z_NEGRO} F900', f'G1 E{ret:g} F2400', *zz[1:], f'G1 E-{ret:g} F2400',
             f'G1 Y{ty1 - 3:.2f} F9000 ; limpia la punta', f'G1 Y{ty0 + 3:.2f} F9000', 'G1 Z15 F1200', 'M106 S255']
L[j:j] = [f';COLOR_CHANGE,T0,{"#FFFFFF" if INVERTIDO else "#1A1C1D"} (capa {Z_NEGRO} mm)'] + purga
# el viaje de vuelta a la pieza se hace alto: baja recién encima del punto de arranque
k = j + 1 + len(purga); a = next(q for q in range(k, k + 10) if re.match(r'G1 Z[\d.]+ F', L[q]))
viaje = []; q = a + 1
while re.match(r'G1 X[-\d.]+ Y[-\d.]+( Z[\d.]+)?$', L[q].strip()): viaje.append(L[q]); q += 1
assert viaje and re.match(r'G1 Z%s\b' % re.escape(f'{Z_NEGRO:g}'), L[q]), L[a:q + 1]
xy = re.match(r'G1 X[-\d.]+ Y[-\d.]+', viaje[-1])[0]
L[a:q] = [xy + ' F24000', L[a]]

# miniatura: blanco hasta 3,0 y negro arriba, fondo claro
sys.path.insert(0, '/home/pedro/3D/nutrinatvet/gradilla_tubos/scripts')
from render import load_stl, render_bands
png = tmp + '.png'; render_bands([(load_stl(stl), [(Z_BLANCO + .01, C_CUERPO), (1e9, C_RELIEVE)])], 'top', png, res=0.2 if tirita else 0.05)
im = Image.open(png).convert('RGB'); bg = Image.new('RGB', (max(im.size) + 60,) * 2, (245, 245, 245))
bg.paste(im, ((bg.width - im.width) // 2, (bg.height - im.height) // 2)); bl = []
for s in (96, 300):
    b = io.BytesIO(); bg.resize((s, s), Image.LANCZOS).save(b, 'PNG'); d = base64.b64encode(b.getvalue()).decode()
    bl.append('\n'.join(['; THUMBNAIL_BLOCK_START', ';', f'; thumbnail begin {s}x{s} {len(d)}'] + ['; ' + d[x:x + 78] for x in range(0, len(d), 78)] + ['; thumbnail end', '; THUMBNAIL_BLOCK_END', '']))
g = '\n'.join(L); c = g.index('; HEADER_BLOCK_END\n') + len('; HEADER_BLOCK_END\n')
open(dst, 'w').write(g[:c] + '\n' + '\n'.join(bl) + g[c:])
print(f'{dst}: cambio a {"blanco" if INVERTIDO else "negro"} en z={Z_NEGRO}, retraccion {ret}, {n} velocidades bajadas en la primera capa negra')
