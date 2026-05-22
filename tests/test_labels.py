from sidechainsense.features import derive_labels

def test_buried_hydrophobe_rule():
    row = {
        "sasa": 10.0, "is_hydrophobic": 1, "neighbor_count_6a": 20,
        "is_charged": 0, "is_polar_uncharged": 0, "is_hbond_capable": 0,
        "is_aromatic": 0, "aa": "L", "is_sulfur": 0, "is_special_backbone": 0,
        "has_ligand_contact": 0, "interchain_contact_count": 0,
        "is_metal_binding_common": 0, "has_metal_contact": 0,
    }
    cfg = {"features": {"buried_sasa_threshold": 35.0, "exposed_sasa_threshold": 85.0, "neighbor_dense_threshold": 14, "interface_contact_threshold": 3}}
    labels = derive_labels(row, cfg)
    assert labels["label_buried_hydrophobe"] == 1
