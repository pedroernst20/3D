# Gradilla para 12 tubos de ensayo (2 × 6), mínimo filamento

Forma de "C": placa superior con agujeros, pared trasera calada y base con asientos. Adelante queda abierta
para ver los tubos. Se imprime **en una sola pieza, sin soportes**, acostada sobre la pared trasera
(los STL ya vienen orientados así).

| Archivo | Para tubos de | Ejemplos | Medidas (L × P × A) | PLA | Tiempo (Ender-3 V3 KE) |
|---|---|---|---|---|---|
| `stl/gradilla_12_tubos_13mm.stl` | 12–13 mm | tubos de sangre 13×75, 13×100 | 138 × 49 × 42 mm | 30,6 g | 1 h 19 min |
| `stl/gradilla_12_tubos_16mm.stl` | 15–16 mm | tubo de ensayo clásico 16×100, 16×150 | 156 × 55 × 55 mm | 38,4 g | 1 h 35 min |
| `stl/gradilla_12_tubos_18mm.stl` | 17–18 mm | 18×150, 18×180 | 168 × 59 × 60 mm | 43,1 g | 1 h 46 min |

**¿Qué tubo tengo?** La medida comercial es "diámetro × largo" en mm: un 16×150 mide 16 mm de diámetro.
Si no tiene la medida, medí el diámetro exterior con un calibre o una regla.

## Impresión
- Sin soportes y sin brim. Los agujeros son "gota" y los calados son rombos para que no haya voladizos.
- Capa 0,2 y 3 perímetros (las paredes de 2 mm salen macizas).
- PLA anda bien. Si la van a limpiar seguido con alcohol o desinfectante, mejor PETG.
  Ninguna de las dos aguanta autoclave ni agua hirviendo.

## Modificar
Todo está al principio de `scripts/gradilla.py` (agujero, distancia entre tubos, alto, espesores).
Para regenerar: `freecad.cmd scripts/gradilla.py`. Vista previa: `previews/resumen_16mm.png`.

## Gcode listo para la KE — `gcode/gradillas_16mm_x2_KE.gcode`
Son 2 gradillas de 16 mm en la misma cama, en un solo color y sin soportes. Tardan **2 h 58 min** y usan **77 g**.
- Perfiles de fábrica de Orca 2.5.4 para la KE con "Generic PLA @Creality Ender-3V3-all" (220 °C / 55 °C).
- Cambios: primera capa a 30 mm/s, 3 perímetros, relleno 20 % y retracción de 0,8 mm.
- **Capa de 0,24 mm.** Comparación para las 2 gradillas: a 0,20 tardan 3 h 21 min; a 0,24, 2 h 58 min; a 0,28, 2 h 38 min.
