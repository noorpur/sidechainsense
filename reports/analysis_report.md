# Analysis Report: SideChainSense

## Executive summary

I built a reproducible structural-bioinformatics agent for labeling protein side chains from real RCSB PDB structures. The pipeline downloads mmCIF structures, extracts residue-level geometric and chemical features, derives interpretable side-chain annotations, tunes a multi-label classifier, evaluates it with held-out structures, and provides an agent interface for annotating new PDB IDs.

## Dataset

- Residue rows: 6,023
- Structures: 19
- Chains: 41

## Model tuning

I evaluated 18 Random Forest configurations using grouped structure-level splits.
- Best macro-F1: 0.887
- Best micro-F1: 0.993
- Best mean label accuracy: 0.999
- Best n_estimators: 200.0
- Best max_depth: nan
- Best min_samples_leaf: 2.0

## Overall held-out performance

|   micro_f1 |   macro_f1 |   mean_label_accuracy |   n_rows |   n_structures |   n_train |   n_test |   n_labels |   best_n_estimators |   best_max_depth |   best_min_samples_leaf |
|------------|------------|-----------------------|----------|----------------|-----------|----------|------------|---------------------|------------------|-------------------------|
|      0.994 |      0.884 |                 0.999 |     6023 |             19 |      4449 |     1574 |         11 |                 200 |              nan |                       2 |

## Per-label performance

| label                         |   support |   accuracy |   precision |   recall |    f1 |
|-------------------------------|-----------|------------|-------------|----------|-------|
| label_buried_hydrophobe       |        29 |      0.997 |       1     |    0.828 | 0.906 |
| label_exposed_charged         |       102 |      1     |       1     |    1     | 1     |
| label_exposed_polar           |       140 |      1     |       1     |    1     | 1     |
| label_aromatic_candidate      |        95 |      0.999 |       0.979 |    1     | 0.99  |
| label_disulfide_capable       |        88 |      1     |       1     |    1     | 1     |
| label_sulfur_sidechain        |       101 |      1     |       1     |    1     | 1     |
| label_backbone_special        |       182 |      1     |       1     |    1     | 1     |
| label_ligand_contact          |       259 |      1     |       1     |    1     | 1     |
| label_interface_candidate     |        24 |      1     |       1     |    1     | 1     |
| label_metal_binding_candidate |         0 |      1     |       0     |    0     | 0     |
| label_flexible_surface        |        21 |      0.996 |       1     |    0.714 | 0.833 |

## Interpretation

SideChainSense is designed as an interpretable side-chain labeling assistant. The labels are rule-derived from chemistry and 3D environment, then learned by a model so users can inspect how structural features map to side-chain roles. Because multi-label residue annotation is sparse, mean accuracy can be inflated by abundant negative cases. Macro-F1 and per-label F1 are therefore more informative than raw accuracy. The agent is useful for education, structural triage, dataset annotation, and protein-design intuition. It is not a replacement for expert structural biology review or experimental validation.


## Metal-binding label validation note

The current benchmark should not be interpreted as validating the `metal_binding_candidate` label. Although the full dataset contains a small number of metal-contact positives, the held-out test split contains zero positive examples for this label. As a result, the reported F1 score for `metal_binding_candidate` is 0.000 and does not provide evidence that the trained model can reliably detect metal-binding residues.

In this project, `metal_binding_candidate` should be treated as an interpretable rule-based flag and exploratory annotation only. Reliable model validation for this label would require an expanded benchmark enriched for metalloproteins and experimentally resolved metal-coordination sites.

## Reproducibility

All commands are scripted in `scripts/run_full_pipeline.sh`. Dataset provenance is documented in `DATASET.md`. Generated structures, features, and model artifacts are intentionally ignored by Git.