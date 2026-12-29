"""Run the real projection code on reference inputs and write predictions for kit/checks/check.py."""
import argparse
import json
from pathlib import Path

from worker.geometry import Pose, project


def predict(cases):
    predictions = {}
    for case in cases:
        result = project(case["K"], Pose(case["R_wc"], case["C_world"]), case["X_world"])
        predictions[case["id"]] = result.uv.tolist() if result.valid else None
    return predictions


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("inputs", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    cases = json.loads(args.inputs.read_text(encoding="utf-8"))["cases"]
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(predict(cases), indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
