# 02_build_dataset.py
import numpy as np
import pandas as pd

from config import (
    BASE_PATH, DATA_DIR, ESTADOS_EXCLUIR, ESTADOS_EXITO,
    ESTADOS_PERDIDO, METRICS_DIR, SCORING_DATE, SHEET_NAME,
)
from utils import (
    clean_columns, contains_any, first_existing,
    normalize_text, parse_date, to_numeric,
)


def build_dataset() -> pd.DataFrame:
    # ── Leer y limpiar ─────────────────────────────────────────────────────
    df = pd.read_excel(BASE_PATH, sheet_name=SHEET_NAME, engine="openpyxl")
    df = clean_columns(df)
    df["row_id"] = np.arange(1, len(df) + 1)

    scoring_date = pd.to_datetime(SCORING_DATE).date()

    # ── Etapa del negocio ──────────────────────────────────────────────────
    df["etapa_negocio_raw"] = first_existing(df, ["etapa_del_negocio"])
    df["etapa_negocio"]     = normalize_text(df["etapa_negocio_raw"])

    # ── Compania vigente normalizada ───────────────────────────────────────
    df["compania_vigente_raw"]  = first_existing(df, ["compania_vigente"])
    df["compania_vigente_norm"] = normalize_text(df["compania_vigente_raw"])

    # ── TARGET: cliente que YA tiene póliza ───────────────────────────────
    # ÉXITO = 1: etapa emitido/emitido con intermediario
    #            + compania_vigente no nula y no "sin póliza"
    tiene_poliza = (
        df["etapa_negocio"].isin(ESTADOS_EXITO)
        & df["compania_vigente_raw"].notna()
        & ~df["compania_vigente_norm"].str.contains(
            r"sin poliza|sin p.liza|^0$|^$|sin seguro|ninguna",
            regex=True, na=True
        )
    )

    # PERDIDO = 0: no compró
    sin_poliza = df["etapa_negocio"].isin(ESTADOS_PERDIDO)

    df["target_tiene_poliza"] = np.select(
        [tiene_poliza, sin_poliza],
        [1, 0],
        default=np.nan,
    )

    # ── Estado modelable ───────────────────────────────────────────────────
    df["estado_modelable"] = np.select(
        [
            df["target_tiene_poliza"].notna(),
            df["etapa_negocio"].isin(ESTADOS_EXCLUIR),
        ],
        ["modelable", "excluir_estado_operativo"],
        default="revisar_estado",
    )

    # ── Fechas ─────────────────────────────────────────────────────────────
    df["fecha_cotizacion_limpia"] = parse_date(first_existing(df, ["fecha_de_cotizacion"]))
    df["fecha_cierre_limpia"]     = parse_date(first_existing(df, ["fecha_de_cierre"]))
    df["fecha_creacion_limpia"]   = parse_date(first_existing(df, ["fecha_de_creacion"]))
    df["fecha_emitido_limpia"]    = parse_date(first_existing(df, ["date_entered_emitido_autos_nuevos"]))

    # ── Contacto ───────────────────────────────────────────────────────────
    df["telefono_raw"]   = first_existing(df, ["telefono"])
    df["correo_raw"]     = first_existing(df, ["correo"])
    df["telefono_limpio"] = (
        df["telefono_raw"].astype("string").str.replace(r"[^0-9]", "", regex=True)
    )
    df["telefono_valido"] = df["telefono_limpio"].str.len().fillna(0).ge(10)
    df["correo_valido"]   = (
        df["correo_raw"].astype("string")
        .str.contains(r"^[^@\s]+@[^@\s]+\.[^@\s]+$", regex=True, na=False)
    )

    # ── Identificadores ────────────────────────────────────────────────────
    df["documento"]      = first_existing(df, ["numero_de_identificacion", "numero_de_documento", "doc_tomador", "doc_asegurado"])
    df["placa_modelo"]   = first_existing(df, ["placa", "placa_2"])
    df["nombre_cliente"] = first_existing(df, ["nombre_del_contacto", "nombres"])

    # ── Historial de compañías ─────────────────────────────────────────────
    compania_cols = [c for c in df.columns if c.startswith("compania")]
    historial_companias = (
        df[compania_cols].astype("string").fillna("").agg(" | ".join, axis=1)
        if compania_cols
        else pd.Series("", index=df.index)
    )
    df["fue_cliente_allianz"] = contains_any(historial_companias, "allianz")

    # ── Compañía actual ────────────────────────────────────────────────────
    df["compania_actual"] = first_existing(
        df, ["compania_vigente", "compania_1", "cual", "otra_compania"]
    )
    compania_actual_norm = normalize_text(df["compania_actual"])

    df["esta_con_competencia"] = (
        df["compania_actual"].notna()
        & ~compania_actual_norm.str.contains(
            r"allianz|sin poliza|sin p.liza|^0$", regex=True, na=False
        )
    )
    df["esta_con_allianz"] = (
        df["compania_actual"].notna()
        & compania_actual_norm.str.contains(r"allianz", regex=True, na=False)
    )
    df["sin_poliza_identificada"] = (
        df["compania_actual"].isna()
        | compania_actual_norm.str.contains(
            r"sin poliza|sin p.liza|^0$", regex=True, na=False
        )
    )

    # ── Fin de vigencia competencia ────────────────────────────────────────
    df["fin_vigencia_competencia"] = parse_date(
        first_existing(df, ["fin_vigencia_1", "fin_vigencia_2", "fin_vigencia_3"])
    )

    # ── Valores económicos ─────────────────────────────────────────────────
    df["prima_allianz"] = to_numeric(
        first_existing(df, ["prima_neta", "prima_cotizada", "valor_total_prima", "valor_recibo", "valor"])
    )
    df["valor_vehiculo"] = to_numeric(
        first_existing(df, ["valor_actual", "valor_inicio_vigencia"])
    )
    valor_valido = df["valor_vehiculo"].gt(0).fillna(False)
    df["prima_relativa_vs_valor_vehiculo"] = np.where(
        valor_valido,
        df["prima_allianz"] / df["valor_vehiculo"],
        np.nan,
    )

    # ── Días desde eventos ─────────────────────────────────────────────────
    for src, dst in [
        ("fecha_cotizacion_limpia", "dias_desde_cotizacion"),
        ("fecha_cierre_limpia",     "dias_desde_cierre"),
    ]:
        date_series = pd.to_datetime(df[src], errors="coerce")
        df[dst] = (pd.to_datetime(scoring_date) - date_series).dt.days

    # ── Vencimiento competencia ────────────────────────────────────────────
    df["dias_para_vencimiento_competencia"] = (
        pd.to_datetime(df["fin_vigencia_competencia"], errors="coerce")
        - pd.to_datetime(scoring_date)
    ).dt.days

    df["vencimiento_en_30d"] = df["dias_para_vencimiento_competencia"].between(0, 30)
    df["vencimiento_en_60d"] = df["dias_para_vencimiento_competencia"].between(0, 60)
    df["vencimiento_en_90d"] = df["dias_para_vencimiento_competencia"].between(0, 90)

    # ── Cierre perdido ─────────────────────────────────────────────────────
    df["cierre_perdido"]         = df["etapa_negocio"].eq("cierre perdido")
    df["cierre_perdido_reciente"] = df["cierre_perdido"] & df["dias_desde_cierre"].le(180)

    # ── Tipo de oportunidad ────────────────────────────────────────────────
    df["tipo_oportunidad"] = np.select(
        [
            ~df["telefono_valido"],
            df["fue_cliente_allianz"] & df["esta_con_competencia"] & df["vencimiento_en_90d"],
            df["esta_con_allianz"],
            df["esta_con_competencia"] & df["vencimiento_en_90d"],
            df["fue_cliente_allianz"] & ~df["esta_con_competencia"],
            df["cierre_perdido"] & df["telefono_valido"],
            df["etapa_negocio"].isin(["lead", "posible cliente"]),
            df["sin_poliza_identificada"] & df["telefono_valido"],
        ],
        [
            "no_accionable",
            "winback_competencia",
            "cliente_activo_allianz",
            "vencimiento_competencia",
            "excliente_allianz",
            "cierre_perdido_recuperable",
            "cotizante_perdido",
            "sin_poliza_identificada",
        ],
        default="no_accionable",
    )

    return df


def main() -> None:
    df = build_dataset()

    # ── Guardar pickle ─────────────────────────────────────────────────────
    df.to_pickle(DATA_DIR / "python_02_base_modelo.pkl")
    print(f"✅ Dataset guardado: {len(df)} filas")

    # ── Métricas del target ────────────────────────────────────────────────
    with pd.ExcelWriter(METRICS_DIR / "python_02_target_oportunidades.xlsx", engine="openpyxl") as writer:
        # Distribución target
        df.groupby(
            ["estado_modelable", "etapa_negocio_raw", "compania_vigente_raw"],
            dropna=False
        ).size().reset_index(name="n").to_excel(
            writer, sheet_name="target_por_estado", index=False
        )

        # Distribución tipo oportunidad
        df["tipo_oportunidad"].value_counts(dropna=False).reset_index().to_excel(
            writer, sheet_name="oportunidades", index=False
        )

        # Resumen target
        modelable = df[df["estado_modelable"].eq("modelable")]
        pd.DataFrame({
            "total_modelable":  [len(modelable)],
            "con_poliza_1":     [int(modelable["target_tiene_poliza"].eq(1).sum())],
            "sin_poliza_0":     [int(modelable["target_tiene_poliza"].eq(0).sum())],
            "tasa_exito":       [round(float(modelable["target_tiene_poliza"].mean()), 4)],
        }).to_excel(writer, sheet_name="resumen_target", index=False)

    print(f"✅ Métricas guardadas en: {METRICS_DIR / 'python_02_target_oportunidades.xlsx'}")


if __name__ == "__main__":
    main()
