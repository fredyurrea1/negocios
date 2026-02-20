# nuevos-negocios-canal-directo

Proyecto de ciencia de datos para aumentar la tasa de conversión del portal web de Allianz Colombia, transformando visitantes en ventas efectivas mediante análisis de datos y aprendizaje automático.

## 📋 Descripción

Este proyecto analiza datos del potenciales cliente de seguros de autos y hogar para:
- Identificar patrones de conversión en el canal directo
- Optimizar el proceso de ventas online
- Predecir probabilidad de conversión de leads
- Mejorar la experiencia del usuario en el portal web

## 🗂️ Estructura del Proyecto

```
nuevos-negocios-canal-directo/
├── src/                        # Código fuente modular
│   ├── data/                   # Carga y preprocesamiento de datos
│   ├── features/               # Feature engineering
│   ├── models/                 # Entrenamiento de modelos
│   ├── visualization/          # Funciones de visualización
│   └── utils/                  # Utilidades generales
│
├── notebooks/                  # Jupyter notebooks para análisis
│   ├── motor/                  # Análisis de motor de autos
│   └── hogar/                  # Análisis de seguros de hogar
│
├── data/                       # Datos (no versionados en git)
│   ├── motor/                  # Datos del motor de autos
│   └── hogar/                  # Datos de seguros de hogar
│
├── docs/                       # Documentación del proyecto
│   ├── motor/                  # Diccionario y modelo de datos motor
│   └── hogar/                  # Diccionario y modelo de datos hogar
│
├── config/                     # Archivos de configuración
├── requirements.txt            # Dependencias Python
├── setup.py                    # Instalación del paquete
└── CONTRIBUTING.md             # Guía de contribución
```

## 🚀 Instalación y Configuración

### Requisitos Previos

- Python 3.8 o superior
- pip (gestor de paquetes de Python)
- Git

### 1. Clonar el Repositorio

```bash
git clone <url-del-repositorio>
cd nuevos-negocios-canal-directo
```

### 2. Crear Entorno Virtual (Recomendado)

**Opción A: Con venv (Python estándar)**
```bash
# Crear entorno virtual
python -m venv venv

# Activar entorno virtual
# En Windows:
venv\Scripts\activate
# En Linux/Mac:
source venv/bin/activate
```

**Opción B: Con conda**
```bash
# Crear entorno con conda
conda create -n canal-directo python=3.10
conda activate canal-directo
```

### 3. Instalar Dependencias

```bash
# Instalar todas las dependencias del proyecto
pip install -r requirements.txt

# Instalar el paquete src en modo editable (recomendado para desarrollo)
pip install -e .
```

### 4. Configurar Acceso a Datos (IMPORTANTE)

**El proyecto usa rutas dinámicas para que cualquier persona pueda replicar el análisis sin modificar código.**

```bash
# 1. Copiar el archivo de configuración de rutas
cp .env.example .env

# 2. Editar .env y reemplazar CE03225 con tu código de usuario
# Ejemplo: Si tu usuario es CE01234, cambia:
#   DATA_BASE_PATH=C:\Users\CE03225\...
# por:
#   DATA_BASE_PATH=C:\Users\CE01234\...
```

**Nota:** Si SharePoint está sincronizado en la ubicación estándar, el sistema detectará automáticamente tu usuario y no necesitarás crear el archivo `.env`. Sin embargo, se recomienda crearlo para mayor control.

### 5. Verificar Instalación

```bash
# Verificar que las librerías se instalaron correctamente
python -c "import pandas; import sklearn; import matplotlib; print('✓ Instalación exitosa')"

# Verificar que las rutas de datos funcionan
python -c "from src.utils.paths import get_motor_input_path; print(f'✓ Rutas configuradas: {get_motor_input_path()}')"
```

### 6. Pre-procesar Datos (Recomendado)

**Para archivos grandes, se recomienda pre-procesarlos una vez y usar las versiones optimizadas.**

```bash
# Pre-procesar un dataset específico
python scripts/preprocess_data.py --dataset crm_hubspot

# Pre-procesar múltiples datasets
python scripts/preprocess_data.py --dataset crm_hubspot autos_122025

# Pre-procesar todos los datasets de motor
python scripts/preprocess_data.py --product motor --all

# Listar datasets disponibles
python scripts/preprocess_data.py --list
```

**Beneficios del pre-procesamiento:**
- ✅ Reduce el tamaño de archivos (optimización de tipos de datos)
- ✅ Carga de datos 5-10x más rápida (formato Parquet)
- ✅ Datos ya limpios y estandarizados
- ✅ Menos uso de memoria en análisis

**¿Qué hace el pre-procesamiento?**
- Optimiza tipos de datos (int64 → int32, object → category)
- Elimina columnas innecesarias (configurable)
- Estandariza fechas, textos e identificadores
- Elimina duplicados
- Guarda en formato Parquet comprimido

La configuración de limpieza se encuentra en `config/data_schema.yaml` y puede personalizarse.

## 💻 Uso

### Desde Jupyter Notebooks

```python
# Importar módulos del proyecto
from src.data.loader import load_dataset  # Nuevo: carga datos procesados automáticamente
from src.visualization import plot_distribution
from src.utils.helpers import print_dataframe_info

# ========== FORMA RECOMENDADA (usa datos procesados si existen) ==========
# Carga automática de datos procesados (rápido)
crm = load_dataset('crm_hubspot', product='motor')
autos = load_dataset('autos_122025', product='motor')

# Si no existen datos procesados, carga los crudos automáticamente
# y te sugiere ejecutar el pre-procesamiento

# ========== FORMA ALTERNATIVA (datos crudos directamente) ==========
from src.data.loader import load_data
from src.utils.paths import get_file_path

ruta_crm = get_file_path("Negocios Autos 2025.xlsx", product="motor")
crm = load_data(ruta_crm)

# ========== ANÁLISIS ==========
# Analizar un dataset
print_dataframe_info(crm, name="CRM HubSpot")

# Crear visualizaciones
plot_distribution(crm, 'Edad')
```

### Desde Scripts Python

```python
# script.py
from src.data.loader import load_dataset
from src.data.preprocessing import preprocess_dataframe

# Cargar datos procesados (recomendado - más rápido)
df = load_dataset('crm_hubspot', product='motor')

# Si necesitas hacer transformaciones adicionales
config = {
    'date_columns': ['FECHA_CREACION'],
    'categorical_columns': ['ETAPA_NEGOCIO']
}
df_transformed, stats = preprocess_dataframe(df, config)

print(f"Memoria reducida: {stats['memory_reduction_pct']:.1f}%")
```

### Listar Archivos Disponibles

```python
from src.utils.paths import get_path_manager

# Ver qué archivos tienes disponibles
manager = get_path_manager()
archivos = manager.list_available_files("motor")

print("Archivos Excel:", [f.name for f in archivos['excel']])
print("Archivos CSV:", [f.name for f in archivos['csv']])
```

## 🔄 Pipeline de Datos

El proyecto implementa un pipeline híbrido de procesamiento de datos:

```
SharePoint Input (datos crudos)
         ↓
[scripts/preprocess_data.py]  ← Ejecutar UNA VEZ
         ↓
SharePoint Processed (datos optimizados en Parquet)
         ↓
[load_dataset()]  ← Usar en notebooks/scripts
         ↓
Análisis (carga 5-10x más rápida)
```

### Estructura de Carpetas

```
SharePoint/Motor/
├── Input/              # Datos crudos (Excel, CSV)
│   ├── Negocios Autos 2025.xlsx
│   ├── Autos_122025.xlsx
│   └── THUNICA_AUTOS_COL.csv
│
└── Processed/          # Datos procesados (Parquet)
    ├── Negocios Autos 2025.parquet  ← Optimizado
    ├── Autos_122025.parquet         ← Optimizado
    └── THUNICA_AUTOS_COL.parquet    ← Optimizado
```

### Configurar Limpieza de Datos

Personaliza la limpieza en `config/data_schema.yaml`:

```yaml
motor:
  crm_hubspot:
    # Eliminar duplicados
    drop_duplicates: true

    # Columnas a eliminar (reducir tamaño)
    columns_to_drop:
      - COLUMNA_TEMPORAL_1
      - COLUMNA_INNECESARIA_2

    # Columnas de fecha
    date_columns:
      - FECHA_CREACION
      - FECHA_CIERRE

    # Columnas categóricas (optimiza memoria)
    categorical_columns:
      - ETAPA_NEGOCIO
      - CANAL
```

## 🔧 Configuración

### Configuración de Rutas (Requerido)

El proyecto usa un sistema de rutas dinámicas que se adapta automáticamente a cada usuario:

1. **Opción A: Configuración Manual (Recomendado)**
   ```bash
   # Copiar el archivo de ejemplo
   cp .env.example .env

   # Editar .env y cambiar CE03225 por tu código de usuario
   ```

2. **Opción B: Detección Automática**
   Si no creas el archivo `.env`, el sistema detectará automáticamente tu usuario de Windows y construirá las rutas. Esto funciona si tienes SharePoint sincronizado en:
   ```
   C:\Users\TU_USUARIO\Allianz\CoE Data Analitica e IA - Squad Nuevos Clientes\
   ```

### Configuración de Parámetros (Opcional)

```bash
# Copiar configuración de ejemplo
cp config/config_example.yaml config/config.yaml

# Editar config.yaml para ajustar parámetros de modelos, visualización, etc.
```

## 🤝 Contribuir

Lee la [Guía de Contribución](CONTRIBUTING.md) para conocer:
- Flujo de trabajo con Git y ramas
- Estándares de código Python
- Cómo crear Pull Requests
- Buenas prácticas para notebooks

### Flujo Rápido

```bash
# Crear una nueva rama para tu trabajo
git checkout -b feature/nombre-descriptivo

# Hacer cambios y commits
git add .
git commit -m "Descripción clara del cambio"

# Subir cambios
git push -u origin feature/nombre-descriptivo

# Crear Pull Request en GitHub
```

## 📊 Datasets

El proyecto trabaja con los siguientes datasets (ver `docs/` para detalles):

**Motor de Autos:**
- `crm_hubspot`: Negocios y leads del CRM (34K registros)
- `autos_122025`: Pólizas diciembre 2025 (216K registros)
- `thunica_autos_col`: Tabla única histórica (1.1M registros)
- `asegurados`: Maestro de asegurados (4.8M registros)
- `clientes`: Maestro de tomadores (1.2M registros)
- `andemos_vvn`: Ventas de vehículos nuevos (12 meses)

## 📚 Documentación Adicional

- [Diccionario de Datos - Motor](docs/motor/diccionario_de_datos.md)
- [Modelo Relacional - Motor](docs/motor/modelo_relacional.md)
- [Guía de Contribución](CONTRIBUTING.md)

## 👥 Equipo

Equipo de Data Science - Allianz Colombia

## 📄 Licencia

Proyecto interno de Allianz Colombia
