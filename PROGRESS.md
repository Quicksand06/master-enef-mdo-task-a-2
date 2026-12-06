# AMDO Hausarbeit 2 · Aufgabe 2 · Team A

## Status for subtasks 4–6

- [x] B2 · Calculate and export the bounds for uniform ±5% and ±10% variation.
- [x] B3 · Define the input/output contract and test it with the Python mock.
- [ ] B3 · Switch to the GNU Octave model and verify a run in HEEDS.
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

From the project directory, run `python mock_model.py` to generate
`output.txt`. It writes `R_S_5`, `R_S_9` and `R_S_10` in that order.
The responses are synthetic and intended only for testing the file interface.
Run `python -m unittest -v` to test nominal, perturbed and incomplete inputs.

For the HEEDS handoff, tag the 13 numeric values in `input.txt` as design
variables and the three numeric values in `output.txt` as responses. Run the
mock by its absolute script path if HEEDS uses a separate evaluation directory.
Give each concurrent evaluation its own working directory. When the Octave
model is ready, keep the same filenames and field names and switch the analysis
command to the Octave entry point.
