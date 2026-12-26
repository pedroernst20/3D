"""Separa la cama armada por 04_armar_cama.py en un STL por llavero (+ linea.stl), en su lugar de la cama.
Así Orca los toma como objetos distintos y termina cada llavero antes de pasar al siguiente: con un solo objeto
saltaba entre llaveros ~10 veces por capa (y >700 en la capa planchada), con hilos y golpes en la primera capa.
Uso: python3 08_separar_cama.py cama.stl carpeta_salida      -> laminar con --arrange 0 pasando todos los STL."""
import struct, sys, os, numpy as np
src, out = sys.argv[1:3]; os.makedirs(out, exist_ok=True)
b = open(src, 'rb').read(); n = struct.unpack('<I', b[80:84])[0]
T = np.frombuffer(b, dtype=np.dtype([('n', '<3f4'), ('v', '<9f4'), ('a', '<u2')]), count=n, offset=84)
k = 14 if (n - 12) % 14 == 0 and (n - 12) // 14 * 14 + 12 == n and 'cama_14' in src else 4
per = (n - 12) // k; assert per * k + 12 == n, 'no reconozco la cama'
def w(p, t): open(p, 'wb').write(b'llavero'.ljust(80) + struct.pack('<I', len(t)) + t.tobytes())
for i in range(k): w(f'{out}/llavero_{i + 1:02d}.stl', T[i * per:(i + 1) * per])
w(f'{out}/linea.stl', T[-12:]); print(k, 'llaveros + linea ->', out)
