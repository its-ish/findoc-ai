from pathlib import Path

import pymupdf 
import pandas as pd


def extract_pdf_text(path: str) -> str:
    with pymupdf.open(path) as pdf:
        return "\n".join(page.get_text() for page in pdf)


def extract_table(path: str) -> list[dict]:
    if Path(path).suffix.lower() == ".csv":
        df = pd.read_csv(path)
    else:
        df = pd.read_excel(path)
    return df.to_dict(orient="records")