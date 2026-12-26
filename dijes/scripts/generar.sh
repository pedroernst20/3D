#!/bin/bash
# Genera todos los dijes de un pedido, uno por proceso y en paralelo.
# Uso: scripts/generar.sh [pedidos/archivo.json]
cd "$(dirname "$0")/.."
P="${1:-pedidos/muestras.json}"
N=$(python3 -c "import json,sys; print(len(json.load(open(sys.argv[1]))))" "$P")
mkdir -p build/log
for i in $(seq 0 $((N-1))); do
  ( DIJES_PEDIDO="$PWD/$P" DIJES_SOLO=$i timeout 240 freecad.cmd scripts/dije.py > build/log/dije_$i.txt 2>&1
    r=$?; l=$(grep -a -E "^\[ *[0-9.]+s\] [a-z]" build/log/dije_$i.txt | grep -v listo | tr -d '\t')
    [ -n "$l" ] && echo "$l" || echo "dije $i: FALLÓ (código $r, ver build/log/dije_$i.txt)" ) &
done
wait
