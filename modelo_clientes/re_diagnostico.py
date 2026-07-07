import pandas as pd

# Corre esto para diagnosticar
df = pd.read_pickle(r"C:\Users\CE03225\proyectos\modelo_clientes\data\processed\python_02_base_modelo.pkl")

print("=== Etapas en registros con target=1 ===")
print(df[df["target_tiene_poliza"] == 1]["etapa_negocio_raw"].value_counts())

print("\n=== Compania_vigente en target=1 ===")
print(df[df["target_tiene_poliza"] == 1]["compania_vigente_raw"].value_counts().head(10))

print("\n=== Etapas que quedaron fuera (revisar_estado) ===")
print(df[df["estado_modelable"] == "revisar_estado"]["etapa_negocio_raw"].value_counts().head(20))
