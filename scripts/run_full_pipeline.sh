#!/usr/bin/env bash
set -euo pipefail

CONFIG="${1:-configs/default.yaml}"

python3 -m sidechainsense.data --config "$CONFIG"
python3 -m sidechainsense.features --config "$CONFIG"
python3 -m sidechainsense.tune --config "$CONFIG"
python3 -m sidechainsense.diagnostics --config "$CONFIG"
python3 -m sidechainsense.train --config "$CONFIG"
python3 -m sidechainsense.agent annotate --config "$CONFIG" --pdb-id 1UBQ --output results/example_annotations.csv
python3 -m sidechainsense.report --config "$CONFIG"
