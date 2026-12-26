#!/usr/bin/env python3
"""Costo y precio de los portatubos (mismo criterio y precios que nutrinatvet/llaveros/scripts/05_costos.py y las gradillas).
Precios de referencia dic-2026: verificar."""
PLA_KG, KWH, IMPRESORA, VIDA_H, FALLAS = 20_000, 250, 512_000, 3_000, 0.05
POT_KW, PREP_MIN = 0.125, 6
VALOR_HORA = 10_000      # tu hora de trabajo
MANO_MIN = 30            # preparar, sacar soportes, limpiar y revisar (los dos)
MARGEN, DESC_CONOCIDO = 0.50, 0.20
MIN, G = 349.15, 139.70  # Orca: perro + gato juntos (5 h 49 min, 139,7 g), gato con orejas corregidas
h = (MIN + PREP_MIN) / 60
pla, luz, amo = G / 1000 * PLA_KG, h * POT_KW * KWH, h * IMPRESORA / VIDA_H
fallas = (pla + luz + amo) * FALLAS
costo = pla + luz + amo + fallas
mano = MANO_MIN / 60 * VALOR_HORA
base = costo + mano
lista = base * (1 + MARGEN)
conocido = lista * (1 - DESC_CONOCIDO)
for k, v in [(f"filamento ({G:.0f} g)", pla), (f"electricidad ({h:.1f} h)", luz), ("amortización impresora", amo),
             ("margen fallas 5 %", fallas), ("= costo de producción", costo), (f"mano de obra ({MANO_MIN} min)", mano),
             ("= costo real (piso)", base), ("precio de lista (+50 %)", lista), ("precio conocido (-20 %)", conocido)]:
    print(f"  {k:28s}{v:9,.0f}")
