"""AMDO Hausarbeit 2, Aufgabe 2. Auswertung der Teilaufgaben 5 und 6.

Aufruf: python redundancy_analysis.py
Für die interaktiven HTML-Diagramme wird Plotly benötigt.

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
    import plotly.graph_objects as go
    from plotly.colors import qualitative

    samples_per_year = 100
    times = [step / samples_per_year for step in range(10 * samples_per_year + 1)]
    total_rate = sum(values[name] for name in RATE_NAMES)
    baseline, battery, quartz, combined, gain_b, gain_q = [], [], [], [], [], []
    for year in times:
        hazard = battery_hazard(values, year)
        base = math.exp(-hazard - year * total_rate)
        db, dq = gains(values, year, base, hazard)
        baseline.append(100 * base)
        battery.append(100 * (base + db))
        quartz.append(100 * (base + dq))
        # Battery redundancy also increases the baseline for the quartz gain.
        quartz_failure = -math.expm1(-year * values[QUARTZ_RATE])
        combined.append(100 * (base + db + dq + db * quartz_failure))
        gain_b.append(100 * db)
        gain_q.append(100 * dq)

    baseline_style = ("Ohne Redundanz", qualitative.Plotly[0], "dash", "circle")
    battery_style = ("Batterieredundanz", qualitative.Plotly[1], "solid", "square")
    quartz_style = ("Quarzredundanz", qualitative.Plotly[2], "dashdot", "diamond")
    combined_style = ("Batterie- und Quarzredundanz", qualitative.Plotly[3], "dot", "triangle-up")
    figures = (
        (
            output, "Systemzuverlässigkeit bei Nominalwerten",
            "Überlebenswahrscheinlichkeit [%]", "%", 0,
            ((baseline, baseline_style), (battery, battery_style), (quartz, quartz_style),
             (combined, combined_style)),
        ),
        (
            output.with_name("redundanzgewinn.html"), "Zuverlässigkeitsgewinn durch Redundanz",
            "Gewinn [Prozentpunkte]", "PP", 8,
            ((gain_b, battery_style), (gain_q, quartz_style)),
        ),
    )
    for path, title, ylabel, unit, first_year, series in figures:
        fig = go.Figure()
        first_sample = first_year * samples_per_year
        plot_times = times[first_sample:]
        for curve, (label, color, dash, marker) in series:
            endpoint = f"{curve[-1]:.3f}".replace(".", ",")
            fig.add_scatter(
                x=plot_times, y=curve[first_sample:], mode="lines+markers",
                name=f"{label} · {endpoint} {unit}",
                line=dict(color=color, dash=dash, width=1.8),
                marker=dict(symbol=marker, size=[0] * (len(plot_times) - 1) + [8],
                            line=dict(color="white", width=1)),
                hovertemplate=f"<b>{label}</b><br>%{{x:.2f}} Jahre<br>%{{y:.3f}} {unit}<extra></extra>",
            )
        fig.add_vline(x=times[-1], line_color="#aab4bf", line_width=1, layer="below")
        fig.update_layout(
            title=title, xaxis_title="Nutzungsdauer [Jahre]", yaxis_title=ylabel,
            template="plotly_white", hovermode="closest", separators=",.",
            legend=dict(title_text="Werte nach 10 Jahren", orientation="h",
                        yanchor="bottom", y=1.02, x=0),
            margin=dict(l=70, r=30, t=115, b=70), height=720,
        )
        fig.write_html(
            path, include_plotlyjs=True, full_html=True,
            config=dict(
                responsive=True, displayModeBar=True, displaylogo=False, scrollZoom=True,
                toImageButtonOptions=dict(format="png", filename=path.stem, scale=2),
            ),
        )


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
    plot_results(values, output / "systemzuverlaessigkeit.html")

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
