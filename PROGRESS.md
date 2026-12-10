# AMDO Hausarbeit 2 · Aufgabe 2 · Team A

## Status for subtasks 4–6

- [x] B2 · Calculate and export the bounds for uniform ±5% and ±10% variation.
- [x] B3 · Implement and test the standalone Python reliability model using the HEEDS file interface.
- [x] B3 · Configure HEEDS to run the packaged Python model and complete both DOE studies.
- [x] Subtask 4 · Calculate and interpret sensitivities at 5, 9 and 10 years.
- [x] Subtask 5 · Select the component for redundancy and derive the system equation.
- [x] Subtask 6 · Compare the survival probabilities with and without redundancy.

## B2

The nominal values come from the parameter table on page 2 of
`AMDO_Hausarbeit_2_Team_A_WiSe_2026_2027.pdf` (Runge, 2010).
All 13 table parameters vary, including the three battery parameters and both
weld-connection entries. For a nominal value `p` and relative variation `r`,
the bounds are `p × (1 − r)` and `p × (1 + r)`, in the nominal value's units.

From the project directory, run the following with Python 3. The script uses
only the standard library.

```powershell
python bounds.py
python -m unittest -v
```

The script writes `output/bounds_5pct.csv` and `output/bounds_10pct.csv`.
Each uses UTF-8, comma-separated columns and decimal points.

## B3

Each evaluation uses `input.txt` and `output.txt` in its working directory.
Use UTF-8 with one `name = value` pair per line, decimal points and optional
scientific notation. The included `input.txt` holds nominal values for all
13 inputs. Each input must appear once. Input order is flexible.

Page 2 of the assignment specifies a series system, a three-parameter Weibull
battery, and ten components with constant failure rates. Assuming independent
failures, system survival at time `t` in years is
`exp(-(max(0, t - t0) / eta)**beta - t * sum(lambda_2, ..., lambda_11))`.

Run `python reliability_model.py` from the project directory with Python 3.9+
to write `R_S_5`, `R_S_9` and `R_S_10` in that order. The nominal responses
are `0.997088337136`, `0.994765112034` and `0.975147256245`. The model uses
only the Python standard library. Run `python -m unittest -v` to verify the
nominal responses, the Weibull threshold, all ten failure-rate inputs, and
error handling for incomplete input.

The saved HEEDS project runs `reliability-model-windows/reliability_model.exe`
through Analysis_1. The command stores an absolute path, so update it if the
project moves. The GitHub Actions workflow in
`.github/workflows/windows-build.yml` runs the tests and packages the model
as a standalone Windows executable. All four Python unit tests passed on
10 December 2026.

HEEDS records both DOE studies as completed on 9 December 2026, with 150 designs
each. The design tables are in [csv](csv/) and the study settings and correlation
plots are in [screenshots](screenshots/). The largest absolute difference
between an exported HEEDS response and the Python baseline is
`9.368 × 10⁻⁶` on the probability scale, in the ±10% study at 10 years.
The source of that difference remains unverified.

## Subtask 4 · Sensitivity

The table gives the three strongest Pearson correlations by magnitude,
calculated separately from each exported design table.

| Years | ±5% DOE | ±10% DOE |
| ---: | --- | --- |
| 5 | `lambda_11` −0.753, `lambda_6` −0.538, `lambda_5` −0.399 | `lambda_11` −0.753, `lambda_6` −0.538, `lambda_5` −0.399 |
| 9 | `lambda_11` −0.741, `lambda_6` −0.533, `lambda_5` −0.370 | `t0` +0.455, `lambda_11` −0.146, `eta` +0.144 |
| 10 | `t0` +0.861, `eta` +0.150, `lambda_9` −0.060 | `t0` +0.804, `eta` +0.179, `lambda_8` −0.064 |

At 5 years the battery remains below its Weibull threshold for all sampled
designs, and quartz (`lambda_11`) has the strongest correlation. At 9 years the
wider variation allows more designs to cross the battery threshold, and the
battery threshold `t0` has the strongest correlation in the ±10% study.
At 10 years `t0` leads in both studies.

## Subtasks 5 and 6 · Redundancy

Duplicating one component as two identical, independent active units in
parallel gives block survival `1 − (1 − R_i)^2`. With the other components in
series, system survival becomes `R_S × (2 − R_i)`, an absolute gain of
`R_S × (1 − R_i)`.

For maximum nominal survival at 10 years, duplicate the battery. Quartz is
the better nominal choice at 5 and 9 years.

| Years | Baseline | Battery doubled | Quartz doubled |
| ---: | ---: | ---: | ---: |
| 5 | 99.708834% | 99.708834% | 99.834886% |
| 9 | 99.476511% | 99.476511% | 99.702762% |
| 10 | 97.514726% | 99.382059% | 97.761126% |

At 10 years, battery duplication has the larger gain in 117 of the 150
designs in the ±5% study and 95 of the 150 designs in the ±10% study.
`python redundancy_analysis.py` regenerates the [nominal comparison](output/redundanz/vergleich.csv),
[DOE comparison](output/redundanz/heeds_doe_vergleich.csv) and
[survival plot](output/redundanz/systemzuverlaessigkeit.png). Plot generation
requires Matplotlib 3.6 or later.
