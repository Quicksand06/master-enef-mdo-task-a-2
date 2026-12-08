"""AMDO Hausarbeit 2, Aufgabe 2 series reliability model and HEEDS entry point."""

import math
from pathlib import Path

# Assignment PDF, page 2 (Runge, 2010 parameter table).
RATE_NAMES = tuple(f"lambda_{index}" for index in range(2, 12))
PARAMETER_NAMES = {"beta", "eta", "t0", *RATE_NAMES}


def read_input(path: Path) -> dict[str, float]:
    values = {}
    for line_number, line in enumerate(path.read_text(encoding="utf-8-sig").splitlines(), 1):
        if not line.strip():
            continue
        name, separator, raw_value = line.partition("=")
        name = name.strip()
        if not separator or name not in PARAMETER_NAMES or name in values:
            raise ValueError(f"{path}:{line_number}: expected a unique parameter name followed by '='")
        try:
            value = float(raw_value)
        except ValueError:
            raise ValueError(f"{path}:{line_number}: invalid number for {name}") from None
        if not math.isfinite(value):
            raise ValueError(f"{path}:{line_number}: {name} must be finite")
        values[name] = value
    missing = PARAMETER_NAMES - values.keys()
    if missing:
        raise ValueError(f"{path}: missing parameters {', '.join(sorted(missing))}")
    return values


def reliability_responses(values: dict[str, float]) -> dict[str, float]:
    """Return series-system survival assuming independent component failures."""
    beta, eta, t0 = values["beta"], values["eta"], values["t0"]
    if beta <= 0 or eta <= 0:
        raise ValueError("beta and eta must be positive")
    rates = [values[name] for name in RATE_NAMES]
    if any(rate < 0 for rate in rates):
        raise ValueError("component failure rates must be nonnegative")
    total_rate = sum(rates)

    responses = {}
    for years in (5, 9, 10):
        battery_age = max(0.0, years - t0)
        try:
            battery_hazard = (battery_age / eta) ** beta
        except OverflowError:
            battery_hazard = math.inf
        # Multiplying component survival probabilities adds their cumulative hazards.
        responses[f"R_S_{years}"] = math.exp(-battery_hazard - years * total_rate)
    return responses


def main() -> None:
    output_path = Path("output.txt")
    try:
        # A failed run must not leave the previous run's responses for HEEDS.
        output_path.unlink(missing_ok=True)
        responses = reliability_responses(read_input(Path("input.txt")))
        output_path.write_text(
            "".join(f"{name} = {value:.12g}\n" for name, value in responses.items()),
            encoding="utf-8",
        )
    except (OSError, ValueError) as error:
        raise SystemExit(f"Reliability model failed: {error}") from None


if __name__ == "__main__":
    main()
