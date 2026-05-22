from __future__ import annotations

AA3_TO_1 = {
    "ALA": "A", "ARG": "R", "ASN": "N", "ASP": "D", "CYS": "C",
    "GLN": "Q", "GLU": "E", "GLY": "G", "HIS": "H", "ILE": "I",
    "LEU": "L", "LYS": "K", "MET": "M", "PHE": "F", "PRO": "P",
    "SER": "S", "THR": "T", "TRP": "W", "TYR": "Y", "VAL": "V",
}
HYDROPHOBIC = set("AILMFWVYP")
AROMATIC = set("FWYH")
POSITIVE = set("KRH")
NEGATIVE = set("DE")
POLAR_UNCHARGED = set("STNQCY")
SULFUR = set("CM")
SPECIAL_BACKBONE = set("GP")
METAL_BINDING_COMMON = set("CDEH")
HBOND_DONOR_ACCEPTOR = set("RKNQHDESTYCW")
KYTE_DOOLITTLE = {"I":4.5,"V":4.2,"L":3.8,"F":2.8,"C":2.5,"M":1.9,"A":1.8,"G":-0.4,"T":-0.7,"S":-0.8,"W":-0.9,"Y":-1.3,"P":-1.6,"H":-3.2,"E":-3.5,"Q":-3.5,"D":-3.5,"N":-3.5,"K":-3.9,"R":-4.5}
MAX_ASA = {"A":121,"R":265,"N":187,"D":187,"C":148,"Q":214,"E":214,"G":97,"H":216,"I":195,"L":191,"K":230,"M":203,"F":228,"P":154,"S":143,"T":163,"W":264,"Y":255,"V":165}
SIDECHAIN_ATOMS = {
    "ALA":["CB"], "ARG":["CB","CG","CD","NE","CZ","NH1","NH2"], "ASN":["CB","CG","OD1","ND2"], "ASP":["CB","CG","OD1","OD2"],
    "CYS":["CB","SG"], "GLN":["CB","CG","CD","OE1","NE2"], "GLU":["CB","CG","CD","OE1","OE2"], "GLY":[],
    "HIS":["CB","CG","ND1","CD2","CE1","NE2"], "ILE":["CB","CG1","CG2","CD1"], "LEU":["CB","CG","CD1","CD2"], "LYS":["CB","CG","CD","CE","NZ"],
    "MET":["CB","CG","SD","CE"], "PHE":["CB","CG","CD1","CD2","CE1","CE2","CZ"], "PRO":["CB","CG","CD"], "SER":["CB","OG"],
    "THR":["CB","OG1","CG2"], "TRP":["CB","CG","CD1","CD2","NE1","CE2","CE3","CZ2","CZ3","CH2"], "TYR":["CB","CG","CD1","CD2","CE1","CE2","CZ","OH"], "VAL":["CB","CG1","CG2"],
}
LABEL_COLUMNS = [
    "label_buried_hydrophobe","label_exposed_charged","label_exposed_polar","label_aromatic_candidate",
    "label_disulfide_capable","label_sulfur_sidechain","label_backbone_special","label_ligand_contact",
    "label_interface_candidate","label_metal_binding_candidate","label_flexible_surface"
]
def aa1(resname: str) -> str | None:
    return AA3_TO_1.get(str(resname).upper())
def residue_chemistry_features(aa: str) -> dict:
    return {
        "is_hydrophobic": int(aa in HYDROPHOBIC), "is_aromatic": int(aa in AROMATIC),
        "is_positive": int(aa in POSITIVE), "is_negative": int(aa in NEGATIVE),
        "is_charged": int(aa in POSITIVE or aa in NEGATIVE), "is_polar_uncharged": int(aa in POLAR_UNCHARGED),
        "is_sulfur": int(aa in SULFUR), "is_special_backbone": int(aa in SPECIAL_BACKBONE),
        "is_metal_binding_common": int(aa in METAL_BINDING_COMMON), "is_hbond_capable": int(aa in HBOND_DONOR_ACCEPTOR),
        "hydropathy": KYTE_DOOLITTLE.get(aa, 0.0), "max_asa": MAX_ASA.get(aa, 180.0)
    }
