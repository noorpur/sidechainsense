from __future__ import annotations

import argparse
from pathlib import Path

import pandas as pd

from .chemistry import LABEL_COLUMNS
from .utils import load_config


def diagnose(config_path: str) -> None:
    cfg = load_config(config_path)
    df = pd.read_csv(cfg["paths"]["feature_table"])

    rows = []
    n = len(df)

    for label in LABEL_COLUMNS:
        positives = int(df[label].sum())
        negatives = int(n - positives)
        prevalence = positives / n if n else 0.0
        imbalance_ratio = negatives / positives if positives else float("inf")

        if positives == 0:
            status = "absent"
        elif positives < 20:
            status = "very_rare"
        elif positives < 50:
            status = "rare"
        else:
            status = "represented"

        rows.append({
            "label": label,
            "positives": positives,
            "negatives": negatives,
            "prevalence": prevalence,
            "neg_to_pos_ratio": imbalance_ratio,
            "status": status,
        })

    out = pd.DataFrame(rows)
    Path("results").mkdir(exist_ok=True)
    out.to_csv("results/label_imbalance.csv", index=False)

    print("[diagnostics] Label imbalance")
    print(out.to_string(index=False))
    print("[diagnostics] Wrote results/label_imbalance.csv")


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--config", default="configs/default.yaml")
    args = parser.parse_args()
    diagnose(args.config)


if __name__ == "__main__":
    main()
