"""Resuelve perfiles de OrcaSlicer v2.5.4 (los mismos que trae la app instalada) siguiendo 'inherits'. Uso: python3 resolver_254.py DIR"""
import json, os, sys, urllib.request, urllib.parse
TAG = "v2.5.4"; RAW = f"https://raw.githubusercontent.com/OrcaSlicer/OrcaSlicer/{TAG}/"
DIR = sys.argv[1]; idx_p = os.path.join(DIR, "index.json")
if not os.path.exists(idx_p):                       # índice nombre -> ruta, de los JSON de Creality y OrcaFilamentLibrary
    idx = {}
    for vendor in ("Creality", "OrcaFilamentLibrary"):
        api = f"https://api.github.com/repos/OrcaSlicer/OrcaSlicer/contents/resources/profiles?ref={TAG}"
        sha = next(e["sha"] for e in json.load(urllib.request.urlopen(api, timeout=60)) if e["name"] == vendor)
        tree = json.load(urllib.request.urlopen(f"https://api.github.com/repos/OrcaSlicer/OrcaSlicer/git/trees/{sha}?recursive=1", timeout=60))
        for e in tree["tree"]:
            if e["path"].endswith(".json"):
                kind = e["path"].split("/")[0]
                idx.setdefault(kind, {}).setdefault(os.path.basename(e["path"])[:-5], f"resources/profiles/{vendor}/{e['path']}")
    json.dump(idx, open(idx_p, "w"))
idx = json.load(open(idx_p))
def get(kind, name):
    p = os.path.join(DIR, "parents", f"{kind}__{name}.json")
    if not os.path.exists(p):
        os.makedirs(os.path.dirname(p), exist_ok=True)
        open(p, "wb").write(urllib.request.urlopen(RAW + urllib.parse.quote(idx[kind][name]), timeout=60).read())
    return json.load(open(p))
for kind, name in [("machine", "Creality Ender-3 V3 KE 0.4 nozzle"), ("process", "0.20mm Standard @Creality Ender3V3KE"),
                   ("filament", "Generic PLA @Creality Ender-3V3-all")]:
    chain = [get(kind, name)]
    while chain[-1].get("inherits"):
        chain.append(get(kind, chain[-1]["inherits"]))
    out = {}
    for c in reversed(chain): out.update(c)
    out.pop("inherits", None); out["from"] = "User"
    print(kind, ":", " <- ".join(c.get("name", "?") for c in chain))
    json.dump(out, open(os.path.join(DIR, f"full_{kind}.json"), "w"), indent=1)
