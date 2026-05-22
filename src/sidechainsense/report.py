from __future__ import annotations
import argparse
from pathlib import Path
import pandas as pd
from tabulate import tabulate
from .utils import load_config

def report(config_path):
    cfg = load_config(config_path)
    features = pd.read_csv(cfg["paths"]["feature_table"]) if Path(cfg["paths"]["feature_table"]).exists() else pd.DataFrame()
    metrics = pd.read_csv(cfg["paths"]["metrics_path"]) if Path(cfg["paths"]["metrics_path"]).exists() else pd.DataFrame()
    per_label = pd.read_csv(cfg["paths"]["per_label_metrics_path"]) if Path(cfg["paths"]["per_label_metrics_path"]).exists() else pd.DataFrame()
    imbalance = pd.read_csv("results/label_imbalance.csv") if Path("results/label_imbalance.csv").exists() else pd.DataFrame()
    tuning = pd.read_csv(cfg["paths"]["tuning_results_path"]) if Path(cfg["paths"]["tuning_results_path"]).exists() else pd.DataFrame()
    lines = [
        "# Analysis Report: SideChainSense", "",
        "## Executive summary", "",
        "I built a reproducible structural-bioinformatics agent for labeling protein side chains from real RCSB PDB structures. The pipeline downloads mmCIF structures, extracts residue-level geometric and chemical features, derives interpretable side-chain annotations, tunes a multi-label classifier, evaluates it with held-out structures, and provides an agent interface for annotating new PDB IDs.", "",
        "## Dataset", "",
        f"- Residue rows: {len(features):,}",
        f"- Structures: {features['pdb_id'].nunique() if not features.empty else 0}",
        f"- Chains: {features[['pdb_id','chain_id']].drop_duplicates().shape[0] if not features.empty else 0}",
        "",
        "## Model tuning", "",
    ]
    if not tuning.empty:
        best = tuning.iloc[0]
        lines += [
            f"I evaluated {len(tuning)} Random Forest configurations using grouped structure-level splits.",
            f"- Best macro-F1: {best['macro_f1']:.3f}",
            f"- Best micro-F1: {best['micro_f1']:.3f}",
            f"- Best mean label accuracy: {best['mean_label_accuracy']:.3f}",
            f"- Best n_estimators: {best['n_estimators']}",
            f"- Best max_depth: {best['max_depth']}",
            f"- Best min_samples_leaf: {best['min_samples_leaf']}",
            "",
        ]
    else:
        lines.append("No tuning results found.")
    lines += ["## Overall held-out performance", ""]
    lines.append(tabulate(metrics.round(3), headers="keys", tablefmt="github", showindex=False) if not metrics.empty else "No metrics found.")
    lines += ["", "## Per-label performance", ""]
    lines.append(tabulate(per_label.round(3), headers="keys", tablefmt="github", showindex=False) if not per_label.empty else "No per-label metrics found.")
    lines += [
        "", "## Interpretation", "",
        "SideChainSense is designed as an interpretable side-chain labeling assistant. The labels are rule-derived from chemistry and 3D environment, then learned by a model so users can inspect how structural features map to side-chain roles. Because multi-label residue annotation is sparse, mean accuracy can be inflated by abundant negative cases. Macro-F1 and per-label F1 are therefore more informative than raw accuracy. The agent is useful for education, structural triage, dataset annotation, and protein-design intuition. It is not a replacement for expert structural biology review or experimental validation.",
        "", "## Reproducibility", "",
        "All commands are scripted in `scripts/run_full_pipeline.sh`. Dataset provenance is documented in `DATASET.md`. Generated structures, features, and model artifacts are intentionally ignored by Git.",
    ]
    Path(cfg["paths"]["report_path"]).parent.mkdir(parents=True, exist_ok=True)
    Path(cfg["paths"]["report_path"]).write_text("\\n".join(lines))
    print(f"[report] Wrote {cfg['paths']['report_path']}")

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--config", default="configs/default.yaml")
    args = parser.parse_args()
    report(args.config)

if __name__ == "__main__":
    main()
