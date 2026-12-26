# Portatubos con forma de animal (low-poly, diseño propio)

Pedido de la tía (veterinaria): portatubos como los de la foto (perro echado y gato durmiendo) para sus tubos de
13-14 mm. Diseño propio, se puede vender.

| Animal | Tubos | Medidas | PLA | Tiempo (KE, 0,2 mm, 12 % gyroid, 3 paredes) | Soporte |
|---|---|---|---|---|---|
| `stl/portatubos_perro.stl` | 3 | 152 × 65 × 72 mm | 70 g | 3 h 03 min | árbol, 11 g (hocico, orejas) |
| `stl/portatubos_gato.stl`  | 4 | 117 × 83 × 48 mm | 68 g | 2 h 38 min | árbol, 3 g (cola y manos, abajo) |

Agujeros de Ø14,6 mm y 28 mm de hondo (tubo de 14 justo, de 13 con un poco de juego), 19-22 mm entre centros.

## Cómo se hace
`scripts/animal.py perro|gato [--agujero 14.6] [--prof 28] [--caras 600]`
(con `.venv/bin/python`; el venv tiene scikit-image, trimesh, manifold3d y fast-simplification)
1. El animal se esculpe con elipsoides y cápsulas unidas en suave (SDF), en `perro()` y `gato()`.
2. Marching cubes + simplificación a ~600 caras = look low-poly.
3. Base plana y agujeros con manifold3d (sale estanco). Informa pared alrededor de los agujeros y voladizos.
Vista: `scripts/render3d.py stl/portatubos_gato.stl preview/gato 8E6FD6 -125,-40` (con los tubos puestos).
Laminado: perfil `build/proc_animal.json` (soporte árbol sólo desde la cama, 45°) + máquina y filamento de los llaveros.

## Gcode de los dos juntos — `gcode/portatubos_perro_gato_KE.gcode` (2026-12-23)
Perro + gato en la misma cama, un solo color, soporte árbol desde la cama. **5 h 53 min, 140 g** (15 g de soporte).
Costo: `python3 scripts/costos.py` (producción ~$4.200; con 30 min de mano de obra ~$9.200; lista ~$13.800; conocido ~$11.000).
Agujeros de 14,6 mm: si los tubos resultan de 13 mm justos, regenerar con `--agujero 13.8`.

## Orejas del gato corregidas (2026-12-23)
El borde del hueco de las orejas quedaba de 0,55 mm (corte rasante). Ahora el hueco corta la oreja casi en ángulo recto
(`HUECO_OREJA` en `scripts/animal.py`); la pared más fina del gato pasó a 1,18 mm. Copia anterior: `build/animal_v3.py`, `build/portatubos_gato_v3.stl`.
- `gcode/portatubos_perro_gato_KE.gcode`: los dos juntos en blanco, **5 h 49 min, 139,7 g**.
- `gcode/portatubos_gato_negro_KE.gcode`: el gato solo en negro (210 °C), **2 h 41 min, 68,3 g**. El perro solo en blanco está laminado en `build/orca_perro` (3 h 08 min, 71,5 g), sin miniatura.
