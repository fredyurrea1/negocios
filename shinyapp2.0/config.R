# Rutas de fuentes para shinyapp2.0.
# Edite este archivo cuando cambie la ubicacion de los insumos.

app_config <- list(
  clientes_vigentes_xlsx = "C:/Users/furre/OneDrive/Documentos/datacanal/CLIENTESVIGENTES.xlsx",
  clientes_vigentes_sheet = "Hoja1",

  # Puede ser .parquet o .csv. La app detecta el formato por extension.
  cotizaciones_file = "C:/Users/furre/OneDrive/Documentos/datacanal/muestra_cotizaciones.parquet",
  poblacion_dane_csv = "C:/Users/furre/OneDrive/Documentos/datacanal/raw_2026_poblacion_dane.csv",

  shape_municipios = file.path(app_dir, "shapes", "municipios", "Copia de MGN_MPIO_POLITICO.shp"),

  mercado_territorial_rds = "C:/Users/furre/OneDrive/Documentos/nuevos-negocios-canal-directo/shiny_app/data/territorial_data.rds"
)
