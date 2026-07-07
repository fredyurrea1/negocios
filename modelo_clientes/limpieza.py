#%%
import pandas as pd



# %%


# ── Archivo 1 ──────────────────────────────────────────────────────────────
ruta1 = r"C:\Users\CE03225\Allianz\CoE Data Analitica e IA - Squad Nuevos Clientes\Motor\Input\BD_AUTOS_COE_032026.xlsx"

df1 = pd.read_excel(ruta1, engine="openpyxl")

print("=== BD_AUTOS_COE_032026 ===")
print(df1.head())
print(df1.info())
print(f"Filas: {df1.shape[0]}, Columnas: {df1.shape[1]}")

#%%
# ── Archivo 2 ──────────────────────────────────────────────────────────────
ruta2 = r"C:\Users\CE03225\proyectos\modelo_clientes\BASE2.xlsx"

df2 = pd.read_excel(ruta2, engine="openpyxl")

print("\n=== BASE2 ===")
print(df2.head())
print(df2.info())
print(f"Filas: {df2.shape[0]}, Columnas: {df2.shape[1]}")

# %%
# ── Traer INTERMEDIARIO a BASE2 por PLACA ─────────────────────────────────
df2 = df2.merge(
    df1[["PLACA", "INTERMEDIARIO"]],
    on="PLACA",
    how="left"
)
# %%
# ── Actualizar "Etapa del negocio" ────────────────────────────────────────
df2.loc[df2["INTERMEDIARIO"].notna(), "Etapa del negocio"] = "Emitido con Intermediario"

# ── Verificar resultado ───────────────────────────────────────────────────
print(f"Filas actualizadas: {(df2['Etapa del negocio'] == 'Emitido con Intermediario').sum()}")
print(f"Filas sin cambio:   {(df2['Etapa del negocio'] != 'Emitido con Intermediario').sum()}")

print("\nMuestra de filas actualizadas:")
print(df2[df2["Etapa del negocio"] == "Emitido con Intermediario"][["PLACA", "INTERMEDIARIO", "Etapa del negocio"]].head(10))
# %%
# ── Muestra del df2 final ─────────────────────────────────────────────────
resumen = pd.DataFrame({
    "Columna": df2.columns,
    "Tipo": df2.dtypes.values,
    "Ejemplo": [df2[col].dropna().iloc[0] if df2[col].dropna().shape[0] > 0 else "N/A" for col in df2.columns]
})

print(resumen.to_string(index=False))


# %%
# ── Imprimir TODAS las columnas sin truncar ───────────────────────────────
pd.set_option("display.max_rows", None)
pd.set_option("display.max_columns", None)
pd.set_option("display.width", None)

resumen = pd.DataFrame({
    "Columna": df2.columns,
    "Tipo": df2.dtypes.values,
    "Ejemplo": [df2[col].dropna().iloc[0] if df2[col].dropna().shape[0] > 0 else "N/A" for col in df2.columns]
})

print(resumen.to_string(index=False))
# %%
