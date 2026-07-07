# 01_perfil_base.py
import pandas as pd

from config import BASE_PATH, METRICS_DIR, SHEET_NAME
from utils import clean_columns


def main() -> None:
    # ── Leer base ──────────────────────────────────────────────────────────
    df = pd.read_excel(BASE_PATH, sheet_name=SHEET_NAME, engine="openpyxl")
    df = clean_columns(df)

    print(f"Dimensiones: {df.shape[0]} filas x {df.shape[1]} columnas")

    # ── Verificar duplicadas (informativo) ────────────────────────────────
    dups = [c for c in df.columns if df.columns.tolist().count(c) > 1]
    if dups:
        print(f"⚠️  Columnas duplicadas detectadas: {dups}")

    # ── Perfil por columna ─────────────────────────────────────────────────
    profile_rows = []
    for col in df.columns:
        serie = df[col]  # siempre Serie gracias a clean_columns
        profile_rows.append(
            {
                "columna":   col,
                "tipo":      str(serie.dtype),
                "no_nulos":  int(serie.notna().sum()),
                "nulos":     int(serie.isna().sum()),
                "pct_nulos": round(float(serie.isna().mean()) * 100, 2),
                "unicos":    int(serie.nunique(dropna=True)),
                "ejemplo":   serie.dropna().iloc[0] if serie.notna().any() else "N/A",
            }
        )

    # ── Distribución etapa del negocio ────────────────────────────────────
    etapa_col = "etapa_del_negocio"
    estados = (
        df[etapa_col]
        .value_counts(dropna=False)
        .reset_index()
        .rename(columns={"index": "etapa", etapa_col: "n"})
        if etapa_col in df.columns
        else pd.DataFrame()
    )

    # ── Distribución compania_vigente ─────────────────────────────────────
    comp_col = "compania_vigente"
    companias = (
        df[comp_col]
        .value_counts(dropna=False)
        .reset_index()
        .rename(columns={"index": "compania", comp_col: "n"})
        if comp_col in df.columns
        else pd.DataFrame()
    )

    # ── Guardar Excel ──────────────────────────────────────────────────────
    with pd.ExcelWriter(
        METRICS_DIR / "python_01_perfil_base.xlsx", engine="openpyxl"
    ) as writer:
        pd.DataFrame({
            "filas":    [len(df)],
            "columnas": [df.shape[1]],
        }).to_excel(writer, sheet_name="dimensiones", index=False)

        pd.DataFrame(profile_rows).sort_values("columna").to_excel(
            writer, sheet_name="perfil_columnas", index=False
        )
        estados.to_excel(writer, sheet_name="estados_negocio", index=False)
        companias.to_excel(writer, sheet_name="companias_vigentes", index=False)

    print(f"✅ Perfil guardado en: {METRICS_DIR / 'python_01_perfil_base.xlsx'}")


if __name__ == "__main__":
    main()
