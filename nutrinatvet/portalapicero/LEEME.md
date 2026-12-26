# Portalápices con el logo (Consultorio Integral Veterinario)

Vaso de 70 × 71 × 85 mm (atrás redondo, frente plano), con el logo en relieve (0,6 mm) en el frente.
Apoyo de 70 × 70 mm: antes de volcar aguanta 43° de inclinación hacia adelante y 50° hacia atrás (la versión anterior, de 54 mm de fondo, volcaba a 33°).
Está pensado para gastar el mínimo de filamento: pared de 0,8 mm (2 líneas con pico 0,4) y base de 1,2 mm.

- **Imprimir:** `stl/portalapicero.stl`, parado tal como viene, sin soportes ni brim.
  En la Ender-3 V3 KE con PLA y capa de 0,2: **23,5 g y 1 h 08 min** (costo ≈ $755).
- **Logo:** sale del mismo color que el vaso. Para que resalte, pasale un marcador indeleble o un pincel casi
  seco con acrílico solo por el relieve.
- **Vista previa:** `previews/portalapicero.png`.

## Versión 2 colores (recomendada) — `stl/bicolor/`
- `vaso.stl`: vaso liso de 70 × 71 × 85 mm, con un aro guía en el frente. Va parado, en un color: 23,5 g y 1 h 07 min.
- `medalla.stl`: disco de Ø48 × 2 mm con el logo, igual a la cara del llavero. Va acostado, con cambio de color en la capa de **1,4 mm**: 3,0 g y ~5 min.
- Se pega con cianoacrilato en gel o con Poxipol. El aro guía la centra sola y tapa la línea del pegamento.
- **Todo en una sola impresión, con el cambio de color SOLO en la medalla (recomendado):**
  `gcode/portalapicero_2colores_KE.gcode` está listo para mandar a la KE. Usa el perfil de fábrica de la KE + PLA genérico (220 °C / 55 °C), con la **primera capa a 30 mm/s**
  y capa de **0,20 mm**. La medalla necesita 0,20 para que el cambio caiga justo a 1,2 mm. El vaso a 0,16 tardaría 86 min; a 0,24, 61 min.
  1. Arrancá con el filamento **claro**.
  2. Primero imprime la medalla. A los **~5 min** se pausa (M600): cambiá al **oscuro** y reanudá.
  3. Termina la medalla y después imprime el vaso entero, todo oscuro y sin franjita.
  Total: ~1 h 17 min, 2,6 g de claro + 23,8 g de oscuro.
  Orca no deja poner cambios de color en el modo "Por objeto": el `M600` lo agrega `scripts/insertar_cambio.py`.
  Para relaminarlo con tus propios ajustes:
  1. En Orca, cargá `medalla.stl` y `vaso.stl` como objetos separados.
  2. Poné Proceso > Otros > Secuencia de impresión = **Por objeto**.
  3. Laminá y exportá el gcode.
  4. Corré `python3 scripts/insertar_cambio.py archivo.gcode 1.4`.
- **Solo el vaso, en un color:** `gcode/portalapicero_vaso_KE.gcode`. Tarda 1 h 12 min y usa 23,5 g (7,9 m).
  Primera capa a 30 mm/s, capa de 0,20 y retracción de 0,8.
  El aro guía queda listo para pegar la medalla más adelante: `medalla.stl`, con cambio de color a 1,4 mm.
- Alternativa en modo normal (por capa): `portalapicero_2colores_juntos.stl` con un cambio en la capa de 1,40 mm. El cambio afecta a
  toda la cama, así que el vaso queda con una franjita clara de 1,2 mm en la base.
- Costo ≈ $900 (vaso $752 + medalla $144, sin contar el pegamento).
- **Más estable todavía:** pegá 2 o 3 arandelas o monedas en el fondo de adentro; quedan tapadas por las lapiceras.
- Vista previa: `previews/bicolor.png`.

## Modificar
Medidas, espesores y tamaño del logo están al principio de `scripts/portalapicero.py`.
Para regenerar todo (1 color y 2 colores): `freecad.cmd scripts/portalapicero.py`.
El logo vectorizado está en `build/logo_rings.json`; es una copia del de `/home/pedro/3D/nutrinatvet/llaveros/`.

## Medalla gris + blanco (gcode listo) — `gcode/medalla_gris_blanco_KE.gcode`

El vaso ya está impreso en blanco.

- **Este archivo trae 1 medalla:** ≈ 14 min, pausa para el blanco ≈ min 12, 2,7 g de gris + 0,3 g de blanco.
- **`gcode/medalla_x2_gris_blanco_KE.gcode`:** la misma con 2 medallas, por si hace falta un repuesto.

- **Fondo gris (capas 0–1,2 mm).**
  - Al llegar a la capa de 1,4 mm se pausa con M600 (≈ min 24) para pasar a **blanco**: logo y aro de 0,6 mm.
  - Con 2 medallas: total ≈ 28 min; 5,4 g de gris + 0,6 g de blanco.
- **Cambios respecto de la versión anterior (pensados para filamento medio húmedo):**
  - **Logo con trazo grueso**, el mismo del llavero v2: ~0,7–0,9 mm = 2 pasadas. Antes era ~0,5 mm.
    - El viejo quedó en `build/logo_rings_v1_trazo_fino.json`.
  - **Relieve de 0,6 mm** (3 capas) en vez de 0,8: menos capas con saltitos = menos hilos.
  - **Planchado sólo del fondo gris** (capa 1,2): queda liso y parejo y hace resaltar el logo.
    - Orca también planchaba la cara de arriba de los trazos blancos, cosa que sólo suma hilos.
    - Se saca con `scripts/planchar_solo_hasta.py`.
  - **Temperaturas:** gris a 215 °C (primera capa a 220); el blanco pasa a **210 °C** al hacer el cambio.
  - **Velocidades:** paredes a 50/80 mm/s; viajes a 500 mm/s (menos tiempo para gotear); "evitar cruzar paredes" activado.
- **Perfiles:** `nutrinatvet/llaveros/build/orca254/proc_medalla.json` + `fil_medalla.json` + `machine_llavero.json`.
- **Cómo se armó:** Orca → `planchar_solo_hasta.py plate_1.gcode 1.2` → `insertar_cambio.py ... 1.4 ... 210` → miniatura.
- **Pegado:** si quedan pelitos, pistola de calor rápido. Se pega dentro del aro guía del vaso con gotita o cemento de contacto.
