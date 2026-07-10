app_dir <- normalizePath(getwd(), winslash = "/", mustWork = TRUE)
if (!file.exists(file.path(app_dir, "app.R"))) {
  app_dir <- normalizePath(file.path(getwd(), "shinyapp2.0"), winslash = "/", mustWork = TRUE)
}

user_lib <- path.expand(Sys.getenv("R_LIBS_USER"))
if (dir.exists(user_lib)) .libPaths(c(user_lib, .libPaths()))

required <- c("readxl", "dplyr")
missing <- required[!vapply(required, requireNamespace, logical(1), quietly = TRUE)]
if (length(missing)) {
  stop("Faltan paquetes de R: ", paste(missing, collapse = ", "), ". Ejecute shinyapp2.0/install_dependencies.R.")
}

suppressPackageStartupMessages({
  library(dplyr)
})

config_path <- file.path(app_dir, "config.R")
if (!file.exists(config_path)) stop("No existe config.R en: ", config_path)
source(config_path, local = TRUE, encoding = "UTF-8")
if (!exists("app_config") || !is.list(app_config)) stop("config.R debe definir app_config.")

quotes_file <- if (!is.null(app_config$cotizaciones_file)) app_config$cotizaciones_file else app_config$cotizaciones_csv
clients_file <- app_config$clientes_vigentes_xlsx
clients_sheet <- if (!is.null(app_config$clientes_vigentes_sheet)) app_config$clientes_vigentes_sheet else "Hoja1"
population_file <- app_config$poblacion_dane_csv
output_file <- if (!is.null(app_config$opportunity_metrics_rds)) {
  app_config$opportunity_metrics_rds
} else {
  file.path(app_dir, "data", "opportunity_metrics.rds")
}

clean_text <- function(x) {
  x <- trimws(as.character(x))
  x[x == "" | is.na(x)] <- NA_character_
  x
}

safe_num <- function(x) suppressWarnings(as.numeric(x))

parse_amount <- function(x) {
  x <- clean_text(x)
  x <- gsub("\\$", "", x)
  x <- gsub("\\s+", "", x)
  x <- gsub("\\.", "", x)
  x <- gsub(",", ".", x)
  suppressWarnings(as.numeric(x))
}

dane_key <- function(x) {
  values <- suppressWarnings(as.numeric(x))
  ifelse(is.na(values), NA_character_, sprintf("%05.0f", values))
}

most_frequent <- function(x) {
  x <- clean_text(x)
  x <- x[!is.na(x)]
  if (!length(x)) return(NA_character_)
  names(sort(table(x), decreasing = TRUE))[[1]]
}

positive_min <- function(...) {
  values <- c(...)
  values <- values[is.finite(values) & values > 0]
  if (!length(values)) return(NA_real_)
  min(values)
}

rank01 <- function(x) {
  x <- suppressWarnings(as.numeric(x))
  out <- rep(0, length(x))
  ok <- is.finite(x)
  if (sum(ok) > 1) out[ok] <- dplyr::percent_rank(x[ok])
  if (sum(ok) == 1) out[ok] <- 1
  out
}

read_csv_data <- function(path) {
  bytes <- readBin(path, what = "raw", n = file.info(path)$size)
  text <- rawToChar(bytes)
  text <- iconv(text, from = "UTF-8", to = "UTF-8", sub = "")
  if (is.na(text)) text <- iconv(rawToChar(bytes), from = "latin1", to = "UTF-8", sub = "")
  read.csv(text = text, stringsAsFactors = FALSE, check.names = FALSE)
}

read_quotes <- function(path) {
  if (!file.exists(path)) stop("No existe el archivo de cotizaciones: ", path)
  cols <- c(
    "PLACA", "CODIGO_DANE", "EDAD", "MODELO", "CANAL", "PRODUCTO", "MARCA", "CLASE",
    "VALOR_ASEGURADO", "PRIMA_COTIZADA", "PRIMA_COTIZADA_2", "PRIMA_COTIZADA_3", "PRIMA_COTIZADA_4"
  )
  ext <- tolower(tools::file_ext(path))
  if (identical(ext, "parquet")) {
    if (!requireNamespace("arrow", quietly = TRUE)) {
      stop("Para leer .parquet instale el paquete R 'arrow'. Ejecute shinyapp2.0/install_dependencies.R.")
    }
    ds <- arrow::open_dataset(path)
    available <- intersect(cols, names(ds))
    return(as.data.frame(ds %>% dplyr::select(dplyr::all_of(available)) %>% dplyr::collect(), stringsAsFactors = FALSE))
  }
  if (identical(ext, "csv")) {
    x <- read_csv_data(path)
    available <- intersect(cols, names(x))
    return(x[, available, drop = FALSE])
  }
  stop("Formato no soportado para cotizaciones: .", ext, ". Use .parquet o .csv.")
}

population_30_50 <- function(population) {
  age_cols <- paste0("T_", 30:50)
  existing <- intersect(age_cols, names(population))
  if (!length(existing)) stop("No se encontraron columnas T_30 a T_50 en poblacion DANE.")
  data.frame(
    dane = dane_key(population[["MPIO"]]),
    poblacion_30_50 = rowSums(population[, existing, drop = FALSE], na.rm = TRUE),
    stringsAsFactors = FALSE
  ) %>%
    group_by(dane) %>%
    summarise(poblacion_DANE_30_50 = sum(poblacion_30_50, na.rm = TRUE), .groups = "drop")
}

build_opportunity_metrics <- function(quotes, clients, population) {
  required_cols <- c("PLACA", "CODIGO_DANE", "EDAD", "MODELO", "CANAL", "MARCA", "CLASE", "VALOR_ASEGURADO",
                     "PRIMA_COTIZADA", "PRIMA_COTIZADA_2", "PRIMA_COTIZADA_3", "PRIMA_COTIZADA_4")
  missing_cols <- setdiff(required_cols, names(quotes))
  if (length(missing_cols)) stop("Faltan columnas en cotizaciones: ", paste(missing_cols, collapse = ", "))
  if (!"PRODUCTO" %in% names(quotes)) quotes$PRODUCTO <- NA_character_

  q <- quotes
  q$row_id <- seq_len(nrow(q))
  q$placa_key <- toupper(clean_text(q$PLACA))
  q$dane <- dane_key(q$CODIGO_DANE)
  q$edad_num <- safe_num(q$EDAD)
  q$modelo_num <- safe_num(q$MODELO)
  q$valor_asegurado_num <- parse_amount(q$VALOR_ASEGURADO)
  q$prima_1 <- parse_amount(q$PRIMA_COTIZADA)
  q$prima_2 <- parse_amount(q$PRIMA_COTIZADA_2)
  q$prima_3 <- parse_amount(q$PRIMA_COTIZADA_3)
  q$prima_4 <- parse_amount(q$PRIMA_COTIZADA_4)
  q <- q[!is.na(q$placa_key) & !is.na(q$dane), , drop = FALSE]
  if (!nrow(q)) stop("No hay cotizaciones con PLACA y CODIGO_DANE validos.")

  plate_muni <- q %>%
    group_by(placa_key, dane) %>%
    summarise(
      row_first = min(row_id, na.rm = TRUE),
      cotizaciones_placa_municipio = n(),
      canales_distintos = n_distinct(clean_text(CANAL), na.rm = TRUE),
      productos_distintos = n_distinct(clean_text(PRODUCTO), na.rm = TRUE),
      edad_30_50 = any(edad_num >= 30 & edad_num <= 50, na.rm = TRUE),
      modelo_2020_2024 = any(modelo_num >= 2020 & modelo_num <= 2024, na.rm = TRUE),
      marca_principal = most_frequent(MARCA),
      clase_principal = most_frequent(CLASE),
      canal_principal = most_frequent(CANAL),
      prima_promedio_autos_esencial = mean(ifelse(prima_1 > 0, prima_1, NA_real_), na.rm = TRUE),
      prima_promedio_autos_esencial_totales = mean(ifelse(prima_2 > 0, prima_2, NA_real_), na.rm = TRUE),
      prima_promedio_autos_plus = mean(ifelse(prima_3 > 0, prima_3, NA_real_), na.rm = TRUE),
      prima_promedio_autos_llave_en_mano = mean(ifelse(prima_4 > 0, prima_4, NA_real_), na.rm = TRUE),
      prima_promedio_general = mean(c(prima_1[prima_1 > 0], prima_2[prima_2 > 0], prima_3[prima_3 > 0], prima_4[prima_4 > 0]), na.rm = TRUE),
      valor_asegurado_promedio = mean(valor_asegurado_num, na.rm = TRUE),
      .groups = "drop"
    )

  plate_assignment <- plate_muni %>%
    arrange(placa_key, desc(cotizaciones_placa_municipio), row_first) %>%
    group_by(placa_key) %>%
    slice(1) %>%
    ungroup()

  cotizaciones_muni <- q %>%
    group_by(dane) %>%
    summarise(
      cotizaciones_totales = n(),
      cotizaciones_canal_directo = sum(toupper(clean_text(CANAL)) %in% c("CD", "DIRECTO", "CANALDIRECTO", "CANAL DIRECTO", "WS"), na.rm = TRUE),
      canales_distintos_municipio = n_distinct(clean_text(CANAL), na.rm = TRUE),
      .groups = "drop"
    ) %>%
    mutate(
      cotizaciones_otros_canales = cotizaciones_totales - cotizaciones_canal_directo,
      participacion_canal_directo = cotizaciones_canal_directo / pmax(cotizaciones_totales, 1)
    )

  plate_metrics <- plate_assignment %>%
    group_by(dane) %>%
    summarise(
      placas_unicas_cotizadas = n_distinct(placa_key),
      placas_unicas_modelo_2020_2024 = sum(modelo_2020_2024, na.rm = TRUE),
      placas_unicas_clientes_30_50 = sum(edad_30_50, na.rm = TRUE),
      porcentaje_modelos_2020_2024 = placas_unicas_modelo_2020_2024 / pmax(placas_unicas_cotizadas, 1),
      porcentaje_clientes_30_50 = placas_unicas_clientes_30_50 / pmax(placas_unicas_cotizadas, 1),
      prima_promedio_autos_esencial = mean(prima_promedio_autos_esencial, na.rm = TRUE),
      prima_promedio_autos_esencial_totales = mean(prima_promedio_autos_esencial_totales, na.rm = TRUE),
      prima_promedio_autos_plus = mean(prima_promedio_autos_plus, na.rm = TRUE),
      prima_promedio_autos_llave_en_mano = mean(prima_promedio_autos_llave_en_mano, na.rm = TRUE),
      prima_promedio_general = mean(prima_promedio_general, na.rm = TRUE),
      valor_asegurado_promedio = mean(valor_asegurado_promedio, na.rm = TRUE),
      marca_mas_frecuente = most_frequent(marca_principal),
      clase_mas_frecuente = most_frequent(clase_principal),
      canal_dominante = most_frequent(canal_principal),
      cotizaciones_promedio_por_placa = mean(cotizaciones_placa_municipio, na.rm = TRUE),
      numero_canales_distintos_por_placa = mean(canales_distintos, na.rm = TRUE),
      numero_productos_cotizados_por_placa = mean(productos_distintos, na.rm = TRUE),
      .groups = "drop"
    )

  clients_muni <- clients
  clients_muni$dane <- if ("CODINE" %in% names(clients_muni)) dane_key(clients_muni$CODINE) else NA_character_
  clients_muni$id_cliente <- if ("NUMID" %in% names(clients_muni)) clean_text(clients_muni$NUMID) else seq_len(nrow(clients_muni))
  clients_muni <- clients_muni %>%
    filter(!is.na(dane), !is.na(id_cliente)) %>%
    distinct(dane, id_cliente) %>%
    group_by(dane) %>%
    summarise(clientes_vigentes = n_distinct(id_cliente), .groups = "drop")

  out <- plate_metrics %>%
    full_join(cotizaciones_muni, by = "dane") %>%
    left_join(clients_muni, by = "dane") %>%
    left_join(population_30_50(population), by = "dane")

  numeric_zero <- c("placas_unicas_cotizadas", "placas_unicas_modelo_2020_2024", "placas_unicas_clientes_30_50",
                    "cotizaciones_totales", "cotizaciones_canal_directo", "cotizaciones_otros_canales",
                    "clientes_vigentes", "poblacion_DANE_30_50")
  for (col in intersect(numeric_zero, names(out))) out[[col]][is.na(out[[col]])] <- 0

  out %>%
    mutate(
      penetracion_cotizacion_30_50 = placas_unicas_clientes_30_50 / pmax(poblacion_DANE_30_50, 1),
      relacion_cotizaciones_clientes = placas_unicas_cotizadas / (clientes_vigentes + 1),
      oportunidad_frente_clientes = placas_unicas_cotizadas / (clientes_vigentes + 1),
      presencia_digital_o_canal = participacion_canal_directo,
      confiabilidad_muestra = pmin(1, placas_unicas_cotizadas / 30),
      fit_vehiculo_ajustado = porcentaje_modelos_2020_2024 * confiabilidad_muestra,
      fit_edad_ajustado = porcentaje_clientes_30_50 * confiabilidad_muestra,
      score_prioridad_pauta = 100 * (
        0.40 * rank01(log1p(placas_unicas_cotizadas)) +
          0.20 * rank01(log1p(poblacion_DANE_30_50)) +
          0.15 * rank01(fit_vehiculo_ajustado) +
          0.10 * rank01(fit_edad_ajustado) +
          0.10 * rank01(prima_promedio_autos_plus) +
          0.05 * rank01(log1p(oportunidad_frente_clientes))
      ),
      indice_oportunidad = score_prioridad_pauta,
      categoria_oportunidad = dplyr::case_when(
        score_prioridad_pauta >= 80 ~ "Prioridad alta",
        score_prioridad_pauta >= 60 ~ "Prioridad media",
        score_prioridad_pauta >= 40 ~ "Oportunidad exploratoria",
        TRUE ~ "Baja prioridad"
      )
    )
}

message("Leyendo clientes vigentes...")
clients <- as.data.frame(readxl::read_excel(clients_file, sheet = clients_sheet, col_types = "text"), stringsAsFactors = FALSE)

message("Leyendo poblacion DANE...")
population <- read_csv_data(population_file)

message("Leyendo cotizaciones y calculando indicadores...")
quotes <- read_quotes(quotes_file)
metrics <- build_opportunity_metrics(quotes, clients, population)

dir.create(dirname(output_file), recursive = TRUE, showWarnings = FALSE)
saveRDS(metrics, output_file, compress = "xz")

message("OK: ", nrow(metrics), " municipios guardados en ", normalizePath(output_file, winslash = "/", mustWork = FALSE))
