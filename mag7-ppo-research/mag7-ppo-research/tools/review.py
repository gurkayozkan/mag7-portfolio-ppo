"""Check the rounded study tables and compare any two reported strategies."""
import argparse
import csv
from decimal import Decimal
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def read_table(name):
    with (ROOT / "results" / name).open(encoding="utf-8", newline="") as source:
        return list(csv.DictReader(source))


def main():
    rows = read_table("performance.csv")
    strategies = {row["strategy"]: row for row in rows}
    attribution = read_table("attribution.csv")
    if len(strategies) != 8 or len(rows) != 8 or len(attribution) != 7:
        raise ValueError("Check the number of entries in Tables 2 and 3.")
    candidates = [r for r in rows if r["validation_sharpe"]]
    best = max(candidates, key=lambda r: Decimal(r["validation_sharpe"]))
    if len(candidates) != 4 or best["strategy"] != "Macro PPO":
        raise ValueError("Selection differs from the report.")
    gross = sum(Decimal(r["gross_bp_per_week"]) for r in attribution)
    if gross != Decimal("3.927"):
        raise ValueError("Gross contributions do not reconcile with Table 3.")

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--strategy", choices=strategies, default=best["strategy"])
    parser.add_argument("--against", choices=strategies, default="Equal weight")
    args = parser.parse_args()
    left, right = strategies[args.strategy], strategies[args.against]
    print(f"Validation winner: {best['strategy']} ({best['validation_sharpe']})")
    print(f"Macro gross attribution vs equal weight: {gross} bp/week\n")
    print(f"{args.strategy} minus {args.against} | 114 weekly returns")
    for key, label, unit in [
        ("net_return_pct", "Cumulative net return", " pp"),
        ("sharpe", "Annualized Sharpe (rounded inputs)", ""),
        ("max_drawdown_pct", "Drawdown (positive means shallower)", " pp"),
    ]:
        print(f"{label}: {Decimal(left[key]) - Decimal(right[key]):+f}{unit}")


if __name__ == "__main__":
    main()
