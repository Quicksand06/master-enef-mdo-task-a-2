"""Export parameter bounds for AMDO Hausarbeit 2, Aufgabe 2 (B2)."""

import csv
from decimal import Decimal
from pathlib import Path

# Assignment PDF, page 2, parameter table (Runge, 2010).
PARAMETERS = (
    ("beta", "Batterie", "1", "6.55"),
    ("eta", "Batterie", "years", "1.79"),
    ("t0", "Batterie", "years", "9.02"),
    ("lambda_2", "Schweißverbindungen", "failures/year", "1.56e-7"),
    ("lambda_3", "IC", "failures/year", "1.56e-7"),
    ("lambda_4", "Reedkontakt", "failures/year", "2.00e-9"),
    ("lambda_5", "Tantalkondensatoren", "failures/year", "1.32e-4"),
    ("lambda_6", "Keramikkondensatoren", "failures/year", "1.81e-4"),
    ("lambda_7", "Widerstände", "failures/year", "1.64e-5"),
    ("lambda_8", "Schweißverbindungen", "failures/year", "1.56e-7"),
    ("lambda_9", "Durchführung", "failures/year", "1.56e-7"),
    ("lambda_10", "Gehäuse", "failures/year", "1.56e-7"),
    ("lambda_11", "Quarz", "failures/year", "2.53e-4"),
)


def export_bounds(output_dir: Path) -> None:
    output_dir.mkdir(parents=True, exist_ok=True)
    for percent in (5, 10):
        fraction = Decimal(percent) / 100
        path = output_dir / f"bounds_{percent}pct.csv"
        with path.open("w", encoding="utf-8", newline="") as file:
            writer = csv.writer(file)
            writer.writerow(("parameter", "component", "unit", "nominal", "lower", "upper"))
            for parameter, component, unit, value in PARAMETERS:
                nominal = Decimal(value)
                lower = nominal * (1 - fraction)
                upper = nominal * (1 + fraction)
                writer.writerow((parameter, component, unit, nominal, lower, upper))


if __name__ == "__main__":
    export_bounds(Path(__file__).resolve().parent / "output")
