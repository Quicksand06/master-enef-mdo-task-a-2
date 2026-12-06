"""Temporary command-line mock for the HEEDS text-file interface."""

import math
from pathlib import Path

from bounds import PARAMETERS

NOMINALS = {name: float(value) for name, _, _, value in PARAMETERS}


def read_input(path: Path) -> dict[str, float]:
    values = {}
    for line_number, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
        if not line.strip():
            continue
        name, separator, raw_value = line.partition("=")
        name = name.strip()
        if not separator or name not in NOMINALS or name in values:
            raise ValueError(f"{path}:{line_number}: expected a unique parameter name followed by '='")
        try:
            value = float(raw_value)
        except ValueError:
            raise ValueError(f"{path}:{line_number}: invalid number for {name}") from None
        if not math.isfinite(value):
            raise ValueError(f"{path}:{line_number}: {name} must be finite")
        values[name] = value
    missing = NOMINALS.keys() - values.keys()
    if missing:
        raise ValueError(f"{path}: missing parameters {', '.join(sorted(missing))}")
    return values


def mock_responses(values: dict[str, float]) -> dict[str, float]:
    """Return synthetic values that respond to changes in every input."""
    shift = sum(values[name] / nominal - 1 for name, nominal in NOMINALS.items()) / len(NOMINALS)
    return {
        "R_S_5": 0.90 + shift * 0.10,
        "R_S_9": 0.70 + shift * 0.20,
        "R_S_10": 0.50 + shift * 0.30,
    }


def main() -> None:
    output_path = Path("output.txt")
    try:
        # A failed run must not leave the previous run's responses for HEEDS.
        output_path.unlink(missing_ok=True)
        responses = mock_responses(read_input(Path("input.txt")))
        if not all(math.isfinite(value) for value in responses.values()):
            raise ValueError("mock responses must be finite")
        output_path.write_text(
            "".join(f"{name} = {value:.12g}\n" for name, value in responses.items()),
            encoding="utf-8",
        )
    except (OSError, ValueError) as error:
        raise SystemExit(f"Mock model failed: {error}") from None


if __name__ == "__main__":
    main()
