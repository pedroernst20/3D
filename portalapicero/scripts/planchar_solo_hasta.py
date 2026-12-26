"""Deja el planchado (ironing) de Orca sólo en las capas de altura <= z_max y lo saca del resto.
Uso: python3 planchar_solo_hasta.py entrada.gcode z_max [salida.gcode]

Sirve para planchar el fondo de la medalla (último piso gris) sin planchar la cara de arriba del logo:
en trazos finos el planchado sólo suma saltitos y retracciones, o sea más hilos.
Requiere extrusión relativa (M83, como saca Orca para la KE). Sólo borra las líneas que extruyen
dentro de los bloques ;TYPE:Ironing: los viajes, retracciones, wipes y subidas de Z quedan, así que
todas las posiciones siguen siendo absolutas y el filamento queda en el mismo estado de retracción.
"""
import re, sys
src, zmax = sys.argv[1], float(sys.argv[2])
dst = sys.argv[3] if len(sys.argv) > 3 else src.replace('.gcode', '_planchado.gcode')
L = open(src).read().split('\n')
assert any(l.startswith('M83') for l in L), 'el gcode no usa extrusión relativa (M83)'
EXT = re.compile(r'^G1 (?=.*X)(?=.*Y).*E(\.\d+|\d+\.?\d*)\b')     # XY con E positiva
out, z, ironing, removed = [], 0.0, False, 0
for l in L:
    if l.startswith(';Z:'): z = float(l[3:])
    if l.startswith(';TYPE:'): ironing = l == ';TYPE:Ironing'
    elif l.startswith((';LAYER_CHANGE', '; printing object', '; stop printing object')): ironing = False
    if ironing and z > zmax + 1e-6 and EXT.match(l.split(';')[0].strip()):
        removed += 1; continue
    out.append(l)
open(dst, 'w').write('\n'.join(out))
print(f'{dst}: borradas {removed} líneas de planchado por encima de z={zmax}')
