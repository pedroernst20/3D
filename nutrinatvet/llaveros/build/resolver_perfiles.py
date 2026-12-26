"""Resuelve la cadena 'inherits' de perfiles de OrcaSlicer bajando los padres del repo y guarda JSON completos."""
import json, os, sys, urllib.request, urllib.parse
BASE = "https://raw.githubusercontent.com/SoftFever/OrcaSlicer/v2.3.1/resources/profiles/"
DIR = sys.argv[1]
def fetch(vendor, kind, name):
    p = os.path.join(DIR, "parents", f"{vendor}__{kind}__{name}.json")
    if not os.path.exists(p):
        os.makedirs(os.path.dirname(p), exist_ok=True)
        url = BASE + urllib.parse.quote(f"{vendor}/{kind}/{name}.json")
        try:
            data = urllib.request.urlopen(url, timeout=30).read()
        except Exception:
            return None
        open(p, "wb").write(data)
    return json.load(open(p))
def resolve(d, kind):
    chain = [d]
    while chain[-1].get("inherits"):
        name = chain[-1]["inherits"]
        par = None
        for vendor in ("Creality", "OrcaFilamentLibrary" if kind == "filament" else "Creality"):
            par = fetch(vendor, kind, name)
            if par: break
        if par is None:
            sys.exit(f"no encontré el padre {name}")
        chain.append(par)
    out = {}
    for c in reversed(chain):
        out.update(c)
    out.pop("inherits", None)
    print(kind, "cadena:", " <- ".join(c.get("name", "?") for c in chain))
    return out
for fname, kind in [("Creality Ender-3 V3 KE 0.4 nozzle.json", "machine"),
                    ("0.20mm Standard @Creality Ender3V3KE.json", "process"),
                    ("Creality Generic PLA @Ender-3V3-all.json", "filament")]:
    d = json.load(open(os.path.join(DIR, fname)))
    r = resolve(d, kind)
    r["from"] = "User"
    json.dump(r, open(os.path.join(DIR, "full_" + kind + ".json"), "w"), indent=1)
