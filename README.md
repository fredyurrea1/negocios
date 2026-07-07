# Nuevos Negocios Canal Directo

Proyecto de analitica territorial y priorizacion comercial para el canal directo de autos. El repositorio organiza fuentes internas y externas, documentacion de datos, mapas en Shiny y un modelo de scoring para perfilar clientes u oportunidades de contacto.

## Indice rapido

- [Objetivo](#objetivo)
- [Estructura del repositorio](#estructura-del-repositorio)
- [Fuentes de datos activas](#fuentes-de-datos-activas)
- [Documentacion de datos](#documentacion-de-datos)
- [Aplicaciones Shiny](#aplicaciones-shiny)
- [Modelo de clientes](#modelo-de-clientes)
- [Ejecucion en el PC de Allianz](#ejecucion-en-el-pc-de-allianz)
- [Notas operativas](#notas-operativas)

## Objetivo

El proyecto busca cruzar informacion comercial, geografica y demografica para responder preguntas como:

- Donde se concentran las cotizaciones de autos por municipio, marca y modelo del vehiculo.
- Como se relacionan las cotizaciones con poblacion objetivo por rangos de edad.
- Donde estan ubicados los clientes vigentes y como se distribuyen por edad, ingresos, profesion, canal e intermediario.
- Que oportunidades deben priorizarse para reactivacion o contacto comercial.

La meta final es que el proyecto pueda ejecutarse desde el equipo de Allianz, con datos alojados en rutas corporativas como SharePoint o Azure y con mapas disponibles en una carpeta controlada.

## Estructura del repositorio

```text
.
├── docs/
│   └── motor/
│       ├── diccionario_de_datos.md
│       └── modelo_relacional.md
├── modelo_clientes/
│   ├── 01_profile.py
│   ├── 02_build_dataset.py
│   ├── 03_train_score.py
│   ├── 04_train_2025_test_2026.py
│   ├── config.py
│   ├── run_all.py
│   ├── seleccion_400_clientes.py
│   ├── data/
│   └── outputs/
├── pruebas/
│   ├── app.R
│   └── run_prueba_mapa.R
├── shiny_app/
│   ├── app.R
│   ├── prepare_data.R
│   ├── run_app.R
│   ├── test_app.R
│   ├── data/
│   └── www/
├── shapes/
├── CLIENTESVIGENTES.xlsx
├── muestra_cotizaciones.csv
├── raw_2026_poblacion_dane.csv
├── tabla_maestra.csv
└── CRECIMIENTO_DEL_PARQUE_AUTOMOTOR_RUNT2.0_20260706.csv
```

Nota: los archivos de datos pueden moverse a SharePoint, Azure u otra ruta corporativa. Si eso ocurre, se deben ajustar las rutas de lectura en las aplicaciones y scripts.

## Fuentes de datos activas

| Fuente | Archivo o ruta actual | Uso principal |
| --- | --- | --- |
| `CLIENTESVIGENTES` | `CLIENTESVIGENTES.xlsx` | Base vigente de clientes. Reemplaza fuentes antiguas como clientes, asegurados y autos_122025. |
| `COTIZACIONES_AUTOS_NEW` | Azure / muestra local `muestra_cotizaciones.csv` | Cotizaciones de autos que entran por canales, agentes y cotizadores online. |
| `ANDEMOS` | `tabla_maestra.csv` | Ventas o matriculas nuevas por departamento, marca, linea, tecnologia y periodo. |
| `raw_2026_poblacion_dane` | `raw_2026_poblacion_dane.csv` | Proyeccion DANE 2026 por municipio, genero, area geografica y edad. |
| `CRECIMIENTO_DEL_PARQUE_AUTOMOTOR_RUNT2.0` | `CRECIMIENTO_DEL_PARQUE_AUTOMOTOR_RUNT2.0_20260706.csv` | Parque automotor nacional registrado en RUNT 2.0. |
| `SHAPES_GEOGRAFIA` | `shapes/` | Geometrias municipales, departamentales y nacionales para mapas. |

Las fuentes externas se dejan al final del diccionario de datos: DANE, RUNT y shapes geograficos.

## Documentacion de datos

La documentacion principal esta en:

- [Diccionario de datos](docs/motor/diccionario_de_datos.md)
- [Modelo relacional](docs/motor/modelo_relacional.md)

El diccionario contiene solo definicion de variables y uso funcional. No debe incluir estadisticas descriptivas sobre muestras pequenas, porque las muestras locales no representan necesariamente el archivo completo.

Actualmente el diccionario conserva las fuentes activas y elimina referencias a fuentes que ya no se usan:

- No se usa `THUNICA`.
- No se usan las tablas antiguas de `asegurados` ni `clientes`.
- `autos_122025` fue reemplazada por `CLIENTESVIGENTES.xlsx`.
- La tabla de ventas se documenta como `ANDEMOS`, aunque el archivo local sea `tabla_maestra.csv`.

## Aplicaciones Shiny

### `shiny_app/`

Es la aplicacion territorial principal existente. Su objetivo es visualizar indicadores geograficos del negocio de autos, incluyendo cotizaciones, emisiones, parque automotor, clientes, ventas y oportunidades por municipio, departamento o regional.

Archivos principales:

- `shiny_app/app.R`: interfaz y servidor de la aplicacion.
- `shiny_app/prepare_data.R`: preparacion de datos territoriales y generacion del RDS.
- `shiny_app/run_app.R`: lanzador local.
- `shiny_app/test_app.R`: prueba de carga de la app.
- `shiny_app/data/territorial_data.rds`: datos preparados que consume la app.
- `shiny_app/www/styles.css`: estilos visuales.

Comandos utiles en R:

```r
source("shiny_app/install_dependencies.R")
source("shiny_app/prepare_data.R")
shiny::runApp("shiny_app", launch.browser = TRUE)
```

Tambien puede ejecutarse desde terminal con Rscript:

```powershell
& "C:\Program Files\R\R-4.4.1\bin\Rscript.exe" shiny_app/run_app.R
```

Punto importante: esta app ya existe y usa un RDS preparado. Si se cambian las fuentes o rutas corporativas, primero debe actualizarse `prepare_data.R` y regenerarse `shiny_app/data/territorial_data.rds`.

### `pruebas/`

Carpeta de prototipos para probar rapido las nuevas fuentes antes de incorporarlas a la app principal. Actualmente contiene una prueba de mapa de Colombia con filtros multiples tipo Power BI.

La prueba permite explorar:

- Cotizaciones por marca y modelo del vehiculo.
- Agrupacion de modelo `2010 o anteriores` y anos individuales desde 2011 en adelante.
- Poblacion DANE 2026 por rangos de edad.
- Clientes vigentes por intermediario, edad, ingresos, profesion y ubicacion geografica.

Rangos de edad usados en los prototipos:

- 18 a 29
- 30 a 40
- 41 a 50
- 51 a 65
- 66 o mas

Ejecucion:

```r
setwd("C:/Users/furre/OneDrive/Documentos/nuevos-negocios-canal-directo")
shiny::runApp("pruebas", launch.browser = TRUE)
```

Para limitar la lectura de `CLIENTESVIGENTES.xlsx` durante pruebas:

```r
Sys.setenv(CLIENTES_SAMPLE_N = 5000)
shiny::runApp("pruebas", launch.browser = TRUE)
```

Paquetes R esperados:

```r
install.packages(c(
  "shiny", "bslib", "sf", "dplyr", "readr", "stringr",
  "leaflet", "scales", "htmltools", "readxl"
))
```

## Modelo de clientes

La carpeta [modelo_clientes](modelo_clientes/) contiene un pipeline en Python para perfilar clientes y priorizar oportunidades de reactivacion o contacto comercial.

### Que modelo estadistico es

El pipeline implementa un problema de clasificacion binaria supervisada. El objetivo es estimar la probabilidad de que una oportunidad termine en exito comercial, usando historico de oportunidades, caracteristicas del cliente, informacion del vehiculo, fechas, contacto y estado comercial.

Modelos entrenados:

- Regresion logistica.
- Random Forest.
- XGBoost, si la libreria esta instalada.

El modelo campeon se escoge por desempeno en validacion, principalmente usando `pr_auc`. Despues, el score del modelo se combina con reglas de negocio para producir un ranking final de reactivacion.

### Fuente principal

La entrada principal actual es:

```text
modelo_clientes/BASE2.xlsx
```

Sin embargo, `modelo_clientes/config.py` todavia contiene una ruta absoluta local:

```python
BASE_PATH = Path(r"C:\Users\CE03225\proyectos\modelo_clientes\BASE2.xlsx")
```

Antes de correrlo en otro equipo, esa ruta debe ajustarse a una ruta relativa del repositorio o a la ubicacion corporativa definida por Allianz.

### Flujo del pipeline

1. `01_profile.py`
   - Lee la base.
   - Limpia nombres de columnas.
   - Genera un perfil basico de estructura y distribuciones.
   - Produce `outputs/model_metrics/python_01_perfil_base.xlsx`.

2. `02_build_dataset.py`
   - Construye la variable objetivo.
   - Excluye estados operativos o no cerrados.
   - Crea variables derivadas de contacto, fechas, compania vigente, poliza, placa y oportunidad.
   - Guarda `data/processed/python_02_base_modelo.pkl`.
   - Produce `outputs/model_metrics/python_02_target_oportunidades.xlsx`.

3. `03_train_score.py`
   - Divide los datos por ventanas temporales.
   - Entrena modelos candidatos.
   - Evalua ROC AUC, PR AUC, precision y recall en top porcentajes.
   - Selecciona el modelo campeon.
   - Genera ranking de oportunidades para call center.

4. `04_train_2025_test_2026.py`
   - Variante de validacion temporal.
   - Entrena con 2025 y evalua contra 2026.

5. `seleccion_400_clientes.py`
   - Script tactico para seleccionar 400 clientes.
   - Usa reglas de negocio y filtros adicionales.
   - Tambien contiene rutas absolutas que deben parametrizarse antes de productivizar.

### Variable objetivo

El target se construye a partir del estado de la oportunidad:

- `1`: oportunidades exitosas, por ejemplo `emitido` o `emitido con intermediario`.
- `0`: oportunidades cerradas sin compra o perdidas.
- Se excluyen registros en estados intermedios como lead, posible cliente, inspeccion, documentos o pre-emision.

Esto significa que el modelo no predice una venta observada de forma directa en todos los casos, sino una probabilidad de exito segun la definicion operacional disponible en la base.

### Scoring final

El ranking final no es solo la probabilidad estadistica del modelo. El pipeline calcula:

```text
score_final_reactivacion =
  score_modelo
  * factor_urgencia
  * factor_contactabilidad
  * factor_valor_negocio
  * factor_oportunidad
```

Esto permite incorporar criterio comercial sobre urgencia, calidad de contacto, valor esperado y tipo de oportunidad.

### Salidas principales

| Salida | Descripcion |
| --- | --- |
| `outputs/model_metrics/python_01_perfil_base.xlsx` | Perfil inicial de la base. |
| `outputs/model_metrics/python_02_target_oportunidades.xlsx` | Resumen de target y oportunidades. |
| `outputs/model_metrics/python_03_metricas_modelos.xlsx` | Metricas de modelos candidatos y lift. |
| `outputs/model_metrics/python_champion_model.joblib` | Modelo campeon serializado. |
| `outputs/callcenter/lista_priorizada_reactivacion_allianz_python.xlsx` | Lista priorizada para gestion comercial. |

### Como correr el modelo

Instalar dependencias principales:

```powershell
python -m pip install pandas numpy scikit-learn openpyxl joblib
```

Opcional para XGBoost:

```powershell
python -m pip install xgboost
```

Ejecutar flujo completo:

```powershell
cd modelo_clientes
python run_all.py
```

Ejecutar pasos individuales:

```powershell
python 01_profile.py
python 02_build_dataset.py
python 03_train_score.py
```

## Ejecucion en el PC de Allianz

Pasos recomendados para llevar el proyecto a otro equipo:

1. Copiar o clonar el repositorio en una ruta estable del PC.
2. Definir donde viviran las fuentes: SharePoint, Azure, carpeta local sincronizada o unidad de red.
3. Mantener la misma estructura de carpetas o actualizar rutas en `config.py`, `prepare_data.R` y `pruebas/app.R`.
4. Verificar que los shapefiles incluyan todos sus componentes: `.shp`, `.dbf`, `.shx`, `.prj` y `.CPG` cuando exista.
5. Instalar dependencias de R y Python.
6. Probar primero `pruebas/` con muestras pequenas.
7. Regenerar datos preparados de `shiny_app/` cuando las fuentes definitivas esten disponibles.
8. Ejecutar el pipeline de `modelo_clientes/` y revisar metricas antes de usar listas comerciales.

## Notas operativas

- No usar estadisticas de muestra como definiciones oficiales del diccionario.
- Las cotizaciones pueden tener duplicados por placa, canal o cotizador online. Para analisis de vehiculos unicos, se debe deduplicar segun la regla de negocio definida.
- Para mapas municipales, la llave geografica debe estandarizarse a codigo DANE municipal.
- Las fuentes externas DANE, RUNT y geografia deben mantenerse separadas de las fuentes comerciales internas.
- Antes de mover esto a produccion, conviene parametrizar rutas en un archivo de configuracion comun para R y Python.
