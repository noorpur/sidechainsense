from __future__ import annotations
import argparse
from pathlib import Path
import requests
from tqdm import tqdm
from .utils import load_config, standardize_pdb_id

def download_structure(pdb_id: str, raw_dir: str, template: str) -> Path:
    pdb_id = standardize_pdb_id(pdb_id)
    out = Path(raw_dir) / f"{pdb_id}.cif"
    out.parent.mkdir(parents=True, exist_ok=True)
    if out.exists() and out.stat().st_size > 0:
        return out
    url = template.format(pdb_id=pdb_id)
    resp = requests.get(url, timeout=90)
    resp.raise_for_status()
    out.write_bytes(resp.content)
    return out

def download(config_path: str) -> None:
    cfg = load_config(config_path)
    for pdb_id in tqdm(cfg["dataset"]["pdb_ids"], desc="Downloading structures"):
        path = download_structure(pdb_id, cfg["paths"]["raw_dir"], cfg["dataset"]["download_url_template"])
        print(f"[data] {pdb_id} -> {path}")

def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--config", default="configs/default.yaml")
    args = parser.parse_args()
    download(args.config)

if __name__ == "__main__":
    main()
