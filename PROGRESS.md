# AMDO Hausarbeit 2 · Aufgabe 2 · Team A

## Status for subtasks 4–6

- [x] B2 · Calculate and export the bounds for uniform ±5% and ±10% variation.
- [x] B3 · Implement and test the standalone Python reliability model using the HEEDS file interface.
- [ ] B3 · Set the HEEDS analysis command to Python and verify a run in HEEDS.
- [ ] Subtask 4 · Calculate and interpret sensitivities at 5, 9 and 10 years.
- [ ] Subtask 5 · Select the component for redundancy and derive the system equation.
- [ ] Subtask 6 · Compare the survival probabilities with and without redundancy.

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

The saved HEEDS project still has the Octave analysis command. In HEEDS, set
the Analysis_1 command to the Python executable and pass the absolute path to
`reliability_model.py` as its argument. Quote paths containing spaces.
Use the analysis folder as the working directory for each evaluation and keep
the existing input and output tags. The Python entry point has been tested from
a separate evaluation directory. A run inside HEEDS is pending.
