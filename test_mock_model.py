from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest


PROJECT = Path(__file__).resolve().parent


class MockModelTest(unittest.TestCase):
    def test_command_line_interface(self):
        with TemporaryDirectory() as temp_dir:
            run_dir = Path(temp_dir)
            input_path = run_dir / "input.txt"
            output_path = run_dir / "output.txt"
            nominal_input = (PROJECT / "input.txt").read_text(encoding="utf-8")
            command = [sys.executable, "-B", str(PROJECT / "mock_model.py")]

            input_path.write_text(nominal_input, encoding="utf-8")
            subprocess.run(command, cwd=run_dir, check=True, capture_output=True)
            self.assertEqual(
                output_path.read_text(encoding="utf-8"),
                "R_S_5 = 0.9\nR_S_9 = 0.7\nR_S_10 = 0.5\n",
            )

            # Vary just the last failure rate by +10%.
            input_path.write_text(nominal_input.replace("2.53e-4", "2.783e-4"), encoding="utf-8")
            subprocess.run(command, cwd=run_dir, check=True, capture_output=True)
            responses = [float(line.split("=")[1]) for line in output_path.read_text(encoding="utf-8").splitlines()]
            self.assertEqual(len(responses), 3)
            for value, baseline, scale in zip(responses, (0.9, 0.7, 0.5), (0.1, 0.2, 0.3)):
                self.assertAlmostEqual(value, baseline + scale * 0.1 / 13)

            input_path.write_text("beta = 6.55\n", encoding="utf-8")
            failed = subprocess.run(command, cwd=run_dir, capture_output=True, text=True)
            self.assertNotEqual(failed.returncode, 0)
            self.assertIn("missing parameters", failed.stderr)
            self.assertFalse(output_path.exists())
