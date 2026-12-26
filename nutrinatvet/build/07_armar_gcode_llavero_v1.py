"""Termina el gcode del llavero que sale de Orca: cambio a negro con purga afuera de la pieza, planchado y miniatura.
Uso: python3 07_armar_gcode_llavero.py plate_1.gcode salida.gcode modelo.stl

1. Planchado sólo en el blanco (hasta z=3,0); las letras negras no se planchan.
2. Al empezar la capa de 3,2 mm: M600, 210 °C y una LÍNEA DE PURGA en la cama, adelante y lejos de la pieza.
   Así el primer negro (con restos de blanco y el moquito del cambio) queda ahí y no sobre el llavero.
3. La primera capa negra va a la mitad de velocidad, para que los trazos finos se agarren bien.
4. Miniatura blanca y negra para la pantalla de la KE.
"""
import base64, io, re, subprocess, sys, tempfile, os
import numpy as np
from PIL import Image
Z_BLANCO, Z_NEGRO, T_NEGRO, FACTOR = 3.0, 3.2, 210, 0.5
PX0, PX1, PY = 60.0, 140.0, 20.0          # línea de purga: X de 60 a 140, Y = 20 y 21,2 (cama 220 x 220)
src, dst, stl = sys.argv[1:4]
tmp = os.path.join(tempfile.mkdtemp(), 'p.gcode')
subprocess.run([sys.executable, '/home/pedro/3D/nutrinatvet/portalapicero/scripts/planchar_solo_hasta.py', src, str(Z_BLANCO), tmp], check=True)
L = open(tmp).read().split('\n')
assert 'M600' not in L and any(l.startswith('M83') for l in L) and any(l.startswith('G90') for l in L)

# la purga tiene que caer lejos de la pieza
pol = next(l for l in L if l.startswith('EXCLUDE_OBJECT_DEFINE')); P = np.array(re.findall(r'\[(-?[\d.]+),(-?[\d.]+)\]', pol), float)
assert P[:, 1].min() > PY + 15, f'la pieza llega hasta Y={P[:,1].min()}: no hay lugar para la purga'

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
L[j:j] = [f';COLOR_CHANGE,T0,#1A1C1D (capa {Z_NEGRO} mm)'] + purga
# el viaje de vuelta a la pieza se hace alto: baja recién encima del punto de arranque
k = j + 1 + len(purga); a = next(q for q in range(k, k + 10) if re.match(r'G1 Z[\d.]+ F', L[q]))
viaje = []; q = a + 1
while re.match(r'G1 X[-\d.]+ Y[-\d.]+( Z[\d.]+)?$', L[q].strip()): viaje.append(L[q]); q += 1
assert viaje and re.match(r'G1 Z3\.2\b', L[q]), L[a:q + 1]
xy = re.match(r'G1 X[-\d.]+ Y[-\d.]+', viaje[-1])[0]
L[a:q] = [xy + ' F24000', L[a]]

# miniatura: blanco hasta 3,0 y negro arriba, fondo claro
sys.path.insert(0, '/home/pedro/3D/nutrinatvet/gradilla_tubos/scripts')
from render import load_stl, render_bands
png = tmp + '.png'; render_bands([(load_stl(stl), [(Z_BLANCO + .01, (255, 255, 255)), (1e9, (40, 42, 45))])], 'top', png, res=0.05)
im = Image.open(png).convert('RGB'); bg = Image.new('RGB', (max(im.size) + 60,) * 2, (245, 245, 245))
bg.paste(im, ((bg.width - im.width) // 2, (bg.height - im.height) // 2)); bl = []
for s in (96, 300):
    b = io.BytesIO(); bg.resize((s, s), Image.LANCZOS).save(b, 'PNG'); d = base64.b64encode(b.getvalue()).decode()
    bl.append('\n'.join(['; THUMBNAIL_BLOCK_START', ';', f'; thumbnail begin {s}x{s} {len(d)}'] + ['; ' + d[x:x + 78] for x in range(0, len(d), 78)] + ['; thumbnail end', '; THUMBNAIL_BLOCK_END', '']))
g = '\n'.join(L); c = g.index('; HEADER_BLOCK_END\n') + len('; HEADER_BLOCK_END\n')
open(dst, 'w').write(g[:c] + '\n' + '\n'.join(bl) + g[c:])
print(f'{dst}: cambio a negro en z={Z_NEGRO}, retraccion {ret}, {n} velocidades bajadas en la primera capa negra')
