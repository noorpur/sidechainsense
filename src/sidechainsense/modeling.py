from __future__ import annotations
import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.ensemble import RandomForestClassifier
from sklearn.impute import SimpleImputer
from sklearn.multioutput import MultiOutputClassifier
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler
from sklearn.metrics import f1_score, accuracy_score, precision_score, recall_score
from .chemistry import LABEL_COLUMNS

ID_COLUMNS = ["pdb_id","chain_id","residue_number","insertion_code","resname","aa"]
CAT_COLUMNS = ["aa","resname"]

def build_xy(df):
    y = df[LABEL_COLUMNS].astype(int)
    X = df.drop(columns=LABEL_COLUMNS)
    numeric_cols = [c for c in X.columns if c not in ID_COLUMNS and c not in CAT_COLUMNS and pd.api.types.is_numeric_dtype(X[c])]
    categorical_cols = [c for c in CAT_COLUMNS if c in X.columns]
    return X, y, numeric_cols, categorical_cols

def make_model(seed, n_estimators=300, max_depth=None, min_samples_leaf=2):
    return RandomForestClassifier(
        n_estimators=int(n_estimators),
        max_depth=max_depth,
        min_samples_leaf=int(min_samples_leaf),
        random_state=int(seed),
        class_weight="balanced_subsample",
        n_jobs=-1,
    )

def make_pipeline(numeric_cols, categorical_cols, base):
    preprocess = ColumnTransformer([
        ("num", Pipeline([("imputer", SimpleImputer(strategy="median")), ("scaler", StandardScaler())]), numeric_cols),
        ("cat", OneHotEncoder(handle_unknown="ignore"), categorical_cols),
    ])
    return Pipeline([("preprocess", preprocess), ("clf", MultiOutputClassifier(base, n_jobs=-1))])

def evaluate_predictions(y_test, pred):
    rows = []
    for label in LABEL_COLUMNS:
        rows.append({
            "label": label,
            "support": int(y_test[label].sum()),
            "accuracy": accuracy_score(y_test[label], pred[label]),
            "precision": precision_score(y_test[label], pred[label], zero_division=0),
            "recall": recall_score(y_test[label], pred[label], zero_division=0),
            "f1": f1_score(y_test[label], pred[label], zero_division=0),
        })
    per_label = pd.DataFrame(rows)
    summary = {
        "micro_f1": f1_score(y_test, pred, average="micro", zero_division=0),
        "macro_f1": f1_score(y_test, pred, average="macro", zero_division=0),
        "mean_label_accuracy": per_label["accuracy"].mean(),
    }
    return summary, per_label
