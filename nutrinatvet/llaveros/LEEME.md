# Llavero Consultorio Integral Veterinario

Medalla Ø50 mm con orejita para argolla (agujero Ø4,5 mm). Medida total 50 × 58,5 mm.
Vista previa de todas las variantes: `previews/resumen.png`.

## Opción 1 (recomendada): una sola pieza — `stl/1_pieza/llavero_1pieza.stl`
- Espesor 3,8 mm: 3,0 mm de cuerpo + 0,8 mm de relieve (logo y aro del borde).
- Se imprime **tal como viene**: el teléfono va contra la cama, grabado 0,6 mm y ya espejado,
  así que se lee derecho al dar vuelta el llavero.
- **Dos colores con un solo extrusor** (vista previa: `previews/final_dos_colores.png`).
  Usá capas de 0,2 mm, también la primera. Es el mismo STL; solo se agregan 2 cambios de filamento en el slicer:
  1. Arrancás con el color **oscuro**. Las capas de 0 a 0,6 mm forman el dorso.
  2. Cambio a **claro** al comenzar la capa de **0,8 mm**. Esa capa tapa el grabado, así que el número y la huella se ven claros.
  3. Cambio a **oscuro** al comenzar la capa de **3,2 mm**: logo y aro en relieve.
  - Con un solo cambio (el de 3,2 mm) el logo sale en color y el número queda grabado del color del cuerpo.
  - En cada cambio, purgá hasta que salga el color nuevo limpio y limpiá el pico antes de seguir.
  - Los cambios valen para toda la bandeja: conviene imprimir varios llaveros juntos.

## Opción 1B (descartada): una pieza + tapa con el número en relieve — `stl/1_pieza_con_tapa/`
- `cuerpo.stl`: igual que la opción 1, pero atrás lleva un bolsillo de 1,6 mm y la huellita grabada.
- `tapa_numero.stl`: una placa de 41,7 × 18,7 mm con los números en relieve. Se imprime boca arriba.
  Encastra en el bolsillo (0,15 mm de juego por lado y chaflán abajo) y los números quedan al ras con el borde.
- Las dos piezas van en la **misma bandeja**, con 2 cambios de filamento:
  1. Arrancás con el color **oscuro**.
  2. Cambio a **claro** al comenzar la capa de **1,0 mm**.
  3. Cambio a **oscuro** al comenzar la capa de **3,2 mm**.
  Queda así: logo oscuro sobre fondo claro de un lado; del otro, dorso oscuro con números y huella claros.
  El canto queda con una franja oscura arriba y otra abajo.
- El techo del bolsillo se imprime como puente de ~19 mm. Si en tu impresora se cuelga, activá soportes
  "solo desde la cama": el único voladizo es el bolsillo, y queda tapado.
- Si la tapa entra muy justa, lijá apenas el borde o escalala al 99 % en X/Y. Pegala con cianoacrilato en gel.
- Previsualización: `previews/resumen_con_tapa.png`.

**Truco sin pegamento para la opción 1:** arrancás con oscuro, cambiás a claro al comenzar la capa de **0,8 mm** y
volvés a oscuro en la de **3,2 mm**. El fondo de los números grabados queda claro sobre el dorso oscuro
(`previews/1pieza_telefono_truco_color.png`).

## Opción 2: dos piezas pegadas — `stl/2_piezas/`
- `A_logo.stl` y `B_telefono.stl` se imprimen las dos con el relieve hacia arriba (1,6 mm de cuerpo + 0,8 mm de relieve).
  Cambio de color al comenzar la capa de **1,8 mm**. Las dos caras quedan bicolor.
- Unión: cada pieza trae 2 agujeros (Ø1,95 × 0,8 mm) en el dorso. Cortá 2 trocitos de filamento de 1,75 mm
  de ~1,5 mm de largo como clavijas, pegá con cianoacrilato o epoxi y alineá pasando algo por el agujero de la argolla.
  Espesor final 4,8 mm.

## Multicolor (AMS / MMU) — carpetas `multicolor/`
Importar el cuerpo y el relieve **juntos como un solo objeto con varias partes** y asignar un filamento a cada parte.

## Parámetros de impresión sugeridos
- Pico 0,4 mm, capas de 0,2 mm, generador de perímetros **Arachne** (viene por defecto en Prusa/Orca/Cura 5):
  las líneas más finas del logo miden ~0,5 mm.
- 3 perímetros, relleno 20 %, 4 capas superiores y 4 inferiores.
- Compensación de pata de elefante 0,1–0,15 mm para que el número grabado no se cierre en la primera capa.
- PLA o PETG.

## Regenerar / modificar
1. `python3 scripts/01_vectorizar_logo.py`: logo → vectores (con `DILATE_PX` se ajusta el engrosado de las líneas).
2. `freecad.cmd scripts/02_generar_llavero.py`: genera todos los STL (tamaño, espesores, texto y posiciones están al principio del script).
3. `python3 scripts/03_render_preview.py <stl> <png> [top|bottom]`: render rápido.
   `python3 build/render_colores.py` arma las vistas con los cambios de color.
   `python3 build/check_stl.py <stl...>` controla que las mallas estén cerradas.

## Producción en serie (Ender-3 V3 KE, cama 220 × 220)
- `stl/cama/cama_14_llaveros_1cambio.stl` y `cama_14_llaveros_2cambios.stl`: 14 llaveros en filas alternadas de 4 y 3
  (el acomodo automático de Orca mete 12). Se laminó con OrcaSlicer: perfil KE, PLA, capa de 0,2, 3 perímetros, 20 % de relleno, Arachne.
  - 1 cambio: 3 h 05 min y 81,7 g por cama. El cambio de color es a los ~2 h 37 min (capa de 3,2 mm).
  - 2 cambios: 2 h 52 min y 79,5 g por cama. Los cambios son a los ~50 min (capa de 0,8) y a los ~2 h 24 min (capa de 3,2).
- Un llavero suelto: ~5,9 g y ~13 min.
- Costos: `python3 scripts/05_costos.py` (los precios se editan al principio del archivo).


## Portalápices
Ahora tiene su propia carpeta: `/home/pedro/3D/nutrinatvet/portalapicero/`.

## Camas v4 (las que hay que usar) — `gcode/cama_4_llaveros_v4_KE.gcode` y `gcode/cama_14_llaveros_v4_KE.gcode` (2026-12-21)
Foto del usuario: en los números feos falla el **primer 6** (632): se pierde la columnita del hueco y el 6 queda como una mancha.
Aun con un objeto por llavero (v3), Orca hacía esa columnita (y la de otros 6/9) en una visita aparte, casi siempre la primera de la
capa 1, lejos del resto del llavero. `07_armar_gcode_llavero.py` ahora junta esos tramos con el resto de su llavero
(`juntar()`): 1 entrada por llavero y por capa en todas las capas. Recorridos idénticos a la v3, sólo cambia el orden.

## Camas v3 (reemplazadas por la v4, archivos en `build/`)
Las v2 siguieron dando algunos ásperos y números feos. El usuario notó que la impresora saltaba entre llaveros a mitad de capa:
con la cama como **un solo objeto**, Orca entraba ~10 veces por capa a cada llavero (109 entradas en la capa 1, 714 en la planchada).
Ahora cada llavero es un objeto aparte (`scripts/08_separar_cama.py` -> `stl/cama/separados_14/`, laminar con `--arrange 0` pasando
todos los STL): 1 entrada por llavero y por capa. Mismos ajustes que v2. Pendiente: ver fotos de los defectos para confirmar.
Sospechoso para los números: los huecos del 6 y del 9 son columnitas sueltas de ~1,5 mm en las capas 0,2–1,0.

## Camas v2 — `gcode/cama_4_llaveros_v2_KE.gcode` (primero) y `gcode/cama_14_llaveros_v2_KE.gcode` (después, 2 veces)
La primera cama de 14 (v1, 2026-12-19) dio 2 llaveros con la cara áspera, 1 áspero a medias y 1 con el número de atrás mal. Mismos ajustes en
los 14: lo áspero empezaba al arrancar un llavero, después de 5 min planchando el anterior. Causa más probable: falta de plástico por planchar
muy lento y con ~96 retracciones sobre 18 mm de filamento. Cambios (`proc_llavero_detalle_v2.json`, `fil_llavero_v2.json`):
- planchado a 100 mm/s y cada 0,15 mm (antes 50 y 0,1): 1 min 40 por llavero en vez de 5, misma cantidad de plástico por mm²;
- sin retracción en los saltos cortos del planchado: 96 -> 37 por llavero (lo hace `07_armar_gcode_llavero.py`);
- cama a 60 °C (antes 55), para que agarren mejor los números;
- la purga del negro es **una línea ida y vuelta** sobre una paredcita de 1,2 mm de ancho (el usuario no quiere tiras gruesas ni parches).
- 4 llaveros: ~1 h 45, pausa a ~1 h 25. 14 llaveros: ~6 h, pausa a ~4 h 55 (más 5-10 min de calentar y calibrar).

## Cama de 14, v1 (no usar) — `build/cama_14_llaveros_KE_v1.gcode`
Misma receta que el llavero probado. ~6 h 40; pausa para pasar a **negro** a las ~5 h 40 (capa de 3,2 mm). 83 g de blanco y 5 g de negro por cama.
- Al arrancar purga blanco en la esquina de atrás a la derecha (saca restos del negro de la cama anterior).
- Después de la pausa purga el negro **arriba de una tirita blanca** en la esquina de atrás a la izquierda: a ras de la cama el cabezal podría chocar las piezas.
- Para rehacerla: `04_armar_cama.py stl/1_pieza/llavero_1cambio.stl stl/cama/cama_14_llaveros_1cambio.stl 3.0`, laminar con
  `proc_llavero_detalle.json` + `fil_llavero.json` y terminar con `07_armar_gcode_llavero.py`.

## Llavero de prueba — `gcode/llavero_detalle_KE.gcode`
Revisión del 2026-12-19. Reemplaza a `llavero_prueba2_1cambio_KE.gcode`. ~30 min, ~5,9 g de blanco y ~0,4 g de negro.
Arrancás con **blanco**; a los ~25 min (capa de 3,2 mm) pausa y pasás a **negro**.
- **Modelo:** las "A" se tapaban al engrosar las líneas. `01_vectorizar_logo.py` ahora conserva los huecos chicos del logo original.
- **Laminado** (`build/orca254/proc_llavero_detalle.json`): pared externa a 35 mm/s (antes 200), interna a 50 (antes 300), cara superior a 60 (antes 250),
  cara blanca planchada, Arachne ajustado para trazos finos. Primera capa a 30 mm/s, igual que antes.
- **Filamento** (`fil_llavero.json`): 220 °C la primera capa, 215 °C el resto, 210 °C el negro.
- **Cambio de color** (`scripts/07_armar_gcode_llavero.py`): después de la pausa hace dos líneas de purga en la cama, adelante,
  y recién ahí va a la pieza. La primera capa negra sale a la mitad de velocidad.
- `build/comparar_capas.py` compara lo que traza la boquilla con el corte del STL.
- **Impreso el 2026-12-19: salió perfecto.** Con esta receta se hizo la cama de 14.

## Versión anterior — `gcode/llavero_prueba2_1cambio_KE.gcode`
La primera prueba salió con hilos sobre la cara blanca y con las líneas del logo finas y onduladas. Cambios para la versión 2:
- **Modelo:**
  - líneas del logo de ~0,7–0,9 mm, antes ~0,5 (`DILATE_PX` = 16);
  - relieve de 0,6 mm, antes 0,8 (`RELIEF`).
- **Laminado:** perfiles de fábrica de Orca 2.5.4 para la KE con "Generic PLA @Creality Ender-3V3-all", más estos cambios:
  - primera capa a 30 mm/s;
  - Arachne;
  - 3 perímetros;
  - relleno 20 %;
  - pata de elefante 0,1;
  - evitar cruzar perímetros;
  - **retracción 0,8 mm a 40 mm/s** (de fábrica: 0,5 a 30).

  Archivos: `build/orca254/machine_llavero.json` y `proc_llavero_prueba.json`.
- Arrancás con **blanco** a 220 °C. Hay **1 cambio** (M600), al comenzar la capa de 3,2 mm (~12 min): pasás a **negro** (los detalles van en negro desde el 2026-12-19, antes gris).
  El gcode es el mismo para cualquier color. Con negro sobre blanco se nota todo: extruí hasta que salga negro puro y limpiá el pico antes de seguir.
  El gcode baja el pico a **210 °C** para el logo (`insertar_cambio.py ... 3.2 salida.gcode 210`).
- 14 min en total. Vista de las capas: `previews/llavero_prueba_capas.png`.
- Si quedan pelitos, se sacan con una pasada rápida de pistola de calor. Filamento húmedo = más hilos: secalo si estuvo mucho tiempo afuera.
