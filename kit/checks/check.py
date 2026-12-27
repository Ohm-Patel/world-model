"""Read prediction JSON and compare with independent analytical values. Python 3.9+."""
import argparse
import json
import math
import sys
from pathlib import Path

EXPECTED = {
    "projection": {
        "center": [320, 240], "near": [280, 240], "far": [300, 240],
        "off_axis": [411, 78], "turn_right": [160, 310],
        "on_plane": None, "behind": None,
    },
    "moments": {
        "empty": [0.3, 0], "half_white": [0.5, 0.25],
        "uniform": [0.25, 0], "front_occludes": [0.8, 0],
        "colored_bg": [0.625, 0.171875], "reverse": [0.375, 0.171875],
        "transparent": [0.7, 0],
    },
}
TOLERANCE = {"projection": 1e-4, "moments": 1e-6}


def unique_fields(pairs):
    obj = {}
    for key, value in pairs:
        if key in obj:
            raise ValueError(f"Duplicate field {key}")
        obj[key] = value
    return obj


def errors(suite, predicted):
    expected = EXPECTED[suite]
    if not isinstance(predicted, dict):
        return ["Expected a JSON object mapping case IDs to results"]
    failures = [f"Unexpected ID {key}" for key in predicted.keys() - expected.keys()]
    for case, correct in expected.items():
        if case not in predicted:
            failures.append(f"{case} missing")
            continue
        value = predicted[case]
        if correct is None:
            passed = value is None
        else:
            passed = (
                isinstance(value, list) and len(value) == 2 and
                all(type(x) in (int, float) and math.isfinite(x)
                    and abs(x - y) <= TOLERANCE[suite] for x, y in zip(value, correct))
            )
        if not passed:
            failures.append(f"{case} got {value!r}, expected {correct!r}")
    return failures


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("suite", choices=list(EXPECTED))
    parser.add_argument("predictions", type=Path)
    args = parser.parse_args()
    try:
        actual = json.loads(args.predictions.read_text(encoding="utf-8"),
                            object_pairs_hook=unique_fields)
        problems = errors(args.suite, actual)
    except (ValueError, OSError, OverflowError) as exc:
        print(f"Invalid predictions: {exc}", file=sys.stderr)
        return 2
    for message in problems:
        print(f"FAIL {message}", file=sys.stderr)
    if problems:
        return 1
    print(f"PASS {args.suite} ({len(EXPECTED[args.suite])} cases)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
