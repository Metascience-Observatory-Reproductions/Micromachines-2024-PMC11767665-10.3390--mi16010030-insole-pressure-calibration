"""Regenerate the three "±" columns of Table 4 in PMC11767665 (Micromachines 2025, 16(1), 30).

MATLAB's default generator (a fresh session, or rng('default')) is the Mersenne Twister seeded
with 5489; its rand() doubles are bit-identical to np.random.RandomState(5489).random_sample().

Recipe: draws 1-55 of that stream are not used by Table 4; draws 56-66 give
    Mass SD     = 0.02 + 0.1 * u          (kg, uniform on [0.02, 0.12))
    Force SD    = 9.81 * Mass SD          (N, unrounded mass SD)
    Pressure SD = Force SD / 0.1692       (kPa, i.e. N / 1.692e-4 m^2 / 1000, unrounded force SD)

Writes compare.csv (published, exact generated value, diff = published - generated) and exits
non-zero unless all 33 cells equal the generated value rounded to the printed 2 decimals.
"""

import csv
import sys
from decimal import Decimal, ROUND_HALF_UP
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent

G = 9.81          # m/s^2
AREA = 0.1692     # 1.692e-4 m^2 (169.2 mm^2), in the units that give kPa from N directly

stream = np.random.RandomState(5489).random_sample(66)   # MATLAB: rng('default'); rand(66, 1)
print(f'first draws: {stream[0]:.4f} {stream[1]:.4f}  (MATLAB\'s well-known 0.8147 0.9058)')
u = stream[55:66]                     # stream positions 55-65 (0-based), draws 56-66
mass_sd = 0.02 + 0.1 * u
force_sd = G * mass_sd
pressure_sd = force_sd / AREA

rows = list(csv.DictReader(open(HERE / 'table4.csv', encoding='utf-8')))
COLS = [('Mass (kg) SD', mass_sd), ('Force (N) SD', force_sd), ('Pressure (Kpa) SD', pressure_sd)]


def printed(x, decimals=2):
    return str(Decimal(repr(float(x))).quantize(Decimal(1).scaleb(-decimals), ROUND_HALF_UP))


out, ok, n = [], 0, 0
per_col = {c: 0 for c, _ in COLS}
for i, r in enumerate(rows):
    rec = {'row': i + 1, 'Arduino Analog Data': r['Arduino Analog Data']}
    for col, gen in COLS:
        pub = r[col]
        g = float(gen[i])
        d = float(pub) - g
        rec[f'{col}_published'] = pub
        rec[f'{col}_generated'] = repr(g)
        rec[f'{col}_diff'] = '0' if d == 0 else f'{d:.2e}'
        hit = printed(g) == pub
        ok += hit
        per_col[col] += hit
        n += 1
    out.append(rec)

with open(HERE / 'compare.csv', 'w', newline='', encoding='utf-8') as f:
    w = csv.DictWriter(f, list(out[0]))
    w.writeheader()
    w.writerows(out)

print('\nTable 4 (published / generated at 2 decimals):')
print(f'{"analog":>6} | {"Mass SD":>11} | {"Force SD":>11} | {"Pressure SD":>11}')
for i, r in enumerate(rows):
    print(f'{r["Arduino Analog Data"]:>6} | ' + ' | '.join(
        f'{r[c]:>5} {printed(g[i]):>5}' for c, g in COLS))
for col, _ in COLS:
    print(f'{col}: {per_col[col]} of {len(rows)} cells reproduced')

# Which constants reproduce the printed digits? Scan g (force) and the area (pressure).
gs = np.round(np.arange(9.70, 9.90, 0.00001), 5)
g_ok = [x for x in gs if all(printed(m * x) == r['Force (N) SD'] for m, r in zip(mass_sd, rows))]
fac = np.round(np.arange(57.50, 58.50, 0.00001), 5)
f_ok = [x for x in fac if all(printed(m * x) == r['Pressure (Kpa) SD'] for m, r in zip(mass_sd, rows))]
print(f'\nForce SD reproduces for g between {min(g_ok):.5f} and {max(g_ok):.5f} m/s^2 '
      f'(9.80665 {"inside" if min(g_ok) <= 9.80665 <= max(g_ok) else "outside"}).')
print(f'Pressure SD reproduces for kPa-per-kg factors {min(f_ok):.5f} to {max(f_ok):.5f}; with g = 9.81 '
      f'that is an area of {9.81 / max(f_ok) * 1000:.3f} to {9.81 / min(f_ok) * 1000:.3f} mm^2 '
      f'(pi * 7.34^2 = {np.pi * 7.34 ** 2:.3f} mm^2 from the 14.68 mm sensing diameter).')

print(f'\n{ok} of {n} published cells reproduced exactly at 2 decimals.')
sys.exit(0 if ok == n else 1)
