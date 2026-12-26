#!/usr/bin/env python3
"""Presupuesto: 42 llaveros (3 camas de 14, versión 1 cambio) + 2 gradillas de 18 mm. Editá precios arriba."""
PLA_KG, KWH, IMPRESORA, VIDA_H, FALLAS, ARGOLLA = 20_000, 250, 512_000, 3_000, 0.05, 50
POT_KW, PREP_MIN, PURGA_G, VALOR_HORA = 0.125, 6, 2, 10_000
PRECIO_LLAVERO, PRECIO_GRADILLA = 800, 4_200

def trabajo_maquina(minutos, gramos):
    h = (minutos + PREP_MIN) / 60
    pla, luz, amo = gramos / 1000 * PLA_KG, h * POT_KW * KWH, h * IMPRESORA / VIDA_H
    return h, pla * (1 + FALLAS), luz * (1 + FALLAS), amo * (1 + FALLAS)

items = {  # nombre: (cantidad de impresiones, min, g, unidades, argollas, min de trabajo tuyo, precio unitario)
    "42 llaveros (3 camas x14)": (3, 184.9, 81.72 + PURGA_G, 42, 42, 3 * 20 + 42 * 0.7, PRECIO_LLAVERO),
    "2 gradillas 18 mm":         (2, 106.0, 43.1, 2, 0, 2 * 10, PRECIO_GRADILLA),
}
T = dict(h=0, pla=0, luz=0, amo=0, arg=0, mano=0, cobro=0)
for n, (imp, mins, g, u, arg, mano_min, pu) in items.items():
    h, pla, luz, amo = trabajo_maquina(mins, g)
    T["h"] += h * imp; T["pla"] += pla * imp; T["luz"] += luz * imp; T["amo"] += amo * imp
    T["arg"] += arg * ARGOLLA; T["mano"] += mano_min / 60; T["cobro"] += u * pu
    print(f"{n:28s} {u:3d} x ${pu:,} = ${u * pu:,}   (máquina {h * imp:.1f} h)")
gastos = T["pla"] + T["luz"] + T["arg"]
queda = T["cobro"] - gastos - T["amo"]
print(f"\nCOBRÁS                         ${T['cobro']:>8,.0f}")
print(f"- PLA (incluye 5% fallas)      ${T['pla']:>8,.0f}")
print(f"- luz                          ${T['luz']:>8,.0f}")
print(f"- argollas                     ${T['arg']:>8,.0f}")
print(f"- amortización (apartar)       ${T['amo']:>8,.0f}")
print(f"= TE QUEDA                     ${queda:>8,.0f}   por {T['mano']:.1f} h de trabajo tuyo (${queda / T['mano']:,.0f}/h)")
print(f"  si tu hora vale ${VALOR_HORA:,}: ganancia neta ${queda - T['mano'] * VALOR_HORA:,.0f}")
print(f"  impresora ocupada {T['h']:.1f} h en total")
