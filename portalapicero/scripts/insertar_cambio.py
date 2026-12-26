"""Agrega UN cambio de color (M600) al comenzar la capa de altura z de un gcode de OrcaSlicer.
Uso: python3 insertar_cambio.py entrada.gcode [altura_mm=1.4] [salida.gcode] [temp_nueva_°C]
  temp_nueva: si se da, después del cambio pone esa temperatura de pico (p. ej. 210 para que el logo haga menos hilos).
- Laminado normal ("Por capa"): el cambio vale para toda la cama (como el botón "+" de Orca).
- Laminado "Por objeto" (secuencial): el cambio queda SOLO en el primer objeto que se imprime (p. ej. la medalla)."""
import sys
src = sys.argv[1]; z = float(sys.argv[2]) if len(sys.argv) > 2 else 1.4
dst = sys.argv[3] if len(sys.argv) > 3 else src.replace('.gcode', '_cambio.gcode')
temp = int(sys.argv[4]) if len(sys.argv) > 4 else None
L = open(src).read().split('\n')
assert 'M600' not in L, 'El gcode ya tiene un M600'
secuencial = any(l.strip() == '; print_sequence = by object' for l in L)
first = next(l for l in L if l.startswith('; printing object '))
i = next(k for k, l in enumerate(L) if l.startswith(';Z:') and abs(float(l[3:]) - z) < 1e-3)
j = next(k for k in range(i, len(L)) if L[k].startswith('; printing object '))
if secuencial:
    assert L[j] == first, f'La capa {z} no es del primer objeto ({first[18:]})'
L[j:j] = [f';COLOR_CHANGE,T0,#000000 (capa {z} mm)', 'M600'] + ([f'M104 S{temp} ; temperatura para el color nuevo'] if temp else [])
open(dst, 'w').write('\n'.join(L))
print(f'M600 insertado al comenzar la capa de {z} mm' + (f' solo en "{first[18:]}"' if secuencial else ' (toda la cama)') + f' -> {dst}')
