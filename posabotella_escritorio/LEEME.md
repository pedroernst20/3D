# Posabotella giratorio bajo escritorio

Se atornilla abajo del escalón del borde del escritorio (cara de 31,8 mm, baja 19 mm) y gira 180°:
afuera, la botella queda parada al costado del escritorio; adentro, el vaso queda guardado bajo el tablero.
Hecho para una botella de 81,8 mm de diámetro medida en la funda de goma (vaso de 84,5 mm, 50 mm de profundidad).

## Versión vigente: `stl_v3/` (placa impresa acostada)
| Pieza | Archivo | Cómo va en la cama | Paredes / relleno | Gramos |
|---|---|---|---|---|
| Placa con perno de 29 mm | `posabotella_bracket_v3.stl` | cara del escritorio abajo, perno arriba | 6 / 100 % | ~87 |
| Brazo con vaso | `posabotella_arm_v3.stl` | piso del vaso abajo | 4 / 20 % gyroid | ~108 |
| Arandela con hexágono | `posabotella_washer_v3.stl` | avellanado abajo | 5 / 50 % (o 100 %) | ~9 |

- Sin soportes. Capa de 0,20 mm.
- Placa: 220 °C, ventilador al 60 % como máximo, para que las capas peguen fuerte (el perno trabaja entre capas).
- Arranque suave en todas: primera capa a 20 mm/s, 4 capas de transición, ventilador apagado hasta la capa 3, cama a 65 °C en la primera capa.
- Perfiles de Orca en `build/`: `proc_posabotella_placa_v4.json` + `fil_negro_capas_fuertes.json` (placa y arandela),
  `proc_posabotella_brazo_v3.json` + `fil_negro_firme.json` (brazo).

## Armado
- 5 tornillos para madera de 4 × 25 mm, cabeza fresada: 4 para la placa y 1 que traba la arandela en la punta del perno.
- Hacer agujeros guía de 2,5 mm antes de atornillar la placa, centrada en el escalón.
- El tornillo de la arandela regula qué tan duro gira el brazo: apretar de a poco, rosca en plástico.
- Guardarlo siempre sin la botella.

## Historial
- `stl/` y `build/posabotella.py`: primera versión (perno de 20 mm). Quedó débil en las pruebas de resistencia.
- `stl_v2/`: placa para imprimir de costado. Falló 3 veces cerca de la capa 9: el perno acostado tiene un voladizo de 72°
  pegado a la cama que se deforma y arma un pegote. Por eso la v3 se imprime acostada, con el perno engrosado a 29 mm.
