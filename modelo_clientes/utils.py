# utils.py
import re
import unicodedata
from typing import List

import numpy as np
import pandas as pd


def clean_columns(df: pd.DataFrame) -> pd.DataFrame:
    """Normaliza nombres de columnas: minúsculas, sin tildes, espacios → _"""
    def _clean(col: str) -> str:
        col = col.strip().lower()
        col = unicodedata.normalize("NFKD", col)
        col = col.encode("ascii", "ignore").decode("ascii")
        col = re.sub(r"[^a-z0-9]+", "_", col)
        col = col.strip("_")
        return col

    df = df.copy()
    df.columns = [_clean(c) for c in df.columns]

    # ── Renombrar columnas duplicadas agregando sufijo _2, _3, etc. ───────
    seen = {}
    new_cols = []
    for col in df.columns:
        if col in seen:
            seen[col] += 1
            new_cols.append(f"{col}_{seen[col]}")
        else:
            seen[col] = 1
            new_cols.append(col)
    df.columns = new_cols

    return df


def normalize_text(series: pd.Series) -> pd.Series:
    """Normaliza texto: minúsculas, sin tildes, sin espacios extra."""
    return (
        series.astype("string")
        .str.strip()
        .str.lower()
        .str.normalize("NFKD")
        .str.encode("ascii", errors="ignore")
        .str.decode("ascii")
        .str.replace(r"\s+", " ", regex=True)
        .str.strip()
    )


def first_existing(df: pd.DataFrame, cols: List[str]) -> pd.Series:
    """Devuelve la primera columna no nula de la lista dada."""
    existing = [c for c in cols if c in df.columns]
    if not existing:
        return pd.Series(np.nan, index=df.index)
    result = df[existing[0]].copy()
    for col in existing[1:]:
        result = result.combine_first(df[col])
    return result


def parse_date(series: pd.Series) -> pd.Series:
    """Parsea fechas con múltiples formatos, devuelve datetime."""
    return pd.to_datetime(series, errors="coerce", dayfirst=True)


def to_numeric(series: pd.Series) -> pd.Series:
    """Convierte a numérico limpiando símbolos de moneda y separadores."""
    cleaned = (
        series.astype("string")
        .str.replace(r"[$,\.\s]", "", regex=True)
        .str.replace(r"[^\d\-]", "", regex=True)
    )
    return pd.to_numeric(cleaned, errors="coerce")


def contains_any(series: pd.Series, pattern: str) -> pd.Series:
    """Devuelve booleano si la serie contiene el patrón (regex)."""
    return series.astype("string").str.contains(pattern, case=False, regex=True, na=False)
