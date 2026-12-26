#!/usr/bin/env python3
"""Costo de producción de los llaveros (sin mano de obra ni ganancia). Cambiá los valores de PRECIOS por los tuyos.
Uso: python3 scripts/05_costos.py
"""
# ---------------- PRECIOS (ARS) — referencias de dic-2026, verificar ----------------
PLA_KG = 20_000          # $/kg PLA (Plast.Ar ~18-20 mil, Printalot ~22,5-25,5 mil)
KWH = 250                # $/kWh final con impuestos (mirá tu factura: total $ / kWh consumidos)
IMPRESORA = 512_000      # Ender-3 V3 KE (precio de lista habitual)
VIDA_H = 3_000           # horas de impresión en las que la amortizás
ARGOLLA = 50             # $/argolla con cadenita (packs x100 a ~4-6 mil)
FALLAS = 0.05            # 5 % de margen por piezas falladas

# ---------------- DATOS DE ORCASLICER (Ender-3 V3 KE, PLA, capa 0,2, 3 perímetros, 20 %) ----------------
POT_KW = 0.125           # consumo promedio imprimiendo PLA con cama a 60 °C
PREP_MIN = 6             # calentar + autonivelado al inicio de cada cama
PURGA_G = 2              # filamento que se tira en cada cambio de color
camas = {
    "1 cambio  (stl/cama/cama_14_llaveros_1cambio.stl)":  dict(n=14, min=184.9, g=81.72, cambios=1),
    "2 cambios (stl/cama/cama_14_llaveros_2cambios.stl)": dict(n=14, min=172.1, g=79.52, cambios=2),
}
for nombre, c in camas.items():
    h = (c["min"] + PREP_MIN) / 60
    fil = (c["g"] + PURGA_G * c["cambios"]) / 1000 * PLA_KG
    luz = h * POT_KW * KWH
    amo = h * IMPRESORA / VIDA_H
    tot = (fil + luz + amo) * (1 + FALLAS)
    n = c["n"]
    print(f"\n{nombre}\n  cama de {n}: {h:.2f} h de máquina, {c['g'] + PURGA_G * c['cambios']:.1f} g")
    print(f"  {'':22s}{'por cama':>10s}{'por llavero':>13s}")
    for k, v in [("filamento", fil), ("electricidad", luz), ("amortización", amo),
                 (f"margen fallas {FALLAS:.0%}", (fil + luz + amo) * FALLAS)]:
        print(f"  {k:22s}{v:10,.0f}{v / n:13,.0f}")
    print(f"  {'TOTAL impreso':22s}{tot:10,.0f}{tot / n:13,.0f}")
    print(f"  {'+ argolla':22s}{ARGOLLA * n:10,.0f}{ARGOLLA:13,.0f}")
    print(f"  {'TOTAL con argolla':22s}{tot + ARGOLLA * n:10,.0f}{tot / n + ARGOLLA:13,.0f}")


# ======================= COTIZACIÓN =======================
import math
CANT = 50
VARIANTE = "1 cambio  (stl/cama/cama_14_llaveros_1cambio.stl)"
VALOR_HORA = 10_000      # lo que vale TU hora de trabajo (ajustalo)
MIN_POR_CAMA = 20        # preparar cama, cambio(s) de color, despegar y limpiar
MIN_POR_LLAVERO = 0.7    # poner argolla + revisar + embolsar
DISENO = 0               # diseño (una sola vez). Para un conocido: regalado o simbólico
MARGEN = 0.50            # ganancia sobre costo + mano de obra (precio "de lista")
DESC_CONOCIDO = 0.20     # descuento por ser conocido

c = camas[VARIANTE]
camas_n = math.ceil(CANT / c["n"])
h_maq = sum((PREP_MIN + c["min"] * min(c["n"], CANT - i * c["n"]) / c["n"]) / 60 for i in range(camas_n))
g = CANT * c["g"] / c["n"] + PURGA_G * c["cambios"] * camas_n
directo = ((g / 1000 * PLA_KG) + h_maq * POT_KW * KWH + h_maq * IMPRESORA / VIDA_H) * (1 + FALLAS) + CANT * ARGOLLA
h_mano = (camas_n * MIN_POR_CAMA + CANT * MIN_POR_LLAVERO) / 60
mano = h_mano * VALOR_HORA
base = directo + mano + DISENO
lista = base * (1 + MARGEN)
amigo = lista * (1 - DESC_CONOCIDO)
print(f"\n=== COTIZACIÓN x{CANT} ({VARIANTE.split('(')[0].strip()}) ===")
print(f"  {camas_n} camas, {h_maq:.1f} h de máquina, {g:.0f} g de PLA, {h_mano:.1f} h de tu trabajo")
for k, v in [("materiales+máquina+argollas", directo), (f"mano de obra ({h_mano:.1f} h)", mano), ("diseño", DISENO),
             ("= costo real (piso)", base), (f"precio de lista (+{MARGEN:.0%})", lista),
             (f"precio conocido (-{DESC_CONOCIDO:.0%})", amigo)]:
    print(f"  {k:32s}{v:10,.0f}   ({v / CANT:,.0f} c/u)")
print(f"  ganancia real a precio conocido: {amigo - base:,.0f}")
