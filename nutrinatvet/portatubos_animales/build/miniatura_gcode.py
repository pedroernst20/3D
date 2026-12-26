"""Pega miniaturas (96 y 300 px) a un gcode de Orca, después de HEADER_BLOCK_END, sacando las que tuviera.
Uso: miniatura_gcode.py origen.gcode destino.gcode miniatura.png"""
import base64, io, re, sys
from PIL import Image
src, dst, png = sys.argv[1:4]
sq = Image.open(png).convert('RGB')
L = open(src).read()
L = re.sub(r'\n; THUMBNAIL_BLOCK_START.*?; THUMBNAIL_BLOCK_END\n', '\n', L, flags=re.S)
assert not any(l.startswith('M600') for l in L.split('\n'))
bl = []
for s in (96, 300):
    b = io.BytesIO(); sq.resize((s, s), Image.LANCZOS).save(b, 'PNG'); t = base64.b64encode(b.getvalue()).decode()
    bl.append('\n'.join(['; THUMBNAIL_BLOCK_START', ';', f'; thumbnail begin {s}x{s} {len(t)}'] + ['; ' + t[x:x + 78] for x in range(0, len(t), 78)] + ['; thumbnail end', '; THUMBNAIL_BLOCK_END', '']))
c = L.index('; HEADER_BLOCK_END\n') + len('; HEADER_BLOCK_END\n')
out = L[:c] + '\n' + '\n'.join(bl) + L[c:]
open(dst, 'w').write(out)
a = [l for l in re.sub(r'; THUMBNAIL_BLOCK_START.*?; THUMBNAIL_BLOCK_END', '', out, flags=re.S).split('\n') if l.strip()]
b = [l for l in open(src).read().split('\n') if l.strip()]
print(dst, 'cuerpo igual al de Orca:', a == b)
