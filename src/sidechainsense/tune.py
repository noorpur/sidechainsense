from __future__ import annotations
import argparse, itertools
from pathlib import Path
import pandas as pd
from sklearn.model_selection import GroupShuffleSplit
from .utils import load_config, set_seed
from .modeling import build_xy, make_model, make_pipeline, evaluate_predictions

def tune(config_path):
    cfg = load_config(config_path)
    seed = int(cfg["project"]["seed"])
    set_seed(seed)
    df = pd.read_csv(cfg["paths"]["feature_table"])
    X, y, numeric_cols, categorical_cols = build_xy(df)
    groups = df["pdb_id"]
    splitter = GroupShuffleSplit(n_splits=3, test_size=float(cfg["model"]["test_size"]), random_state=seed)
    grid = cfg["model"]["tune_grid"]
    rows = []
    for n_estimators, max_depth, min_samples_leaf in itertools.product(grid["n_estimators"], grid["max_depth"], grid["min_samples_leaf"]):
        fold_scores = []
        for fold, (tr, te) in enumerate(splitter.split(X, y, groups=groups), 1):
            base = make_model(seed + fold, n_estimators=n_estimators, max_depth=max_depth, min_samples_leaf=min_samples_leaf)
            model = make_pipeline(numeric_cols, categorical_cols, base)
            model.fit(X.iloc[tr], y.iloc[tr])
            pred = pd.DataFrame(model.predict(X.iloc[te]), columns=y.columns, index=y.iloc[te].index)
            summary, _ = evaluate_predictions(y.iloc[te], pred)
            fold_scores.append(summary)
        avg = pd.DataFrame(fold_scores).mean().to_dict()
        rows.append({
            "n_estimators": n_estimators,
            "max_depth": "None" if max_depth is None else max_depth,
            "min_samples_leaf": min_samples_leaf,
            **avg,
        })
    out = pd.DataFrame(rows).sort_values(["macro_f1", "micro_f1", "mean_label_accuracy"], ascending=False)
    Path(cfg["paths"]["tuning_results_path"]).parent.mkdir(parents=True, exist_ok=True)
    out.to_csv(cfg["paths"]["tuning_results_path"], index=False)
    print("[tune] Best setting:")
    print(out.head(1).round(3).to_string(index=False))
    print(f"[tune] Wrote {cfg['paths']['tuning_results_path']}")

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--config", default="configs/default.yaml")
    args = parser.parse_args()
    tune(args.config)

if __name__ == "__main__":
    main()
