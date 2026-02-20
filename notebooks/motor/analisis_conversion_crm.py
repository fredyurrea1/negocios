# %% [markdown]
"""
# Analisis de Conversion CRM - Canal Directo

Analisis completo del funnel de ventas del CRM HubSpot incluyendo:
- Funnel de conversion por etapas
- Tasas de conversion y conversion rate
- Tiempos promedio por etapa
- Analisis de efectividad de canales UTM
- Motivos de perdida
- Comparativa leads con/sin historial

**Autor:** CoE Data Analytics
**Fecha:** 2026-02-08
**Actualizado:** 2026-02-12 - Sistema de rutas dinámicas y datos procesados

## Cambios Recientes (2026-02-12):
- ✅ Integrado sistema de rutas dinámicas (funciona para cualquier usuario)
- ✅ Uso de datos procesados con fallback automático a datos crudos
- ✅ Carga de datos hasta 10x más rápida con archivos Parquet
- ✅ Detección automática de columnas para mayor robustez

## Preparación:
1. Configurar archivo .env con tu usuario (ver .env.example)
2. (Opcional pero recomendado) Pre-procesar datos:
   python scripts/preprocess_data.py --dataset crm_hubspot asegurados autos_122025
3. Ejecutar este script
"""

# %% Imports y Configuracion
import sys
from pathlib import Path
import pandas as pd
import numpy as np
import warnings
from datetime import datetime

# Configuracion
warnings.filterwarnings('ignore')
pd.set_option('display.max_columns', None)
pd.set_option('display.width', None)

# %% Funciones Auxiliares

def print_separator(title: str = "", char: str = "="):
    """Imprime un separador visual."""
    print("\n" + char * 80)
    if title:
        print(f"  {title}")
        print(char * 80)


def parse_time_duration(time_str):
    """
    Convierte string de duracion HH:mm:ss a minutos.
    """
    if pd.isna(time_str) or time_str == '':
        return np.nan

    try:
        # Formato: "1:23:45" o "123:45:00"
        parts = str(time_str).split(':')
        if len(parts) == 3:
            hours, minutes, seconds = map(int, parts)
            return hours * 60 + minutes + seconds / 60
        return np.nan
    except:
        return np.nan

# %% Configuracion de Rutas

print_separator()
print("ANALISIS DE CONVERSION CRM - CANAL DIRECTO")
print("=" * 80)
print("\nAnalisis del funnel de ventas y tasas de conversion\n")

# Agregar src al path para importar modulos del proyecto
sys.path.insert(0, str(Path.cwd()))

# Importar sistema de rutas dinamicas
from src.utils.paths import (
    get_motor_input_path,
    get_file_path,
    get_path_manager
)
from src.data.loader import load_dataset, load_data

# Obtener rutas dinamicas (funciona para cualquier usuario)
motor_input = get_motor_input_path()
print(f"[DATA DIR] {motor_input}")
print(f"[INFO] Sistema de rutas dinamicas activado - funciona para cualquier usuario\n")

# %% Carga de Datos

print_separator("CARGANDO DATOS")

print("\n[LOADING] CRM HubSpot...")
try:
    # Intentar cargar datos procesados (más rápido)
    df_crm_full = load_dataset('crm_hubspot', product='motor')
    df_crm = df_crm_full.copy()  # Usar el dataset completo
    print(f"  [OK] {len(df_crm):,} leads cargados con {len(df_crm.columns)} columnas")
except Exception as e:
    print(f"  [ERROR] No se pudo cargar CRM HubSpot: {e}")
    print(f"  [INFO] Sugerencia: Ejecuta 'python scripts/preprocess_data.py --dataset crm_hubspot'")
    raise

print("\n[LOADING] Asegurados (para identificar leads con historial)...")
try:
    # Cargar asegurados usando el nuevo sistema
    df_asegurados = load_dataset('asegurados', product='motor')

    # Verificar que tenga la columna necesaria
    if 'NIF_ALTER' not in df_asegurados.columns and 'NUMID' in df_asegurados.columns:
        df_asegurados['NIF_ALTER'] = df_asegurados['NUMID']

    print(f"  [OK] {len(df_asegurados):,} asegurados cargados")
except Exception as e:
    print(f"  [ERROR] No se pudo cargar Asegurados: {e}")
    print(f"  [WARNING] Continuando sin identificacion de historial...")
    df_asegurados = pd.DataFrame()

print("\n[LOADING] Autos 122025 (para analisis de antiguedad)...")
try:
    df_autos = load_dataset('autos_122025', product='motor')
    print(f"  [OK] {len(df_autos):,} polizas actuales cargadas")
    print(f"  Columnas disponibles: {len(df_autos.columns)}")
except PermissionError:
    print(f"  [WARNING] Archivo Excel esta abierto en otra aplicacion.")
    print(f"  [INFO] Por favor cierra el archivo Excel y vuelve a ejecutar el script.")
    raise
except Exception as e:
    print(f"  [WARNING] No se pudo cargar Autos_122025: {e}")
    print(f"  [INFO] Continuando sin datos de polizas actuales...")
    df_autos = pd.DataFrame()

# %% Enriquecimiento: Identificar Leads con Historial

print("\n[PROCESSING] Identificando leads con historial...")
df_crm_clean = df_crm.copy()

# Identificar leads con historial solo si tenemos datos de asegurados
if not df_asegurados.empty and 'NIF_ALTER' in df_asegurados.columns:
    # Buscar columna de identificación en CRM (puede tener diferentes nombres)
    id_col = None
    for col in df_crm_clean.columns:
        if 'identificaci' in col.lower() or 'numid' in col.lower() or 'nif' in col.lower():
            id_col = col
            break

    if id_col:
        df_crm_clean['tiene_historial'] = df_crm_clean[id_col].isin(
            df_asegurados['NIF_ALTER']
        )
        leads_con_historial = df_crm_clean['tiene_historial'].sum()
        leads_sin_historial = (~df_crm_clean['tiene_historial']).sum()

        print(f"  Leads con historial: {leads_con_historial:,} ({leads_con_historial/len(df_crm_clean)*100:.1f}%)")
        print(f"  Leads sin historial (nuevos): {leads_sin_historial:,} ({leads_sin_historial/len(df_crm_clean)*100:.1f}%)")
    else:
        print(f"  [WARNING] No se encontro columna de identificacion en CRM")
        df_crm_clean['tiene_historial'] = False
else:
    print(f"  [WARNING] No hay datos de asegurados, marcando todos como sin historial")
    df_crm_clean['tiene_historial'] = False

# %% Enriquecimiento 2: Perfil Demografico (COMENTADO)

# NOTA: Seccion de enriquecimiento demografico comentada temporalmente
# Para activar: descomenta este bloque y asegúrate de tener datos procesados
"""
print_separator("ENRIQUECIMIENTO DEMOGRAFICO")

print("\n[LOADING] Datos demograficos de Clientes...")
# Cargar datos de clientes usando el nuevo sistema
try:
    df_clientes_full = load_dataset('clientes', product='motor')
    columnas_demo_clientes = ['NIF_ALTER', 'SEXO', 'FECHNACI', 'ECIVIL', 'SITULABORAL', 'PROF', 'NROHIJOS']
    # Seleccionar solo columnas disponibles
    cols_disponibles = [col for col in columnas_demo_clientes if col in df_clientes_full.columns]
    df_clientes_demo = df_clientes_full[cols_disponibles]
    print(f"  [OK] {len(df_clientes_demo):,} clientes con datos demograficos")
except Exception as e:
    print(f"  [ERROR] No se pudo cargar datos de clientes: {e}")
    df_clientes_demo = pd.DataFrame()

print("\n[LOADING] Datos demograficos de Asegurados (respaldo)...")
# Ya tenemos df_asegurados cargado arriba
columnas_demo_asegurados = ['NIF_ALTER', 'SEXO', 'FECHNACI', 'ECIVIL', 'SITULABORAL', 'PROF']
cols_disponibles_aseg = [col for col in columnas_demo_asegurados if col in df_asegurados.columns]
df_asegurados_demo = df_asegurados[cols_disponibles_aseg] if not df_asegurados.empty else pd.DataFrame()
print(f"  [OK] {len(df_asegurados_demo):,} asegurados con datos demograficos")

# Normalizar NIFs del CRM para cruce
print("\n[PROCESSING] Normalizando NIFs para cruce...")
df_crm_full['nif_limpio'] = df_crm_full['Número de identificación '].apply(
    lambda x: str(x).replace('.0', '').strip().upper() if pd.notna(x) else None
)

# CRUCE 1: Con Clientes (preferido - mejor calidad de datos)
print("\n[PROCESSING] Cruzando con base de Clientes...")
df_crm_enriched = df_crm_full.merge(
    df_clientes_demo,
    left_on='nif_limpio',
    right_on='NIF_ALTER',
    how='left',
    suffixes=('', '_clientes')
)

# Marcar origen de datos demograficos
df_crm_enriched['fuente_demo'] = df_crm_enriched['NIF_ALTER'].notna().apply(
    lambda x: 'Clientes' if x else None
)

match_clientes = df_crm_enriched['fuente_demo'].notna().sum()
print(f"  Match con Clientes: {match_clientes:,} leads ({match_clientes/len(df_crm_enriched)*100:.1f}%)")

# CRUCE 2: Con Asegurados (respaldo para sin match)
print("\n[PROCESSING] Cruzando leads sin match con Asegurados...")
sin_match_mask = df_crm_enriched['fuente_demo'].isna()
leads_sin_match = df_crm_enriched[sin_match_mask].copy()

if len(leads_sin_match) > 0:
    leads_con_match_aseg = leads_sin_match.merge(
        df_asegurados_demo,
        left_on='nif_limpio',
        right_on='NIF_ALTER',
        how='inner',
        suffixes=('', '_asegurados')
    )

    match_asegurados = len(leads_con_match_aseg)
    print(f"  Match con Asegurados: {match_asegurados:,} leads adicionales ({match_asegurados/len(df_crm_enriched)*100:.1f}%)")

    # Actualizar datos demograficos de asegurados
    for idx in leads_con_match_aseg.index:
        df_crm_enriched.loc[idx, 'SEXO'] = leads_con_match_aseg.loc[idx, 'SEXO_asegurados']
        df_crm_enriched.loc[idx, 'FECHNACI'] = leads_con_match_aseg.loc[idx, 'FECHNACI_asegurados']
        df_crm_enriched.loc[idx, 'ECIVIL'] = leads_con_match_aseg.loc[idx, 'ECIVIL_asegurados']
        df_crm_enriched.loc[idx, 'SITULABORAL'] = leads_con_match_aseg.loc[idx, 'SITULABORAL_asegurados']
        df_crm_enriched.loc[idx, 'PROF'] = leads_con_match_aseg.loc[idx, 'PROF_asegurados']
        df_crm_enriched.loc[idx, 'fuente_demo'] = 'Asegurados'

# Renombrar columnas demograficas
print("\n[PROCESSING] Procesando datos demograficos...")
df_crm_enriched.rename(columns={
    'SEXO': 'sexo_lead',
    'FECHNACI': 'fechnaci_lead',
    'ECIVIL': 'estado_civil_lead',
    'SITULABORAL': 'situacion_laboral_lead',
    'PROF': 'profesion_lead',
    'NROHIJOS': 'num_hijos_lead'+
}, inplace=True)

# Estandarizar valores de genero
def estandarizar_genero(valor):
    if pd.isna(valor):
        return 'Sin dato'
    valor_str = str(valor).strip().upper()
    if valor_str in ['VARON', 'VARÓN', 'M', 'MASCULINO']:
        return 'Masculino'
    elif valor_str in ['HEMBRA', 'F', 'FEMENINO']:
        return 'Femenino'
    else:
        return 'Sin dato'

df_crm_enriched['sexo_lead'] = df_crm_enriched['sexo_lead'].apply(estandarizar_genero)

# Calcular edad
def calcular_edad(fecha_nac):
    if pd.isna(fecha_nac):
        return None
    try:
        # Formato DD/MM/YYYY
        from datetime import datetime
        fecha = datetime.strptime(str(fecha_nac), '%d/%m/%Y')
        edad = 2026 - fecha.year
        return edad if 18 <= edad <= 100 else None
    except:
        return None

df_crm_enriched['edad_lead'] = df_crm_enriched['fechnaci_lead'].apply(calcular_edad)

# Crear rangos de edad
def asignar_rango_edad(edad):
    if pd.isna(edad):
        return 'Sin dato'
    elif edad < 26:
        return '18-25'
    elif edad < 36:
        return '26-35'
    elif edad < 46:
        return '36-45'
    elif edad < 56:
        return '46-55'
    elif edad < 66:
        return '56-65'
    else:
        return '65+'

df_crm_enriched['rango_edad_lead'] = df_crm_enriched['edad_lead'].apply(asignar_rango_edad)

# Crear generacion
def asignar_generacion(edad):
    if pd.isna(edad):
        return 'Sin dato'
    elif edad < 26:
        return 'Gen Z'
    elif edad < 41:
        return 'Millennials'
    elif edad < 57:
        return 'Gen X'
    else:
        return 'Baby Boomers'

df_crm_enriched['generacion_lead'] = df_crm_enriched['edad_lead'].apply(asignar_generacion)

# Reemplazar df_crm_full con el enriquecido
df_crm_full = df_crm_enriched.copy()

# Estadisticas de cobertura
total_con_demo = df_crm_full['fuente_demo'].notna().sum()
total_sin_demo = df_crm_full['fuente_demo'].isna().sum()
"""

# %% ANALISIS 1: Funnel de Conversion por Etapas

print_separator("1. FUNNEL DE CONVERSION POR ETAPAS")

etapa_col = 'Etapa del negocio'

if etapa_col not in df_crm_full.columns:
    print(f"[ERROR] Columna {etapa_col} no encontrada")
    raise ValueError(f"Columna {etapa_col} no encontrada")

# Contar por etapa
funnel = df_crm_full[etapa_col].value_counts().sort_index()

print(f"\n[DISTRIBUCION POR ETAPA]")
print(f"{'Etapa':<30} {'Cantidad':<12} {'%':<10} {'Barra':<30}")
print("-" * 85)

total_leads = len(df_crm_full)

for etapa, count in funnel.items():
    pct = (count / total_leads) * 100
    bar_length = int(pct / 2)  # Escala para visualizacion
    bar = '#' * bar_length
    print(f"{etapa:<30} {count:<12,} {pct:<10.2f}% {bar:<30}")

# Calcular conversion rate
emitidos = df_crm_full[df_crm_full[etapa_col] == 'Emitido'].shape[0]
perdidos = df_crm_full[df_crm_full[etapa_col] == 'Cierre perdido'].shape[0]
en_proceso = total_leads - emitidos - perdidos

print(f"\n[METRICAS CLAVE DEL FUNNEL]")
print(f"  Total Leads: {total_leads:,}")
print(f"  Emitidos (Ganados): {emitidos:,} ({emitidos/total_leads*100:.2f}%)")
print(f"  Perdidos: {perdidos:,} ({perdidos/total_leads*100:.2f}%)")
print(f"  En Proceso: {en_proceso:,} ({en_proceso/total_leads*100:.2f}%)")
print(f"\n  Conversion Rate: {emitidos/(emitidos+perdidos)*100:.2f}% (de los cerrados)")
print(f"  Win Rate: {emitidos/total_leads*100:.2f}% (del total)")

# %% ANALISIS 2: Tasas de Conversion entre Etapas

print_separator("2. TASAS DE CONVERSION ENTRE ETAPAS")

# Orden logico de etapas
etapas_orden = [
    'Lead (Autos (Nuevos))',
    'Posible cliente (Autos (Nuevos))',
    'Documentos (Autos (Nuevos))',
    'En modificación (Autos (Nuevos))',
    'Inspección  (Autos (Nuevos))',
    'Pre emisión  (Autos (Nuevos))',
    'Emitido (Autos (Nuevos))',
    'Cierre perdido (Autos (Nuevos))'
]

print(f"\n[CONVERSION ENTRE ETAPAS CONSECUTIVAS]")
print(f"{'De Etapa -> A Etapa':<50} {'Tasa':<15}")
print("-" * 70)

# Esta es una aproximacion simplificada
# Un analisis mas detallado requeriria tracking de cambios de etapa por lead
for i in range(len(etapas_orden) - 1):
    etapa_actual = etapas_orden[i]
    etapa_siguiente = etapas_orden[i + 1]

    # Contar leads en o despues de cada etapa
    if etapa_actual in funnel.index and etapa_siguiente in funnel.index:
        count_actual = funnel[etapa_actual]
        count_siguiente = funnel[etapa_siguiente]

        # Calcular aproximacion de conversion
        # Nota: esto es simplificado, el analisis real necesitaria historial
        if i < len(etapas_orden) - 2:  # No calcular para "Cierre perdido"
            print(f"{etapa_actual:<25} -> {etapa_siguiente:<25} {'(ver nota)':<15}")

print(f"\n[NOTA] Para tasas exactas entre etapas se requiere historial de cambios")
print(f"       por lead. Los datos actuales muestran estado final de cada lead.")

# %% ANALISIS 3: Tiempos de Conversion

print_separator("3. TIEMPOS DE CONVERSION")

tiempo_col = 'Tiempo promedio venta Autos (HH:mm:ss)'

if tiempo_col in df_crm_full.columns:
    print(f"\n[TIEMPO PROMEDIO DE VENTA]")

    # Convertir tiempos a minutos
    df_crm_full['tiempo_minutos'] = df_crm_full[tiempo_col].apply(parse_time_duration)

    # Filtrar solo emitidos con tiempo valido
    emitidos_con_tiempo = df_crm_full[
        (df_crm_full[etapa_col] == 'Emitido') &
        (df_crm_full['tiempo_minutos'].notna())
    ]

    if len(emitidos_con_tiempo) > 0:
        tiempo_promedio = emitidos_con_tiempo['tiempo_minutos'].mean()
        tiempo_mediano = emitidos_con_tiempo['tiempo_minutos'].median()
        tiempo_min = emitidos_con_tiempo['tiempo_minutos'].min()
        tiempo_max = emitidos_con_tiempo['tiempo_minutos'].max()

        print(f"  Polizas emitidas con tiempo registrado: {len(emitidos_con_tiempo):,}")
        print(f"  Tiempo promedio: {tiempo_promedio/60:.1f} horas ({tiempo_promedio/60/24:.1f} dias)")
        print(f"  Tiempo mediano: {tiempo_mediano/60:.1f} horas ({tiempo_mediano/60/24:.1f} dias)")
        print(f"  Tiempo minimo: {tiempo_min/60:.1f} horas")
        print(f"  Tiempo maximo: {tiempo_max/60:.1f} horas ({tiempo_max/60/24:.1f} dias)")

        # Distribucion de tiempos
        print(f"\n  [DISTRIBUCION DE TIEMPOS]")
        bins = [0, 24*60, 48*60, 72*60, 7*24*60, 30*24*60, float('inf')]
        labels = ['<24h', '24-48h', '48-72h', '3-7 dias', '1-4 semanas', '>4 semanas']

        emitidos_con_tiempo['rango_tiempo'] = pd.cut(
            emitidos_con_tiempo['tiempo_minutos'],
            bins=bins,
            labels=labels
        )

        dist_tiempos = emitidos_con_tiempo['rango_tiempo'].value_counts().sort_index()

        for rango, count in dist_tiempos.items():
            pct = (count / len(emitidos_con_tiempo)) * 100
            print(f"    {rango:<15}: {count:>5,} ({pct:>5.1f}%)")

# %% ANALISIS 4: Tiempo en Cada Etapa

print_separator("4. TIEMPO EN CADA ETAPA")

# Columnas de tiempo acumulativo por etapa
tiempo_etapas = {
    'Lead': 'Cumulative time in "Lead (Autos (Nuevos))" (HH:mm:ss)',
    'Posible cliente': 'Cumulative time in "Posible cliente (Autos (Nuevos))" (HH:mm:ss)',
    'Documentos': 'Cumulative time in "Documentos (Autos (Nuevos))" (HH:mm:ss)',
    'Inspección': 'Cumulative time in "Inspección  (Autos (Nuevos))" (HH:mm:ss)',
    'Pre emisión': 'Cumulative time in "Pre emisión  (Autos (Nuevos))" (HH:mm:ss)',
    'Emitido': 'Cumulative time in "Emitido (Autos (Nuevos))" (HH:mm:ss)'
}

print(f"\n[TIEMPO ACUMULADO POR ETAPA - Solo leads que pasaron por esa etapa]")
print(f"{'Etapa':<20} {'Leads':<10} {'Tiempo Promedio':<20} {'Mediana':<15}")
print("-" * 75)

for etapa, col in tiempo_etapas.items():
    if col in df_crm_full.columns:
        df_crm_full[f'{etapa}_minutos'] = df_crm_full[col].apply(parse_time_duration)

        # Filtrar solo leads que pasaron por esta etapa (tienen tiempo registrado)
        leads_etapa = df_crm_full[df_crm_full[f'{etapa}_minutos'].notna()]

        if len(leads_etapa) > 0:
            promedio = leads_etapa[f'{etapa}_minutos'].mean()
            mediana = leads_etapa[f'{etapa}_minutos'].median()

            promedio_horas = promedio / 60
            mediana_horas = mediana / 60

            print(f"{etapa:<20} {len(leads_etapa):<10,} {promedio_horas:<20.1f}h {mediana_horas:<15.1f}h")

# %% ANALISIS 5: Canales UTM

print_separator("5. ANALISIS DE CANALES UTM")

fuente_col = 'Fuente UTM'
medio_col = 'Medio UTM'
campana_col = 'Campaña UTM'

if fuente_col in df_crm_full.columns:
    print(f"\n[TOP FUENTES DE TRAFICO]")
    top_fuentes = df_crm_full[fuente_col].value_counts().head(10)

    print(f"{'Fuente':<20} {'Leads':<10} {'%':<10}")
    print("-" * 45)

    for fuente, count in top_fuentes.items():
        pct = (count / len(df_crm_full)) * 100
        print(f"{str(fuente):<20} {count:<10,} {pct:<10.2f}%")

if medio_col in df_crm_full.columns:
    print(f"\n[TOP MEDIOS DE MARKETING]")
    top_medios = df_crm_full[medio_col].value_counts().head(10)

    print(f"{'Medio':<20} {'Leads':<10} {'%':<10}")
    print("-" * 45)

    for medio, count in top_medios.items():
        pct = (count / len(df_crm_full)) * 100
        print(f"{str(medio):<20} {count:<10,} {pct:<10.2f}%")

# %% Conversion Rate por Fuente

if fuente_col in df_crm_full.columns:
    print(f"\n[CONVERSION RATE POR FUENTE]")
    print(f"{'Fuente':<20} {'Total':<10} {'Emitidos':<12} {'Conv Rate':<12}")
    print("-" * 60)

    for fuente in top_fuentes.head(5).index:
        leads_fuente = df_crm_full[df_crm_full[fuente_col] == fuente]
        total_fuente = len(leads_fuente)
        emitidos_fuente = len(leads_fuente[leads_fuente[etapa_col] == 'Emitido'])

        if total_fuente > 0:
            conv_rate = (emitidos_fuente / total_fuente) * 100
            print(f"{str(fuente):<20} {total_fuente:<10,} {emitidos_fuente:<12,} {conv_rate:<12.2f}%")

# %% ANALISIS 6: Motivos de Perdida

print_separator("6. MOTIVOS DE PERDIDA")

motivo_col = 'Motivos perdidos (autos)'

if motivo_col in df_crm_full.columns:
    perdidos_df = df_crm_full[df_crm_full[etapa_col] == 'Cierre perdido']

    print(f"\n[TOP MOTIVOS DE CIERRE PERDIDO]")
    print(f"Total de cierres perdidos: {len(perdidos_df):,}\n")

    motivos = perdidos_df[motivo_col].value_counts().head(10)

    print(f"{'Motivo':<40} {'Cantidad':<12} {'%':<10}")
    print("-" * 70)

    for motivo, count in motivos.items():
        pct = (count / len(perdidos_df)) * 100
        motivo_str = str(motivo)[:37] + '...' if len(str(motivo)) > 40 else str(motivo)
        print(f"{motivo_str:<40} {count:<12,} {pct:<10.2f}%")

# %% ANALISIS 7: Comparativa Leads con/sin Historial

print_separator("7. COMPARATIVA: LEADS CON VS SIN HISTORIAL")

# Enriquecer df_crm_full con flag de historial
df_crm_full['tiene_historial'] = df_crm_full['Número de identificación '].apply(
    lambda x: str(x).replace('.0', '').strip().upper()
).isin(df_asegurados['NIF_ALTER'])

con_hist = df_crm_full[df_crm_full['tiene_historial']]
sin_hist = df_crm_full[~df_crm_full['tiene_historial']]

print(f"\n[METRICAS COMPARATIVAS]")
print(f"{'Metrica':<30} {'Con Historial':<20} {'Sin Historial':<20}")
print("-" * 75)

# Total leads
print(f"{'Total Leads':<30} {len(con_hist):<20,} {len(sin_hist):<20,}")

# Emitidos
emit_con = len(con_hist[con_hist[etapa_col] == 'Emitido'])
emit_sin = len(sin_hist[sin_hist[etapa_col] == 'Emitido'])
print(f"{'Emitidos':<30} {emit_con:<20,} {emit_sin:<20,}")

# Conversion rate
conv_con = (emit_con / len(con_hist)) * 100 if len(con_hist) > 0 else 0
conv_sin = (emit_sin / len(sin_hist)) * 100 if len(sin_hist) > 0 else 0
print(f"{'Conversion Rate':<30} {conv_con:<20.2f}% {conv_sin:<20.2f}%")

# Tiempo promedio (solo emitidos)
if 'tiempo_minutos' in df_crm_full.columns:
    tiempo_con = con_hist[
        (con_hist[etapa_col] == 'Emitido') &
        (con_hist['tiempo_minutos'].notna())
    ]['tiempo_minutos'].mean()

    tiempo_sin = sin_hist[
        (sin_hist[etapa_col] == 'Emitido') &
        (sin_hist['tiempo_minutos'].notna())
    ]['tiempo_minutos'].mean()

    if not np.isnan(tiempo_con):
        print(f"{'Tiempo Promedio (dias)':<30} {tiempo_con/60/24:<20.1f} {tiempo_sin/60/24:<20.1f}")

print(f"\n[INTERPRETACION]")
if conv_con > conv_sin:
    dif = conv_con - conv_sin
    print(f"  - Leads con historial tienen {dif:.1f}pp mas de conversion")
    print(f"  - Son clientes conocidos que regresan (mayor probabilidad de cierre)")
else:
    dif = conv_sin - conv_con
    print(f"  - Leads sin historial tienen {dif:.1f}pp mas de conversion")
    print(f"  - Pueden ser clientes nuevos mas motivados")

# %% ANALISIS 8: Desempeño por Vendedor (Propietario del Negocio)

print_separator("8. DESEMPEÑO POR VENDEDOR")

propietario_col = 'Propietario del negocio'

if propietario_col in df_crm_full.columns:
    print(f"\n[ANALISIS DE CONVERSION POR VENDEDOR]")

    # Crear dataframe de metricas por vendedor
    vendedores_stats = []

    for vendedor in df_crm_full[propietario_col].unique():
        if pd.notna(vendedor):
            leads_vendedor = df_crm_full[df_crm_full[propietario_col] == vendedor]
            total_leads = len(leads_vendedor)

            # Contar emitidos
            emitidos_vendedor = len(leads_vendedor[leads_vendedor[etapa_col] == 'Emitido'])

            # Contar perdidos
            perdidos_vendedor = len(leads_vendedor[leads_vendedor[etapa_col] == 'Cierre perdido'])

            # Calcular conversion rate (de los cerrados)
            cerrados = emitidos_vendedor + perdidos_vendedor
            conv_rate = (emitidos_vendedor / cerrados * 100) if cerrados > 0 else 0

            # Win rate (del total)
            win_rate = (emitidos_vendedor / total_leads * 100) if total_leads > 0 else 0

            # Tiempo promedio (solo emitidos con tiempo valido)
            tiempo_promedio = np.nan
            if 'tiempo_minutos' in df_crm_full.columns:
                emitidos_con_tiempo = leads_vendedor[
                    (leads_vendedor[etapa_col] == 'Emitido') &
                    (leads_vendedor['tiempo_minutos'].notna())
                ]
                if len(emitidos_con_tiempo) > 0:
                    tiempo_promedio = emitidos_con_tiempo['tiempo_minutos'].mean()

            vendedores_stats.append({
                'Vendedor': vendedor,
                'Total_Leads': total_leads,
                'Emitidos': emitidos_vendedor,
                'Perdidos': perdidos_vendedor,
                'En_Proceso': total_leads - emitidos_vendedor - perdidos_vendedor,
                'Conversion_Rate': conv_rate,
                'Win_Rate': win_rate,
                'Tiempo_Promedio_dias': tiempo_promedio / 60 / 24 if not np.isnan(tiempo_promedio) else np.nan
            })

    # Convertir a DataFrame y ordenar por conversion rate
    df_vendedores = pd.DataFrame(vendedores_stats)
    df_vendedores = df_vendedores.sort_values('Conversion_Rate', ascending=False)

    # Mostrar TOP 15 vendedores por conversion rate
    print(f"\n[TOP 15 VENDEDORES POR CONVERSION RATE]")
    print(f"{'Vendedor':<35} {'Leads':<8} {'Emitidos':<10} {'Conv Rate':<12} {'Win Rate':<12}")
    print("-" * 85)

    for idx, row in df_vendedores.head(15).iterrows():
        vendedor_str = str(row['Vendedor'])[:32] + '...' if len(str(row['Vendedor'])) > 35 else str(row['Vendedor'])
        print(f"{vendedor_str:<35} {row['Total_Leads']:<8,} {row['Emitidos']:<10,} "
              f"{row['Conversion_Rate']:<12.2f}% {row['Win_Rate']:<12.2f}%")

    # Mostrar vendedores con mas leads emitidos
    print(f"\n[TOP 15 VENDEDORES POR CANTIDAD DE EMISIONES]")
    df_vendedores_emitidos = df_vendedores.sort_values('Emitidos', ascending=False)

    print(f"{'Vendedor':<35} {'Leads':<8} {'Emitidos':<10} {'Conv Rate':<12} {'Win Rate':<12}")
    print("-" * 85)

    for idx, row in df_vendedores_emitidos.head(15).iterrows():
        vendedor_str = str(row['Vendedor'])[:32] + '...' if len(str(row['Vendedor'])) > 35 else str(row['Vendedor'])
        print(f"{vendedor_str:<35} {row['Total_Leads']:<8,} {row['Emitidos']:<10,} "
              f"{row['Conversion_Rate']:<12.2f}% {row['Win_Rate']:<12.2f}%")

    # Estadisticas generales de vendedores
    print(f"\n[ESTADISTICAS GENERALES DE VENDEDORES]")
    print(f"  Total de vendedores: {len(df_vendedores):,}")
    print(f"  Conversion rate promedio: {df_vendedores['Conversion_Rate'].mean():.2f}%")
    print(f"  Conversion rate mediano: {df_vendedores['Conversion_Rate'].median():.2f}%")
    print(f"  Win rate promedio: {df_vendedores['Win_Rate'].mean():.2f}%")
    print(f"  Leads promedio por vendedor: {df_vendedores['Total_Leads'].mean():.1f}")
    print(f"  Emitidos promedio por vendedor: {df_vendedores['Emitidos'].mean():.1f}")

    # Distribucion de conversion rates
    print(f"\n[DISTRIBUCION DE CONVERSION RATES]")
    bins = [0, 10, 20, 30, 40, 50, 60, 70, 80, 90, 100]
    labels = ['0-10%', '10-20%', '20-30%', '30-40%', '40-50%', '50-60%', '60-70%', '70-80%', '80-90%', '90-100%']

    df_vendedores['rango_conv'] = pd.cut(df_vendedores['Conversion_Rate'], bins=bins, labels=labels)
    dist_conv = df_vendedores['rango_conv'].value_counts().sort_index()

    for rango, count in dist_conv.items():
        pct = (count / len(df_vendedores)) * 100
        print(f"  {rango:<12}: {count:>4,} vendedores ({pct:>5.1f}%)")

    # Tiempo promedio por vendedor (top 10 mas rapidos con mas de 5 emisiones)
    if 'tiempo_minutos' in df_crm_full.columns:
        df_vendedores_tiempo = df_vendedores[df_vendedores['Emitidos'] >= 5].copy()
        df_vendedores_tiempo = df_vendedores_tiempo[df_vendedores_tiempo['Tiempo_Promedio_dias'].notna()]
        df_vendedores_tiempo = df_vendedores_tiempo.sort_values('Tiempo_Promedio_dias')

        if len(df_vendedores_tiempo) > 0:
            print(f"\n[TOP 10 VENDEDORES MAS RAPIDOS EN CIERRE (min. 5 emisiones)]")
            print(f"{'Vendedor':<35} {'Emitidos':<10} {'Tiempo Prom':<15}")
            print("-" * 65)

            for idx, row in df_vendedores_tiempo.head(10).iterrows():
                vendedor_str = str(row['Vendedor'])[:32] + '...' if len(str(row['Vendedor'])) > 35 else str(row['Vendedor'])
                print(f"{vendedor_str:<35} {row['Emitidos']:<10,} {row['Tiempo_Promedio_dias']:<15.1f} dias")

    print(f"\n[INTERPRETACION]")
    mejor_vendedor = df_vendedores.iloc[0]
    print(f"  - Mejor conversion rate: {mejor_vendedor['Vendedor']} con {mejor_vendedor['Conversion_Rate']:.1f}%")

    mas_productivo = df_vendedores_emitidos.iloc[0]
    print(f"  - Mas productivo: {mas_productivo['Vendedor']} con {mas_productivo['Emitidos']:,} polizas emitidas")

    # Identificar vendedores que necesitan apoyo (conversion rate < promedio y mas de 20 leads)
    promedio_conv = df_vendedores['Conversion_Rate'].mean()
    vendedores_apoyo = df_vendedores[
        (df_vendedores['Conversion_Rate'] < promedio_conv) &
        (df_vendedores['Total_Leads'] >= 20)
    ]

    if len(vendedores_apoyo) > 0:
        print(f"  - {len(vendedores_apoyo)} vendedores con conversion por debajo del promedio ({promedio_conv:.1f}%) y suficiente volumen")
        print(f"    (Oportunidad de mejora con capacitacion o coaching)")

# %% ANALISIS 9: Impacto de Antigüedad en Conversión

print_separator("9. IMPACTO DE ANTIGUEDAD EN CONVERSION")

print("\n[PROCESAMIENTO] Cruzando CRM con base de polizas actuales...")

# Normalizar NIFs para el cruce
df_crm_full['nif_normalizado'] = df_crm_full['Número de identificación '].apply(
    lambda x: str(x).replace('.0', '').strip().upper() if pd.notna(x) else None
)

df_autos['nif_normalizado'] = df_autos['NUMID'].apply(
    lambda x: str(x).replace('.0', '').strip().upper() if pd.notna(x) else None
)

# Verificar nombre de columna de antiguedad (puede tener encoding issues)
col_antiguedad = None
for col in df_autos.columns:
    if 'antig' in col.lower():
        col_antiguedad = col
        break

if col_antiguedad is None:
    print("[ERROR] No se encontró columna de Antigüedad en autos_122025")
    raise ValueError("Columna de Antigüedad no encontrada")

print(f"  Usando columna: {col_antiguedad}")

# Obtener antigüedad promedio por cliente (puede tener varias polizas)
df_autos_antiguedad = df_autos.groupby('nif_normalizado').agg({
    col_antiguedad: 'mean'  # Promedio si tiene multiples polizas
}).reset_index()

df_autos_antiguedad.rename(columns={col_antiguedad: 'antiguedad_cliente'}, inplace=True)

# Cruzar CRM con antigüedad
df_crm_antiguedad = df_crm_full.merge(
    df_autos_antiguedad,
    on='nif_normalizado',
    how='left'
)

# Clasificar leads
df_crm_antiguedad['tiene_antiguedad'] = df_crm_antiguedad['antiguedad_cliente'].notna()

# Crear segmentos de antigüedad
def asignar_segmento_antiguedad(antiguedad):
    if pd.isna(antiguedad):
        return 'Sin antigüedad'
    elif antiguedad == 0:
        return 'Cliente nuevo (0 años)'
    elif antiguedad < 1:
        return 'Menos de 1 año'
    elif antiguedad < 2:
        return '1-2 años'
    elif antiguedad < 5:
        return '2-5 años'
    elif antiguedad < 10:
        return '5-10 años'
    else:
        return '10+ años'

df_crm_antiguedad['segmento_antiguedad'] = df_crm_antiguedad['antiguedad_cliente'].apply(
    asignar_segmento_antiguedad
)

# Estadisticas de cruce
leads_con_antiguedad = df_crm_antiguedad['tiene_antiguedad'].sum()
leads_sin_antiguedad = (~df_crm_antiguedad['tiene_antiguedad']).sum()

print(f"  Leads con antigüedad identificada: {leads_con_antiguedad:,} ({leads_con_antiguedad/len(df_crm_antiguedad)*100:.1f}%)")
print(f"  Leads sin antigüedad (nuevos): {leads_sin_antiguedad:,} ({leads_sin_antiguedad/len(df_crm_antiguedad)*100:.1f}%)")

# Analisis comparativo: Con vs Sin Antigüedad
print(f"\n[COMPARATIVA: LEADS CON VS SIN ANTIGUEDAD]")

con_antig = df_crm_antiguedad[df_crm_antiguedad['tiene_antiguedad']]
sin_antig = df_crm_antiguedad[~df_crm_antiguedad['tiene_antiguedad']]

print(f"{'Metrica':<30} {'Con Antigüedad':<20} {'Sin Antigüedad':<20} {'Diferencia':<15}")
print("-" * 90)

# Total leads
print(f"{'Total Leads':<30} {len(con_antig):<20,} {len(sin_antig):<20,} {'':<15}")

# Emitidos
emit_con_antig = len(con_antig[con_antig[etapa_col] == 'Emitido'])
emit_sin_antig = len(sin_antig[sin_antig[etapa_col] == 'Emitido'])
print(f"{'Emitidos':<30} {emit_con_antig:<20,} {emit_sin_antig:<20,} {'':<15}")

# Conversion rate
conv_con_antig = (emit_con_antig / len(con_antig)) * 100 if len(con_antig) > 0 else 0
conv_sin_antig = (emit_sin_antig / len(sin_antig)) * 100 if len(sin_antig) > 0 else 0
dif_conv = conv_con_antig - conv_sin_antig
print(f"{'Conversion Rate':<30} {conv_con_antig:<20.2f}% {conv_sin_antig:<20.2f}% {dif_conv:+.2f}pp")

# Perdidos
perd_con_antig = len(con_antig[con_antig[etapa_col] == 'Cierre perdido'])
perd_sin_antig = len(sin_antig[sin_antig[etapa_col] == 'Cierre perdido'])
print(f"{'Perdidos':<30} {perd_con_antig:<20,} {perd_sin_antig:<20,} {'':<15}")

# Tasa de perdida
tasa_perd_con = (perd_con_antig / len(con_antig)) * 100 if len(con_antig) > 0 else 0
tasa_perd_sin = (perd_sin_antig / len(sin_antig)) * 100 if len(sin_antig) > 0 else 0
dif_perd = tasa_perd_con - tasa_perd_sin
print(f"{'Tasa de Perdida':<30} {tasa_perd_con:<20.2f}% {tasa_perd_sin:<20.2f}% {dif_perd:+.2f}pp")

# Tiempo promedio (solo emitidos)
if 'tiempo_minutos' in df_crm_antiguedad.columns:
    tiempo_con_antig = con_antig[
        (con_antig[etapa_col] == 'Emitido') &
        (con_antig['tiempo_minutos'].notna())
    ]['tiempo_minutos'].mean()

    tiempo_sin_antig = sin_antig[
        (sin_antig[etapa_col] == 'Emitido') &
        (sin_antig['tiempo_minutos'].notna())
    ]['tiempo_minutos'].mean()

    if not np.isnan(tiempo_con_antig) and not np.isnan(tiempo_sin_antig):
        dif_tiempo = tiempo_con_antig - tiempo_sin_antig
        print(f"{'Tiempo Promedio (dias)':<30} {tiempo_con_antig/60/24:<20.1f} {tiempo_sin_antig/60/24:<20.1f} {dif_tiempo/60/24:+.1f}")

# Analisis por segmento de antigüedad - SIMPLIFICADO
print(f"\n[CONVERSION POR SEGMENTO DE ANTIGUEDAD - COMPARATIVA PRINCIPAL]")

# Crear clasificación simplificada: Nuevos (0 o NULL) vs Con Historial (>0)
df_crm_antiguedad['segmento_simple'] = df_crm_antiguedad['antiguedad_cliente'].apply(
    lambda x: 'Clientes Nuevos' if pd.isna(x) or x == 0 else 'Clientes con Historial'
)

print(f"{'Segmento':<25} {'Total':<10} {'Emitidos':<10} {'Conv Rate':<12} {'Perdidos':<10} {'Tasa Perd':<12}")
print("-" * 85)

segmentos_stats = []

for segmento in ['Clientes Nuevos', 'Clientes con Historial']:
    leads_seg = df_crm_antiguedad[df_crm_antiguedad['segmento_simple'] == segmento]

    if len(leads_seg) > 0:
        total_seg = len(leads_seg)
        emit_seg = len(leads_seg[leads_seg[etapa_col] == 'Emitido'])
        perd_seg = len(leads_seg[leads_seg[etapa_col] == 'Cierre perdido'])

        conv_seg = (emit_seg / total_seg) * 100 if total_seg > 0 else 0
        tasa_perd_seg = (perd_seg / total_seg) * 100 if total_seg > 0 else 0

        print(f"{segmento:<25} {total_seg:<10,} {emit_seg:<10,} {conv_seg:<12.2f}% {perd_seg:<10,} {tasa_perd_seg:<12.2f}%")

        segmentos_stats.append({
            'Segmento': segmento,
            'Total': total_seg,
            'Emitidos': emit_seg,
            'Conversion_Rate': conv_seg
        })

# Desglose detallado de clientes con historial
print(f"\n[DESGLOSE: CLIENTES CON HISTORIAL POR AÑOS DE ANTIGUEDAD]")

# Orden lógico de segmentos (solo los que tienen antigüedad > 0)
orden_segmentos_historial = [
    'Menos de 1 año',
    '1-2 años',
    '2-5 años',
    '5-10 años',
    '10+ años'
]

print(f"{'Segmento':<25} {'Total':<10} {'Emitidos':<10} {'Conv Rate':<12} {'Perdidos':<10} {'Tasa Perd':<12}")
print("-" * 85)

for segmento in orden_segmentos_historial:
    leads_seg = df_crm_antiguedad[df_crm_antiguedad['segmento_antiguedad'] == segmento]

    if len(leads_seg) > 0:
        total_seg = len(leads_seg)
        emit_seg = len(leads_seg[leads_seg[etapa_col] == 'Emitido'])
        perd_seg = len(leads_seg[leads_seg[etapa_col] == 'Cierre perdido'])

        conv_seg = (emit_seg / total_seg) * 100 if total_seg > 0 else 0
        tasa_perd_seg = (perd_seg / total_seg) * 100 if total_seg > 0 else 0

        print(f"{segmento:<25} {total_seg:<10,} {emit_seg:<10,} {conv_seg:<12.2f}% {perd_seg:<10,} {tasa_perd_seg:<12.2f}%")

# Estadisticas de antigüedad en clientes con antigüedad
if len(con_antig) > 0:
    print(f"\n[ESTADISTICAS DE ANTIGUEDAD (Solo clientes con antigüedad)]")
    print(f"  Antigüedad promedio: {con_antig['antiguedad_cliente'].mean():.1f} años")
    print(f"  Antigüedad mediana: {con_antig['antiguedad_cliente'].median():.1f} años")
    print(f"  Antigüedad minima: {con_antig['antiguedad_cliente'].min():.1f} años")
    print(f"  Antigüedad maxima: {con_antig['antiguedad_cliente'].max():.1f} años")

    # Distribución de antigüedad
    print(f"\n  [DISTRIBUCION DE ANTIGUEDAD]")
    dist_antig = df_crm_antiguedad['segmento_antiguedad'].value_counts()

    for segmento in orden_segmentos:
        if segmento in dist_antig.index:
            count = dist_antig[segmento]
            pct = (count / len(df_crm_antiguedad)) * 100
            bar_length = int(pct / 2)
            bar = '#' * bar_length
            print(f"    {segmento:<25}: {count:>6,} ({pct:>5.1f}%) {bar}")

# Interpretación
print(f"\n[INTERPRETACION]")

# Obtener métricas de los dos grupos principales
if len(segmentos_stats) == 2:
    df_seg_stats = pd.DataFrame(segmentos_stats)
    nuevos = df_seg_stats[df_seg_stats['Segmento'] == 'Clientes Nuevos'].iloc[0]
    historial = df_seg_stats[df_seg_stats['Segmento'] == 'Clientes con Historial'].iloc[0]

    dif_conv_seg = historial['Conversion_Rate'] - nuevos['Conversion_Rate']

    if historial['Conversion_Rate'] > nuevos['Conversion_Rate']:
        print(f"  >> Clientes CON HISTORIAL tienen {abs(dif_conv_seg):.1f}pp MAS de conversion que nuevos")
        print(f"     - Conversion: {historial['Conversion_Rate']:.2f}% (con historial) vs {nuevos['Conversion_Rate']:.2f}% (nuevos)")
        print(f"     - La relacion existente facilita el cierre de ventas")
        print(f"     - Mayor confianza y conocimiento de la marca")
    else:
        print(f"  >> Clientes NUEVOS tienen {abs(dif_conv_seg):.1f}pp MAS de conversion que con historial")
        print(f"     - Conversion: {nuevos['Conversion_Rate']:.2f}% (nuevos) vs {historial['Conversion_Rate']:.2f}% (con historial)")
        print(f"     - Clientes nuevos estan mas motivados para contratar")
        print(f"     - Menor resistencia al cambio")

    # Volúmenes
    total_emitidos = nuevos['Emitidos'] + historial['Emitidos']
    pct_nuevos = (nuevos['Emitidos'] / total_emitidos) * 100
    pct_historial = (historial['Emitidos'] / total_emitidos) * 100

    print(f"\n  >> Distribucion de polizas emitidas:")
    print(f"     - Clientes Nuevos: {nuevos['Emitidos']:,} polizas ({pct_nuevos:.1f}% del total)")
    print(f"     - Clientes con Historial: {historial['Emitidos']:,} polizas ({pct_historial:.1f}% del total)")
    print(f"     - Total: {total_emitidos:,} polizas")

    # Composición de "Clientes Nuevos"
    sin_antig_count = df_crm_antiguedad[df_crm_antiguedad['segmento_antiguedad'] == 'Sin antigüedad'].shape[0]
    cero_antig_count = df_crm_antiguedad[df_crm_antiguedad['segmento_antiguedad'] == 'Cliente nuevo (0 años)'].shape[0]

    print(f"\n  >> Composicion de 'Clientes Nuevos' ({nuevos['Total']:,} leads):")
    print(f"     - Sin antigüedad identificada: {sin_antig_count:,} leads ({sin_antig_count/nuevos['Total']*100:.1f}%)")
    print(f"     - Con antigüedad = 0 años: {cero_antig_count:,} leads ({cero_antig_count/nuevos['Total']*100:.1f}%)")

# %% ANALISIS 10: Intermediarios de los Leads

print_separator("10. ANALISIS DE INTERMEDIARIOS")

print("\n[PROCESAMIENTO] Identificando intermediarios de los leads...")

# Verificar si existe columna INTERMEDIARIO en autos
if 'INTERMEDIARIO' in df_autos.columns:
    # Obtener intermediario por cliente (puede tener varias polizas, tomamos la mas frecuente)
    df_autos_intermediario = df_autos.groupby('nif_normalizado').agg({
        'INTERMEDIARIO': lambda x: x.mode()[0] if len(x.mode()) > 0 else None,
        'CLAVE': lambda x: x.mode()[0] if len(x.mode()) > 0 else None  # Codigo del intermediario
    }).reset_index()

    # Cruzar con CRM
    df_crm_intermediario = df_crm_antiguedad.merge(
        df_autos_intermediario,
        on='nif_normalizado',
        how='left'
    )

    # Identificar leads con intermediario
    df_crm_intermediario['tiene_intermediario'] = df_crm_intermediario['INTERMEDIARIO'].notna()

    leads_con_inter = df_crm_intermediario['tiene_intermediario'].sum()
    leads_sin_inter = (~df_crm_intermediario['tiene_intermediario']).sum()

    print(f"  Leads con intermediario identificado: {leads_con_inter:,} ({leads_con_inter/len(df_crm_intermediario)*100:.1f}%)")
    print(f"  Leads sin intermediario: {leads_sin_inter:,} ({leads_sin_inter/len(df_crm_intermediario)*100:.1f}%)")

    # Comparativa: Con vs Sin Intermediario
    print(f"\n[COMPARATIVA: LEADS CON VS SIN INTERMEDIARIO]")

    con_inter = df_crm_intermediario[df_crm_intermediario['tiene_intermediario']]
    sin_inter = df_crm_intermediario[~df_crm_intermediario['tiene_intermediario']]

    print(f"{'Metrica':<30} {'Con Intermediario':<20} {'Sin Intermediario':<20} {'Diferencia':<15}")
    print("-" * 90)

    # Total leads
    print(f"{'Total Leads':<30} {len(con_inter):<20,} {len(sin_inter):<20,} {'':<15}")

    # Emitidos
    emit_con_inter = len(con_inter[con_inter[etapa_col] == 'Emitido'])
    emit_sin_inter = len(sin_inter[sin_inter[etapa_col] == 'Emitido'])
    print(f"{'Emitidos':<30} {emit_con_inter:<20,} {emit_sin_inter:<20,} {'':<15}")

    # Conversion rate
    conv_con_inter = (emit_con_inter / len(con_inter)) * 100 if len(con_inter) > 0 else 0
    conv_sin_inter = (emit_sin_inter / len(sin_inter)) * 100 if len(sin_inter) > 0 else 0
    dif_conv_inter = conv_con_inter - conv_sin_inter
    print(f"{'Conversion Rate':<30} {conv_con_inter:<20.2f}% {conv_sin_inter:<20.2f}% {dif_conv_inter:+.2f}pp")

    # Top 15 Intermediarios por volumen de leads
    print(f"\n[TOP 15 INTERMEDIARIOS POR CANTIDAD DE LEADS]")
    top_intermediarios = con_inter['INTERMEDIARIO'].value_counts().head(15)

    print(f"{'Intermediario':<40} {'Leads':<10} {'%':<10}")
    print("-" * 65)

    for intermediario, count in top_intermediarios.items():
        pct = (count / len(con_inter)) * 100
        inter_str = str(intermediario)[:37] + '...' if len(str(intermediario)) > 40 else str(intermediario)
        print(f"{inter_str:<40} {count:<10,} {pct:<10.2f}%")

    # Conversion rate por intermediario (top 15 con mas leads)
    print(f"\n[CONVERSION RATE POR INTERMEDIARIO (Top 15)]")
    print(f"{'Intermediario':<40} {'Leads':<8} {'Emitidos':<10} {'Conv Rate':<12}")
    print("-" * 75)

    intermediarios_stats = []

    for intermediario in top_intermediarios.head(15).index:
        leads_inter = con_inter[con_inter['INTERMEDIARIO'] == intermediario]
        total_inter = len(leads_inter)
        emit_inter = len(leads_inter[leads_inter[etapa_col] == 'Emitido'])
        conv_inter = (emit_inter / total_inter) * 100 if total_inter > 0 else 0

        inter_str = str(intermediario)[:37] + '...' if len(str(intermediario)) > 40 else str(intermediario)
        print(f"{inter_str:<40} {total_inter:<8,} {emit_inter:<10,} {conv_inter:<12.2f}%")

        intermediarios_stats.append({
            'Intermediario': intermediario,
            'Leads': total_inter,
            'Emitidos': emit_inter,
            'Conversion_Rate': conv_inter
        })

    # Matriz: Antiguedad vs Intermediario
    print(f"\n[CRUCE: ANTIGUEDAD Y INTERMEDIARIO]")

    # Leads con ambos datos
    con_ambos = df_crm_intermediario[
        (df_crm_intermediario['tiene_intermediario']) &
        (df_crm_intermediario['tiene_antiguedad'])
    ]

    solo_inter = df_crm_intermediario[
        (df_crm_intermediario['tiene_intermediario']) &
        (~df_crm_intermediario['tiene_antiguedad'])
    ]

    solo_antig = df_crm_intermediario[
        (~df_crm_intermediario['tiene_intermediario']) &
        (df_crm_intermediario['tiene_antiguedad'])
    ]

    ninguno = df_crm_intermediario[
        (~df_crm_intermediario['tiene_intermediario']) &
        (~df_crm_intermediario['tiene_antiguedad'])
    ]

    print(f"{'Segmento':<35} {'Leads':<10} {'Emitidos':<10} {'Conv Rate':<12}")
    print("-" * 72)

    # Con ambos
    emit_ambos = len(con_ambos[con_ambos[etapa_col] == 'Emitido'])
    conv_ambos = (emit_ambos / len(con_ambos)) * 100 if len(con_ambos) > 0 else 0
    print(f"{'Con Intermediario + Antiguedad':<35} {len(con_ambos):<10,} {emit_ambos:<10,} {conv_ambos:<12.2f}%")

    # Solo intermediario
    emit_solo_inter = len(solo_inter[solo_inter[etapa_col] == 'Emitido'])
    conv_solo_inter = (emit_solo_inter / len(solo_inter)) * 100 if len(solo_inter) > 0 else 0
    print(f"{'Solo Intermediario (sin antiguedad)':<35} {len(solo_inter):<10,} {emit_solo_inter:<10,} {conv_solo_inter:<12.2f}%")

    # Solo antiguedad
    emit_solo_antig = len(solo_antig[solo_antig[etapa_col] == 'Emitido'])
    conv_solo_antig = (emit_solo_antig / len(solo_antig)) * 100 if len(solo_antig) > 0 else 0
    print(f"{'Solo Antiguedad (sin intermediario)':<35} {len(solo_antig):<10,} {emit_solo_antig:<10,} {conv_solo_antig:<12.2f}%")

    # Ninguno
    emit_ninguno = len(ninguno[ninguno[etapa_col] == 'Emitido'])
    conv_ninguno = (emit_ninguno / len(ninguno)) * 100 if len(ninguno) > 0 else 0
    print(f"{'Sin Intermediario ni Antiguedad':<35} {len(ninguno):<10,} {emit_ninguno:<10,} {conv_ninguno:<12.2f}%")

    # Interpretacion
    print(f"\n[INTERPRETACION]")
    print(f"  >> Del total de leads, {leads_con_inter/len(df_crm_intermediario)*100:.1f}% tienen intermediario identificado")

    if conv_con_inter > conv_sin_inter:
        print(f"  >> Leads con intermediario tienen {abs(dif_conv_inter):.1f}pp MAS de conversion")
    else:
        print(f"  >> Leads sin intermediario tienen {abs(dif_conv_inter):.1f}pp MAS de conversion")

    print(f"\n  >> Combinacion mas efectiva:")
    print(f"     - Con Intermediario + Antiguedad: {conv_ambos:.2f}% conversion")
    print(f"     - Total leads en este segmento: {len(con_ambos):,}")

    # Mejor intermediario
    if len(intermediarios_stats) > 0:
        df_inter_stats = pd.DataFrame(intermediarios_stats)
        # Solo considerar intermediarios con mas de 50 leads para evitar outliers
        df_inter_stats_filtered = df_inter_stats[df_inter_stats['Leads'] >= 50]
        if len(df_inter_stats_filtered) > 0:
            mejor_inter = df_inter_stats_filtered.loc[df_inter_stats_filtered['Conversion_Rate'].idxmax()]
            print(f"\n  >> Mejor intermediario (min 50 leads): {mejor_inter['Intermediario']}")
            print(f"     - Conversion rate: {mejor_inter['Conversion_Rate']:.2f}%")
            print(f"     - Total emitidos: {mejor_inter['Emitidos']:,}")

else:
    print("[WARNING] No se encontro columna INTERMEDIARIO en la base de autos_122025")

print_separator()
print("ANALISIS COMPLETO")
print("=" * 80)

# %% ANALISIS 11: Canal Directo - Nuevos vs Con Historial

print_separator("11. CANAL DIRECTO: NUEVOS VS CON HISTORIAL")

print("\n[PROCESAMIENTO] Identificando leads de Canal Directo...")

# Verificar columnas necesarias
if 'CLAVE' in df_autos.columns and col_antiguedad in df_autos.columns:

    # Filtrar solo registros de Canal Directo
    df_autos_cd = df_autos[df_autos['CLAVE'].astype(str).str.upper().str.contains('DIRECTA', na=False)].copy()

    print(f"  Total registros en autos_122025: {len(df_autos):,}")
    print(f"  Registros de Canal Directo (CLAVE contiene 'DIRECTA'): {len(df_autos_cd):,}")

    # Mostrar los valores unicos de CLAVE que contienen DIRECTA
    claves_directa = df_autos[df_autos['CLAVE'].astype(str).str.upper().str.contains('DIRECTA', na=False)]['CLAVE'].unique()
    print(f"\n  Valores de CLAVE identificados como Canal Directo:")
    for clave in claves_directa[:10]:  # Mostrar primeros 10
        count = len(df_autos_cd[df_autos_cd['CLAVE'] == clave])
        print(f"    - {clave}: {count:,} registros")

    if len(df_autos_cd) > 0:
        # Clasificar por antiguedad dentro de Canal Directo
        df_autos_cd['es_nuevo'] = (df_autos_cd[col_antiguedad].fillna(0) == 0)
        df_autos_cd['es_con_historial'] = (df_autos_cd[col_antiguedad].fillna(0) > 0)

        nuevos_cd = df_autos_cd['es_nuevo'].sum()
        historial_cd = df_autos_cd['es_con_historial'].sum()

        print(f"\n[SEGMENTACION CANAL DIRECTO POR ANTIGUEDAD]")
        print(f"  Clientes nuevos (Antiguedad = 0 o vacio): {nuevos_cd:,} ({nuevos_cd/len(df_autos_cd)*100:.1f}%)")
        print(f"  Clientes con historial (Antiguedad > 0): {historial_cd:,} ({historial_cd/len(df_autos_cd)*100:.1f}%)")

        # Crear dataframe agregado por cliente con clasificacion
        df_cd_por_cliente = df_autos_cd.groupby('nif_normalizado').agg({
            col_antiguedad: 'mean',
            'es_nuevo': 'any',  # Si tiene alguna poliza nueva
            'es_con_historial': 'any',  # Si tiene alguna poliza con historial
            'INTERMEDIARIO': lambda x: x.mode()[0] if len(x.mode()) > 0 else None,
            'CLAVE': lambda x: x.mode()[0] if len(x.mode()) > 0 else None
        }).reset_index()

        # Clasificar clientes
        df_cd_por_cliente['tipo_cliente'] = df_cd_por_cliente.apply(
            lambda row: 'Nuevo' if row[col_antiguedad] == 0 or pd.isna(row[col_antiguedad]) else 'Con Historial',
            axis=1
        )

        print(f"\n  Clientes unicos de Canal Directo: {len(df_cd_por_cliente):,}")
        print(f"    - Nuevos: {(df_cd_por_cliente['tipo_cliente']=='Nuevo').sum():,}")
        print(f"    - Con Historial: {(df_cd_por_cliente['tipo_cliente']=='Con Historial').sum():,}")

        # Cruzar con leads del CRM
        df_crm_cd = df_crm_antiguedad.merge(
            df_cd_por_cliente[['nif_normalizado', 'tipo_cliente', 'INTERMEDIARIO', 'CLAVE']],
            on='nif_normalizado',
            how='left',
            suffixes=('', '_cd')
        )

        # Identificar leads de Canal Directo
        df_crm_cd['es_canal_directo'] = df_crm_cd['tipo_cliente'].notna()

        leads_canal_directo = df_crm_cd['es_canal_directo'].sum()
        leads_otros = (~df_crm_cd['es_canal_directo']).sum()

        print(f"\n[LEADS DEL CRM EN CANAL DIRECTO]")
        print(f"  Leads identificados como Canal Directo: {leads_canal_directo:,} ({leads_canal_directo/len(df_crm_cd)*100:.1f}%)")
        print(f"  Leads de otros canales o sin identificar: {leads_otros:,} ({leads_otros/len(df_crm_cd)*100:.1f}%)")

        # Analisis comparativo: Nuevos vs Con Historial (solo Canal Directo)
        print(f"\n[COMPARATIVA CANAL DIRECTO: NUEVOS VS CON HISTORIAL]")

        cd_nuevos = df_crm_cd[df_crm_cd['tipo_cliente'] == 'Nuevo']
        cd_historial = df_crm_cd[df_crm_cd['tipo_cliente'] == 'Con Historial']

        print(f"{'Metrica':<30} {'Nuevos (Ant=0)':<20} {'Con Historial (Ant>0)':<25} {'Diferencia':<15}")
        print("-" * 95)

        # Total leads
        print(f"{'Total Leads':<30} {len(cd_nuevos):<20,} {len(cd_historial):<25,} {'':<15}")

        # Emitidos
        emit_nuevos = len(cd_nuevos[cd_nuevos[etapa_col] == 'Emitido'])
        emit_historial = len(cd_historial[cd_historial[etapa_col] == 'Emitido'])
        print(f"{'Emitidos':<30} {emit_nuevos:<20,} {emit_historial:<25,} {'':<15}")

        # Conversion rate
        conv_nuevos = (emit_nuevos / len(cd_nuevos)) * 100 if len(cd_nuevos) > 0 else 0
        conv_historial = (emit_historial / len(cd_historial)) * 100 if len(cd_historial) > 0 else 0
        dif_conv_cd = conv_historial - conv_nuevos
        print(f"{'Conversion Rate':<30} {conv_nuevos:<20.2f}% {conv_historial:<25.2f}% {dif_conv_cd:+.2f}pp")

        # Perdidos
        perd_nuevos = len(cd_nuevos[cd_nuevos[etapa_col] == 'Cierre perdido'])
        perd_historial = len(cd_historial[cd_historial[etapa_col] == 'Cierre perdido'])
        print(f"{'Perdidos':<30} {perd_nuevos:<20,} {perd_historial:<25,} {'':<15}")

        # Tasa de perdida
        tasa_perd_nuevos = (perd_nuevos / len(cd_nuevos)) * 100 if len(cd_nuevos) > 0 else 0
        tasa_perd_historial = (perd_historial / len(cd_historial)) * 100 if len(cd_historial) > 0 else 0
        dif_perd_cd = tasa_perd_historial - tasa_perd_nuevos
        print(f"{'Tasa de Perdida':<30} {tasa_perd_nuevos:<20.2f}% {tasa_perd_historial:<25.2f}% {dif_perd_cd:+.2f}pp")

        # En proceso
        proc_nuevos = len(cd_nuevos) - emit_nuevos - perd_nuevos
        proc_historial = len(cd_historial) - emit_historial - perd_historial
        tasa_proc_nuevos = (proc_nuevos / len(cd_nuevos)) * 100 if len(cd_nuevos) > 0 else 0
        tasa_proc_historial = (proc_historial / len(cd_historial)) * 100 if len(cd_historial) > 0 else 0
        print(f"{'En Proceso':<30} {proc_nuevos:<20,} {proc_historial:<25,} {'':<15}")
        print(f"{'Tasa En Proceso':<30} {tasa_proc_nuevos:<20.2f}% {tasa_proc_historial:<25.2f}% {'':<15}")

        # Tiempo promedio
        if 'tiempo_minutos' in df_crm_cd.columns:
            tiempo_nuevos = cd_nuevos[
                (cd_nuevos[etapa_col] == 'Emitido') &
                (cd_nuevos['tiempo_minutos'].notna())
            ]['tiempo_minutos'].mean()

            tiempo_historial = cd_historial[
                (cd_historial[etapa_col] == 'Emitido') &
                (cd_historial['tiempo_minutos'].notna())
            ]['tiempo_minutos'].mean()

            if not np.isnan(tiempo_nuevos) and not np.isnan(tiempo_historial):
                dif_tiempo_cd = tiempo_historial - tiempo_nuevos
                print(f"{'Tiempo Promedio (dias)':<30} {tiempo_nuevos/60/24:<20.1f} {tiempo_historial/60/24:<25.1f} {dif_tiempo_cd/60/24:+.1f}")

        # Distribucion de segmentos de antiguedad en Canal Directo
        print(f"\n[DISTRIBUCION DE ANTIGUEDAD EN CANAL DIRECTO]")

        cd_con_tipo = df_crm_cd[df_crm_cd['es_canal_directo']]

        if len(cd_con_tipo) > 0:
            # Usar segmento de antiguedad existente
            dist_cd = cd_con_tipo['segmento_antiguedad'].value_counts()

            print(f"{'Segmento':<25} {'Leads':<10} {'%':<10} {'Emitidos':<10} {'Conv Rate':<12}")
            print("-" * 75)

            for segmento in orden_segmentos:
                if segmento in dist_cd.index:
                    leads_seg = cd_con_tipo[cd_con_tipo['segmento_antiguedad'] == segmento]
                    count = len(leads_seg)
                    pct = (count / len(cd_con_tipo)) * 100
                    emit_seg = len(leads_seg[leads_seg[etapa_col] == 'Emitido'])
                    conv_seg = (emit_seg / count) * 100 if count > 0 else 0
                    print(f"{segmento:<25} {count:<10,} {pct:<10.1f}% {emit_seg:<10,} {conv_seg:<12.2f}%")

        # Interpretacion
        print(f"\n[INTERPRETACION - CANAL DIRECTO]")

        if len(cd_nuevos) > 0 and len(cd_historial) > 0:
            if conv_historial > conv_nuevos:
                print(f"  >> Dentro de Canal Directo, clientes CON HISTORIAL tienen {abs(dif_conv_cd):.1f}pp MAS de conversion")
                print(f"     - Los clientes que regresan tienen mayor probabilidad de conversion")
                print(f"     - Conversion: {conv_historial:.2f}% (con historial) vs {conv_nuevos:.2f}% (nuevos)")
            else:
                print(f"  >> Dentro de Canal Directo, clientes NUEVOS tienen {abs(dif_conv_cd):.1f}pp MAS de conversion")
                print(f"     - Los clientes nuevos estan mas motivados para contratar")
                print(f"     - Conversion: {conv_nuevos:.2f}% (nuevos) vs {conv_historial:.2f}% (con historial)")

            # Volumenes
            total_emit_cd = emit_nuevos + emit_historial
            pct_nuevos = (emit_nuevos / total_emit_cd) * 100 if total_emit_cd > 0 else 0
            pct_historial = (emit_historial / total_emit_cd) * 100 if total_emit_cd > 0 else 0

            print(f"\n  >> Distribucion de polizas emitidas en Canal Directo:")
            print(f"     - Nuevos: {emit_nuevos:,} polizas ({pct_nuevos:.1f}%)")
            print(f"     - Con Historial: {emit_historial:,} polizas ({pct_historial:.1f}%)")
            print(f"     - Total: {total_emit_cd:,} polizas")

            # Tiempo
            if 'tiempo_minutos' in df_crm_cd.columns and not np.isnan(tiempo_nuevos) and not np.isnan(tiempo_historial):
                if tiempo_nuevos < tiempo_historial:
                    print(f"\n  >> Clientes nuevos cierran {abs(dif_tiempo_cd/60/24):.1f} dias MAS RAPIDO")
                else:
                    print(f"\n  >> Clientes con historial cierran {abs(dif_tiempo_cd/60/24):.1f} dias MAS RAPIDO")

        else:
            print(f"  >> No hay suficientes datos de Canal Directo para comparar")
            if len(cd_nuevos) == 0:
                print(f"     - No se encontraron leads nuevos en Canal Directo")
            if len(cd_historial) == 0:
                print(f"     - No se encontraron leads con historial en Canal Directo")

    else:
        print(f"\n[WARNING] No se encontraron registros de Canal Directo en autos_122025")
        print(f"           Verifica el valor del campo CLAVE")

else:
    print(f"\n[ERROR] No se encontraron columnas necesarias:")
    if 'CLAVE' not in df_autos.columns:
        print(f"  - Falta columna CLAVE")
    if col_antiguedad not in df_autos.columns:
        print(f"  - Falta columna de Antiguedad")

