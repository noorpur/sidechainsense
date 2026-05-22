from __future__ import annotations
import argparse
from pathlib import Path
import numpy as np
import pandas as pd
from Bio.PDB import MMCIFParser, NeighborSearch, ShrakeRupley
from tqdm import tqdm
from .chemistry import aa1, residue_chemistry_features, SIDECHAIN_ATOMS, LABEL_COLUMNS
from .utils import load_config, standardize_pdb_id

METAL_ELEMENTS = {"ZN","FE","MG","MN","CA","CU","CO","NI","NA","K"}

def is_standard_residue(residue) -> bool:
    return residue.id[0] == " " and aa1(residue.resname) is not None

def residue_atoms(residue):
    return [a for a in residue.get_atoms() if a.element != "H"]

def sidechain_atoms(residue):
    wanted = set(SIDECHAIN_ATOMS.get(residue.resname, []))
    atoms = [a for a in residue.get_atoms() if a.name in wanted and a.element != "H"]
    if not atoms and "CA" in residue:
        atoms = [residue["CA"]]
    elif not atoms:
        atoms = residue_atoms(residue)
    return atoms

def centroid(atoms):
    return np.array([a.coord for a in atoms], dtype=float).mean(axis=0)

def collect_atoms(model):
    all_atoms, metal_atoms = [], []
    for chain in model:
        for residue in chain:
            for atom in residue.get_atoms():
                if atom.element == "H":
                    continue
                all_atoms.append(atom)
                if not is_standard_residue(residue):
                    element = (atom.element or "").upper()
                    name = atom.name.strip().upper()
                    if element in METAL_ELEMENTS or name in METAL_ELEMENTS:
                        metal_atoms.append(atom)
    return all_atoms, metal_atoms

def compute_sasa(structure):
    try:
        sr = ShrakeRupley(n_points=100)
        sr.compute(structure, level="R")
    except Exception:
        for r in structure.get_residues():
            r.sasa = np.nan

def count_neighbors(ns, center, radius, own_residue):
    nearby = ns.search(center, radius, level="R")
    return sum(1 for res in nearby if res is not own_residue and is_standard_residue(res))

def hetero_contact(ns, center, radius):
    nearby = ns.search(center, radius, level="R")
    return int(any(not is_standard_residue(res) for res in nearby))

def metal_contact(metal_atoms, center, radius):
    return int(any(np.linalg.norm(atom.coord - center) <= radius for atom in metal_atoms)) if metal_atoms else 0

def interface_contacts(model, chain_id, center, radius):
    count = 0
    for chain in model:
        if chain.id == chain_id:
            continue
        for residue in chain:
            if not is_standard_residue(residue):
                continue
            if any(np.linalg.norm(atom.coord - center) <= radius for atom in residue_atoms(residue)):
                count += 1
    return count

def derive_labels(row, cfg):
    fcfg = cfg["features"]
    buried = row["sasa"] < float(fcfg["buried_sasa_threshold"])
    exposed = row["sasa"] > float(fcfg["exposed_sasa_threshold"])
    dense = row["neighbor_count_6a"] >= int(fcfg["neighbor_dense_threshold"])
    interface = row["interchain_contact_count"] >= int(fcfg["interface_contact_threshold"])
    return {
        "label_buried_hydrophobe": int(row["is_hydrophobic"] and buried and dense),
        "label_exposed_charged": int(row["is_charged"] and exposed),
        "label_exposed_polar": int((row["is_polar_uncharged"] or row["is_hbond_capable"]) and exposed),
        "label_aromatic_candidate": int(row["is_aromatic"] and row["neighbor_count_6a"] >= 6),
        "label_disulfide_capable": int(row["aa"] == "C"),
        "label_sulfur_sidechain": int(row["is_sulfur"]),
        "label_backbone_special": int(row["is_special_backbone"]),
        "label_ligand_contact": int(row["has_ligand_contact"]),
        "label_interface_candidate": int(interface),
        "label_metal_binding_candidate": int(row["is_metal_binding_common"] and row["has_metal_contact"]),
        "label_flexible_surface": int(exposed and row["neighbor_count_6a"] <= 5 and row["is_special_backbone"]),
    }

def extract_structure_features(cif_path, cfg):
    cif_path = Path(cif_path)
    pdb_id = cif_path.stem.upper()
    parser = MMCIFParser(QUIET=True)
    structure = parser.get_structure(pdb_id, str(cif_path))
    compute_sasa(structure)
    model = next(structure.get_models())
    all_atoms, metal_atoms = collect_atoms(model)
    ns = NeighborSearch(all_atoms)
    rows = []
    for chain in model:
        for residue in chain:
            if not is_standard_residue(residue):
                continue
            aa = aa1(residue.resname)
            sc_atoms = sidechain_atoms(residue)
            center = centroid(sc_atoms)
            chem = residue_chemistry_features(aa)
            sasa = float(getattr(residue, "sasa", np.nan))
            row = {
                "pdb_id": pdb_id, "chain_id": chain.id, "residue_number": residue.id[1],
                "insertion_code": residue.id[2].strip(), "resname": residue.resname, "aa": aa,
                "sidechain_atom_count": len(sc_atoms), "centroid_x": float(center[0]), "centroid_y": float(center[1]),
                "centroid_z": float(center[2]), "sasa": sasa,
                "relative_sasa": sasa / chem["max_asa"] if chem["max_asa"] and not np.isnan(sasa) else np.nan,
                "neighbor_count_6a": count_neighbors(ns, center, float(cfg["features"]["neighbor_radius_angstrom"]), residue),
                "has_ligand_contact": hetero_contact(ns, center, float(cfg["features"]["ligand_contact_radius_angstrom"])),
                "has_metal_contact": metal_contact(metal_atoms, center, float(cfg["features"]["metal_contact_radius_angstrom"])),
                "interchain_contact_count": interface_contacts(model, chain.id, center, float(cfg["features"]["interface_radius_angstrom"])),
            }
            row.update(chem)
            row.update(derive_labels(row, cfg))
            rows.append(row)
    return pd.DataFrame(rows)

def build(config_path):
    cfg = load_config(config_path)
    frames = []
    for pdb_id in tqdm(cfg["dataset"]["pdb_ids"], desc="Extracting features"):
        cif = Path(cfg["paths"]["raw_dir"]) / f"{standardize_pdb_id(pdb_id)}.cif"
        if not cif.exists():
            raise FileNotFoundError(f"Missing {cif}. Run data step first.")
        frames.append(extract_structure_features(cif, cfg))
    df = pd.concat(frames, ignore_index=True)
    Path(cfg["paths"]["feature_table"]).parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(cfg["paths"]["feature_table"], index=False)
    print(f"[features] Wrote {len(df):,} residue rows to {cfg['paths']['feature_table']}")
    print(f"[features] Structures: {df['pdb_id'].nunique()}, labels: {len(LABEL_COLUMNS)}")

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--config", default="configs/default.yaml")
    args = parser.parse_args()
    build(args.config)

if __name__ == "__main__":
    main()
