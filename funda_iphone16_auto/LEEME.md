# Funda iPhone 16 de TPU + encastre de cuarto de vuelta para el auto (sin imanes ni pegamento)

La **funda** es de TPU 95A y la imprime otra persona: mandarle la carpeta `para_imprimir_tpu/` (STL, STEP e instrucciones).
La **traba** es rígida (PETG). Tiene un ala de 70 x 61,5 mm que queda atrapada entre la espalda de goma y el teléfono; no se pega.
El **cabezal** no cambió: apoyar el teléfono acostado, con la cámara a la izquierda, y girar un cuarto de vuelta en sentido horario hasta el clic y el tope.
Estado: revisado sólo en la computadora; **falta probarlo impreso**.

| Orden | Pieza | Archivo | Material | Peso | Tiempo |
|---|---|---|---|---|---|
| 1 | Traba, prueba de giro | `gcode/traba_ala_SOLO_PRUEBA_PLA_KE.gcode` | PLA, sólo para probar | 13,9 g con soportes | 27 min |
| 1 | Cabezal con bola de 17 mm | `gcode/cabezal_bola_17mm_KE.gcode` | PLA (PETG para uso diario) | 8,4 g | 30 min |
| 2 | Funda | `para_imprimir_tpu/funda_iphone16_TPU95A.stl` | TPU 95A | unos 46 g | según impresora |
| 3 | Traba definitiva | `stl/traba_ala_PETG.stl` | PETG, 4 paredes, 100 %, soportes sólo desde la cama | unos 12,5 g | sin receta probada |

La traba y el cabezal son también la prueba del calce: imprimirlos antes de mandar a hacer la funda.
Los soportes de la traba van sólo por afuera, bajo el ala. Lijar lo que quede: esa cara apoya en la goma.

## Clip para la rejilla del Ka (4 piezas más; medidas de la rejilla estimadas por foto, sin probar)
| Pieza | Gcode | PLA | Tiempo |
|---|---|---|---|
| Gancho | `gcode/gancho_rejilla_KE.gcode` | 2,0 g | 7 min |
| Placa de apoyo | `gcode/placa_apoyo_KE.gcode` | 2,6 g | 8 min |
| Zócalo de la bola | `gcode/zocalo_bola_KE.gcode` | 9,7 g | 33 min |
| Manguito de apriete | `gcode/manguito_apriete_KE.gcode` | 9,1 g | 34 min |

Imprimir primero gancho y placa y probarlos en la rejilla: el gancho pasa sobre la 2.ª lama y la toma por atrás.
Sirve para lamas de unos 14 a 22 mm de fondo y con 8 mm o más de luz entre una y otra. Medir fondo, espesor y distancia.
Armado: manguito por encima de la bola, bola a presión en el zócalo, gancho en la lama, placa por la varilla,
enroscar el zócalo a mano (suave, la lama es plástica) y apretar el manguito.
El modelo editable del clip está en 3D Builds; estos STL salen de ahí (no de `funda.py`).

## Armado de la funda
1. Meter la traba desde adentro, con el lado más largo del ala hacia abajo, hasta que asome por la ventana.
2. Limpiar arenilla y rebabas: la cara del ala mira al vidrio, a 0,2 mm.
3. Poner el teléfono: primero el lado de los botones de volumen, después estirar las otras esquinas.

## Ajustes (en 3D Builds)
- Botones duros: `membrana` 0,7 u `aire_boton` 0,1. Se aprietan solos: `aire_boton` 0,4.
- Teléfono flojo: `holgura` 0. Muy justo: `holgura` 0,3.
- Clic muy duro: `clic` 0,4. Muy flojo: `clic` 0,8. No gira: `juego` 0,5 o `juego_axial` 0,3.
- Laminar: `scripts/laminar.sh nombre archivo.stl clave=valor ...`

## Límites
- El PLA se ablanda a 55-60 °C: no dejar piezas de PLA en el auto al sol.
- La funda mide 77,5 x 153,5 x 13,7 mm. Sin carga MagSafe.
- No se calculó cuánto protege en una caída.
- Versiones viejas: `anterior_funda_rigida/` (PLA) y `anterior_imanes/`. `scripts/funda.py` genera la de imanes.

## 3D Builds
https://claude.ai/artifact/LQ8vnSDLx9MrPmCGEHebRA
