# Shiny App 2.0

Tablero Shiny de descripcion del cliente actual para `CLAVE DIRECTA`.

## Instalar dependencias

```powershell
& 'C:\Program Files\R\R-4.4.1\bin\Rscript.exe' shinyapp2.0/install_dependencies.R
```

## Ejecutar

```powershell
& 'C:\Program Files\R\R-4.4.1\bin\Rscript.exe' shinyapp2.0/run_app.R
```

Abrir `http://127.0.0.1:3839`.

Desde una consola de R ya abierta, use una de estas dos opciones:

```r
source("nuevos-negocios-canal-directo/shinyapp2.0/run_app.R")
```

o:

```r
shiny::runApp("nuevos-negocios-canal-directo/shinyapp2.0")
```

No use `runApp(".../run_app.R")` si la app ya esta corriendo.

## Configurar rutas

Las rutas de entrada estan centralizadas en:

```text
shinyapp2.0/config.R
```

Edite ese archivo si cambian los insumos:

```r
app_config <- list(
  clientes_vigentes_xlsx = "C:/Users/furre/OneDrive/Documentos/datacanal/CLIENTESVIGENTES.xlsx",
  clientes_vigentes_sheet = "Hoja1",
  cotizaciones_file = "C:/Users/furre/OneDrive/Documentos/datacanal/muestra_cotizaciones.parquet",
  poblacion_dane_csv = "C:/Users/furre/OneDrive/Documentos/datacanal/raw_2026_poblacion_dane.csv",
  shape_municipios = "C:/Users/furre/OneDrive/Documentos/Shapes/Copia de MGN_MPIO_POLITICO.shp",
  mercado_territorial_rds = "C:/Users/furre/OneDrive/Documentos/nuevos-negocios-canal-directo/shiny_app/data/territorial_data.rds"
)
```

La app lee automaticamente:

```text
C:\Users\furre\OneDrive\Documentos\datacanal\CLIENTESVIGENTES.xlsx
```

El tablero tiene un filtro para comparar:

- `CLAVE DIRECTA`
- `Demas intermediarios`
- `Todos`

Incluye distribuciones por rangos de edad e ingresos en millones.

Tambien incorpora el shapefile municipal:

```text
C:\Users\furre\OneDrive\Documentos\Shapes\Copia de MGN_MPIO_POLITICO.shp
```

El mapa pinta municipios segun la proporcion de clientes del filtro activo.

## Oportunidad publicitaria

La pestana `Oportunidad pauta` lee:

```text
C:\Users\furre\OneDrive\Documentos\datacanal\muestra_cotizaciones.parquet
C:\Users\furre\OneDrive\Documentos\datacanal\raw_2026_poblacion_dane.csv
```

La unidad principal es `PLACA` unica asignada a municipio por `CODIGO_DANE`. Si una placa aparece varias veces en el mismo municipio, cuenta una sola vez para los indicadores principales. Si aparece en mas de un municipio y no hay fecha de cotizacion, se asigna al municipio mas frecuente y, en empate, a la primera aparicion.

La fuente de cotizaciones puede ser `.parquet` o `.csv`; configure la ruta en `cotizaciones_file`.

El indice de oportunidad combina placas unicas, prima potencial, modelos 2020-2024, cotizantes 30-50, oportunidad frente a clientes vigentes y participacion de canal directo.

## Mercado automotor

La pestana `Mercado automotor` reutiliza el RDS preparado de la app original. Permite ver ventas por tecnologia en:

- Departamentos
- Regionales Allianz

Los indicadores disponibles incluyen ventas totales, porcentaje de hibridos, electricos, hibridos + electricos, gasolina, diesel y volumenes de hibridos/electricos.
