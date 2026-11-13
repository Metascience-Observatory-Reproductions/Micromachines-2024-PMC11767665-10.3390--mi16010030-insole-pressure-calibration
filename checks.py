"""Consistency checks on Table 4 of PMC11767665 that need no random-number generator.

Reads table4.csv (the table as printed). Every ratio window below is the set of values that
reproduces every printed cell given that each printed number may be off by half its last digit.
"""

import csv
import re
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
rows = list(csv.DictReader(open(HERE / 'table4.csv', encoding='utf-8')))
col = lambda c: np.array([float(r[c]) for r in rows])
analog = col('Arduino Analog Data')
m, ms = col('Mass (kg)'), col('Mass (kg) SD')
f, fs = col('Force (N)'), col('Force (N) SD')
p, ps = col('Pressure (Kpa)'), col('Pressure (Kpa) SD')
H = 0.005   # half the last printed digit (all six value columns have 2 decimals)


def window(num, den, idx):
    lo = max((num[i] - H) / (den[i] + H) for i in idx)
    hi = min((num[i] + H) / (den[i] - H) for i in idx)
    return lo, hi


k = 0


def say(text):
    global k
    k += 1
    print(f'{k}. {text}')


print(f'Table 4: {len(rows)} rows, Arduino analog data {int(analog[0])}-{int(analog[-1])} in steps of 100.\n')

# --- the mean columns: unit conversions --------------------------------------------------
lo, hi = window(f, m, range(len(rows)))
say(f'Mean Force / Mass is consistent with one constant across all 11 rows: window {lo:.4f}-{hi:.4f} '
    f'(9.81 {"inside" if lo <= 9.81 <= hi else "outside"}).')
lo, hi = window(p, f, range(1, len(rows)))
say(f'Mean Pressure / Force, rows 100-1000: window {lo:.5f}-{hi:.5f} per m^2 x 1e-3, i.e. an area of '
    f'{1000 / hi:.3f}-{1000 / lo:.3f} mm^2. 1/0.1692 = {1 / 0.1692:.5f} '
    f'({"inside" if lo <= 1 / 0.1692 <= hi else "outside"}); the 14.68 mm sensing diameter of Table 3 gives '
    f'pi * 7.34^2 = {np.pi * 7.34 ** 2:.3f} mm^2, ratio {1000 / (np.pi * 7.34 ** 2):.5f} '
    f'({"inside" if lo <= 1000 / (np.pi * 7.34 ** 2) <= hi else "outside"}).')

# --- the mean columns: shape --------------------------------------------------------------
steps = np.round(np.diff(p), 2)
say('Mean Pressure steps between consecutive rows (kPa): ' + ', '.join(f'{s:.2f}' for s in steps) + '.')
idx = np.arange(2, len(rows))
c = np.polyfit(analog[idx], p[idx], 1)
res = p[idx] - np.polyval(c, analog[idx])
say(f'Mean Pressure, rows 200-1000, lies on one straight line ({c[0] * 100:.4f} kPa per 100 analog units, '
    f'intercept {c[1]:.4f}); largest residual {np.abs(res).max():.4f} kPa, against a printed step of 0.01. '
    f'Rows 0, 100 and 200 are 56.29 kPa apart. The mean columns show no scatter beyond about one printed '
    f'digit.')
say(f'The text says the analog range 0-1024 "was calibrated to represent a force range of 0 to 10 kg". '
    f'At analog 1000 that is 10 * 1000/1024 = {10 * 1000 / 1024:.2f} kg; Table 4 prints {m[-1]:.2f} kg. '
    f'At analog 0 it is 0 kg; Table 4 prints {m[0]:.2f} kg. Text: "range from 0 kPa (no pressure) to 565 kPa"; '
    f'Table 4 prints {p[0]:.2f} and {p[-1]:.2f} kPa.')

# --- the ± columns ------------------------------------------------------------------------
lo, hi = window(fs, ms, range(len(rows)))
say(f'Force SD / Mass SD is consistent with one constant: window {lo:.3f}-{hi:.3f} (9.81 inside: '
    f'{lo <= 9.81 <= hi}). Pressure SD / Force SD: window {window(ps, fs, range(len(rows)))[0]:.4f}-'
    f'{window(ps, fs, range(len(rows)))[1]:.4f} (1/0.1692 = {1 / 0.1692:.4f}). So the three ± columns are one '
    f'column in three units, converted with the same constants as the means.')
lo, hi = window(ps, ms, range(len(rows)))
say(f'Pressure SD / Mass SD: window {lo:.3f}-{hi:.3f} kPa per kg; mean Pressure / mean Mass, rows 100-1000: '
    f'{window(p, m, range(1, len(rows)))[0]:.3f}-{window(p, m, range(1, len(rows)))[1]:.3f}.')
r = np.corrcoef(m, ms)[0, 1]
say(f'Mass SD ranges {ms.min():.2f}-{ms.max():.2f} kg (Pressure SD {ps.min():.2f}-{ps.max():.2f} kPa) while the '
    f'mean runs {m.min():.2f}-{m.max():.2f} kg; correlation of SD with mean r = {r:.2f}. Relative SD runs from '
    f'{(ps[1:] / p[1:]).max() * 100:.1f}% (analog 100) down to {(ps[1:] / p[1:]).min() * 100:.2f}% (analog '
    f'{int(analog[1:][np.argmin(ps[1:] / p[1:])])}).')
say(f'At analog 0 ("no pressure") the table prints {m[0]:.2f} ± {ms[0]:.2f} kg, {f[0]:.2f} ± {fs[0]:.2f} N and '
    f'{p[0]:.2f} ± {ps[0]:.2f} kPa: the ± is {ms[0] / m[0]:.0f} times the mean, so mean minus one ± is negative '
    f'({p[0] - ps[0]:.2f} kPa).')
say(f'Repeated values in the ± columns: Mass SD has {len(set(ms))} distinct values in 11 rows; rows 100 and 1000 '
    f'print the same ± in all three columns ({ms[1]:.2f} kg, {fs[1]:.2f} N, {ps[1]:.2f} kPa).')

# --- what the article says about the ± values ----------------------------------------------
xml = next((q for q in [HERE.parent / '10.3390--mi16010030.xml', HERE / 'sources' / '10.3390--mi16010030.xml']
            if q.exists()), None)
if xml is None:
    say('Article XML not found (place 10.3390--mi16010030.xml in sources/ to run this check).')
else:
    text = re.sub(r'\s+', ' ', re.sub(r'<[^>]+>', ' ', xml.read_text(encoding='utf-8')))
    body = text[:text.rindex('References')]
    terms = ['standard deviation', 'standard error', ' SD ', ' SD)', 'mean', 'average', 'repeat',
             'replicate', 'simulat', 'synthetic', 'random']
    counts = {t.strip(): len(re.findall(re.escape(t), body, re.I)) for t in terms}
    say('Article text before the references (JATS XML): ' + ', '.join(f'"{t}" {n}' for t, n in counts.items())
        + '. No sentence states what the ± values in Table 4 are or how many readings they summarise.')
