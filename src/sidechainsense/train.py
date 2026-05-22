from __future__ import annotations
import argparse
from pathlib import Path
import joblib
import pandas as pd
from sklearn.model_selection import GroupShuffleSplit
from .utils import load_config, set_seed
from .modeling import build_xy, make_model, make_pipeline, evaluate_predictions
from .chemistry import LABEL_COLUMNS

def best_params(cfg):
    path = Path(cfg["paths"]["tuning_results_path"])
    if not path.exists():
        return {"n_estimators": 300, "max_depth": None, "min_samples_leaf": 2}
    best = pd.read_csv(path).iloc[0].to_dict()
    md = best["max_depth"]
    if str(md) == "None" or pd.isna(md):
        md = None
    else:
        md = int(float(md))
    return {"n_estimators": int(best["n_estimators"]), "max_depth": md, "min_samples_leaf": int(best["min_samples_leaf"])}

def train(config_path):
    cfg = load_config(config_path)
    seed = int(cfg["project"]["seed"])
    set_seed(seed)
    df = pd.read_csv(cfg["paths"]["feature_table"])
    X, y, numeric_cols, categorical_cols = build_xy(df)
    groups = df["pdb_id"]
    splitter = GroupShuffleSplit(n_splits=1, test_size=float(cfg["model"]["test_size"]), random_state=seed)
    train_idx, test_idx = next(splitter.split(X, y, groups=groups))
    params = best_params(cfg)
    base = make_model(seed, **params)
    model = make_pipeline(numeric_cols, categorical_cols, base)
    model.fit(X.iloc[train_idx], y.iloc[train_idx])
    pred = pd.DataFrame(model.predict(X.iloc[test_idx]), columns=LABEL_COLUMNS, index=y.iloc[test_idx].index)
    summary, per_label = evaluate_predictions(y.iloc[test_idx], pred)
    summary.update({
        "n_rows": len(df),
        "n_structures": df["pdb_id"].nunique(),
        "n_train": len(train_idx),
        "n_test": len(test_idx),
        "n_labels": len(LABEL_COLUMNS),
        **{f"best_{k}": ("None" if v is None else v) for k, v in params.items()},
    })
    metrics = pd.DataFrame([summary])
    Path(cfg["paths"]["model_path"]).parent.mkdir(parents=True, exist_ok=True)
    joblib.dump({"model": model, "label_columns": LABEL_COLUMNS, "numeric_cols": numeric_cols, "categorical_cols": categorical_cols, "config": cfg, "params": params}, cfg["paths"]["model_path"])
    Path(cfg["paths"]["metrics_path"]).parent.mkdir(parents=True, exist_ok=True)
    metrics.to_csv(cfg["paths"]["metrics_path"], index=False)
    per_label.to_csv(cfg["paths"]["per_label_metrics_path"], index=False)
    print("[train] Saved model to", cfg["paths"]["model_path"])
    print(metrics.round(3).to_string(index=False))
    print(per_label.round(3).to_string(index=False))

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--config", default="configs/default.yaml")
    args = parser.parse_args()
    train(args.config)

if __name__ == "__main__":
    main()
