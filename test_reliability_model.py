import math
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest

from reliability_model import RATE_NAMES, read_input, reliability_responses


PROJECT = Path(__file__).resolve().parent


class ReliabilityModelTest(unittest.TestCase):
    def test_battery_at_and_after_threshold(self):
        values = dict.fromkeys(RATE_NAMES, 0.0)
        values.update(beta=2.0, eta=2.0, t0=9.0)
        self.assertEqual(
            reliability_responses(values),
            {"R_S_5": 1.0, "R_S_9": 1.0, "R_S_10": math.exp(-0.25)},
        )

    def test_each_failure_rate_changes_all_responses(self):
        values = read_input(PROJECT / "input.txt")
        baseline = reliability_responses(values)
        for name in RATE_NAMES:
            with self.subTest(parameter=name):
                delta = values[name] * 0.10
                perturbed = reliability_responses({**values, name: values[name] + delta})
                for years in (5, 9, 10):
                    key = f"R_S_{years}"
                    self.assertAlmostEqual(
                        perturbed[key], baseline[key] * math.exp(-years * delta), places=14
                    )

    def test_command_line_interface(self):
        with TemporaryDirectory() as temp_dir:
            run_dir = Path(temp_dir)
            input_path = run_dir / "input.txt"
            output_path = run_dir / "output.txt"
            nominal_input = (PROJECT / "input.txt").read_text(encoding="utf-8")
            command = [sys.executable, "-B", str(PROJECT / "reliability_model.py")]

            input_path.write_text(nominal_input, encoding="utf-8")
            subprocess.run(command, cwd=run_dir, check=True, capture_output=True)
            self.assertEqual(
                output_path.read_text(encoding="utf-8"),
                "R_S_5 = 0.997088337136\nR_S_9 = 0.994765112034\nR_S_10 = 0.975147256245\n",
            )

            input_path.write_text("beta = 6.55\n", encoding="utf-8")
            failed = subprocess.run(command, cwd=run_dir, capture_output=True, text=True)
            self.assertNotEqual(failed.returncode, 0)
            self.assertIn("missing parameters", failed.stderr)
            self.assertFalse(output_path.exists())
