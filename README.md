# SideChainSense

**SideChainSense** is a reproducible structural-bioinformatics agent for labeling protein side chains from real 3D structures.

It downloads public RCSB PDB mmCIF structures, extracts residue-level chemistry and 3D-environment features, derives transparent side-chain annotations, tunes a multi-label classifier, evaluates on held-out structures, and provides an agent interface for annotating or explaining residues in new PDB IDs.

## What makes it usable

SideChainSense is not just a toy amino-acid lookup table. It uses:

- real public structures from RCSB PDB
- mmCIF parsing through Biopython Bio.PDB
- residue-level solvent-accessible surface area
- side-chain centroid geometry
- local residue-neighbor counts
- ligand, metal, and interchain contact flags
- deterministic interpretable side-chain labels
- tuned multi-label Random Forest models
- held-out structure-level evaluation
- reproducible reports and CSV outputs

## Labels

The agent predicts labels such as:

- buried hydrophobic core residue
- exposed charged residue
- exposed polar residue
- aromatic interaction candidate
- disulfide-capable cysteine
- sulfur-containing side chain
- glycine/proline backbone-shape special case
- ligand-contact side chain
- protein-interface candidate
- metal-binding candidate
- flexible exposed loop-like residue

These are structural-bioinformatics annotations for education, design intuition, and residue triage. They are not clinical claims.

## Full run

```bash
python3 -m venv .venv
source .venv/bin/activate

python -m pip install --upgrade pip
pip install -e ".[dev]"

bash scripts/run_full_pipeline.sh configs/default.yaml
```

For a smaller smoke run:

```bash
bash scripts/run_laptop_pipeline.sh
```

## Use the agent

Annotate ubiquitin:

```bash
python3 -m sidechainsense.agent annotate \
  --config configs/default.yaml \
  --pdb-id 1UBQ \
  --output results/1UBQ_sidechain_labels.csv
```

Explain a residue:

```bash
python3 -m sidechainsense.agent explain \
  --config configs/default.yaml \
  --pdb-id 1UBQ \
  --chain A \
  --residue 13
```

## Main outputs

```text
data/processed/residue_features.csv
models/sidechain_labeler.joblib
results/metrics.csv
results/per_label_metrics.csv
results/tuning_results.csv
results/example_annotations.csv
reports/analysis_report.md
```

## Dataset and citations

See [`DATASET.md`](DATASET.md) and [`reports/references.md`](reports/references.md). Generated structures, features, models, and reports are ignored by default but can be force-added when you want to publish benchmark outputs.



## Metal-binding label validation note

The current benchmark should not be interpreted as validating the `metal_binding_candidate` label. Although the full dataset contains a small number of metal-contact positives, the held-out test split contains zero positive examples for this label. As a result, the reported F1 score for `metal_binding_candidate` is 0.000 and does not provide evidence that the trained model can reliably detect metal-binding residues.

In this project, `metal_binding_candidate` should be treated as an interpretable rule-based flag and exploratory annotation only. Reliable model validation for this label would require an expanded benchmark enriched for metalloproteins and experimentally resolved metal-coordination sites.

## Model reliability and class imbalance

SideChainSense is a multi-label residue annotation model. Most residues do **not** have most labels, so raw accuracy can look very high even when rare labels are difficult to learn. For that reason, the project reports:

- micro-F1
- macro-F1
- per-label precision/recall/F1
- label prevalence and imbalance diagnostics

In the default run, common labels such as exposed charged residues, exposed polar residues, aromatic candidates, sulfur side chains, ligand-contact residues, and interface candidates perform strongly. Rare labels, especially metal-binding candidates and flexible-surface labels, should be interpreted cautiously unless the dataset is expanded with structures enriched for those cases.

This project is intended for structural annotation, protein-design intuition, teaching, and exploratory analysis. It is not intended for clinical diagnosis, treatment selection, or autonomous therapeutic decision-making.
