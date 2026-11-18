# Reproducing data in "Additive Manufacturing of Smart Footwear Components for Healthcare Applications" with a random number generator

**Summary**

- All 33 "±" values in Table 4 (the ± parts of the Mass, Force and Pressure columns, 11 rows
  each) equal, to the printed two decimals, output of MATLAB's default random-number stream
  (Mersenne Twister, seed 5489), draws 56–66.
- Recipe: `mass_sd = 0.02 + 0.1*rand(11,1)`; the Force ± is `9.81*mass_sd` and the Pressure ± is
  that force divided by an area of 1.692 cm² (169.2 mm²), both from the unrounded value.
- The paper presents Table 4 as "the calculated pressure values" of its Arduino/FSR sensor
  calibration. It does not say what the ± values are, how many readings they summarise, or that
  any values were simulated. Its Methods name MATLAB R2022a.
- The mean values in the same columns are not random: they lie on straight lines within about one
  printed digit, and the means use the same constants (9.81 and 169.2 mm²) as the ± values.

## Paper

Aravind Kanna Kundumani Janarthanan and Bala Vaidhyanathan. "Additive Manufacturing of Smart
Footwear Components for Healthcare Applications." *Micromachines* 2025, 16(1), 30 (received 29
November 2024, accepted 27 December 2024, published online 28 December 2024).
[doi:10.3390/mi16010030](https://doi.org/10.3390/mi16010030) ·
[Europe PMC](https://europepmc.org/article/PMC/PMC11767665).

## Important

Findings discussed in this README file are presented for informational purposes only. Nothing shown or expressed is intended to be an accusation of misconduct against any party, nor should be used in place of an independent investigation by responsible authorities. We believe the material included here is accurate; however, this material has not been independently verified, audited, or tested. We cannot and do not guarantee that it is error-free. Everything here is based on publicly available information, which may be incomplete or in error. Additional information, such as raw data or clarification by the authors, could affect the information presented and any concerns expressed. So far as we know, none of the authors involved in the production of this material have any financial conflicts of interest with the research or researchers discussed.

## Table

**Table 4**, "Values corresponding to Arduino analog data and color codes.", has 11 rows (Arduino
analog data 0 to 1000 in steps of 100, colour code 0 to 250) and three columns printed as
mean ± value: "Mass (kg)", "Force (N)" and "Pressure (Kpa)". It is transcribed in `table4.csv`,
with each ± part in its own column ("… SD"); the transcription is checked cell by cell against the
article XML.

What the paper says about it:

- Section 2.4, "Sensor Integration and Pressure Analysis": FSR 402 sensors on an insole were
  connected to an Arduino Nano 33 BLE sense; "The analog output ranged from 0 (indicating no
  pressure) to 1023 (representing maximum pressure)". "The force data obtained from the Arduino
  serial monitor were captured and transformed into a color map using MATLAB (The MathWorks Inc.,
  Natick, MA, USA, MATLAB version R2022a)".
- Section 3.3.1, "Pressure Distribution Mapping": "The Arduino analog data range of 0–1024 was
  calibrated to represent a force range of 0 to 10 kg, while the color code ranges from 0 to
  255. Table 4 presents the calculated pressure values for Arduino analog data in multiples of
  100, ranging from 0 to 1000, along with their corresponding color codes and pressure values."
  It adds: "The pressure values range from 0 kPa (no pressure) to 565 kPa (maximum pressure),
  providing a quantitative measure of the force exerted on different areas of the insole."
- Table 3 gives the sensor's "Sensing dimension—∅14.68 mm".
- Data availability statement: "The raw data supporting the conclusions of this article will be
  made available by the authors on request."

The article does not use the words "standard deviation", "mean", "average", "repeat",
"simulated" or "random" anywhere before its reference list (`checks.py`, item 11).

## Finding

The three ± columns are reproduced exactly, all 33 cells to two decimals, by these lines run in a
fresh MATLAB session:

```matlab
rng('default')                      % MATLAB's startup state: Mersenne Twister, seed 5489
rand(55,1);                         % 55 earlier draws, not used by Table 4
mass_sd     = 0.02 + 0.1*rand(11,1);  % "Mass (kg)" ± column, analog 0 to 1000
force_sd    = 9.81*mass_sd;           % "Force (N)" ± column
pressure_sd = force_sd/0.1692;        % "Pressure (Kpa)" ± column: N / 1.692e-4 m^2 / 1000
```

- **Distribution.** The Mass ± values are uniform draws between 0.02 and 0.12 kg, taken in table
  order (analog 0 first). The printed values run from 0.04 to 0.12 kg.
- **Stream position.** They are draws 56–66 of the default stream. What the first 55 draws were
  used for is not known (see *Not explained*).
- **Derived columns.** The Force ± is 9.81 × the **unrounded** Mass ±, and the Pressure ± is the
  unrounded Force ± divided by 0.1692. With these two constants all 22 derived cells reproduce.
  `replay.py` scans both constants: the Force ± reproduces only for g between 9.80864 and 9.82899
  (standard gravity, 9.80665, does not), and the Pressure ± only for an area between 169.198 and
  169.210 mm². The area of a 14.68 mm circle, 169.255 mm², is outside that window.
- **No disclosure.** The paper does not say that any value in Table 4 was simulated or
  generated.

Run `python replay.py` (NumPy only) or `octave --no-gui --quiet replay.m` (MATLAB or GNU Octave).
Both print the table side by side and end with:

    33 of 33 published cells reproduced exactly at 2 decimals.

`replay.py` also writes `compare.csv`, with the generator's exact output and the difference
for every cell.

## Published vs generated values

Table 4 of the paper with the paper's column names. "± published" is the printed ± value, and
"± generated" is the output of the script above rounded to two decimals; the printed means are
shown for context only (they are not generated). `compare.csv` has the unrounded values and the
differences. All 33 pairs are identical. The "Color Code" column (0, 25, …, 250) is left out.

<table>
  <thead>
    <tr>
      <th rowspan="2">Arduino Analog Data</th>
      <th colspan="3">Mass (kg)</th>
      <th colspan="3">Force (N)</th>
      <th colspan="3">Pressure (Kpa)</th>
    </tr>
    <tr>
      <th>mean (printed)</th><th>± published</th><th>± generated</th><th>mean (printed)</th><th>± published</th><th>± generated</th><th>mean (printed)</th><th>± published</th><th>± generated</th>
    </tr>
  </thead>
  <tbody>
    <tr><td align="center">0</td><td align="right">0.01</td><td align="right">0.07</td><td align="right">0.07</td><td align="right">0.10</td><td align="right">0.69</td><td align="right">0.69</td><td align="right">0.56</td><td align="right">4.05</td><td align="right">4.05</td></tr>
    <tr><td align="center">100</td><td align="right">0.98</td><td align="right">0.12</td><td align="right">0.12</td><td align="right">9.62</td><td align="right">1.14</td><td align="right">1.14</td><td align="right">56.85</td><td align="right">6.72</td><td align="right">6.72</td></tr>
    <tr><td align="center">200</td><td align="right">1.95</td><td align="right">0.05</td><td align="right">0.05</td><td align="right">19.14</td><td align="right">0.53</td><td align="right">0.53</td><td align="right">113.14</td><td align="right">3.13</td><td align="right">3.13</td></tr>
    <tr><td align="center">300</td><td align="right">2.93</td><td align="right">0.08</td><td align="right">0.08</td><td align="right">28.70</td><td align="right">0.77</td><td align="right">0.77</td><td align="right">169.61</td><td align="right">4.55</td><td align="right">4.55</td></tr>
    <tr><td align="center">400</td><td align="right">3.90</td><td align="right">0.04</td><td align="right">0.04</td><td align="right">38.25</td><td align="right">0.42</td><td align="right">0.42</td><td align="right">226.08</td><td align="right">2.46</td><td align="right">2.46</td></tr>
    <tr><td align="center">500</td><td align="right">4.87</td><td align="right">0.10</td><td align="right">0.10</td><td align="right">47.81</td><td align="right">0.93</td><td align="right">0.93</td><td align="right">282.55</td><td align="right">5.52</td><td align="right">5.52</td></tr>
    <tr><td align="center">600</td><td align="right">5.85</td><td align="right">0.05</td><td align="right">0.05</td><td align="right">57.36</td><td align="right">0.45</td><td align="right">0.45</td><td align="right">339.02</td><td align="right">2.64</td><td align="right">2.64</td></tr>
    <tr><td align="center">700</td><td align="right">6.82</td><td align="right">0.07</td><td align="right">0.07</td><td align="right">66.92</td><td align="right">0.69</td><td align="right">0.69</td><td align="right">395.50</td><td align="right">4.09</td><td align="right">4.09</td></tr>
    <tr><td align="center">800</td><td align="right">7.80</td><td align="right">0.09</td><td align="right">0.09</td><td align="right">76.47</td><td align="right">0.88</td><td align="right">0.88</td><td align="right">451.97</td><td align="right">5.21</td><td align="right">5.21</td></tr>
    <tr><td align="center">900</td><td align="right">8.77</td><td align="right">0.11</td><td align="right">0.11</td><td align="right">86.03</td><td align="right">1.07</td><td align="right">1.07</td><td align="right">508.44</td><td align="right">6.32</td><td align="right">6.32</td></tr>
    <tr><td align="center">1000</td><td align="right">9.74</td><td align="right">0.12</td><td align="right">0.12</td><td align="right">95.58</td><td align="right">1.14</td><td align="right">1.14</td><td align="right">564.92</td><td align="right">6.72</td><td align="right">6.72</td></tr>
  </tbody>
</table>

## Supporting observations (`python checks.py`)

1. **The means use the same constants.** Mean Force / Mass is consistent with 9.81 in all 11
   rows (window 9.8076–9.8108). Mean Pressure / Force in rows 100–1000 implies an area of
   169.192–169.202 mm²: 169.2 mm² fits, and the 14.68 mm sensing diameter of Table 3
   (169.255 mm²) does not.
2. **The means are straight lines.** The mean pressure rises by 56.29 kPa per row from analog 0
   to 200, then by 56.47 or 56.48 kPa per row. From analog 200 to 1000 it lies on one line
   (56.4723 kPa per 100 units), with a largest residual of 0.0056 kPa. There is no scatter in the
   means beyond about one printed digit.
3. **Calibration range.** The text says 0–1024 was calibrated to 0–10 kg, which gives 9.77 kg at
   analog 1000; Table 4 prints 9.74 kg. At analog 0 Table 4 prints 0.01 kg, 0.10 N and 0.56 kPa.
4. **The ± does not scale with load.** Mass ± runs from 0.04 to 0.12 kg while the mean runs from
   0.01 to 9.74 kg (correlation r = 0.34). The relative ± runs from 11.8% at analog 100 to 0.78%
   at analog 600.
5. **The ± at zero load.** At analog 0 ("no pressure") the table prints 0.01 ± 0.07 kg and
   0.56 ± 4.05 kPa: the ± is 7 times the mean, so mean minus one ± is negative (−3.49 kPa).
6. **One column in three units.** The ± columns have the same ratios as the means (Force ± / Mass
   ± window 9.545–9.842; Pressure ± / Force ± window 5.8984–5.9197, containing 1/0.1692). Rows
   100 and 1000 print the same ± in all three columns (0.12 kg, 1.14 N, 6.72 kPa).
7. **What the ± is.** No sentence in the article states what the ± values are, or how many
   readings they summarise.

## Not explained

- **The mean columns.** They are not random at the printed precision (item 2), so there is
  nothing for a generator to reproduce. Their two slopes (56.29 kPa per step up to analog 200,
  about 56.47 after) and the 9.74 kg printed at analog 1000 do not follow from the stated 0–1024 to
  0–10 kg calibration; the conversion that produced them is not given in the paper. The screen
  skips monotone columns, so `screen/` holds no result for them.
- **The first 55 draws.** Table 4 uses draws 56–66 of the stream. The first 55 may have been used
  for something else in the same MATLAB session, for example the heatmaps of Figure 8 or the
  real-time maps of Figure 10, which were "transformed into a color map using MATLAB"; this was
  not checked, because those figures are images.
- **Mass ± on its own.** With two decimals and eight distinct values, the Mass ± column alone is
  too coarse for the screen. The screen of all six value columns (`screen/`) flags the Force ±
  and Pressure ± columns at seed 5489, stream position 55, and nothing else.

## Open checks

- Ask the authors for the raw sensor readings behind Table 4, which the data availability
  statement says are available on request, and for the number of readings behind each ±.
- The first author's Loughborough PhD thesis has the same title ("Additive manufacturing of
  smart footwear components for healthcare applications", Loughborough University, 2024,
  [repository record 26196560](https://repository.lboro.ac.uk/articles/thesis/Additive_manufacturing_of_smart_footwear_components_for_healthcare_applications/26196560)).
  Its file is under embargo until 31 March 2027, so its version of the table was not compared.
- Check whether Figures 8–10 are drawn from values in the same seed-5489 stream.

## Technical notes

- MATLAB's `rng('default')` stream (MT19937, seed 5489) is bit-identical to NumPy's
  `RandomState(5489).random_sample()`. Octave loads the same state from
  `mt19937_seed5489_state.txt` (first draws 0.8147, 0.9058).
- The screen reports the block as stream positions 55–65 (0-based), i.e. draws 56–66. It indexed
  the stream as `numpy_legacy:uniform`, seed 5489, which is the same stream.
- `rngdetect_replay_kit/` (see *Generator details*) replays the screen's rounded direct fit of the
  Pressure ± column, 1.162 + 5.795 × u. It is an independent check of the same 11 draws; the
  recipe in *Finding* is the one that also gives the Mass ± and Force ± columns.

## Status

- Found with `rngdetect` version 0.1.0 (Europe PMC table screen, 2026-11-08), then reproduced independently with plain NumPy and with Octave.
- Reviewer verdict: *pending*.
- The authors and the journal have not been contacted.
- This repository documents a reproducible numerical match and does not establish how or why the
  values entered the paper.

## About this reproduction

This repository documents one paper. A short script reproduces values that the paper presents
as data or results exactly from a standard random-number generator with a well-known seed. The
scripts are self-contained (NumPy, and MATLAB/GNU Octave or R where the authors probably used
that language), so you do not need to trust any detection tool: run them and compare the output
with the published values.

The match was replayed independently and reviewed against the paper's text. The scripts and
this write-up were prepared with AI assistance (Claude Sonnet 5.5); `replay.py` fails unless every
cell it reports as reproduced equals the published value, and any published cell that does
not reproduce is listed under "Not explained".

**Reading it.** A reproduced column shows that the published numbers equal a generator's
output. It does not show how they got there. There can be innocent explanations, such as a
placeholder table left in by mistake, a disclosed simulation we missed, or undisclosed
anonymisation. The sections above state what the paper says about the values and what is still
unexplained.

<!-- rngdetect-kit:start -->
## Generator details

Every block the `rngdetect` screen matched in this paper, with the call that regenerates it.
`rngdetect_replay_kit/` replays each block in a fresh session and checks it cell by cell against the
published values (`published_values.csv` gives each value's sheet and cell). The kit is
written automatically from the screen's fits and covers only those blocks; the sections above
cover the rest of the reproduction.

| block | where | Python (NumPy) | MATLAB / R | stream positions | values reproduced |
|---|---|---|---|---|---|
| F1B1 | Table 4, column 'Pressure (Kpa) [2nd]' | `np.random.seed(5489)`, then `1.162 + 5.795 * np.random.random_sample(66)` | `rng('default')`, then `1.162 + 5.795 * rand(66, 1)` | 55–65 | 11 of 11 |

- **Stream positions** are 0-based draws after seeding. A block starting at position *k* takes
  the values that follow the first *k* draws; the code draws through the block's last position
  and keeps the block's slice (see `replay.py`).
- **Consecutive blocks.** Blocks under one seed whose positions follow on from each other are
  consistent with one run of the generator drawing them in order.
- **MATLAB.** `rng(seed); rand` gives the same stream as NumPy's `RandomState(seed).random_sample`;
  `rng('default')` is seed 5489. `replay.m` runs in MATLAB and in GNU Octave (Octave loads the
  MT19937 state file).
<!-- rngdetect-kit:end -->

## Files

| file | contents |
|---|---|
| `README.md` | the paper, the values, the generating recipe, checks, what is not explained, status |
| `table4.csv` | Table 4 as printed, with each ± part in its own "… SD" column |
| `replay.py` | regenerates the 33 ± cells with NumPy, compares every cell, scans the two constants; exits non-zero on any mismatch |
| `replay.m`, `mt19937_seed5489_state.txt` | the same recipe in MATLAB / GNU Octave, and the MATLAB default state for Octave |
| `checks.py` | consistency checks that need no generator |
| `compare.csv` | published value, generated value (the generator's exact output) and diff (published − generated), written by `replay.py` |
| `screen/` | `rngdetect screen` of all six value columns of Table 4 (input CSV and JSON result) |
| `sources/` | downloaded material for local reference; not committed (see `.gitignore`) |
| `rngdetect_replay_kit/` | the `rngdetect` replay kit: `published_values.csv` (each matched value with its sheet and cell), `replay.py`, `replay.m` (MATLAB/Octave), and the `compare.csv` they write |

## Run

```
pip install -r requirements.txt
python replay.py
python checks.py
octave --no-gui --quiet replay.m
cd rngdetect_replay_kit && python replay.py && octave --no-gui --quiet replay.m
```

**Funding stated** (Funding). "This research received no further funding, other than mentioned in the acknowledgment."
