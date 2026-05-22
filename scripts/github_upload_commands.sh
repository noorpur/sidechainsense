#!/usr/bin/env bash
set -euo pipefail
git init
git add README.md DATASET.md pyproject.toml LICENSE .gitignore Makefile
git add configs scripts src tests reports/references.md
git add data/raw/.gitkeep data/processed/.gitkeep models/.gitkeep results/.gitkeep
git add -f reports/analysis_report.md results/metrics.csv results/per_label_metrics.csv results/tuning_results.csv results/example_annotations.csv
git commit -m "Add SideChainSense side-chain labeling agent"
git branch -M main
git remote add origin https://github.com/noorpur/sidechainsense.git
git push -u origin main
