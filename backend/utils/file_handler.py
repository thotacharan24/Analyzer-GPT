import pandas as pd
import os
from typing import Dict, Any

UPLOAD_DIR = "uploads"

if not os.path.exists(UPLOAD_DIR):
    os.makedirs(UPLOAD_DIR)

def save_uploaded_file(file, filename: str) -> str:
    file_path = os.path.join(UPLOAD_DIR, filename)
    with open(file_path, "wb") as f:
        f.write(file)
    return file_path

def load_csv(file_path: str) -> pd.DataFrame:
    return pd.read_csv(file_path)

def get_metadata(df: pd.DataFrame) -> Dict[str, Any]:
    return {
        "columns": list(df.columns),
        "rows": len(df),
        "dtypes": df.dtypes.astype(str).to_dict(),
        "head": df.head().to_dict(orient="records")
    }

def get_summary(df: pd.DataFrame) -> Dict[str, Any]:
    return {
        "columns": list(df.columns),
        "missing": df.isnull().sum().to_dict(),
        "sample": df.head(5).to_dict(orient="records"),
        "rows": len(df),
        "dtypes": df.dtypes.astype(str).to_dict(),
    }