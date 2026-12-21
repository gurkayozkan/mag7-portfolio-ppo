"""Verify the frozen project files without running the research code."""
import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def verify():
    for line in (ROOT / "SHA256SUMS").read_text().splitlines():
        expected, path = line.split("  ", 1)
        file = ROOT / path
        if not file.is_file() or hashlib.sha256(file.read_bytes()).hexdigest() != expected:
            raise SystemExit(f"Missing or modified file: {path}. Restore it from a clean checkout.")
    book = json.loads((ROOT / "Mag7_PPO.ipynb").read_bytes())
    outputs = [o for cell in book["cells"] for o in cell.get("outputs", [])]
    if not outputs or any(o["output_type"] == "error" for o in outputs):
        raise SystemExit("Check the saved notebook outputs.")
    saved = book["metadata"]["study"]["data_sha256"]
    inputs = list((ROOT / "data").glob("*.csv"))
    if len(inputs) != 10:
        raise SystemExit("Expected exactly ten CSV files in data/.")
    for file in inputs:
        if hashlib.sha256(file.read_bytes()).hexdigest() != saved.get(file.name):
            raise SystemExit(f"Input differs from notebook metadata: {file.name}")
    print("Verified notebook, protocol, preparation script, report and all ten input files.")


if __name__ == "__main__":
    verify()
