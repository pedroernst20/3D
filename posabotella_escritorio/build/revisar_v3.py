import re, sys, collections
for f in sys.argv[1:]:
    print("===", f.split("/")[-1])
    z = 0; typ = None; x = y = 0.0; e_abs = False
    por_tipo = collections.defaultdict(lambda: [9e9, -9e9, 9e9, -9e9, 9e9, -9e9, 0.0])
    obj = None; por_obj = collections.defaultdict(lambda: [9e9, -9e9, 9e9, -9e9, 9e9, -9e9])
    vel_capa1 = collections.Counter(); temps = []; capa = 0; f_act = 0
    for ln in open(f, errors="ignore"):
        if ln.startswith(";TYPE:"): typ = ln[6:].strip(); continue
        if ln.startswith("; start printing object"): obj = ln.split("id:")[-1].strip(); continue
        if ln.startswith("; stop printing object"): obj = None; continue
        if ln.startswith(";LAYER_CHANGE"): capa += 1; continue
        if ln.startswith(("M104", "M109", "M140", "M190")) and capa < 3: temps.append(ln.split(";")[0].strip())
        if not ln.startswith(("G1 ", "G0 ", "G2 ", "G3 ")): continue
        m = dict((k, float(v)) for k, v in re.findall(r"([XYZEF])(-?[\d.]+)", ln.split(";")[0]))
        if "F" in m: f_act = m["F"]
        if "Z" in m: z = m["Z"]
        nx, ny = m.get("X", x), m.get("Y", y)
        if m.get("E", 0) > 0 and ("X" in m or "Y" in m) and typ:
            b = por_tipo[typ]
            for i, v in ((0, nx), (2, ny), (4, z)):
                b[i] = min(b[i], v); b[i+1] = max(b[i+1], v)
            if obj and typ not in ("Support", "Support interface", "Support transition", "Brim", "Skirt"):
                o = por_obj[obj]
                for i, v in ((0, nx), (2, ny), (4, z)):
                    o[i] = min(o[i], v); o[i+1] = max(o[i+1], v)
            if capa == 1: vel_capa1[round(f_act / 60)] += 1
        x, y = nx, ny
    for t, b in sorted(por_tipo.items()):
        print("  %-22s x %6.1f..%6.1f  y %6.1f..%6.1f  z %5.2f..%5.2f" % (t, *b[:6]))
    for o, b in por_obj.items():
        print("  objeto %-6s x %6.1f..%6.1f  y %6.1f..%6.1f  z %5.2f..%5.2f" % (o, *b))
    print("  temperaturas inicio:", temps[:6])
    print("  velocidades (mm/s) extruyendo en capa 1:", dict(vel_capa1))
