from sidechainsense.chemistry import aa1, residue_chemistry_features

def test_aa_conversion():
    assert aa1("LYS") == "K"
    assert aa1("XXX") is None

def test_charged_feature():
    feats = residue_chemistry_features("D")
    assert feats["is_negative"] == 1
    assert feats["is_charged"] == 1
