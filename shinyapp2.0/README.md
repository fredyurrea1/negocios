# CoE - Canal directo

Aplicacion Shiny para analisis territorial del canal directo de autos. El tablero consolida informacion de clientes vigentes, cotizaciones, poblacion DANE, geometria municipal y mercado automotor para apoyar lectura comercial y priorizacion geografica.

## Ejecucion

Instalar dependencias:

```powershell
& 'C:\Program Files\R\R-4.4.1\bin\Rscript.exe' shinyapp2.0/install_dependencies.R
```

Ejecutar la aplicacion:

```powershell
& 'C:\Program Files\R\R-4.4.1\bin\Rscript.exe' shinyapp2.0/run_app.R
```

URL local:

```text
http://127.0.0.1:3839
```

Desde una consola de R:

```r
shiny::runApp("nuevos-negocios-canal-directo/shinyapp2.0")
```

`run_app.R` es un lanzador. No debe ejecutarse con `runApp(".../run_app.R")`.

## Preparacion de oportunidad

La aplicacion no lee el archivo de cotizaciones en vivo. El parquet de cotizaciones se procesa fuera de Shiny y se guarda como una tabla agregada liviana.

Ejecutar antes de abrir la app o cada vez que cambien las fuentes:

```powershell
& 'C:\Program Files\R\R-4.4.1\bin\Rscript.exe' shinyapp2.0/prepare_opportunity_data.R
```

Salida esperada:

```text
shinyapp2.0/data/opportunity_metrics.rds
```

Shiny consume este RDS para la pestaña `Oportunidad pauta`. El parquet queda como fuente de actualizacion, no como insumo de lectura interactiva.

## Configuracion

Las rutas de entrada se administran en:

```text
shinyapp2.0/config.R
```

Estructura esperada:

```r
app_config <- list(
  clientes_vigentes_xlsx = "C:/Users/furre/OneDrive/Documentos/datacanal/CLIENTESVIGENTES.xlsx",
  clientes_vigentes_sheet = "Hoja1",

  cotizaciones_file = "C:/Users/furre/OneDrive/Documentos/datacanal/muestra_cotizaciones.parquet",
  poblacion_dane_csv = "C:/Users/furre/OneDrive/Documentos/datacanal/raw_2026_poblacion_dane.csv",
  opportunity_metrics_rds = file.path(app_dir, "data", "opportunity_metrics.rds"),

  shape_municipios = file.path(app_dir, "shapes", "municipios", "Copia de MGN_MPIO_POLITICO.shp"),
  mercado_territorial_rds = "C:/Users/furre/OneDrive/Documentos/nuevos-negocios-canal-directo/shiny_app/data/territorial_data.rds"
)
```

La fuente de cotizaciones se usa en `prepare_opportunity_data.R` y admite dos formatos:

```text
.parquet
.csv
```

Cuando `cotizaciones_file` apunta a un archivo `.parquet`, la lectura se realiza con `arrow::open_dataset()` seleccionando solo las columnas requeridas. El paquete `arrow` se instala desde `install_dependencies.R`.

## Pestañas

### Perfil cliente

Describe la cartera vigente del archivo `CLIENTESVIGENTES.xlsx`.

Filtros disponibles:

```text
CLAVE DIRECTA
Demas intermediarios
Todos
```

Indicadores y visuales:

```text
clientes vigentes
polizas vigentes
registros fuente
edad promedio
ingreso mediano
participacion de cartera solo Autos
mix de productos
segmentos de valor
generaciones
rangos de edad
rangos de ingreso
antiguedad
nivel de riesgo
ciudades principales
cross-sell
marcas y clases de vehiculo
mapa municipal de clientes
```

El mapa usa `CODINE` como llave principal contra el codigo DANE municipal del shapefile. `POBLACION` se conserva como variable descriptiva y respaldo conceptual, no como llave principal.

### Oportunidad pauta

Construye indicadores municipales de oportunidad publicitaria para autos a partir de cotizaciones, poblacion DANE 2026 y clientes vigentes.

Fuentes:

```text
cotizaciones_file
poblacion_dane_csv
clientes_vigentes_xlsx
shape_municipios
```

Unidad principal:

```text
PLACA unica + municipio
```

La fila individual de cotizacion no es la unidad principal para priorizacion geografica. Las filas se usan como indicador secundario de intensidad.

#### Deduplicacion territorial

1. Se normaliza `PLACA`.
2. Se normaliza `CODIGO_DANE` a codigo DANE municipal de cinco digitos.
3. Se eliminan registros sin `PLACA` o sin `CODIGO_DANE`.
4. Para cada `PLACA + CODIGO_DANE`, se consolida una unidad placa-municipio.
5. Si una placa aparece en mas de un municipio, se asigna al municipio con mayor numero de cotizaciones.
6. Si existe empate, se conserva el municipio de la primera aparicion en la base.

El resultado evita que una misma placa con multiples simulaciones distorsione la demanda municipal.

#### Indicadores principales basados en placas unicas

```text
placas_unicas_cotizadas
placas_unicas_modelo_2020_2024
placas_unicas_clientes_30_50
porcentaje_modelos_2020_2024
porcentaje_clientes_30_50
marca_mas_frecuente
clase_mas_frecuente
```

Estos indicadores responden a la ubicacion de vehiculos/personas que mostraron interes en cotizar seguro de autos.

#### Indicadores secundarios basados en cotizaciones

```text
cotizaciones_totales
cotizaciones_canal_directo
cotizaciones_otros_canales
participacion_canal_directo
cotizaciones_promedio_por_placa
numero_canales_distintos_por_placa
numero_productos_cotizados_por_placa
```

Estos indicadores miden intensidad de cotizacion por municipio.

#### Primas por producto

Interpretacion de columnas:

```text
PRIMA_COTIZADA   = Autos Esencial
PRIMA_COTIZADA_2 = Autos Esencial + Totales
PRIMA_COTIZADA_3 = Autos Plus
PRIMA_COTIZADA_4 = Autos Llave en Mano
```

Para cada `PLACA + municipio` se calculan promedios por producto y una prima minima positiva. Luego se agregan a nivel municipal.

Indicadores municipales de prima:

```text
prima_promedio_autos_esencial
prima_promedio_autos_esencial_totales
prima_promedio_autos_plus
prima_promedio_autos_llave_en_mano
prima_promedio_general
valor_asegurado_promedio
```

La tabla de ranking muestra `Prima Autos Plus`, correspondiente a `PRIMA_COTIZADA_3`. La prima potencial no se usa como variable visible de priorizacion.

#### Poblacion DANE 30-50

La poblacion objetivo se calcula desde `raw_2026_poblacion_dane.csv` usando columnas:

```text
T_30, T_31, ..., T_50
```

La agregacion municipal produce:

```text
poblacion_DANE_30_50
penetracion_cotizacion_30_50
```

Donde:

```text
penetracion_cotizacion_30_50 =
placas_unicas_clientes_30_50 / poblacion_DANE_30_50
```

#### Clientes vigentes

Los clientes vigentes se agregan por municipio usando:

```text
CODINE
NUMID
```

Indicadores:

```text
clientes_vigentes
oportunidad_frente_clientes
relacion_cotizaciones_clientes
```

Donde:

```text
oportunidad_frente_clientes =
placas_unicas_cotizadas / (clientes_vigentes + 1)
```

#### Score prioridad pauta

El score se calcula de 0 a 100 y ordena territorios para pauta. La lectura se basa en indicadores observables: placas unicas, cotizaciones totales, prima Autos Plus, poblacion DANE 30-50, fit de edad y fit de modelo.

Cada componente se normaliza con ranking percentil entre 0 y 1. Para variables de volumen se usa transformacion logaritmica `log1p()` antes de rankear. Los porcentajes de fit se ajustan por confiabilidad de muestra para evitar que municipios con pocas placas suban artificialmente.

Formula implementada:

```text
Score_Prioridad_Pauta =
100 * (
  0.40 * Demanda_Observada
  + 0.20 * Mercado_Objetivo
  + 0.15 * Fit_Vehiculo_Ajustado
  + 0.10 * Fit_Edad_Ajustado
  + 0.10 * Valor_Prima
  + 0.05 * Brecha_Clientes
)
```

Definicion de componentes:

```text
Demanda_Observada =
percent_rank(log1p(placas_unicas_cotizadas))

Mercado_Objetivo =
percent_rank(log1p(poblacion_DANE_30_50))

Confiabilidad_Muestra =
min(1, placas_unicas_cotizadas / 30)

Fit_Vehiculo_Ajustado =
percent_rank(porcentaje_modelos_2020_2024 * Confiabilidad_Muestra)

Fit_Edad_Ajustado =
percent_rank(porcentaje_clientes_30_50 * Confiabilidad_Muestra)

Valor_Prima =
percent_rank(prima_promedio_autos_plus)

Brecha_Clientes =
percent_rank(log1p(placas_unicas_cotizadas / (clientes_vigentes + 1)))
```

Clasificacion:

```text
Score >= 80     -> Prioridad alta
Score >= 60     -> Prioridad media
Score >= 40     -> Oportunidad exploratoria
Score < 40      -> Baja prioridad
```

La pestaña incluye:

```text
mapa por regional, departamento o municipio
KPIs de placas, cotizaciones, prima y fit
matriz de priorizacion: placas unicas vs Prima Autos Plus
distribucion por categoria
ranking del nivel seleccionado
```

### Mercado automotor

Reutiliza `mercado_territorial_rds`, preparado por la app original.

Niveles disponibles:

```text
Departamentos
Regionales Allianz
```

Indicadores disponibles:

```text
ventas totales
% hibridos
% electricos
% hibridos + electricos
% gasolina
% diesel
volumen hibridos
volumen electricos
parque automotor
```

La informacion de ventas por tecnologia esta disponible a nivel departamental y regional. No se usa como indicador municipal porque la fuente preparada no contiene ventas tecnologicas municipales.

Regionales Allianz:

```text
Antioquia y eje:
Antioquia, Caldas, Quindio, Risaralda

Bogota:
Bogota D.C., Cundinamarca

Costa atlantica:
Atlantico, Bolivar, Cesar, Cordoba, La Guajira, Magdalena, Sucre

Occidente y centro:
Valle del Cauca, Tolima, Huila, Narino, Cauca

Oriente:
Santander, Norte de Santander, Boyaca, Meta

Resto del pais:
departamentos no incluidos en las regionales anteriores
```

La pestaña incluye:

```text
mapa por departamento o regional
KPIs de ventas y tecnologia
barras apiladas por tecnologia
ranking territorial
```

## Archivos principales

```text
app.R                  aplicacion Shiny
config.R               rutas de entrada
install_dependencies.R instalacion de paquetes R
run_app.R              lanzador local
test_app.R             prueba de carga
www/styles.css         estilos
```
