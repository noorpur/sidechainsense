# Dataset and Reproducibility Notes

## Data source

SideChainSense uses experimentally determined structures from the RCSB Protein Data Bank.

The pipeline downloads mmCIF files using direct RCSB file-download URLs:

```text
https://files.rcsb.org/download/{PDB_ID}.cif
```

RCSB documents file download services and provides PDB entry files in formats including PDBx/mmCIF.

## Default structure set

The default run downloads these PDB IDs:

```text
1UBQ  ubiquitin
1CRN  crambin
4HHB  hemoglobin
1AKE  adenylate kinase
2PTC  trypsin-inhibitor complex
1A3N  collagen-like/trimeric structure
1HHP  HIV protease complex
1FAT  lectin complex
1MBO  myoglobin
2LZM  lysozyme
3PTB  beta trypsin
1BRS  barnase-barstar complex
1A4Y  ribonuclease inhibitor complex
2MHR  myohemerythrin
1STP  streptavidin
```

This gives a mixture of compact proteins, enzymes, oligomers, ligand-contact structures, protein-protein complexes, heme/metal-containing systems, and stable folds.

## Feature table

The pipeline creates:

```text
data/processed/residue_features.csv
```

Each row is one standard amino-acid residue. Feature groups include:

- residue identity
- hydropathy and chemistry flags
- side-chain atom count
- side-chain centroid coordinates
- Shrake-Rupley solvent-accessible surface area
- relative solvent exposure
- local neighbor count
- ligand/hetero contact flag
- metal contact flag
- interchain contact count
- deterministic rule-derived side-chain labels

## Labels

Labels are deterministic, auditable annotations derived from residue chemistry and 3D context. The classifier then learns to reproduce those labels from features.

This design is intentional: the model is interpretable and reproducible, rather than pretending to discover hidden biological truth from a tiny dataset.

## Tuning

`tune.py` evaluates multiple Random Forest hyperparameter settings using grouped train/test splits by PDB ID. The selected model is then trained and evaluated by `train.py`.

## Reproduce from scratch

```bash
python3 -m venv .venv
source .venv/bin/activate

python -m pip install --upgrade pip
pip install -e ".[dev]"

bash scripts/run_full_pipeline.sh configs/default.yaml
```

## Files intentionally not committed

```text
data/raw/*.cif
data/processed/*.csv
models/*.joblib
results/*.csv
reports/analysis_report.md
.venv/
__pycache__/
```

These are generated from public structure downloads and the tracked source code.
