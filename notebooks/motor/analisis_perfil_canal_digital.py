# -*- coding: utf-8 -*-
"""
Analisis de Perfil Sociodemografico: NEGOCIO DIRECTO CANAL DIGITAL vs Otros Canales
Base de datos: autos_122025

Compara el perfil de clientes del canal digital directo contra el resto de canales.
"""

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
from pathlib import Path
import os
import sys
import warnings
warnings.filterwarnings('ignore')

# Configurar encoding para evitar problemas con caracteres especiales
if sys.platform == 'win32':
    try:
        sys.stdout.reconfigure(encoding='utf-8')
    except:
        pass

# Configuracion de visualizacion
plt.style.use('seaborn-v0_8-darkgrid')
sns.set_palette("husl")
pd.set_option('display.max_columns', None)
pd.set_option('display.width', None)
pd.set_option('display.max_colwidth', None)

# ============================================================================
# 1. CARGA DE DATOS
# ============================================================================

print("="*80)
print("ANALISIS DE PERFIL SOCIODEMOGRAFICO")
print("TXDC: NEGOCIO DIRECTO CANAL DIGITAL vs Otros Canales")
print("="*80)
print()

# Ruta del archivo (usar copia local para evitar problemas de permisos)
ruta_archivo = Path.cwd() / "data" / "Autos_122025_clean.xlsx"

print("Cargando datos desde:")
print(f"  {ruta_archivo}")
print()

# Verificar si el archivo existe
if not os.path.exists(ruta_archivo):
    print("ERROR: El archivo no existe o no es accesible.")
    print()
    print("Posibles soluciones:")
    print("1. Verifique que la ruta sea correcta")
    print("2. Si el archivo esta en OneDrive/SharePoint, espere a que se sincronice")
    print("3. Copie el archivo al directorio local del proyecto:")
    print(f"   {Path.cwd() / 'data' / 'Autos_122025_clean.xlsx'}")
    exit(1)

# Leer archivo Excel
try:
    df = pd.read_excel(ruta_archivo, engine='openpyxl')
except PermissionError:
    print("ERROR: No se puede acceder al archivo.")
    print()
    print("Posibles causas:")
    print("1. El archivo esta abierto en Excel - cierrelo e intente de nuevo")
    print("2. No tiene permisos de lectura en esa ubicacion")
    print("3. El archivo esta bloqueado por OneDrive")
    print()
    print("Solucion recomendada:")
    print("Copie el archivo a la carpeta local del proyecto:")
    print(f"  {Path.cwd() / 'data' / 'Autos_122025_clean.xlsx'}")
    exit(1)
except Exception as e:
    print(f"ERROR al leer el archivo: {e}")
    exit(1)

print("[OK] Datos cargados exitosamente")
print(f"  - Total de registros: {len(df):,}")
print(f"  - Total de columnas: {len(df.columns)}")
print()

# ============================================================================
# 2. ANÁLISIS DE LA VARIABLE TXDC
# ============================================================================

print("="*80)
print("1. DISTRIBUCIÓN DE TXDC (Dirección Comercial)")
print("="*80)
print()

print("Valores únicos de TXDC:")
print(df['TXDC'].value_counts())
print()

print("Distribución porcentual:")
print(df['TXDC'].value_counts(normalize=True) * 100)
print()

# Crear variable de segmentación
df['Segmento'] = df['TXDC'].apply(
    lambda x: 'Canal Digital Directo' if x == 'NEGOCIO DIRECTO CANAL DIGITAL'
    else 'Otros Canales'
)

print("Segmentación creada:")
print(df['Segmento'].value_counts())
print()
print(df['Segmento'].value_counts(normalize=True) * 100)
print()

# ============================================================================
# 3. ANÁLISIS DEMOGRÁFICO
# ============================================================================

print("="*80)
print("2. PERFIL DEMOGRÁFICO")
print("="*80)
print()

# 3.1 Género
print("-" * 80)
print("2.1 GÉNERO (SEXO)")
print("-" * 80)
print()

tabla_sexo = pd.crosstab(
    df['Segmento'],
    df['SEXO'],
    normalize='index'
) * 100

print("Distribución por Género (%):")
print(tabla_sexo.round(2))
print()

# Chi-cuadrado para independencia
from scipy.stats import chi2_contingency
tabla_contingencia = pd.crosstab(df['Segmento'], df['SEXO'])
chi2, p_valor, _, _ = chi2_contingency(tabla_contingencia)
print(f"Chi-cuadrado: {chi2:.2f}, p-valor: {p_valor:.4f}")
if p_valor < 0.05:
    print("[OK] Diferencia estadísticamente significativa")
else:
    print("[X] No hay diferencia estadísticamente significativa")
print()

# 3.2 Edad
print("-" * 80)
print("2.2 EDAD")
print("-" * 80)
print()

# Estadísticas descriptivas por segmento
edad_stats = df.groupby('Segmento')['Edad'].describe()
print("Estadísticas descriptivas de Edad:")
print(edad_stats.round(2))
print()

# Prueba t para diferencia de medias
from scipy.stats import ttest_ind
canal_digital = df[df['Segmento'] == 'Canal Digital Directo']['Edad'].dropna()
otros = df[df['Segmento'] == 'Otros Canales']['Edad'].dropna()
t_stat, p_valor = ttest_ind(canal_digital, otros)
print(f"Prueba t: estadístico={t_stat:.2f}, p-valor={p_valor:.4f}")
if p_valor < 0.05:
    print("[OK] Diferencia estadísticamente significativa en edad promedio")
else:
    print("[X] No hay diferencia estadísticamente significativa en edad")
print()

# 3.3 Generación
print("-" * 80)
print("2.3 GENERACIÓN")
print("-" * 80)
print()

tabla_generacion = pd.crosstab(
    df['Segmento'],
    df['Generacion'],
    normalize='index'
) * 100

print("Distribución por Generación (%):")
print(tabla_generacion.round(2))
print()

# 3.4 Estado Civil
print("-" * 80)
print("2.4 ESTADO CIVIL (ECIVIL)")
print("-" * 80)
print()

tabla_ecivil = pd.crosstab(
    df['Segmento'],
    df['ECIVIL'],
    normalize='index'
) * 100

print("Distribución por Estado Civil (%):")
print(tabla_ecivil.round(2))
print()

# 3.5 Situación Laboral
print("-" * 80)
print("2.5 SITUACIÓN LABORAL")
print("-" * 80)
print()

tabla_laboral = pd.crosstab(
    df['Segmento'],
    df['SITULABORAL'],
    normalize='index'
) * 100

print("Distribución por Situación Laboral (%):")
print(tabla_laboral.round(2))
print()

# ============================================================================
# 4. ANÁLISIS GEOGRÁFICO
# ============================================================================

print("="*80)
print("3. PERFIL GEOGRÁFICO")
print("="*80)
print()

print("-" * 80)
print("3.1 TOP 10 CIUDADES")
print("-" * 80)
print()

# Top ciudades por segmento
for segmento in ['Canal Digital Directo', 'Otros Canales']:
    print(f"\n{segmento}:")
    top_ciudades = df[df['Segmento'] == segmento]['POBLACION'].value_counts().head(10)
    print(top_ciudades)
    print()

# ============================================================================
# 5. ANÁLISIS FINANCIERO
# ============================================================================

print("="*80)
print("4. PERFIL FINANCIERO")
print("="*80)
print()

# 5.1 Ingresos
print("-" * 80)
print("4.1 INGRESOS")
print("-" * 80)
print()

tabla_ingresos = pd.crosstab(
    df['Segmento'],
    df['INGRESOS'],
    normalize='index'
) * 100

print("Distribución por Rango de Ingresos (%):")
print(tabla_ingresos.round(2))
print()

# 5.2 Patrimonio
print("-" * 80)
print("4.2 PATRIMONIO")
print("-" * 80)
print()

patrimonio_stats = df.groupby('Segmento')['PATRIMONIO'].describe()
print("Estadísticas descriptivas de Patrimonio:")
print(patrimonio_stats)
print()

# 5.3 Activos
print("-" * 80)
print("4.3 ACTIVOS")
print("-" * 80)
print()

activos_stats = df.groupby('Segmento')['ACTIVOS'].describe()
print("Estadísticas descriptivas de Activos:")
print(activos_stats)
print()

# ============================================================================
# 6. ANÁLISIS DE PRODUCTOS Y COMERCIAL
# ============================================================================

print("="*80)
print("5. PERFIL COMERCIAL Y PRODUCTOS")
print("="*80)
print()

# 6.1 Productos
print("-" * 80)
print("5.1 PRODUCTOS")
print("-" * 80)
print()

tabla_producto = pd.crosstab(
    df['Segmento'],
    df['PRODUCTO'],
    normalize='index'
) * 100

print("Distribución por Producto (%):")
print(tabla_producto.round(2))
print()

# 6.2 Canal de distribución
print("-" * 80)
print("5.2 CANAL DE DISTRIBUCIÓN (TXCANAL)")
print("-" * 80)
print()

tabla_canal = pd.crosstab(
    df['Segmento'],
    df['TXCANAL'],
    normalize='index'
) * 100

print("Distribución por Canal (%):")
print(tabla_canal.round(2))
print()

# 6.3 Segmento de Valor de Cliente
print("-" * 80)
print("5.3 SEGMENTO DE VALOR DE CLIENTE")
print("-" * 80)
print()

tabla_segmento_vc = pd.crosstab(
    df['Segmento'],
    df['SEGMENTO_VC'],
    normalize='index'
) * 100

print("Distribución por Segmento de Valor (%):")
print(tabla_segmento_vc.round(2))
print()

# ============================================================================
# 7. MÉTRICAS DE CLIENTE
# ============================================================================

print("="*80)
print("6. MÉTRICAS DE CLIENTE")
print("="*80)
print()

# 7.1 Antigüedad
print("-" * 80)
print("6.1 ANTIGÜEDAD")
print("-" * 80)
print()

antiguedad_stats = df.groupby('Segmento')['Antigüedad'].describe()
print("Estadísticas descriptivas de Antigüedad (años):")
print(antiguedad_stats.round(2))
print()

# 7.2 Densidad de Pólizas
print("-" * 80)
print("6.2 DENSIDAD DE PÓLIZAS")
print("-" * 80)
print()

dens_pol_stats = df.groupby('Segmento')['Dens_POL'].describe()
print("Estadísticas descriptivas de Densidad de Pólizas:")
print(dens_pol_stats.round(2))
print()

# 7.3 Valor de Cliente
print("-" * 80)
print("6.3 VALOR DE CLIENTE")
print("-" * 80)
print()

valor_cliente_stats = df.groupby('Segmento')['Valor_de_Cliente'].describe()
print("Estadísticas descriptivas de Valor de Cliente:")
print(valor_cliente_stats)
print()

# ============================================================================
# 8. RESUMEN EJECUTIVO
# ============================================================================

print("="*80)
print("7. RESUMEN EJECUTIVO - DIFERENCIAS CLAVE")
print("="*80)
print()

# Comparar promedios de variables numéricas clave
variables_numericas = ['Edad', 'PATRIMONIO', 'ACTIVOS', 'Antigüedad',
                       'Dens_POL', 'Valor_de_Cliente']

resumen = []
for var in variables_numericas:
    if var in df.columns:
        canal_digital_mean = df[df['Segmento'] == 'Canal Digital Directo'][var].mean()
        otros_mean = df[df['Segmento'] == 'Otros Canales'][var].mean()
        diferencia_pct = ((canal_digital_mean - otros_mean) / otros_mean * 100) if otros_mean != 0 else 0

        resumen.append({
            'Variable': var,
            'Canal Digital': canal_digital_mean,
            'Otros Canales': otros_mean,
            'Diferencia %': diferencia_pct
        })

df_resumen = pd.DataFrame(resumen)
print("Comparación de promedios:")
print(df_resumen.to_string(index=False))
print()

# ============================================================================
# 9. VISUALIZACIONES
# ============================================================================

print("="*80)
print("8. GENERANDO VISUALIZACIONES")
print("="*80)
print()

# Crear directorio para gráficos
import os
output_dir = Path("resultados_perfil_canal_digital")
output_dir.mkdir(exist_ok=True)

# 9.1 Distribución por Género
fig, ax = plt.subplots(figsize=(10, 6))
tabla_sexo.T.plot(kind='bar', ax=ax, rot=0)
plt.title('Distribución por Género: Canal Digital vs Otros', fontsize=14, fontweight='bold')
plt.xlabel('Género', fontsize=12)
plt.ylabel('Porcentaje (%)', fontsize=12)
plt.legend(title='Segmento')
plt.tight_layout()
plt.savefig(output_dir / '01_distribucion_genero.png', dpi=300, bbox_inches='tight')
print("[OK] Gráfico guardado: 01_distribucion_genero.png")
plt.close()

# 9.2 Distribución de Edad
fig, axes = plt.subplots(1, 2, figsize=(14, 6))

# Histograma
for segmento in ['Canal Digital Directo', 'Otros Canales']:
    data = df[df['Segmento'] == segmento]['Edad'].dropna()
    axes[0].hist(data, bins=30, alpha=0.6, label=segmento, edgecolor='black')
axes[0].set_title('Distribución de Edad por Segmento', fontsize=12, fontweight='bold')
axes[0].set_xlabel('Edad', fontsize=10)
axes[0].set_ylabel('Frecuencia', fontsize=10)
axes[0].legend()
axes[0].grid(True, alpha=0.3)

# Boxplot
df.boxplot(column='Edad', by='Segmento', ax=axes[1])
axes[1].set_title('Boxplot de Edad por Segmento', fontsize=12, fontweight='bold')
axes[1].set_xlabel('Segmento', fontsize=10)
axes[1].set_ylabel('Edad', fontsize=10)
plt.suptitle('')

plt.tight_layout()
plt.savefig(output_dir / '02_distribucion_edad.png', dpi=300, bbox_inches='tight')
print("[OK] Gráfico guardado: 02_distribucion_edad.png")
plt.close()

# 9.3 Distribución por Generación
fig, ax = plt.subplots(figsize=(12, 6))
tabla_generacion.T.plot(kind='bar', ax=ax, rot=45)
plt.title('Distribución por Generación: Canal Digital vs Otros', fontsize=14, fontweight='bold')
plt.xlabel('Generación', fontsize=12)
plt.ylabel('Porcentaje (%)', fontsize=12)
plt.legend(title='Segmento')
plt.tight_layout()
plt.savefig(output_dir / '03_distribucion_generacion.png', dpi=300, bbox_inches='tight')
print("[OK] Gráfico guardado: 03_distribucion_generacion.png")
plt.close()

# 9.4 Estado Civil
fig, ax = plt.subplots(figsize=(12, 6))
tabla_ecivil.T.plot(kind='bar', ax=ax, rot=45)
plt.title('Distribución por Estado Civil: Canal Digital vs Otros', fontsize=14, fontweight='bold')
plt.xlabel('Estado Civil', fontsize=12)
plt.ylabel('Porcentaje (%)', fontsize=12)
plt.legend(title='Segmento')
plt.tight_layout()
plt.savefig(output_dir / '04_distribucion_estado_civil.png', dpi=300, bbox_inches='tight')
print("[OK] Gráfico guardado: 04_distribucion_estado_civil.png")
plt.close()

# 9.5 Situación Laboral
fig, ax = plt.subplots(figsize=(14, 6))
tabla_laboral.T.plot(kind='bar', ax=ax, rot=45)
plt.title('Distribución por Situación Laboral: Canal Digital vs Otros', fontsize=14, fontweight='bold')
plt.xlabel('Situación Laboral', fontsize=12)
plt.ylabel('Porcentaje (%)', fontsize=12)
plt.legend(title='Segmento')
plt.tight_layout()
plt.savefig(output_dir / '05_distribucion_situacion_laboral.png', dpi=300, bbox_inches='tight')
print("[OK] Gráfico guardado: 05_distribucion_situacion_laboral.png")
plt.close()

# 9.6 Productos
fig, ax = plt.subplots(figsize=(14, 6))
tabla_producto.T.plot(kind='bar', ax=ax, rot=45)
plt.title('Distribución por Producto: Canal Digital vs Otros', fontsize=14, fontweight='bold')
plt.xlabel('Producto', fontsize=12)
plt.ylabel('Porcentaje (%)', fontsize=12)
plt.legend(title='Segmento')
plt.tight_layout()
plt.savefig(output_dir / '06_distribucion_producto.png', dpi=300, bbox_inches='tight')
print("[OK] Gráfico guardado: 06_distribucion_producto.png")
plt.close()

# 9.7 Segmento de Valor de Cliente
fig, ax = plt.subplots(figsize=(10, 6))
tabla_segmento_vc.T.plot(kind='bar', ax=ax, rot=0)
plt.title('Distribución por Segmento de Valor: Canal Digital vs Otros', fontsize=14, fontweight='bold')
plt.xlabel('Segmento de Valor', fontsize=12)
plt.ylabel('Porcentaje (%)', fontsize=12)
plt.legend(title='Segmento')
plt.tight_layout()
plt.savefig(output_dir / '07_distribucion_segmento_valor.png', dpi=300, bbox_inches='tight')
print("[OK] Gráfico guardado: 07_distribucion_segmento_valor.png")
plt.close()

# 9.8 Comparación de métricas clave
fig, ax = plt.subplots(figsize=(12, 6))
df_resumen_plot = df_resumen.set_index('Variable')['Diferencia %']
colors = ['green' if x > 0 else 'red' for x in df_resumen_plot.values]
df_resumen_plot.plot(kind='barh', ax=ax, color=colors)
plt.title('Diferencia % en Métricas: Canal Digital vs Otros Canales', fontsize=14, fontweight='bold')
plt.xlabel('Diferencia (%)', fontsize=12)
plt.ylabel('Variable', fontsize=12)
plt.axvline(x=0, color='black', linestyle='-', linewidth=0.8)
plt.grid(axis='x', alpha=0.3)
plt.tight_layout()
plt.savefig(output_dir / '08_comparacion_metricas.png', dpi=300, bbox_inches='tight')
print("[OK] Gráfico guardado: 08_comparacion_metricas.png")
plt.close()

print()
print("="*80)
print("ANÁLISIS COMPLETADO")
print("="*80)
print(f"Todos los resultados se guardaron en: {output_dir.absolute()}")
print()
