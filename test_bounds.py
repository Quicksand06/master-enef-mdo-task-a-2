import csv
from decimal import Decimal
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from bounds import export_bounds


class BoundsExportTest(unittest.TestCase):
    def test_both_csv_files(self):
        expected_nominals = {
            "beta": "6.55", "eta": "1.79", "t0": "9.02",
            "lambda_2": "1.56e-7", "lambda_3": "1.56e-7", "lambda_4": "2.00e-9",
            "lambda_5": "1.32e-4", "lambda_6": "1.81e-4", "lambda_7": "1.64e-5",
            "lambda_8": "1.56e-7", "lambda_9": "1.56e-7", "lambda_10": "1.56e-7",
            "lambda_11": "2.53e-4",
        }
        with TemporaryDirectory() as temp_dir:
            output_dir = Path(temp_dir) / "output"
            export_bounds(output_dir)
            self.assertEqual(
                {path.name for path in output_dir.iterdir()},
                {"bounds_5pct.csv", "bounds_10pct.csv"},
            )
            for percent in (5, 10):
                with self.subTest(percent=percent):
                    path = output_dir / f"bounds_{percent}pct.csv"
                    with path.open(encoding="utf-8", newline="") as file:
                        reader = csv.DictReader(file)
                        self.assertEqual(
                            reader.fieldnames,
                            ["parameter", "component", "unit", "nominal", "lower", "upper"],
                        )
                        rows = list(reader)
                    self.assertEqual([row["parameter"] for row in rows], list(expected_nominals))
                    for row in rows:
                        with self.subTest(parameter=row["parameter"]):
                            nominal = Decimal(expected_nominals[row["parameter"]])
                            self.assertEqual(Decimal(row["nominal"]), nominal)
                            self.assertEqual(sum(Decimal(row[key]) for key in ("lower", "upper")), 2 * nominal)
                            self.assertEqual(
                                (Decimal(row["upper"]) - Decimal(row["lower"])) * 100,
                                2 * percent * nominal,
                            )
