import pandas as pd
import pickle

# ── Target y oportunidades ─────────────────────────────────────────────────
df = pd.read_pickle(r"C:\Users\CE03225\proyectos\modelo_clientes\data\processed\python_02_base_modelo.pkl")

print("=" * 55)
print("  RESUMEN DEL TARGET")
print("=" * 55)
modelable = df[df["estado_modelable"] == "modelable"]
print(f"Total modelable:      {len(modelable):>10,}")
print(f"Con póliza  (1):      {int(modelable['target_tiene_poliza'].eq(1).sum()):>10,}")
print(f"Sin póliza  (0):      {int(modelable['target_tiene_poliza'].eq(0).sum()):>10,}")
print(f"Tasa de éxito:        {modelable['target_tiene_poliza'].mean():>10.2%}")

print("\n" + "=" * 55)
print("  DISTRIBUCIÓN ESTADO MODELABLE")
print("=" * 55)
print(df["estado_modelable"].value_counts(dropna=False).to_string())

print("\n" + "=" * 55)
print("  DISTRIBUCIÓN TIPO OPORTUNIDAD")
print("=" * 55)
print(df["tipo_oportunidad"].value_counts(dropna=False).to_string())

print("\n" + "=" * 55)
print("  MÉTRICAS DEL MODELO")
print("=" * 55)
metricas = pd.read_excel(
    r"C:\Users\CE03225\proyectos\modelo_clientes\outputs\model_metrics\python_03_metricas_modelos.xlsx",
    sheet_name="metricas"
)
print(metricas[["modelo", "split", "n", "tasa_base", "roc_auc", "pr_auc",
                "precision_top_5", "recall_top_5",
                "precision_top_10", "recall_top_10"]].to_string(index=False))

print("\n" + "=" * 55)
print("  LISTA CALLCENTER — RESUMEN")
print("=" * 55)
lista = pd.read_excel(
    r"C:\Users\CE03225\proyectos\modelo_clientes\outputs\callcenter\lista_priorizada_reactivacion_allianz_python.xlsx"
)
print(f"Total registros:      {len(lista):>10,}")
print(f"\nPor prioridad:")
print(lista["prioridad"].value_counts().to_string())
print(f"\nPor tipo oportunidad:")
print(lista["tipo_oportunidad"].value_counts().to_string())
print(f"\nScore promedio:       {lista['score_modelo'].mean():>10.4f}")
print(f"Score máximo:         {lista['score_modelo'].max():>10.4f}")
print(f"Score mínimo:         {lista['score_modelo'].min():>10.4f}")
