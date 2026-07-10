import sys
import unicodedata
from pathlib import Path

import numpy as np
import pandas as pd


APP_DIR = Path(__file__).resolve().parent
DATA_DIR = APP_DIR / "data"
DEFAULT_SOURCE = Path(r"C:\Users\furre\OneDrive\Documentos\datacanal\CLIENTESVIGENTES.xlsx")
TARGET_INTERMEDIARY = "CLAVE DIRECTA"


def clean_text(series):
    return series.astype("string").str.strip().replace("", pd.NA)


def ascii_text(value):
    if pd.isna(value):
        return value
    text = unicodedata.normalize("NFKD", str(value))
    return text.encode("ascii", "ignore").decode("ascii")


def ascii_frame(df):
    out = df.copy()
    for column in out.select_dtypes(include=["object", "string"]).columns:
        out[column] = out[column].map(ascii_text)
    return out


def safe_numeric(series):
    return pd.to_numeric(series, errors="coerce")


def find_column(df, starts_with):
    normalized = starts_with.lower()
    matches = [col for col in df.columns if str(col).lower().startswith(normalized)]
    if not matches:
        raise KeyError(f"No se encontro columna que empiece por: {starts_with}")
    return matches[0]


def save_csv(df, name):
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    ascii_frame(df).to_csv(DATA_DIR / name, index=False, encoding="utf-8")


def top_table(df, column, name, top_n=12):
    values = clean_text(df[column]).fillna("Sin dato")
    out = (
        values.value_counts(dropna=False)
        .rename_axis("categoria")
        .reset_index(name="clientes")
        .head(top_n)
    )
    out["participacion"] = out["clientes"] / max(out["clientes"].sum(), 1)
    save_csv(out, name)


def make_histogram(df, column, bins, labels, name):
    values = safe_numeric(df[column])
    bucket = pd.cut(values, bins=bins, labels=labels, right=False, include_lowest=True)
    out = (
        bucket.astype("string")
        .fillna("Sin dato")
        .value_counts(sort=False)
        .rename_axis("rango")
        .reset_index(name="clientes")
    )
    out["participacion"] = out["clientes"] / max(out["clientes"].sum(), 1)
    save_csv(out, name)


def main():
    source = Path(sys.argv[1]) if len(sys.argv) > 1 else DEFAULT_SOURCE
    df = pd.read_excel(source, sheet_name="Hoja1")
    intermediary = clean_text(df["INTERMEDIARIO"]).str.upper()
    clients = df[intermediary.eq(TARGET_INTERMEDIARY)].copy()

    age_col = "Edad"
    tenure_col = find_column(clients, "Antig")
    value_col = "Valor_de_Cliente"
    policy_density_col = "Dens_POL"
    lob_density_col = "Dens_LOB"

    unique_clients = clients["NUMID"].nunique(dropna=True)
    unique_policies = clients["POLIZA"].nunique(dropna=True)
    cross_ready = clean_text(clients["Mix"]).fillna("Sin dato").ne("Autos").sum()
    digital_rows = clean_text(clients["Canal"]).eq("CanalDigital").sum()

    numeric_summary = {
        "edad_promedio": safe_numeric(clients[age_col]).mean(),
        "edad_mediana": safe_numeric(clients[age_col]).median(),
        "antiguedad_promedio": safe_numeric(clients[tenure_col]).mean(),
        "antiguedad_mediana": safe_numeric(clients[tenure_col]).median(),
        "valor_cliente_promedio": safe_numeric(clients[value_col]).mean(),
        "valor_cliente_mediana": safe_numeric(clients[value_col]).median(),
        "densidad_polizas_promedio": safe_numeric(clients[policy_density_col]).mean(),
        "densidad_lob_promedio": safe_numeric(clients[lob_density_col]).mean(),
    }

    kpis = pd.DataFrame(
        [
            ("Clientes vigentes", unique_clients, "Personas o empresas unicas"),
            ("Polizas vigentes", unique_policies, "Polizas asociadas a la cartera"),
            ("Filas fuente", len(clients), "Registros del intermediario"),
            ("Edad promedio", numeric_summary["edad_promedio"], "Clientes con edad disponible"),
            ("Antiguedad promedio", numeric_summary["antiguedad_promedio"], "Anios de relacion"),
            ("Valor cliente promedio", numeric_summary["valor_cliente_promedio"], "Score de valor"),
            ("Clientes no solo Autos", cross_ready, "Mix diferente a solo Autos"),
            ("Registros CanalDigital", digital_rows, "Filas con canal informado"),
        ],
        columns=["metrica", "valor", "nota"],
    )
    save_csv(kpis, "kpis.csv")

    numeric = pd.DataFrame(
        [
            ("Edad", numeric_summary["edad_promedio"], numeric_summary["edad_mediana"]),
            (
                "Antiguedad",
                numeric_summary["antiguedad_promedio"],
                numeric_summary["antiguedad_mediana"],
            ),
            (
                "Valor de cliente",
                numeric_summary["valor_cliente_promedio"],
                numeric_summary["valor_cliente_mediana"],
            ),
            ("Densidad polizas", numeric_summary["densidad_polizas_promedio"], np.nan),
            ("Densidad LOB", numeric_summary["densidad_lob_promedio"], np.nan),
        ],
        columns=["indicador", "promedio", "mediana"],
    )
    save_csv(numeric, "numeric_summary.csv")

    for column, filename in [
        ("PRODUCTO", "productos.csv"),
        ("SEGMENTO_VC", "segmentos_valor.csv"),
        ("Generacion", "generaciones.csv"),
        ("Nivel_Antig", "niveles_antiguedad.csv"),
        ("NVRIESGO", "nivel_riesgo.csv"),
        ("POBLACION", "ciudades.csv"),
        ("SEXO", "sexo.csv"),
        ("SITULABORAL", "situacion_laboral.csv"),
        ("Marca", "marcas.csv"),
        ("Clase", "clases_vehiculo.csv"),
        ("Mix", "mix.csv"),
        ("Cross", "cross.csv"),
    ]:
        top_table(clients, column, filename)

    make_histogram(
        clients,
        age_col,
        bins=[0, 25, 35, 45, 55, 65, 120],
        labels=["<25", "25-34", "35-44", "45-54", "55-64", "65+"],
        name="edad_hist.csv",
    )
    make_histogram(
        clients,
        tenure_col,
        bins=[0, 1, 3, 6, 10, 100],
        labels=["<1", "1-2", "3-5", "6-9", "10+"],
        name="antiguedad_hist.csv",
    )

    metadata = pd.DataFrame(
        [
            ("fuente", str(source)),
            ("intermediario", TARGET_INTERMEDIARY),
            ("fecha_min_efecto", str(clients["FEFECTO"].min())),
            ("fecha_max_efecto", str(clients["FEFECTO"].max())),
            ("fecha_min_anulacion", str(clients["FANUL"].min())),
            ("fecha_max_anulacion", str(clients["FANUL"].max())),
            ("filas_filtradas", str(len(clients))),
        ],
        columns=["campo", "valor"],
    )
    save_csv(metadata, "metadata.csv")

    print(f"Datos preparados para {TARGET_INTERMEDIARY}: {len(clients):,} filas")


if __name__ == "__main__":
    main()
