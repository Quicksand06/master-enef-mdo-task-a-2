# AMDO Hausarbeit 2 · Aufgabe 2 · Team A

## Status for subtasks 4–6

- [x] B2 · Calculate and export the bounds for uniform ±5% and ±10% variation.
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
