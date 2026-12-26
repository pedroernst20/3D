#!/usr/bin/env python3
"""Costo de producción de cada gradilla (sin mano de obra ni ganancia). Editá los precios de arriba."""
PLA_KG, KWH, IMPRESORA, VIDA_H, FALLAS = 20_000, 250, 512_000, 3_000, 0.05
POT_KW, PREP_MIN = 0.125, 6
# datos de OrcaSlicer (Ender-3 V3 KE, PLA, capa 0,2, 3 perímetros)
gradillas = {"13 mm": (79, 30.6), "16 mm": (95, 38.4), "18 mm": (106, 43.1)}   # (minutos, gramos)
print(f"{'':8s}{'PLA':>14s}{'luz':>14s}{'amortiz.':>14s}{'fallas 5%':>11s}{'TOTAL':>9s}")
for n, (mins, g) in gradillas.items():
    h = (mins + PREP_MIN) / 60
    pla, luz, amo = g / 1000 * PLA_KG, h * POT_KW * KWH, h * IMPRESORA / VIDA_H
    f = (pla + luz + amo) * FALLAS
    print(f"{n:8s}{pla:7,.0f} ({g:.0f} g){luz:8,.0f} ({h:.1f}h){amo:9,.0f}{'':5s}{f:9,.0f}{pla + luz + amo + f:9,.0f}")
