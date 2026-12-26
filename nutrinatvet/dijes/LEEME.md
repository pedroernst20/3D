# Dijes para mascotas (muestras para la veterinaria)

Dijes personalizados: cuerpo blanco de 2,4 mm + relieve de 0,6 mm (nombre, borde y dibujitos) en el
color del cambio de filamento (negro). Atrás, el teléfono grabado 0,6 mm (se lee al dar vuelta el dije).
Total 3,0 mm, unos 30-44 mm de largo y 2-3 g cada uno. Agujero de 3,6 mm para la argolla.

## Cómo se hace un pedido
1. Copiar `pedidos/muestras.json` a `pedidos/<cliente>.json` y cambiar los datos. Cada dije:
   - `forma`: circulo, hueso, corazon, gato, huella, placa
   - `nombre`: el nombre de la mascota (se agranda solo hasta llenar el lugar)
   - `fuente`: sniglet, pacifico, luckiest, chewy, lobster, titan, gothic
   - `telefono`: "351 123-4567" (el espacio separa las dos líneas; en el hueso va en una)
   - opcionales: `fuente_tel` (por defecto `angosta`), `archivo` (nombre del STL)
   - `invertido: true` = cuerpo negro y relieve blanco (mismo STL, termina en `_negro`):
     se imprime **aparte**, arrancando con negro y cambiando a blanco en z = 2,4
2. `scripts/generar.sh pedidos/<cliente>.json` -> `stl/<cliente>/*.stl` (un proceso por dije, ~5 s)
3. `python3 scripts/vista.py /home/pedro/3D/nutrinatvet/dijes/stl/<cliente>` -> `preview/<cliente>/hoja.png` y controles
   (ancho de trazos, islitas del grabado). Si avisa "nombre fuera del área" o "teléfono chico", revisar.

## Fuentes
Las de `fuentes/` son de Google Fonts (licencia OFL o Apache: se pueden usar para vender).
`gothic` y `angosta` son de la compu (gsfonts).

## Pendiente
- Gcode: `scripts/gcode_cambio.py plate_1.gcode salida.gcode cama.stl 2.4 [invertido]` ya está adaptado
  (copia de la 07 de los llaveros con la altura como parámetro) pero **todavía no se probó**. Falta el script que
  acomoda los dijes en la cama (objetos separados, purga en la cama adelante) y lamina con Orca.
- Imprimir las 6 muestras y revisar sobre todo el teléfono de atrás (letras de 4-6 mm).
