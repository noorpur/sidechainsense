from __future__ import annotations
import argparse
from pathlib import Path
import joblib
import pandas as pd
from tabulate import tabulate
from .data import download_structure
from .features import extract_structure_features
from .chemistry import LABEL_COLUMNS
from .utils import load_config, standardize_pdb_id

LABEL_EXPLANATIONS = {
    "buried_hydrophobe": "hydrophobic, buried, and locally packed; likely contributes to a protein core",
    "exposed_charged": "charged and solvent exposed; often relevant for solubility, salt bridges, or recognition",
    "exposed_polar": "polar and solvent exposed; can participate in hydrogen bonding or solvent interactions",
    "aromatic_candidate": "aromatic side chain in a packed local environment; may support hydrophobic packing or stacking",
    "disulfide_capable": "cysteine side chain; chemically capable of disulfide bonding if geometry permits",
    "sulfur_sidechain": "contains sulfur chemistry, relevant for cysteine/methionine behavior",
    "backbone_special": "glycine/proline-like backbone special case that can affect local geometry",
    "ligand_contact": "near a hetero/ligand residue in the structure",
    "interface_candidate": "near another protein chain; possible protein-protein interface residue",
    "metal_binding_candidate": "metal-compatible chemistry and proximity to a metal atom",
    "flexible_surface": "exposed, sparsely packed glycine/proline-like residue; possible flexible surface region",
}

def predict_labels(config_path, pdb_id):
    cfg = load_config(config_path)
    pdb_id = standardize_pdb_id(pdb_id)
    cif = download_structure(pdb_id, cfg["paths"]["raw_dir"], cfg["dataset"]["download_url_template"])
    features = extract_structure_features(cif, cfg)
    obj = joblib.load(cfg["paths"]["model_path"])
    pred = pd.DataFrame(obj["model"].predict(features), columns=obj["label_columns"])
    out = pd.concat([features[["pdb_id","chain_id","residue_number","insertion_code","resname","aa","sasa","relative_sasa","neighbor_count_6a","has_ligand_contact","interchain_contact_count"]], pred.add_prefix("pred_")], axis=1)
    label_cols = [f"pred_{c}" for c in LABEL_COLUMNS]
    out["predicted_labels"] = out[label_cols].apply(lambda r: ";".join([c.replace("pred_label_","") for c,v in r.items() if int(v)==1]) or "none", axis=1)
    return out

def annotate(config_path, pdb_id, output):
    out = predict_labels(config_path, pdb_id)
    Path(output).parent.mkdir(parents=True, exist_ok=True)
    out.to_csv(output, index=False)
    print(f"[agent] Wrote {len(out):,} residue annotations to {output}")
    print(tabulate(out.head(20), headers="keys", tablefmt="github", showindex=False))

def explain(config_path, pdb_id, chain, residue_number):
    df = predict_labels(config_path, pdb_id)
    hit = df[(df["chain_id"].astype(str) == str(chain)) & (df["residue_number"].astype(int) == int(residue_number))]
    if hit.empty:
        print(f"No residue found for {pdb_id} chain {chain} residue {residue_number}")
        return
    row = hit.iloc[0]
    labels = [x for x in row["predicted_labels"].split(";") if x and x != "none"]
    print(f"# SideChainSense explanation: {pdb_id} chain {chain} residue {residue_number}\\n")
    print(f"Residue: {row['resname']} / {row['aa']}")
    print(f"SASA: {row['sasa']:.2f}")
    print(f"Relative SASA: {row['relative_sasa']:.3f}")
    print(f"Neighbor count within 6 Å: {int(row['neighbor_count_6a'])}")
    print(f"Ligand contact flag: {int(row['has_ligand_contact'])}")
    print(f"Interchain contact count: {int(row['interchain_contact_count'])}\\n")
    if not labels:
        print("Predicted side-chain labels: none")
    else:
        print("Predicted side-chain labels:")
        for label in labels:
            print(f"- {label}: {LABEL_EXPLANATIONS.get(label, 'structural side-chain annotation')}")

def main():
    parser = argparse.ArgumentParser()
    sub = parser.add_subparsers(dest="cmd")
    a = sub.add_parser("annotate")
    a.add_argument("--config", default="configs/default.yaml")
    a.add_argument("--pdb-id", required=True)
    a.add_argument("--output", default="results/example_annotations.csv")
    e = sub.add_parser("explain")
    e.add_argument("--config", default="configs/default.yaml")
    e.add_argument("--pdb-id", required=True)
    e.add_argument("--chain", required=True)
    e.add_argument("--residue", required=True, type=int)
    args = parser.parse_args()
    if args.cmd == "annotate":
        annotate(args.config, args.pdb_id, args.output)
    elif args.cmd == "explain":
        explain(args.config, args.pdb_id, args.chain, args.residue)
    else:
        parser.print_help()

if __name__ == "__main__":
    main()
