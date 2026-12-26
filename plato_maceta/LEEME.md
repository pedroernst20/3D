# Plato antigoteo para maceta

Maceta cónica de base Ø85,5 mm, boca Ø115,5 mm y alto 96,2 mm.

- **Pieza:** `stl/plato_maceta.stl`, de Ø107,5 × 18 mm. Se regenera con `freecad.cmd scripts/plato.py`.
  - Pared abierta 15°, con 7 mm de juego con la maceta en el borde.
  - 6 nervios de 3 mm levantan la maceta, así las raíces no quedan en el agua.
  - Junta hasta ~130 ml antes de rebalsar; ~20 ml quedan por debajo de la maceta.
- **Gcode liso:** `gcode/plato_maceta_KE.gcode`. Tarda 46 min y usa 25,8 g (8,7 m) de PLA. Tiene miniatura.

## Versión decorada (la que está en la impresora)

- **Pieza:** `stl/plato_maceta_deco.stl`, de Ø108 × 18 mm.
  - Por fuera lleva 12 dibujos en relieve de 0,8 mm que se repiten: flor, huellita, carita de perro y hueso (3 de cada uno).
  - El relieve va solo hacia afuera: la pared interior y el fondo son iguales que en el liso.
- **Gcode:** `gcode/plato_maceta_deco_KE.gcode`. Tarda 1 h 9 min y usa 26,8 g (9,0 m) de PLA. Tiene miniatura y ya está subido a la KE.
- Para la carita de perro, las orejas van separadas de la cabeza por una ranura de 0,8 mm. Si se tocan, parece un fantasma.
- Las variantes que probé de la cara están en `build/probar_perro.py`.
- Si salen pelitos entre los dibujos (hay hasta ~70 retracciones por capa), se sacan pasándole la pistola de calor rápido.

## Ajustes para que no pierda agua

Los ajustes se tocan sobre el perfil de fábrica de la KE (Orca 2.5.4):

- **Proceso:** `nutrinatvet/llaveros/build/orca254/proc_plato.json`
  - Capa de 0,2 mm; primera capa a 30 mm/s.
  - Fondo de 6 capas sólidas.
  - 4 paredes, relleno al 100 %.
  - Paredes a 80 y 120 mm/s, relleno sólido a 150 mm/s.
  - Solape relleno-pared del 30 %.
- **Filamento:** `nutrinatvet/llaveros/build/orca254/fil_estanco.json`
  - Pico a 225 °C, flujo 1,02.
- **Máquina:** `machine_llavero.json`, con retracción 0,8 mm a 40 mm/s.

## Antes de usarlo

Llenalo de agua y dejalo un par de horas sobre la pileta o un papel. Si aparece humedad abajo o en la pared, el filamento está húmedo; secalo y reimprimí. Otra opción es pasarle por dentro una mano de barniz o de resina epoxi.

## Plato grande con patas (maceta de piso)

Maceta de base Ø175 mm, boca Ø240 mm y alto 190 mm. Con tierra mojada pesa unos 8–10 kg.

- **Pieza:** `stl/plato_grande.stl`, de Ø199,6 × 30 mm. Se regenera con `freecad.cmd scripts/plato_grande.py`.
  - El fondo queda 6 mm por encima del piso.
  - Por fuera, 12 aberturas trapezoidales forman 12 patitas.
  - Por debajo del fondo hay 9 barras paralelas cada 20 mm, también apoyadas en el piso:
    - Reparten el peso de la maceta por todo el fondo.
    - El fondo se imprime como puentes de 18 mm de una barra a la otra, sin soportes.
    - Tienen muescas para que circule el aire.
  - Por dentro lleva 8 nervios de 3 mm donde apoya la maceta.
  - Juego de 7 mm en el borde.
  - Junta ~0,64 l antes de rebalsar.
- **Gcode:** `gcode/plato_grande_KE.gcode`. Tarda 2 h 54 min y usa 114,8 g de PLA. Ya está subido a la KE.
  - Capa de 0,24 (primera capa de 0,2 a 30 mm/s); fondo de 1,44 mm (6 capas).
  - Mismos ajustes para que no pierda agua que el chico: `proc_plato_024.json` + `fil_estanco.json`.
- Los arcos de las patas tienen costados a 45° y un techo de solo 10 mm. Con arcos rectos de 24 mm, Orca avisaba de un "voladizo flotante": marca cualquier zona sin apoyo a más de 6 mm del borde.
