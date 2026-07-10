from pathlib import Path
import sys
import unicodedata

import numpy as np
import pandas as pd


DEFAULT_SOURCE = Path(r"C:\Users\furre\OneDrive\Documentos\datacanal\CLIENTESVIGENTES.xlsx")
APP_DIR = Path(__file__).resolve().parent
OUT_DIR = APP_DIR / "data" / "profile"
TARGET_INTERMEDIARY = "CLAVE DIRECTA"


def clean_name(value):
    text = unicodedata.normalize("NFKD", str(value))
    text = text.encode("ascii", "ignore").decode("ascii")
    return text.strip()


def clean_text(series):
    return series.astype("string").str.strip().replace("", pd.NA)


def classify_variable(series):
    non_null = series.dropna()
    dtype = str(series.dtype)
    unique_count = int(non_null.nunique(dropna=True))
    total = len(series)
    unique_ratio = unique_count / max(total, 1)

    if pd.api.types.is_datetime64_any_dtype(series):
        return "fecha"
    if pd.api.types.is_numeric_dtype(series):
        if unique_count <= 20:
            return "numerica_discreta"
        return "numerica_continua"
    if unique_count <= 2:
        return "binaria_texto"
    if unique_count <= 30:
        return "categorica"
    if unique_ratio > 0.85:
        return "identificador_o_texto_libre"
    return "texto_categorico_alta_cardinalidad"


def build_schema(df):
    rows = []
    for column in df.columns:
        series = df[column]
        non_null = series.dropna()
        examples = clean_text(non_null.head(5)).tolist() if len(non_null) else []
        rows.append(
            {
                "columna": column,
                "columna_ascii": clean_name(column),
                "dtype_python": str(series.dtype),
                "tipo_sugerido": classify_variable(series),
                "filas": len(series),
                "no_nulos": int(series.notna().sum()),
                "nulos": int(series.isna().sum()),
                "pct_nulos": float(series.isna().mean()),
                "valores_unicos": int(series.nunique(dropna=True)),
                "ejemplos": " | ".join(map(str, examples)),
            }
        )
    return pd.DataFrame(rows)


def categorical_profile(df, max_unique=30):
    tables = []
    for column in df.columns:
        values = clean_text(df[column])
        unique_count = int(values.nunique(dropna=True))
        if unique_count == 0 or unique_count > max_unique:
            continue

        counts = (
            values.fillna("Sin dato")
            .value_counts(dropna=False)
            .rename_axis("categoria")
            .reset_index(name="n")
        )
        counts["columna"] = column
        counts["pct"] = counts["n"] / counts["n"].sum()
        tables.append(counts[["columna", "categoria", "n", "pct"]])

    if not tables:
        return pd.DataFrame(columns=["columna", "categoria", "n", "pct"])
    return pd.concat(tables, ignore_index=True)


def numeric_profile(df):
    numeric_columns = df.select_dtypes(include=[np.number]).columns
    rows = []
    for column in numeric_columns:
        values = pd.to_numeric(df[column], errors="coerce")
        rows.append(
            {
                "columna": column,
                "n": int(values.notna().sum()),
                "media": values.mean(),
                "mediana": values.median(),
                "p25": values.quantile(0.25),
                "p75": values.quantile(0.75),
                "min": values.min(),
                "max": values.max(),
            }
        )
    return pd.DataFrame(rows)


def main():
    source = Path(sys.argv[1]) if len(sys.argv) > 1 else DEFAULT_SOURCE
    intermediary = sys.argv[2] if len(sys.argv) > 2 else TARGET_INTERMEDIARY

    df = pd.read_excel(source, sheet_name="Hoja1")
    OUT_DIR.mkdir(parents=True, exist_ok=True)

    schema = build_schema(df)
    schema.to_csv(OUT_DIR / "01_schema_todos.csv", index=False, encoding="utf-8")

    intermediary_values = (
        clean_text(df["INTERMEDIARIO"])
        .fillna("Sin dato")
        .value_counts(dropna=False)
        .rename_axis("intermediario")
        .reset_index(name="filas")
    )
    intermediary_values.to_csv(OUT_DIR / "02_intermediarios.csv", index=False, encoding="utf-8")

    filtered = df[clean_text(df["INTERMEDIARIO"]).str.upper().eq(intermediary.upper())].copy()
    build_schema(filtered).to_csv(OUT_DIR / "03_schema_intermediario.csv", index=False, encoding="utf-8")
    categorical_profile(filtered).to_csv(OUT_DIR / "04_categoricas_intermediario.csv", index=False, encoding="utf-8")
    numeric_profile(filtered).to_csv(OUT_DIR / "05_numericas_intermediario.csv", index=False, encoding="utf-8")

    summary = pd.DataFrame(
        [
            ("archivo", str(source)),
            ("hoja", "Hoja1"),
            ("filas_total", len(df)),
            ("columnas_total", len(df.columns)),
            ("intermediario_filtrado", intermediary),
            ("filas_intermediario", len(filtered)),
        ],
        columns=["campo", "valor"],
    )
    summary.to_csv(OUT_DIR / "00_resumen.csv", index=False, encoding="utf-8")

    print("Perfil listo en:", OUT_DIR)
    print(summary.to_string(index=False))


if __name__ == "__main__":
    main()
