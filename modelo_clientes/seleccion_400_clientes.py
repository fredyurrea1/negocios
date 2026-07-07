# seleccion_400_clientes.py
import numpy as np
import pandas as pd
from pathlib import Path

# ── Rutas ──────────────────────────────────────────────────────────────────
PKL_PATH    = Path(r"C:\Users\CE03225\proyectos\modelo_clientes\data\processed\python_02_base_modelo.pkl")
OUTPUT_PATH = Path(r"C:\Users\CE03225\proyectos\modelo_clientes\outputs\callcenter\seleccion_400_clientes.xlsx")

# ── Grupos de departamentos ────────────────────────────────────────────────
DEPTOS = {
    "bogota":        ["bogota", "bogotá", "cundinamarca"],
    "eje_cafetero":  ["caldas", "risaralda", "quindio", "quindío"],
    "costa_caribe":  ["atlantico", "atlántico", "bolivar", "bolívar",
                      "magdalena", "cesar", "cordoba", "córdoba",
                      "sucre", "la guajira", "san andres"],
    "santanderes":   ["santander", "norte de santander"],
    "cauca":         ["cauca", "valle del cauca"],
}

# Aplanar a set para filtrar
DEPTOS_VALIDOS = set()
for grupo, lista in DEPTOS.items():
    DEPTOS_VALIDOS.update(lista)


def asignar_grupo_depto(depto: pd.Series) -> pd.Series:
    depto_norm = (
        depto.astype("string")
        .str.strip().str.lower()
        .str.normalize("NFKD")
        .str.encode("ascii", errors="ignore")
        .str.decode("ascii")
    )
    condiciones = [
        depto_norm.isin(DEPTOS["bogota"]),
        depto_norm.isin(DEPTOS["eje_cafetero"]),
        depto_norm.isin(DEPTOS["costa_caribe"]),
        depto_norm.isin(DEPTOS["santanderes"]),
        depto_norm.isin(DEPTOS["cauca"]),
    ]
    etiquetas = ["bogota", "eje_cafetero", "costa_caribe", "santanderes", "cauca"]
    return pd.Series(
        np.select(condiciones, etiquetas, default="otro"),
        index=depto.index,
    )


def calcular_score(df: pd.DataFrame) -> pd.Series:
    """
    Score ponderado:
      - Días sin póliza (más días = más urgente)
      - Historial con Allianz (fue cliente = más propenso)
      - Validación (mismo doc = más confiable)
    """
    # Días desde última vigencia conocida
    scoring_date = pd.to_datetime("2026-03-31")

    # Fin de vigencia más reciente entre todas las compañías
    fin_cols = [c for c in df.columns if c.startswith("fin_vigencia_")]
    if fin_cols:
        fin_max = df[fin_cols].apply(pd.to_datetime, errors="coerce").max(axis=1)
    else:
        fin_max = pd.NaT

    dias_sin_poliza = (scoring_date - fin_max).dt.days.clip(lower=0).fillna(365)

    # Normalizar días (0 a 1, más días = score más alto, cap 730 días = 2 años)
    dias_norm = (dias_sin_poliza.clip(upper=730) / 730)

    # Historial Allianz
    allianz_bonus = df["fue_cliente_allianz"].fillna(False).astype(int) * 0.30

    # Validación: mismo documento propietario = confiable
    validacion_bonus = df["validacion_propietario"].astype(int) * 0.20

    # Credit score normalizado (si existe)
    if "credit_score" in df.columns:
        cs = pd.to_numeric(df["credit_score"], errors="coerce").fillna(0)
        cs_norm = (cs / cs.quantile(0.95).clip(lower=1)).clip(upper=1) * 0.15
    else:
        cs_norm = pd.Series(0, index=df.index)

    # Score final ponderado
    score = (
        dias_norm        * 0.35   # urgencia por días sin póliza
        + allianz_bonus           # historial Allianz
        + validacion_bonus        # confiabilidad del registro
        + cs_norm                 # capacidad de pago
    )
    return score.clip(0, 1)


def main() -> None:
    df = pd.read_pickle(PKL_PATH)

    print(f"Base total: {len(df):,} filas")

    # ── 1. Filtrar SIN póliza activa ───────────────────────────────────────
    sin_poliza = df[
        df["sin_poliza_identificada"].fillna(False)
        | df["etapa_negocio"].isin(["cierre perdido", "perdido",
                                    "no comprado", "no interesado",
                                    "perdido por competencia"])
    ].copy()
    print(f"Sin póliza activa: {len(sin_poliza):,}")

    # ── 2. Validación: mismo documento (propietario = tomador) ────────────
    num_id  = sin_poliza["numero_de_identificacion"].astype("string").str.strip()
    num_doc = sin_poliza["numero_de_documento"].astype("string").str.strip()
    sin_poliza["validacion_propietario"] = num_id == num_doc

    # Prioridad: True primero, luego sin verificar (NaN/vacío), excluir discrepancias
    sin_poliza["prioridad_validacion"] = np.select(
        [
            sin_poliza["validacion_propietario"],
            num_id.isna() | num_doc.isna() | num_id.eq("nan") | num_doc.eq("nan"),
        ],
        [1, 2],   # 1=validado, 2=sin verificar, 3=discrepancia
        default=3,
    )
    # Excluir discrepancias confirmadas
    sin_poliza = sin_poliza[sin_poliza["prioridad_validacion"].isin([1, 2])].copy()
    print(f"Tras filtro validación: {len(sin_poliza):,}")

    # ── 3. Filtro año del vehículo >= 2023 ────────────────────────────────
    if "modelo" in sin_poliza.columns:
        modelo_num = pd.to_numeric(sin_poliza["modelo"], errors="coerce")
        sin_poliza = sin_poliza[modelo_num.ge(2023)].copy()
        print(f"Tras filtro modelo >= 2023: {len(sin_poliza):,}")

    # ── 4. Filtro departamentos ────────────────────────────────────────────
    depto_col = next(
        (c for c in sin_poliza.columns if "departamento" in c or "depto" in c), None
    )
    if depto_col:
        sin_poliza["grupo_depto"] = asignar_grupo_depto(sin_poliza[depto_col])
        sin_poliza = sin_poliza[sin_poliza["grupo_depto"] != "otro"].copy()
        print(f"Tras filtro departamentos: {len(sin_poliza):,}")
    else:
        sin_poliza["grupo_depto"] = "sin_info"
        print("⚠️  No se encontró columna de departamento")

    # ── 5. Calcular score ──────────────────────────────────────────────────
    sin_poliza["score_propension"] = calcular_score(sin_poliza)

    # ── 6. Segmentar en 3 grupos (~133 cada uno) ───────────────────────────
    N_TOTAL   = 400
    N_GRUPO   = N_TOTAL // 3          # 133
    N_EXTRA   = N_TOTAL - N_GRUPO * 3 # 1 extra al primer grupo

    # Ordenar por validación primero, luego score
    sin_poliza = sin_poliza.sort_values(
        ["prioridad_validacion", "score_propension"],
        ascending=[True, False],
    )

    # Grupo A: Sin historial Allianz
    grupo_a = (
        sin_poliza[~sin_poliza["fue_cliente_allianz"].fillna(False)]
        .head(N_GRUPO + N_EXTRA)
        .copy()
    )
    grupo_a["segmento"] = "sin_historial_allianz"

    # Grupo B: Con historial Allianz, modelo >= 2023
    grupo_b = (
        sin_poliza[sin_poliza["fue_cliente_allianz"].fillna(False)]
        .head(N_GRUPO)
        .copy()
    )
    grupo_b["segmento"] = "con_historial_allianz"

    # Grupo C: Con historial Allianz, todos los modelos (sin filtro año)
    df_todos_modelos = pd.read_pickle(PKL_PATH)
    df_todos_modelos["validacion_propietario"] = (
        df_todos_modelos["numero_de_identificacion"].astype("string").str.strip()
        == df_todos_modelos["numero_de_documento"].astype("string").str.strip()
    )
    df_todos_modelos["score_propension"] = calcular_score(df_todos_modelos)

    depto_col2 = next(
        (c for c in df_todos_modelos.columns if "departamento" in c or "depto" in c), None
    )
    if depto_col2:
        df_todos_modelos["grupo_depto"] = asignar_grupo_depto(df_todos_modelos[depto_col2])
        df_todos_modelos = df_todos_modelos[df_todos_modelos["grupo_depto"] != "otro"]

    grupo_c = (
        df_todos_modelos[
            df_todos_modelos["fue_cliente_allianz"].fillna(False)
            & (
                df_todos_modelos["sin_poliza_identificada"].fillna(False)
                | df_todos_modelos["etapa_negocio"].isin([
                    "cierre perdido", "perdido", "no comprado",
                    "no interesado", "perdido por competencia",
                ])
            )
        ]
        .sort_values("score_propension", ascending=False)
        .head(N_GRUPO)
        .copy()
    )
    grupo_c["segmento"] = "allianz_todos_modelos"

    # ── 7. Consolidar y deduplicar ─────────────────────────────────────────
    seleccion = (
        pd.concat([grupo_a, grupo_b, grupo_c], ignore_index=True)
        .drop_duplicates(subset=["documento"], keep="first")
        .head(N_TOTAL)
    )

    # ── 8. Columnas de salida ──────────────────────────────────────────────
    output_cols = [
        "segmento",
        "documento",
        "nombre_cliente",
        "telefono_raw",
        "correo_raw",
        "placa_modelo",
        "grupo_depto",
        "etapa_negocio_raw",
        "compania_actual",
        "fue_cliente_allianz",
        "validacion_propietario",
        "prioridad_validacion",
        "score_propension",
        "modelo",
        "marca",
        "clase",
    ]
    output_cols = [c for c in output_cols if c in seleccion.columns]

    salida = seleccion[output_cols].copy()
    salida["prioridad_validacion"] = salida["prioridad_validacion"].map(
        {1: "validado", 2: "sin_verificar"}
    )

    # ── 9. Guardar ─────────────────────────────────────────────────────────
    with pd.ExcelWriter(OUTPUT_PATH, engine="openpyxl") as writer:
        salida.to_excel(writer, sheet_name="seleccion_400", index=False)

        # Resumen por segmento
        resumen = (
            salida.groupby("segmento")
            .agg(
                n=("documento", "count"),
                score_promedio=("score_propension", "mean"),
                validados=("prioridad_validacion", lambda x: (x == "validado").sum()),
            )
            .reset_index()
        )
        resumen.to_excel(writer, sheet_name="resumen_segmentos", index=False)

        # Resumen por departamento
        if "grupo_depto" in salida.columns:
            salida.groupby(["segmento", "grupo_depto"]).size().reset_index(name="n").to_excel(
                writer, sheet_name="resumen_deptos", index=False
            )

    print(f"\n✅ Selección guardada: {len(salida):,} clientes")
    print(f"📁 {OUTPUT_PATH}")
    print("\n=== Resumen por segmento ===")
    print(resumen.to_string(index=False))


if __name__ == "__main__":
    main()



#%%
import joblib
import pandas as pd

# Cargar el modelo
modelo = joblib.load(r"C:\Users\CE03225\proyectos\modelo_clientes\outputs\model_metrics\python_champion_model.joblib")

# Ver las features usadas
features = modelo["features"]
print(f"Total variables usadas: {len(features)}")
print("\nLista de variables:")
for i, f in enumerate(features, 1):
    print(f"  {i:>3}. {f}")
# %%
