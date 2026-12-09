"""AMDO Hausarbeit 2, Aufgabe 2. Auswertung der Teilaufgaben 5 und 6.

Aufruf: python redundancy_analysis.py
Für die Diagramme wird Matplotlib ab Version 3.6 benötigt.

Modellannahme: Je Variante wird genau ein Bauteil durch zwei identische,
aktive Paralleleinheiten ersetzt. Eine funktionsfähige Einheit genügt.
Die Ausfälle sind unabhängig. Alle übrigen Bauteile liegen in Reihe.

Mit F_i = 1 - R_i gilt für den Parallelblock R_i,2 = 1 - F_i**2.
Wegen 1 - F_i**2 = R_i * (1 + F_i) ergibt sich für das Gesamtsystem
R_S,i,2 = R_S * (1 + F_i). Der absolute Gewinn beträgt R_S * F_i.
"""

import csv
import math
from pathlib import Path
from statistics import median

from reliability_model import PARAMETER_NAMES, RATE_NAMES, read_input, reliability_responses


ROOT = Path(__file__).resolve().parent
YEARS = (5, 9, 10)
QUARTZ_RATE = "lambda_11"


def battery_hazard(values, years):
    """Kumuliertes Ausfallrisiko der Batterie gemäß dem Basismodell."""
    age = max(0.0, years - values["t0"])
    try:
        return (age / values["eta"]) ** values["beta"]
    except OverflowError:
        return math.inf


def gains(values, years, baseline, hazard):
    """Absolute Gewinne der beiden Varianten auf der Wahrscheinlichkeitsskala."""
    battery_failure = -math.expm1(-hazard)
    quartz_failure = -math.expm1(-years * values[QUARTZ_RATE])
    return baseline * battery_failure, baseline * quartz_failure


def percent(value):
    return f"{100 * value:.6f}".replace(".", ",")


def compare_doe(path):
    """Prüft die HEEDS-Basiswerte und wertet die Gewinne je Design aus."""
    samples = {year: [] for year in YEARS}
    with path.open(encoding="utf-8-sig", newline="") as stream:
        # HEEDS schreibt den Studientitel vor die Kopfzeile.
        next(stream, None)
        reader = csv.DictReader(stream, skipinitialspace=True)
        required = PARAMETER_NAMES | {f"R_S_{year}" for year in YEARS}
        if not required.issubset(reader.fieldnames or ()):
            raise ValueError(f"{path.name}: Erwartete HEEDS-Spalten fehlen.")

        for row in reader:
            try:
                values = {name: float(row[name]) for name in PARAMETER_NAMES}
                observed = {year: float(row[f"R_S_{year}"]) for year in YEARS}
                if not all(map(math.isfinite, values.values())):
                    raise ValueError("Parameter müssen endlich sein.")
                if not all(0 <= value <= 1 for value in observed.values()):
                    raise ValueError("HEEDS-Werte müssen zwischen 0 und 1 liegen.")
                responses = reliability_responses(values)
            except (TypeError, ValueError) as error:
                print(f"{path.name}, Zeile {reader.line_num + 1} übersprungen ({error})")
                continue
            for year in YEARS:
                baseline = responses[f"R_S_{year}"]
                gain_b, gain_q = gains(values, year, baseline, battery_hazard(values, year))
                error = abs(observed[year] - baseline)
                samples[year].append((error, gain_b, gain_q))
    return samples


def plot_results(values, output):
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.ticker import FuncFormatter

    times = [step / 100 for step in range(1001)]
    total_rate = sum(values[name] for name in RATE_NAMES)
    baseline, battery, quartz, gain_b, gain_q = [], [], [], [], []
    for year in times:
        hazard = battery_hazard(values, year)
        base = math.exp(-hazard - year * total_rate)
        db, dq = gains(values, year, base, hazard)
        baseline.append(100 * base)
        battery.append(100 * (base + db))
        quartz.append(100 * (base + dq))
        gain_b.append(100 * db)
        gain_q.append(100 * dq)

    fig, (top, bottom) = plt.subplots(2, 1, sharex=True, figsize=(9, 7), layout="constrained")
    top.plot(times, baseline, label="Ohne Redundanz", color="#3f4954", linestyle="--")
    top.plot(times, battery, label="Batterie doppelt", color="#176b9b")
    top.plot(times, quartz, label="Quarz doppelt", color="#a44b14", linestyle="-.")
    top.set(title="Systemzuverlässigkeit bei Nominalwerten", ylabel="Überlebenswahrscheinlichkeit [%]")
    top.legend(loc="lower left")
    bottom.plot(times, gain_b, color="#176b9b", label="Batterie doppelt")
    bottom.plot(times, gain_q, color="#a44b14", linestyle="-.", label="Quarz doppelt")
    bottom.set(title="Gewinn gegenüber dem Basissystem", ylabel="Gewinn [Prozentpunkte]",
               xlabel="Nutzungsdauer [Jahre]", xlim=(0, 10), xticks=range(11))
    bottom.legend(loc="upper left")
    for axis in (top, bottom):
        axis.yaxis.set_major_formatter(FuncFormatter(lambda value, _: f"{value:g}".replace(".", ",")))
        axis.grid(axis="y", alpha=0.25)
        for year in YEARS[:-1]:
            axis.axvline(year, color="#788695", linewidth=0.8, alpha=0.4)
    fig.savefig(output, dpi=180)
    plt.close(fig)


def main():
    values = read_input(ROOT / "input.txt")
    responses = reliability_responses(values)
    output = ROOT / "output" / "redundanz"
    output.mkdir(parents=True, exist_ok=True)
    headers = ("Jahre", "Ohne Redundanz [%]", "Batterie doppelt [%]", "Quarz doppelt [%]",
               "Gewinn Batterie [Prozentpunkte]", "Gewinn Quarz [Prozentpunkte]")
    nominal_rows = []
    for year in YEARS:
        base = responses[f"R_S_{year}"]
        db, dq = gains(values, year, base, battery_hazard(values, year))
        nominal_rows.append((year, *map(percent, (base, base + db, base + dq, db, dq))))

    with (output / "vergleich.csv").open("w", encoding="utf-8-sig", newline="") as stream:
        writer = csv.writer(stream, delimiter=";")
        writer.writerow(headers)
        writer.writerows(nominal_rows)
    plot_results(values, output / "systemzuverlaessigkeit.png")

    print("Nominalwerte")
    print(" | ".join(headers))
    for row in nominal_rows:
        print(" | ".join(map(str, row)))
    rate = values[QUARTZ_RATE]
    if rate == max(values[name] for name in RATE_NAMES):
        print("Der Quarz hat die höchste konstante Ausfallrate und damit den "
              "größten Redundanzgewinn unter den exponentiell modellierten Bauteilen.")
    db, dq = gains(values, YEARS[-1], responses["R_S_10"], battery_hazard(values, YEARS[-1]))
    recommendation = "Batterie" if db > dq else "Quarz" if dq > db else "beide gleichwertig"
    print(f"Auswahl bei maximaler nominaler Zuverlässigkeit nach 10 Jahren: {recommendation}")

    doe_rows = []
    for path in sorted((ROOT / "csv").glob("*DOE*DesignTable.csv")):
        for year, samples in compare_doe(path).items():
            if not samples:
                continue
            errors, battery, quartz = zip(*samples)
            doe_rows.append((
                path.name, year, len(samples), f"{max(errors):.3e}".replace(".", ","),
                percent(median(battery)), percent(median(quartz)),
                sum(b > q for b, q in zip(battery, quartz)),
                sum(q > b for b, q in zip(battery, quartz)),
                sum(b == q for b, q in zip(battery, quartz)),
            ))
    if doe_rows:
        with (output / "heeds_doe_vergleich.csv").open("w", encoding="utf-8-sig", newline="") as stream:
            writer = csv.writer(stream, delimiter=";")
            writer.writerow(("HEEDS-Export", "Jahre", "Gültige Designs",
                             "Max. Abweichung HEEDS zu Basis [absolut]",
                             "Median Gewinn Batterie [Prozentpunkte]",
                             "Median Gewinn Quarz [Prozentpunkte]",
                             "Designs mit Vorteil Batterie", "Designs mit Vorteil Quarz", "Gleichstand"))
            writer.writerows(doe_rows)
        print("HEEDS-Basiswerte geprüft und Redundanzgewinne je DOE-Design nachgerechnet.")
    else:
        print("Keine auswertbaren HEEDS-DOE-Exporte gefunden.")
    print(f"Ausgabeordner: {output}")


if __name__ == "__main__":
    main()
