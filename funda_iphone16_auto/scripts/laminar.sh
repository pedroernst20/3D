#!/bin/bash
# Lamina un STL con OrcaSlicer (flatpak) para la Ender-3 V3 KE y muestra gramos y tiempo.
# Uso: scripts/laminar.sh nombre_salida archivo.stl [clave=valor ...]   (claves del perfil de proceso de Orca)
ROOT="/home/pedro/3D/funda_iphone16_auto"; PERF=/home/pedro/3D/nutrinatvet/llaveros/build/orca254
N="$1"; STL="$(realpath "$2")"; shift 2
OUT="$ROOT/build/orca/$N"; mkdir -p "$OUT"
python3 -I - "$PERF" "$OUT" "$@" <<'P' || exit 1
import json,sys
perf,out,*kv=sys.argv[1:]
p=json.load(open(perf+"/proc_vaso.json")); p["name"]=p["print_settings_id"]="Funda iPhone16 KE"
p["compatible_printers"].append(json.load(open(perf+"/machine_llavero.json"))["name"])
p.update(dict(x.split("=",1) for x in kv)); json.dump(p,open(out+"/proc.json","w"),indent=1)
P
timeout 300 flatpak run --filesystem=home com.orcaslicer.OrcaSlicer --slice 0 --arrange 1 --ensure-on-bed \
  --load-settings "$PERF/machine_llavero.json;$OUT/proc.json" --load-filaments "$PERF/fil_llavero_v2.json" \
  --outputdir "$OUT" "$STL" > "$OUT/log.txt" 2>&1
G=$(ls "$OUT"/*.gcode 2>/dev/null | head -1); [ -z "$G" ] && { echo "$N: FALLÓ"; tail -5 "$OUT/log.txt"; exit 1; }
echo "$N: $(grep -m1 'filament used \[g\]' "$G" | sed 's/.*= //') g | $(grep -m1 -oE 'estimated printing time.*' "$G")"
