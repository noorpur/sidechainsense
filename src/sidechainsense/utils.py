from __future__ import annotations
from pathlib import Path
import random
import numpy as np
import yaml

def load_config(path: str | Path) -> dict:
    with open(path, "r", encoding="utf-8") as f:
        return yaml.safe_load(f)

def set_seed(seed: int) -> None:
    random.seed(seed)
    np.random.seed(seed)

def standardize_pdb_id(pdb_id: str) -> str:
    return pdb_id.strip().upper()
