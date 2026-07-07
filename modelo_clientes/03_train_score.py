# 03_train_score.py
import json

import joblib
import numpy as np
import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.ensemble import RandomForestClassifier
from sklearn.impute import SimpleImputer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import (
    average_precision_score, precision_score,
    recall_score, roc_auc_score,
)
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler

from config import CALLCENTER_DIR, DATA_DIR, METRICS_DIR, SCORING_DATE, VARS_FUGA

# ── Columnas de identificación (no features) ──────────────────────────────
ID_COLS = {
    "row_id", "documento", "nombre_cliente",
    "telefono_raw", "correo_raw", "placa_modelo",
    "etapa_negocio_raw", "compania_vigente_raw", "compania_vigente_norm",
    "fecha_cotizacion_limpia", "fecha_cierre_limpia",
    "fecha_emitido_limpia", "fecha_creacion_limpia",
}


# ── Helpers ────────────────────────────────────────────────────────────────
def make_ohe() -> OneHotEncoder:
    try:
        return OneHotEncoder(handle_unknown="ignore", min_frequency=25, sparse_output=True)
    except TypeError:
        return OneHotEncoder(handle_unknown="ignore", sparse=True)


def temporal_split(
    df: pd.DataFrame,
) -> tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    df = df.copy()
    df["fecha_modelo"] = pd.to_datetime(
        df["fecha_cotizacion_limpia"]
        .fillna(df["fecha_cierre_limpia"])
        .fillna(df["fecha_creacion_limpia"]),
        errors="coerce",
    )
    train = df[(df["fecha_modelo"] >= "2025-01-01") & (df["fecha_modelo"] <= "2025-11-30")]
    valid = df[(df["fecha_modelo"] >= "2025-12-01") & (df["fecha_modelo"] <= "2026-01-31")]
    test  = df[(df["fecha_modelo"] >= "2026-02-01") & (df["fecha_modelo"] <= "2026-02-28")]
    return train, valid, test


def select_features(df: pd.DataFrame) -> list[str]:
    excluded = set(ID_COLS) | set(VARS_FUGA) | {
        "target_tiene_poliza",
        "estado_modelable",
        "etapa_negocio",
        "tipo_oportunidad",
        "cierre_perdido",
        "cierre_perdido_reciente",
        "fecha_modelo",
        # identificadores personales
        "placa", "placa_2",
        "nombre_del_negocio", "propietario_del_negocio",
        "correo", "telefono", "telefono_limpio",
        "nombre_del_contacto", "nombre_cliente", "nombres",
        "numero_de_identificacion", "numero_de_documento",
        "doc_tomador", "doc_asegurado",
        "numero_de_cotizacion", "url_de_la_cotizacion",
        "guia", "codigo", "nro_operacion",
        "valor_recibo", "valor", "valor_actual", "valor_inicio_vigencia",
        "ultima_actividad", "ultima_modificacion", "ultimo_contacto",
        "duracion_real_hh_mm_ss", "rango_de_tiempo",
        "numero_de_actividades_de_ventas", "numero_de_veces_contactado",
        "estado", "lit_operativa",
        # compañías (evitar fuga)
        "compania_actual", "compania_vigente",
        "compania_1", "compania_2", "compania_3", "compania_4",
        "compania_5", "compania_6", "compania_7", "compania_8",
        "fue_cliente_allianz", "esta_con_competencia", "esta_con_allianz",
    }

    raw_time_patterns = (
        "fecha_", "date_", "inicio_vigencia", "fin_vigencia",
        "time_", "tiempo_", "cumulative_", "latest_",
    )
    allowed_time_features = {
        "dias_desde_cotizacion",
        "dias_desde_cierre",
        "dias_para_vencimiento_competencia",
        "vencimiento_en_30d",
        "vencimiento_en_60d",
        "vencimiento_en_90d",
    }
    leakage_patterns = (
        "emitido", "cierre_perdido", "perdido", "motivos_perdidos",
        "etapa", "poliza", "recaudo", "recaudado",
        "pre_emision", "documentos", "inspeccion",
        "lead_a_cierre", "promedio_cierre", "promedio_venta",
        "contactado", "actividad", "modificacion", "modificación",
        "duracion", "url", "documento", "identificacion",
        "telefono", "correo", "nombre", "placa",
        "compania", "aseguradora",
    )

    features = []
    for col in df.columns:
        if col in excluded:
            continue
        if any(p in col for p in leakage_patterns):
            continue
        if any(p in col for p in raw_time_patterns) and col not in allowed_time_features:
            continue
        features.append(col)
    return features


def model_frame(df: pd.DataFrame, features: list[str]) -> pd.DataFrame:
    x = df.loc[:, features].copy()
    return x.astype(object).where(pd.notna(x), np.nan)


def build_preprocessor(train: pd.DataFrame, features: list[str]) -> ColumnTransformer:
    numeric_features     = [c for c in features if pd.api.types.is_numeric_dtype(train[c])]
    categorical_features = [c for c in features if c not in numeric_features]

    numeric_pipe = Pipeline(steps=[
        ("imputer", SimpleImputer(strategy="median")),
        ("scaler",  StandardScaler(with_mean=False)),
    ])
    categorical_pipe = Pipeline(steps=[
        ("imputer", SimpleImputer(strategy="most_frequent")),
        ("ohe",     make_ohe()),
    ])

    return ColumnTransformer(
        transformers=[
            ("num", numeric_pipe,     numeric_features),
            ("cat", categorical_pipe, categorical_features),
        ],
        remainder="drop",
    )


def lift_table(y_true: pd.Series, score: np.ndarray, n_deciles: int = 10) -> pd.DataFrame:
    out = pd.DataFrame({"y": y_true.astype(int), "score": score})
    out["decil"] = (
        pd.qcut(out["score"].rank(method="first", ascending=False), q=n_deciles, labels=False) + 1
    )
    base_rate = out["y"].mean()
    tbl = (
        out.groupby("decil")
        .agg(
            n=("y", "size"),
            tasa_exito=("y", "mean"),
            score_min=("score", "min"),
            score_max=("score", "max"),
        )
        .reset_index()
    )
    tbl["lift"] = tbl["tasa_exito"] / base_rate if base_rate > 0 else np.nan
    tbl["ganancia_acumulada"] = (
        out.sort_values("score", ascending=False)["y"].cumsum().to_numpy()[
            np.cumsum(tbl["n"]).to_numpy() - 1
        ]
        / out["y"].sum()
    )
    return tbl


def metrics_at_k(y_true: pd.Series, score: np.ndarray, k: float) -> dict:
    cutoff = np.quantile(score, 1 - k)
    pred   = score >= cutoff
    return {
        f"precision_top_{int(k * 100)}": precision_score(y_true, pred, zero_division=0),
        f"recall_top_{int(k * 100)}":    recall_score(y_true, pred, zero_division=0),
    }


def evaluate(
    name: str, model: Pipeline, data: pd.DataFrame, features: list[str]
) -> tuple[dict, pd.DataFrame]:
    y     = data["target_tiene_poliza"].astype(int)
    score = model.predict_proba(model_frame(data, features))[:, 1]
    metrics = {
        "modelo":     name,
        "n":          len(data),
        "tasa_base":  float(y.mean()),
        "roc_auc":    float(roc_auc_score(y, score))          if y.nunique() > 1 else np.nan,
        "pr_auc":     float(average_precision_score(y, score)) if y.nunique() > 1 else np.nan,
    }
    metrics.update(metrics_at_k(y, score, 0.05))
    metrics.update(metrics_at_k(y, score, 0.10))
    return metrics, lift_table(y, score)


def fit_models(train: pd.DataFrame, features: list[str]) -> dict[str, Pipeline]:
    preprocessor = build_preprocessor(train, features)

    logit = Pipeline(steps=[
        ("prep",  preprocessor),
        ("model", LogisticRegression(
            penalty="l2", C=0.5, class_weight="balanced",
            solver="saga", max_iter=3000, n_jobs=-1, random_state=20260519,
        )),
    ])

    rf = Pipeline(steps=[
        ("prep",  preprocessor),
        ("model", RandomForestClassifier(
            n_estimators=500, min_samples_leaf=25,
            class_weight="balanced_subsample", n_jobs=-1, random_state=20260519,
        )),
    ])

    models = {"logistica": logit, "random_forest": rf}

    try:
        from xgboost import XGBClassifier
        xgb = Pipeline(steps=[
            ("prep",  preprocessor),
            ("model", XGBClassifier(
                n_estimators=600, max_depth=4, learning_rate=0.035,
                subsample=0.85, colsample_bytree=0.85,
                eval_metric="aucpr", objective="binary:logistic",
                n_jobs=-1, random_state=20260519,
            )),
        ])
        models["xgboost"] = xgb
    except Exception:
        pass

    for model in models.values():
        model.fit(
            model_frame(train, features),
            train["target_tiene_poliza"].astype(int),
        )
    return models


def score_callcenter(
    model: Pipeline, df: pd.DataFrame, features: list[str]
) -> pd.DataFrame:
    scoring_date = pd.to_datetime(SCORING_DATE)

    # Universo accionable: no emitidos, con teléfono
    universo = df[
        (df["tipo_oportunidad"] != "no_accionable")
        & (df["telefono_valido"])
        & (~df["etapa_negocio"].isin(["emitido", "emitido con intermediario"]))
    ].copy()

    universo["score_modelo"] = model.predict_proba(
        model_frame(universo, features)
    )[:, 1]

    q50 = universo["prima_allianz"].quantile(0.50)
    q75 = universo["prima_allianz"].quantile(0.75)

    # ── Factores de ajuste ─────────────────────────────────────────────────
    universo["factor_urgencia"] = np.select(
        [
            universo["vencimiento_en_30d"].fillna(False).to_numpy(dtype=bool),
            universo["vencimiento_en_60d"].fillna(False).to_numpy(dtype=bool),
            universo["vencimiento_en_90d"].fillna(False).to_numpy(dtype=bool),
            universo["cierre_perdido_reciente"].fillna(False).to_numpy(dtype=bool),
            universo["sin_poliza_identificada"].fillna(False).to_numpy(dtype=bool),
        ],
        [1.35, 1.20, 1.10, 1.10, 1.05],
        default=1.00,
    )
    universo["factor_contactabilidad"] = np.select(
        [
            (universo["telefono_valido"] & universo["correo_valido"]).fillna(False).to_numpy(dtype=bool),
            universo["telefono_valido"].fillna(False).to_numpy(dtype=bool),
        ],
        [1.15, 1.05],
        default=0.00,
    )
    prima_top_75 = universo["prima_allianz"].ge(q75).fillna(False)
    prima_top_50 = universo["prima_allianz"].ge(q50).fillna(False)
    universo["factor_valor_negocio"] = np.select(
        [prima_top_75.to_numpy(dtype=bool), prima_top_50.to_numpy(dtype=bool)],
        [1.20, 1.10],
        default=1.00,
    )
    universo["factor_oportunidad"] = np.select(
        [
            universo["tipo_oportunidad"].eq("winback_competencia").fillna(False).to_numpy(dtype=bool),
            universo["tipo_oportunidad"].eq("vencimiento_competencia").fillna(False).to_numpy(dtype=bool),
            universo["tipo_oportunidad"].eq("excliente_allianz").fillna(False).to_numpy(dtype=bool),
            universo["tipo_oportunidad"].eq("cierre_perdido_recuperable").fillna(False).to_numpy(dtype=bool),
            universo["tipo_oportunidad"].eq("sin_poliza_identificada").fillna(False).to_numpy(dtype=bool),
        ],
        [1.35, 1.25, 1.20, 1.10, 1.05],
        default=1.00,
    )

    # ── Score final ────────────────────────────────────────────────────────
    universo["score_final_reactivacion"] = (
        universo["score_modelo"]
        * universo["factor_urgencia"]
        * universo["factor_contactabilidad"]
        * universo["factor_valor_negocio"]
        * universo["factor_oportunidad"]
    )
    universo["decil"] = (
        pd.qcut(
            universo["score_final_reactivacion"].rank(method="first", ascending=False),
            q=10, labels=False,
        ) + 1
    )
    universo["prioridad"] = np.select(
        [universo["decil"].eq(1), universo["decil"].isin([2, 3])],
        ["Alta", "Media"],
        default="Baja",
    )

    # ── Fecha sugerida de contacto ─────────────────────────────────────────
    fin_vig = pd.to_datetime(universo["fin_vigencia_competencia"], errors="coerce")
    universo["fecha_sugerida_contacto"] = np.where(
        fin_vig.notna() & universo["dias_para_vencimiento_competencia"].gt(60),
        fin_vig - pd.Timedelta(days=60),
        scoring_date,
    )

    # ── Motivos de contacto ────────────────────────────────────────────────
    universo["motivo_1"] = np.select(
        [
            (universo["fue_cliente_allianz"] & universo["esta_con_competencia"]).fillna(False).to_numpy(dtype=bool),
            universo["fue_cliente_allianz"].fillna(False).to_numpy(dtype=bool),
            universo["cierre_perdido"].fillna(False).to_numpy(dtype=bool),
        ],
        [
            "Fue cliente Allianz y hoy aparece con otra aseguradora.",
            "Fue cliente Allianz anteriormente.",
            "Negocio cerrado como perdido recuperable.",
        ],
        default="Oportunidad comercial accionable.",
    )
    universo["motivo_2"] = np.select(
        [
            universo["vencimiento_en_30d"].fillna(False).to_numpy(dtype=bool),
            universo["vencimiento_en_60d"].fillna(False).to_numpy(dtype=bool),
            universo["vencimiento_en_90d"].fillna(False).to_numpy(dtype=bool),
            universo["sin_poliza_identificada"].fillna(False).to_numpy(dtype=bool),
        ],
        [
            "La póliza actual vence en menos de 30 días.",
            "La póliza actual vence en menos de 60 días.",
            "La póliza actual vence en menos de 90 días.",
            "No se identifica póliza vigente.",
        ],
        default="Ventana comercial sin vencimiento confirmado.",
    )
    universo["motivo_3"] = np.select(
        [
            universo["prima_allianz"].ge(q75).fillna(False).to_numpy(dtype=bool),
            (universo["telefono_valido"] & universo["correo_valido"]).fillna(False).to_numpy(dtype=bool),
            universo["telefono_valido"].fillna(False).to_numpy(dtype=bool),
        ],
        [
            "Prima esperada alta.",
            "Tiene teléfono y correo válidos.",
            "Tiene teléfono válido.",
        ],
        default="Datos suficientes para priorización.",
    )
    universo["valor_esperado"] = (
        universo["score_modelo"]
        * universo["prima_allianz"].fillna(universo["prima_allianz"].median())
    )

    output_cols = [
        "documento", "nombre_cliente", "telefono_raw", "correo_raw",
        "placa_modelo", "tipo_oportunidad", "etapa_negocio_raw",
        "compania_actual", "fin_vigencia_competencia",
        "dias_para_vencimiento_competencia", "fue_cliente_allianz",
        "score_modelo", "score_final_reactivacion", "decil", "prioridad",
        "motivo_1", "motivo_2", "motivo_3",
        "valor_esperado", "fecha_sugerida_contacto",
    ]

    salida = (
        universo
        .sort_values("score_final_reactivacion", ascending=False)
        .drop_duplicates(subset=["documento", "placa_modelo"], keep="first")
        .loc[:, [c for c in output_cols if c in universo.columns]]
        .rename(columns={
            "documento":                        "cliente_id",
            "telefono_raw":                     "telefono",
            "correo_raw":                       "correo",
            "placa_modelo":                     "placa",
            "etapa_negocio_raw":                "estado_negocio",
            "fin_vigencia_competencia":         "fecha_fin_vigencia",
            "dias_para_vencimiento_competencia":"dias_para_vencimiento",
        })
    )
    salida.insert(1, "documento", salida["cliente_id"])
    return salida


def main() -> None:
    df        = pd.read_pickle(DATA_DIR / "python_02_base_modelo.pkl")
    modelable = df[
        df["estado_modelable"].eq("modelable")
        & df["target_tiene_poliza"].notna()
    ].copy()

    train, valid, test = temporal_split(modelable)

    if len(train) == 0 or len(valid) == 0:
        raise ValueError(
            "La partición temporal quedó vacía. "
            "Revisa fechas de cotizacion/cierre/creacion."
        )

    features = select_features(modelable)
    features = [c for c in features if train[c].notna().any()]
    models   = fit_models(train, features)

    # ── Evaluación ─────────────────────────────────────────────────────────
    metric_rows = []
    lift_sheets = {}
    for name, model in models.items():
        for split_name, split_df in [("valid", valid), ("test", test)]:
            if len(split_df) == 0:
                continue
            m, lift = evaluate(name, model, split_df, features)
            m["split"] = split_name
            metric_rows.append(m)
            lift_sheets[f"lift_{name}_{split_name}"] = lift

    metrics      = pd.DataFrame(metric_rows).sort_values(["split", "pr_auc"], ascending=[True, False])
    champion_name = (
        metrics[metrics["split"].eq("valid")]
        .sort_values("pr_auc", ascending=False)
        .iloc[0]["modelo"]
    )
    champion = models[champion_name]

    # ── Guardar modelo ─────────────────────────────────────────────────────
    joblib.dump(
        {"model": champion, "features": features, "champion_name": champion_name},
        METRICS_DIR / "python_champion_model.joblib",
    )

    # ── Scoring callcenter ─────────────────────────────────────────────────
    salida = score_callcenter(champion, df, features)

    # ── Guardar métricas ───────────────────────────────────────────────────
    with pd.ExcelWriter(METRICS_DIR / "python_03_metricas_modelos.xlsx", engine="openpyxl") as writer:
        metrics.to_excel(writer, sheet_name="metricas", index=False)
        for sheet_name, table in lift_sheets.items():
            table.to_excel(writer, sheet_name=sheet_name[:31], index=False)
        pd.DataFrame({
            "champion":  [champion_name],
            "features":  [json.dumps(features, ensure_ascii=False)],
        }).to_excel(writer, sheet_name="champion", index=False)

    salida.to_excel(
        CALLCENTER_DIR / "lista_priorizada_reactivacion_allianz_python.xlsx",
        index=False,
    )
    print(f"✅ Modelo: {champion_name} | Registros scoring: {len(salida)}")


if __name__ == "__main__":
    main()
