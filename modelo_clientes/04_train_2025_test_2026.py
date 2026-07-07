# 04_train2025_test2026.py
import joblib
import numpy as np
import pandas as pd
from sklearn.metrics import average_precision_score, roc_auc_score

from config import CALLCENTER_DIR, DATA_DIR, METRICS_DIR
from python_pipeline_compat import (
    evaluate, fit_models, lift_table,
    model_frame, score_callcenter, select_features,
)


def precision_recall_top_k(
    y_true: pd.Series,
    score: np.ndarray,
    k_values=(0.01, 0.05, 0.10, 0.20),
) -> pd.DataFrame:
    rows      = []
    base_rate = y_true.mean()
    for k in k_values:
        n_top     = max(1, int(np.ceil(len(y_true) * k)))
        order     = np.argsort(-score)
        top_idx   = order[:n_top]
        hits      = int(y_true.iloc[top_idx].sum())
        precision = hits / n_top
        recall    = hits / int(y_true.sum()) if y_true.sum() > 0 else np.nan
        rows.append({
            "top_pct":          k,
            "n_top":            n_top,
            "con_poliza_en_top": hits,
            "precision_top":    precision,
            "recall_top":       recall,
            "lift":             precision / base_rate if base_rate > 0 else np.nan,
        })
    return pd.DataFrame(rows)


def main() -> None:
    df        = pd.read_pickle(DATA_DIR / "python_02_base_modelo.pkl")
    modelable = df[
        df["estado_modelable"].eq("modelable")
        & df["target_tiene_poliza"].notna()
    ].copy()

    # ── Fecha modelo ───────────────────────────────────────────────────────
    modelable["fecha_modelo"] = pd.to_datetime(
        modelable["fecha_cotizacion_limpia"]
        .fillna(modelable["fecha_cierre_limpia"])
        .fillna(modelable["fecha_creacion_limpia"]),
        errors="coerce",
    )

    # ── Splits temporales ──────────────────────────────────────────────────
    train_2025 = modelable[
        (modelable["fecha_modelo"] >= "2025-01-01")
        & (modelable["fecha_modelo"] <= "2025-12-31")
    ].copy()

    test_2026 = modelable[
        (modelable["fecha_modelo"] >= "2026-01-01")
        & (modelable["fecha_modelo"] <= "2026-03-31")
    ].copy()

    if train_2025.empty:
        raise ValueError("No hay datos modelables en 2025.")
    if test_2026.empty:
        raise ValueError("No hay datos modelables en 2026.")

    print(f"Train 2025: {len(train_2025)} filas | "
          f"tasa éxito: {train_2025['target_tiene_poliza'].mean():.2%}")
    print(f"Test  2026: {len(test_2026)} filas  | "
          f"tasa éxito: {test_2026['target_tiene_poliza'].mean():.2%}")

    # ── Features y entrenamiento ───────────────────────────────────────────
    features = select_features(modelable)
    features = [c for c in features if train_2025[c].notna().any()]
    models   = fit_models(train_2025, features)

    # ── Evaluación en test 2026 ────────────────────────────────────────────
    metric_rows = []
    extra_rows  = []
    lift_sheets = {}
    pred_frames = {}

    docs_2025             = set(train_2025["documento"].dropna().astype(str))
    test_2026_nuevos_doc  = test_2026[
        ~test_2026["documento"].astype(str).isin(docs_2025)
    ].copy()

    for name, model in models.items():
        metrics, lift = evaluate(name, model, test_2026, features)
        metrics["split"] = "test_2026"
        metric_rows.append(metrics)
        lift_sheets[f"lift_{name}"] = lift

        y     = test_2026["target_tiene_poliza"].astype(int)
        score = model.predict_proba(model_frame(test_2026, features))[:, 1]

        extra = precision_recall_top_k(y, score)
        extra.insert(0, "modelo", name)
        extra_rows.append(extra)

        pred_frames[name] = test_2026.assign(score_modelo=score).sort_values(
            "score_modelo", ascending=False
        )

    # ── Champion ───────────────────────────────────────────────────────────
    metrics_df    = pd.DataFrame(metric_rows).sort_values("pr_auc", ascending=False)
    topk_df       = pd.concat(extra_rows, ignore_index=True)
    champion_name = metrics_df.iloc[0]["modelo"]
    champion      = models[champion_name]

    print(f"\n🏆 Champion: {champion_name}")
    print(metrics_df[["modelo", "roc_auc", "pr_auc"]].to_string(index=False))

    # ── Análisis documentos nuevos (no vistos en 2025) ─────────────────────
    y_new     = test_2026_nuevos_doc["target_tiene_poliza"].astype(int)
    score_new = champion.predict_proba(
        model_frame(test_2026_nuevos_doc, features)
    )[:, 1]

    topk_nuevos_doc = precision_recall_top_k(y_new, score_new)
    topk_nuevos_doc.insert(0, "segmento", "documento_no_visto_en_2025")

    resumen_nuevos_doc = pd.DataFrame({
        "segmento":      ["documento_no_visto_en_2025"],
        "filas":         [len(test_2026_nuevos_doc)],
        "con_poliza":    [int(y_new.sum())],
        "tasa_poliza":   [float(y_new.mean())],
        "roc_auc":       [float(roc_auc_score(y_new, score_new)) if y_new.nunique() > 1 else np.nan],
        "pr_auc":        [float(average_precision_score(y_new, score_new)) if y_new.nunique() > 1 else np.nan],
    })

    # ── Ranking test 2026 ──────────────────────────────────────────────────
    ranking_2026 = pred_frames[champion_name].copy()
    ranking_2026["decil_score"] = (
        pd.qcut(
            ranking_2026["score_modelo"].rank(method="first", ascending=False),
            q=10, labels=False,
        ) + 1
    )
    ranking_2026["resultado_real"] = np.where(
        ranking_2026["target_tiene_poliza"].astype(int).eq(1),
        "con_poliza_2026",
        "sin_poliza_2026",
    )

    columnas_ranking = [
        "row_id", "documento", "nombre_cliente",
        "telefono_raw", "correo_raw", "placa_modelo",
        "etapa_negocio_raw", "compania_vigente_raw",
        "resultado_real", "fecha_modelo",
        "tipo_oportunidad", "compania_actual",
        "prima_allianz", "score_modelo", "decil_score",
    ]
    columnas_ranking = [c for c in columnas_ranking if c in ranking_2026.columns]

    # ── Scoring callcenter con modelo 2025 ────────────────────────────────
    salida_callcenter = score_callcenter(champion, df, features)

    # ── Guardar modelo ─────────────────────────────────────────────────────
    joblib.dump(
        {
            "model":          champion,
            "features":       features,
            "champion_name":  champion_name,
            "train":          "2025",
            "test":           "2026",
        },
        METRICS_DIR / "python_champion_model_train2025_test2026.joblib",
    )

    # ── Guardar métricas ───────────────────────────────────────────────────
    with pd.ExcelWriter(
        METRICS_DIR / "python_04_train2025_test2026_metricas.xlsx",
        engine="openpyxl",
    ) as writer:
        pd.DataFrame({
            "dataset":      ["train_2025",  "test_2026"],
            "filas":        [len(train_2025), len(test_2026)],
            "con_poliza":   [
                int(train_2025["target_tiene_poliza"].sum()),
                int(test_2026["target_tiene_poliza"].sum()),
            ],
            "tasa_poliza":  [
                float(train_2025["target_tiene_poliza"].mean()),
                float(test_2026["target_tiene_poliza"].mean()),
            ],
        }).to_excel(writer, sheet_name="resumen_split", index=False)

        metrics_df.to_excel(writer, sheet_name="metricas_2026", index=False)
        topk_df.to_excel(writer, sheet_name="topk_2026", index=False)
        resumen_nuevos_doc.to_excel(writer, sheet_name="nuevos_doc_resumen", index=False)
        topk_nuevos_doc.to_excel(writer, sheet_name="nuevos_doc_topk", index=False)

        for sheet_name, table in lift_sheets.items():
            table.to_excel(writer, sheet_name=sheet_name[:31], index=False)

        ranking_2026[columnas_ranking].head(5000).to_excel(
            writer, sheet_name="ranking_2026_top5000", index=False
        )

    salida_callcenter.to_excel(
        CALLCENTER_DIR / "lista_priorizada_reactivacion_allianz_train2025.xlsx",
        index=False,
    )
    print(f"\n✅ Métricas guardadas en: {METRICS_DIR / 'python_04_train2025_test2026_metricas.xlsx'}")
    print(f"✅ Lista callcenter: {len(salida_callcenter)} registros")


if __name__ == "__main__":
    main()
