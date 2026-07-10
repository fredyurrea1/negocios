app_dir <- normalizePath(getwd(), winslash = "/", mustWork = TRUE)
if (!file.exists(file.path(app_dir, "app.R"))) {
  app_dir <- normalizePath(file.path(getwd(), "shinyapp2.0"), winslash = "/", mustWork = TRUE)
}

user_lib <- path.expand(Sys.getenv("R_LIBS_USER"))
if (dir.exists(user_lib)) .libPaths(c(user_lib, .libPaths()))

required <- c("shiny", "bslib", "readxl", "dplyr", "plotly", "DT", "scales", "htmltools", "sf", "leaflet")
missing <- required[!vapply(required, requireNamespace, logical(1), quietly = TRUE)]
if (length(missing)) {
  stop("Faltan paquetes de R: ", paste(missing, collapse = ", "), ". Ejecute shinyapp2.0/install_dependencies.R.")
}

suppressPackageStartupMessages({
  library(shiny)
  library(bslib)
  library(readxl)
  library(dplyr)
  library(plotly)
  library(DT)
  library(scales)
  library(htmltools)
  library(sf)
  library(leaflet)
})

config_path <- file.path(app_dir, "config.R")
if (!file.exists(config_path)) {
  stop("No existe config.R en: ", config_path)
}
source(config_path, local = TRUE, encoding = "UTF-8")
if (!exists("app_config") || !is.list(app_config)) {
  stop("config.R debe definir una lista llamada app_config.")
}

default_file <- app_config$clientes_vigentes_xlsx
default_sheet <- if (!is.null(app_config$clientes_vigentes_sheet)) app_config$clientes_vigentes_sheet else "Hoja1"
municipality_shape <- app_config$shape_municipios
quotes_file <- if (!is.null(app_config$cotizaciones_file)) app_config$cotizaciones_file else app_config$cotizaciones_csv
population_file <- app_config$poblacion_dane_csv
market_rds_file <- app_config$mercado_territorial_rds

fmt_int <- scales::label_number(big.mark = ".", decimal.mark = ",", accuracy = 1)
fmt_dec <- scales::label_number(big.mark = ".", decimal.mark = ",", accuracy = 0.1)
fmt_pct <- scales::label_percent(decimal.mark = ",", accuracy = 0.1)

clean_text <- function(x) {
  x <- trimws(as.character(x))
  x[x == "" | is.na(x)] <- NA_character_
  x
}

find_col <- function(df, exact = NULL, starts = NULL) {
  nms <- names(df)
  if (!is.null(exact) && exact %in% nms) return(exact)
  if (!is.null(starts)) {
    hit <- nms[tolower(substr(nms, 1, nchar(starts))) == tolower(starts)]
    if (length(hit)) return(hit[[1]])
  }
  NA_character_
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

normalize_key <- function(x) {
  x <- toupper(clean_text(x))
  x <- iconv(x, from = "", to = "ASCII//TRANSLIT", sub = "")
  x <- gsub("[^A-Z0-9 ]", " ", x)
  x <- gsub("\\s+", " ", x)
  trimws(x)
}

normalize_dept <- function(x) {
  x <- normalize_key(x)
  x[x %in% c("BOGOTA", "BOGOTA D C", "BOGOTA DC")] <- "BOGOTA D C"
  x[x == "NORTE DE SANTADER"] <- "NORTE DE SANTANDER"
  x[x == "CASANERO"] <- "CASANARE"
  x[x == "GUIAJIRA"] <- "LA GUAJIRA"
  x[x %in% c("SAN ANDRES", "ARCHIPIELAGO DE SAN ANDRES PROVIDENCIA")] <- "ARCHIPIELAGO DE SAN ANDRES PROVIDENCIA Y SANTA CATALINA"
  x
}

region_for <- function(dept_key) {
  dplyr::case_when(
    dept_key %in% c("ANTIOQUIA", "CALDAS", "QUINDIO", "RISARALDA") ~ "Antioquia y eje",
    dept_key %in% c("BOGOTA D C", "CUNDINAMARCA") ~ "Bogota",
    dept_key %in% c("ATLANTICO", "BOLIVAR", "CESAR", "CORDOBA", "LA GUAJIRA", "MAGDALENA", "SUCRE") ~ "Costa atlantica",
    dept_key %in% c("VALLE DEL CAUCA", "TOLIMA", "HUILA", "NARINO", "CAUCA") ~ "Occidente y centro",
    dept_key %in% c("SANTANDER", "NORTE DE SANTANDER", "BOYACA", "META") ~ "Oriente",
    TRUE ~ "Resto del pais"
  )
}

dane_key <- function(x) {
  values <- suppressWarnings(as.numeric(x))
  out <- ifelse(is.na(values), NA_character_, sprintf("%05.0f", values))
  out
}

to_millions <- function(x) {
  values <- parse_amount(x)
  med <- stats::median(values, na.rm = TRUE)
  if (is.finite(med) && med > 1000) values / 1000000 else values
}

top_counts <- function(df, col, n = 12) {
  if (is.na(col) || !col %in% names(df)) {
    return(data.frame(categoria = character(), clientes = integer(), participacion = numeric()))
  }
  x <- clean_text(df[[col]])
  x[is.na(x)] <- "Sin dato"
  out <- as.data.frame(table(x), stringsAsFactors = FALSE)
  names(out) <- c("categoria", "clientes")
  out <- out[order(out$clientes, decreasing = TRUE), , drop = FALSE]
  out <- head(out, n)
  out$participacion <- out$clientes / max(sum(out$clientes), 1)
  out
}

hist_counts <- function(x, breaks, labels) {
  bucket <- cut(safe_num(x), breaks = breaks, labels = labels, right = FALSE, include.lowest = TRUE)
  bucket <- as.character(bucket)
  bucket[is.na(bucket)] <- "Sin dato"
  out <- as.data.frame(table(bucket), stringsAsFactors = FALSE)
  names(out) <- c("categoria", "clientes")
  out$participacion <- out$clientes / max(sum(out$clientes), 1)
  out
}

schema_table <- function(df) {
  data.frame(
    columna = names(df),
    tipo_r = vapply(df, function(x) paste(class(x), collapse = "|"), character(1)),
    no_nulos = vapply(df, function(x) sum(!is.na(x)), integer(1)),
    nulos = vapply(df, function(x) sum(is.na(x)), integer(1)),
    pct_nulos = vapply(df, function(x) mean(is.na(x)), numeric(1)),
    valores_unicos = vapply(df, function(x) length(unique(x[!is.na(x)])), integer(1)),
    stringsAsFactors = FALSE
  )
}

client_municipality_counts <- function(df, cols) {
  if (!"CODINE" %in% names(df) && (is.na(cols$ciudad) || !cols$ciudad %in% names(df))) {
    return(data.frame(dane = character(), ciudad_key = character(), clientes = integer()))
  }

  id <- if ("NUMID" %in% names(df)) clean_text(df$NUMID) else seq_len(nrow(df))
  dane <- if ("CODINE" %in% names(df)) dane_key(df$CODINE) else rep(NA_character_, nrow(df))
  ciudad_key <- if (!is.na(cols$ciudad) && cols$ciudad %in% names(df)) normalize_key(df[[cols$ciudad]]) else rep(NA_character_, nrow(df))

  base <- data.frame(id = id, dane = dane, ciudad_key = ciudad_key, stringsAsFactors = FALSE)
  base <- base[!is.na(base$id) & (!is.na(base$dane) | !is.na(base$ciudad_key)), , drop = FALSE]
  base <- unique(base)

  by_dane <- base[!is.na(base$dane), , drop = FALSE] %>%
    group_by(dane) %>%
    summarise(clientes = n_distinct(id), .groups = "drop")

  by_city <- base[is.na(base$dane) & !is.na(base$ciudad_key), , drop = FALSE] %>%
    group_by(ciudad_key) %>%
    summarise(clientes_sin_dane = n_distinct(id), .groups = "drop")

  list(by_dane = by_dane, by_city = by_city)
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

minmax01 <- function(x) {
  x <- suppressWarnings(as.numeric(x))
  rng <- range(x, na.rm = TRUE)
  if (!all(is.finite(rng)) || rng[[1]] == rng[[2]]) return(rep(0, length(x)))
  (x - rng[[1]]) / (rng[[2]] - rng[[1]])
}

rank01 <- function(x) {
  x <- suppressWarnings(as.numeric(x))
  out <- rep(0, length(x))
  ok <- is.finite(x)
  if (sum(ok) > 1) out[ok] <- dplyr::percent_rank(x[ok])
  if (sum(ok) == 1) out[ok] <- 1
  out
}

weighted_avg <- function(value, weight) {
  value <- suppressWarnings(as.numeric(value))
  weight <- suppressWarnings(as.numeric(weight))
  ok <- is.finite(value) & is.finite(weight) & weight > 0
  if (!any(ok)) return(NA_real_)
  stats::weighted.mean(value[ok], weight[ok], na.rm = TRUE)
}

read_csv_data <- function(path) {
  validate(need(file.exists(path), paste("No existe el archivo:", path)))
  bytes <- readBin(path, what = "raw", n = file.info(path)$size)
  text <- rawToChar(bytes)
  text <- iconv(text, from = "UTF-8", to = "UTF-8", sub = "")
  if (is.na(text)) text <- iconv(rawToChar(bytes), from = "latin1", to = "UTF-8", sub = "")
  read.csv(text = text, stringsAsFactors = FALSE, check.names = FALSE)
}

read_table_data <- function(path) {
  validate(need(file.exists(path), paste("No existe el archivo:", path)))
  ext <- tolower(tools::file_ext(path))
  if (identical(ext, "parquet")) {
    validate(need(requireNamespace("arrow", quietly = TRUE), "Para leer cotizaciones .parquet instale el paquete R 'arrow'. Ejecute shinyapp2.0/install_dependencies.R."))
    return(as.data.frame(arrow::read_parquet(path), stringsAsFactors = FALSE))
  }
  if (identical(ext, "csv")) return(read_csv_data(path))
  stop("Formato no soportado para cotizaciones: .", ext, ". Use .parquet o .csv.")
}

population_30_50 <- function(population) {
  age_cols <- paste0("T_", 30:50)
  existing <- intersect(age_cols, names(population))
  validate(need(length(existing) > 0, "No se encontraron columnas T_30 a T_50 en poblacion DANE."))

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
  validate(need(!length(missing_cols), paste("Faltan columnas en cotizaciones:", paste(missing_cols, collapse = ", "))))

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
  validate(need(nrow(q) > 0, "No hay cotizaciones con PLACA y CODIGO_DANE validos."))

  plate_muni <- q %>%
    group_by(placa_key, dane) %>%
    summarise(
      row_first = min(row_id, na.rm = TRUE),
      cotizaciones_placa_municipio = n(),
      canales_distintos = n_distinct(clean_text(CANAL), na.rm = TRUE),
      productos_distintos = n_distinct(PRODUCTO, na.rm = TRUE),
      edad_30_50 = any(edad_num >= 30 & edad_num <= 50, na.rm = TRUE),
      modelo_2020_2024 = any(modelo_num >= 2020 & modelo_num <= 2024, na.rm = TRUE),
      marca_principal = most_frequent(MARCA),
      clase_principal = most_frequent(CLASE),
      canal_principal = most_frequent(CANAL),
      prima_promedio_autos_esencial = mean(ifelse(prima_1 > 0, prima_1, NA_real_), na.rm = TRUE),
      prima_promedio_autos_esencial_totales = mean(ifelse(prima_2 > 0, prima_2, NA_real_), na.rm = TRUE),
      prima_promedio_autos_plus = mean(ifelse(prima_3 > 0, prima_3, NA_real_), na.rm = TRUE),
      prima_promedio_autos_llave_en_mano = mean(ifelse(prima_4 > 0, prima_4, NA_real_), na.rm = TRUE),
      prima_minima_producto = mean(mapply(positive_min, prima_1, prima_2, prima_3, prima_4), na.rm = TRUE),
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
      prima_potencial_total = sum(prima_minima_producto, na.rm = TRUE),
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

  pop_muni <- population_30_50(population)

  out <- plate_metrics %>%
    full_join(cotizaciones_muni, by = "dane") %>%
    left_join(clients_muni, by = "dane") %>%
    left_join(pop_muni, by = "dane")

  numeric_zero <- c("placas_unicas_cotizadas", "placas_unicas_modelo_2020_2024", "placas_unicas_clientes_30_50",
                    "cotizaciones_totales", "cotizaciones_canal_directo", "cotizaciones_otros_canales",
                    "clientes_vigentes", "poblacion_DANE_30_50")
  for (col in intersect(numeric_zero, names(out))) out[[col]][is.na(out[[col]])] <- 0

  out <- out %>%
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

  out
}

aggregate_opportunity_metrics <- function(x, group_col) {
  if (!nrow(x)) return(x)
  x %>%
    group_by(.data[[group_col]]) %>%
    summarise(
      territorio = first(.data[[group_col]]),
      placas_unicas_cotizadas = sum(placas_unicas_cotizadas, na.rm = TRUE),
      placas_unicas_modelo_2020_2024 = sum(placas_unicas_modelo_2020_2024, na.rm = TRUE),
      placas_unicas_clientes_30_50 = sum(placas_unicas_clientes_30_50, na.rm = TRUE),
      cotizaciones_totales = sum(cotizaciones_totales, na.rm = TRUE),
      cotizaciones_canal_directo = sum(cotizaciones_canal_directo, na.rm = TRUE),
      cotizaciones_otros_canales = sum(cotizaciones_otros_canales, na.rm = TRUE),
      clientes_vigentes = sum(clientes_vigentes, na.rm = TRUE),
      poblacion_DANE_30_50 = sum(poblacion_DANE_30_50, na.rm = TRUE),
      prima_promedio_autos_esencial = weighted_avg(prima_promedio_autos_esencial, placas_unicas_cotizadas),
      prima_promedio_autos_esencial_totales = weighted_avg(prima_promedio_autos_esencial_totales, placas_unicas_cotizadas),
      prima_promedio_autos_plus = weighted_avg(prima_promedio_autos_plus, placas_unicas_cotizadas),
      prima_promedio_autos_llave_en_mano = weighted_avg(prima_promedio_autos_llave_en_mano, placas_unicas_cotizadas),
      prima_promedio_general = weighted_avg(prima_promedio_general, placas_unicas_cotizadas),
      valor_asegurado_promedio = weighted_avg(valor_asegurado_promedio, placas_unicas_cotizadas),
      marca_mas_frecuente = most_frequent(marca_mas_frecuente),
      clase_mas_frecuente = most_frequent(clase_mas_frecuente),
      canal_dominante = most_frequent(canal_dominante),
      .groups = "drop"
    ) %>%
    mutate(
      porcentaje_modelos_2020_2024 = placas_unicas_modelo_2020_2024 / pmax(placas_unicas_cotizadas, 1),
      porcentaje_clientes_30_50 = placas_unicas_clientes_30_50 / pmax(placas_unicas_cotizadas, 1),
      participacion_canal_directo = cotizaciones_canal_directo / pmax(cotizaciones_totales, 1),
      penetracion_cotizacion_30_50 = placas_unicas_clientes_30_50 / pmax(poblacion_DANE_30_50, 1),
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

kpi_card <- function(title, value, note = NULL, accent = "blue") {
  div(
    class = paste("metric-card", paste0("accent-", accent)),
    span(class = "metric-label", title),
    strong(class = "metric-value", value),
    if (!is.null(note)) span(class = "metric-note", note)
  )
}

section_title <- function(title, subtitle = NULL) {
  div(
    class = "section-title",
    h3(title),
    if (!is.null(subtitle)) p(subtitle)
  )
}

bar_plot <- function(df, color = "#007AB3", horizontal = TRUE) {
  if (!nrow(df)) return(plotly_empty(type = "scatter", mode = "markers"))
  if (horizontal) {
    df <- df[order(df$clientes, decreasing = FALSE), , drop = FALSE]
    plot_ly(
      df,
      x = ~clientes,
      y = ~reorder(categoria, clientes),
      type = "bar",
      orientation = "h",
      marker = list(color = color, line = list(color = "white", width = 1)),
      text = ~fmt_int(clientes),
      hovertemplate = "%{y}<br>Registros: %{text}<extra></extra>"
    ) %>%
      layout(
        xaxis = list(title = "", gridcolor = "#E8EDF4", zeroline = FALSE),
        yaxis = list(title = ""),
        margin = list(l = 120, r = 20, t = 8, b = 36),
        paper_bgcolor = "transparent",
        plot_bgcolor = "transparent"
      ) %>%
      config(displayModeBar = FALSE)
  } else {
    plot_ly(
      df,
      x = ~categoria,
      y = ~clientes,
      type = "bar",
      marker = list(color = color, line = list(color = "white", width = 1)),
      text = ~fmt_int(clientes),
      hovertemplate = "%{x}<br>Registros: %{text}<extra></extra>"
    ) %>%
      layout(
        xaxis = list(title = ""),
        yaxis = list(title = "", gridcolor = "#E8EDF4", zeroline = FALSE),
        margin = list(l = 45, r = 16, t = 8, b = 50),
        paper_bgcolor = "transparent",
        plot_bgcolor = "transparent"
      ) %>%
      config(displayModeBar = FALSE)
  }
}

donut_plot <- function(df, colors) {
  if (!nrow(df)) return(plotly_empty(type = "scatter", mode = "markers"))
  plot_ly(
    df,
    labels = ~categoria,
    values = ~clientes,
    type = "pie",
    hole = 0.62,
    textinfo = "label+percent",
    hovertemplate = "%{label}<br>Registros: %{value:,.0f}<extra></extra>",
    marker = list(colors = colors, line = list(color = "white", width = 2))
  ) %>%
    layout(
      showlegend = FALSE,
      margin = list(l = 8, r = 8, t = 8, b = 8),
      paper_bgcolor = "transparent",
      plot_bgcolor = "transparent"
    ) %>%
    config(displayModeBar = FALSE)
}

theme_v2 <- bs_theme(
  version = 5,
  bootswatch = "flatly",
  primary = "#003781",
  secondary = "#007AB3",
  success = "#168A6A",
  warning = "#C27A00",
  danger = "#C23B22"
)

opportunity_metric_labels <- c(
  "Score prioridad pauta" = "score_prioridad_pauta",
  "Placas unicas" = "placas_unicas_cotizadas",
  "Cotizaciones totales" = "cotizaciones_totales",
  "Prima promedio Autos Esencial" = "prima_promedio_autos_esencial",
  "Prima promedio Autos Esencial + Totales" = "prima_promedio_autos_esencial_totales",
  "Prima promedio Autos Plus" = "prima_promedio_autos_plus",
  "Prima promedio Autos Llave en Mano" = "prima_promedio_autos_llave_en_mano",
  "Prima promedio general" = "prima_promedio_general",
  "Valor asegurado promedio" = "valor_asegurado_promedio",
  "% modelos 2020-2024" = "porcentaje_modelos_2020_2024",
  "% cotizantes 30-50" = "porcentaje_clientes_30_50",
  "Poblacion DANE 30-50" = "poblacion_DANE_30_50",
  "Penetracion cotizacion 30-50" = "penetracion_cotizacion_30_50",
  "Participacion canal directo" = "participacion_canal_directo"
)

market_metric_labels <- c(
  "Ventas totales" = "ventas",
  "% hibridos" = "share_hibridos",
  "% electricos" = "share_electricos",
  "% hibridos + electricos" = "share_hibridos_electricos",
  "% gasolina" = "share_gasolina",
  "% diesel" = "share_diesel",
  "Volumen hibridos" = "Hibridos",
  "Volumen electricos" = "Electricos",
  "Parque automotor" = "automoviles"
)

ui <- navbarPage(
  title = div(class = "brand-lockup", span("CoE"), tags$small("Canal directo")),
  id = "main_nav",
  theme = theme_v2,
  header = tagList(
    tags$meta(name = "viewport", content = "width=device-width, initial-scale=1"),
    includeCSS(file.path(app_dir, "www", "styles.css"))
  ),
  tabPanel(
    "Perfil cliente",
    div(
      class = "app-shell",
      div(
        class = "dashboard-hero",
        div(
          class = "hero-copy",
          span(class = "eyebrow", "Cartera vigente"),
          h1("Descripcion del cliente actual"),
          p("Tablero calculado automaticamente desde CLIENTESVIGENTES.xlsx para comparar CLAVE DIRECTA contra el resto de intermediarios.")
        ),
        div(
          class = "hero-controls",
          selectInput(
            "portfolio_filter",
            "Filtro",
            choices = c(
              "CLAVE DIRECTA" = "clave",
              "Demas intermediarios" = "otros",
              "Todos" = "todos"
            ),
            selected = "clave"
          )
        )
      ),
      uiOutput("status_message"),
      uiOutput("kpi_grid"),
      fluidRow(
        column(width = 7, div(class = "panel-card tall", section_title("Mix de productos", "Distribucion por producto vigente"), plotlyOutput("product_plot", height = "390px"))),
        column(width = 5, div(class = "panel-card tall", section_title("Segmentos de valor", "Composicion comercial"), plotlyOutput("segment_plot", height = "390px")))
      ),
      fluidRow(
        column(width = 4, div(class = "panel-card", section_title("Generaciones", "Grupo etario"), plotlyOutput("generation_plot", height = "330px"))),
        column(width = 4, div(class = "panel-card", section_title("Edad", "Rangos priorizados"), plotlyOutput("age_plot", height = "330px"))),
        column(width = 4, div(class = "panel-card", section_title("Ingresos", "Rangos en millones"), plotlyOutput("income_plot", height = "330px")))
      ),
      fluidRow(
        column(width = 6, div(class = "panel-card", section_title("Antiguedad", "Anios de relacion"), plotlyOutput("tenure_plot", height = "340px"))),
        column(width = 6, div(class = "panel-card", section_title("Nivel de riesgo", "Distribucion de riesgo"), plotlyOutput("risk_plot", height = "340px")))
      ),
      fluidRow(
        column(width = 5, div(class = "panel-card", section_title("Ciudades principales", "Concentracion geografica"), plotlyOutput("city_plot", height = "380px"))),
        column(width = 7, div(class = "panel-card", section_title("Oportunidad de cross-sell", "Productos faltantes mas frecuentes"), plotlyOutput("cross_plot", height = "380px")))
      ),
      fluidRow(
        column(width = 6, div(class = "panel-card", section_title("Marcas de vehiculo", "Top con dato informado"), plotlyOutput("brand_plot", height = "350px"))),
        column(width = 6, div(class = "panel-card", section_title("Clase de vehiculo", "Tipo de activo asegurado"), plotlyOutput("class_plot", height = "350px")))
      ),
      div(
        class = "panel-card table-panel",
        section_title("Mapa de clientes por municipio", "Color segun proporcion de clientes del filtro activo"),
        leafletOutput("client_map", height = "650px")
      )
    )
  ),
  tabPanel(
    "Oportunidad pauta",
    div(
      class = "app-shell",
      div(
        class = "dashboard-hero",
        div(
          class = "hero-copy",
          span(class = "eyebrow", "Canal directo autos"),
          h1("Oportunidad publicitaria municipal"),
          p("Mapa construido con placas unicas cotizadas, prima Autos Plus, perfil de vehiculo, edad, poblacion DANE 30-50 y clientes vigentes.")
        ),
        div(
          class = "hero-controls",
          selectInput(
            "opportunity_level",
            "Nivel territorial",
            choices = c("Municipio" = "municipal", "Departamento" = "department", "Regional Allianz" = "regional"),
            selected = "municipal"
          ),
          selectInput(
            "opportunity_metric",
            "Pintar mapa por",
            choices = opportunity_metric_labels,
            selected = "score_prioridad_pauta"
          )
        )
      ),
      uiOutput("opportunity_kpis"),
      div(
        class = "panel-card table-panel",
        section_title("Mapa de oportunidad publicitaria", "Municipios coloreados por el indicador seleccionado"),
        leafletOutput("opportunity_map", height = "650px")
      ),
      fluidRow(
        column(width = 7, div(class = "panel-card", section_title("Matriz de priorizacion", "Demanda observada vs Prima Autos Plus, sin Bogota"), plotlyOutput("opportunity_scatter", height = "430px"))),
        column(width = 5, div(class = "panel-card", section_title("Categorias", "Distribucion de municipios"), plotlyOutput("opportunity_category_plot", height = "430px")))
      ),
      div(
        class = "panel-card table-panel",
        section_title("Ranking municipal", "Cotizaciones totales = filas de la muestra; placas unicas = vehiculos deduplicados"),
        DTOutput("opportunity_table")
      )
    )
  ),
  tabPanel(
    "Mercado automotor",
    div(
      class = "app-shell",
      div(
        class = "dashboard-hero",
        div(
          class = "hero-copy",
          span(class = "eyebrow", "Mercado y tecnologia"),
          h1("Mix tecnologico por territorio"),
          p("Ventas de autos por tecnologia, disponibles a nivel departamento y regional Allianz.")
        ),
        div(
          class = "hero-controls",
          selectInput(
            "market_level",
            "Nivel",
            choices = c("Departamentos" = "department", "Regionales Allianz" = "regional"),
            selected = "department"
          ),
          selectInput(
            "market_metric",
            "Pintar mapa por",
            choices = market_metric_labels,
            selected = "share_hibridos_electricos"
          )
        )
      ),
      uiOutput("market_kpis"),
      div(
        class = "panel-card table-panel",
        section_title("Mapa de mercado automotor", "Color segun el indicador seleccionado"),
        leafletOutput("market_map", height = "640px")
      ),
      fluidRow(
        column(width = 7, div(class = "panel-card", section_title("Mix tecnologico", "Composicion de ventas por tecnologia"), plotlyOutput("market_mix_plot", height = "430px"))),
        column(width = 5, div(class = "panel-card", section_title("Ranking", "Territorios ordenados por indicador"), DTOutput("market_table")))
      )
    )
  )
)

server <- function(input, output, session) {
  raw_data <- reactive({
    validate(need(file.exists(default_file), paste("No existe el archivo de clientes vigentes definido en config.R:", default_file)))
    as.data.frame(readxl::read_excel(default_file, sheet = default_sheet, col_types = "text"), stringsAsFactors = FALSE)
  })

  quotes_data <- reactive({
    read_table_data(quotes_file)
  })

  population_data <- reactive({
    read_csv_data(population_file)
  })

  market_data <- reactive({
    validate(need(file.exists(market_rds_file), paste("No existe el RDS de mercado definido en config.R:", market_rds_file)))
    readRDS(market_rds_file)
  })

  market_current <- reactive({
    level <- if (is.null(input$market_level)) "department" else input$market_level
    x <- market_data()[[level]]
    validate(need(!is.null(x), paste("No existe el nivel de mercado:", level)))
    x <- x %>%
      mutate(
        share_hibridos_electricos = ifelse(ventas > 0, (Hibridos + Electricos) / ventas, NA_real_)
      )
    x
  })

  municipalities <- reactive({
    validate(need(file.exists(municipality_shape), paste("No existe el shapefile:", municipality_shape)))
    shp <- sf::st_read(municipality_shape, quiet = TRUE)
    shp <- sf::st_transform(shp, 4326)
    shp$dane <- dane_key(shp$MPIO_CCNCT)
    shp$dane_dept <- sprintf("%02.0f", suppressWarnings(as.numeric(shp$DPTO_CCDGO)))
    shp$dept_key <- normalize_dept(shp$DPTO_CNMBR)
    shp$regional <- region_for(shp$dept_key)
    shp$ciudad_key <- normalize_key(shp$MPIO_CNMBR)
    shp$departamento <- shp$DPTO_CNMBR
    shp$municipio <- shp$MPIO_CNMBR
    suppressWarnings(sf::st_simplify(shp, dTolerance = 0.01, preserveTopology = TRUE))
  })

  client_data <- reactive({
    df <- raw_data()
    validate(need("INTERMEDIARIO" %in% names(df), "No existe la columna INTERMEDIARIO en el Excel."))
    intermediary <- toupper(clean_text(df$INTERMEDIARIO))
    if (identical(input$portfolio_filter, "clave")) {
      df[intermediary == "CLAVE DIRECTA", , drop = FALSE]
    } else if (identical(input$portfolio_filter, "otros")) {
      df[is.na(intermediary) | intermediary != "CLAVE DIRECTA", , drop = FALSE]
    } else {
      df
    }
  })

  cols <- reactive({
    df <- client_data()
    list(
      producto = find_col(df, "PRODUCTO"),
      segmento = find_col(df, "SEGMENTO_VC"),
      generacion = find_col(df, "Generacion"),
      ciudad = find_col(df, "POBLACION"),
      edad = find_col(df, "Edad"),
      ingresos = find_col(df, "INGRESOS"),
      antiguedad = find_col(df, starts = "Antig"),
      valor = find_col(df, "Valor_de_Cliente"),
      mix = find_col(df, "Mix"),
      cross = find_col(df, "Cross"),
      marca = find_col(df, "Marca"),
      clase = find_col(df, "Clase"),
      riesgo = find_col(df, "NVRIESGO")
    )
  })

  output$status_message <- renderUI({
    df <- client_data()
    filter_label <- switch(
      input$portfolio_filter,
      clave = "CLAVE DIRECTA",
      otros = "Demas intermediarios",
      todos = "Todos los intermediarios"
    )
    div(
      class = "status-line",
      strong("Filtro activo: "),
      filter_label,
      span(" | "),
      strong("Registros: "),
      fmt_int(nrow(df))
    )
  })

  output$kpi_grid <- renderUI({
    df <- client_data()
    c <- cols()
    clientes_unicos <- if ("NUMID" %in% names(df)) length(unique(df$NUMID[!is.na(df$NUMID)])) else nrow(df)
    polizas_unicas <- if ("POLIZA" %in% names(df)) length(unique(df$POLIZA[!is.na(df$POLIZA)])) else NA_real_
    edad_prom <- if (!is.na(c$edad)) mean(safe_num(df[[c$edad]]), na.rm = TRUE) else NA_real_
    ingreso_med <- if (!is.na(c$ingresos)) median(to_millions(df[[c$ingresos]]), na.rm = TRUE) else NA_real_
    antig_prom <- if (!is.na(c$antiguedad)) mean(safe_num(df[[c$antiguedad]]), na.rm = TRUE) else NA_real_
    solo_autos <- if (!is.na(c$mix)) sum(clean_text(df[[c$mix]]) == "Autos", na.rm = TRUE) else NA_real_

    div(
      class = "metric-grid",
      kpi_card("Clientes vigentes", fmt_int(clientes_unicos), "Identificaciones unicas", "blue"),
      kpi_card("Polizas vigentes", fmt_int(polizas_unicas), "Polizas unicas", "green"),
      kpi_card("Registros fuente", fmt_int(nrow(df)), "Filas filtradas", "teal"),
      kpi_card("Edad promedio", fmt_dec(edad_prom), "Clientes con edad", "gold"),
      kpi_card("Ingreso mediano", paste0("$", fmt_dec(ingreso_med), " M"), "Millones aproximados", "purple"),
      kpi_card("Solo Autos", fmt_pct(solo_autos / max(nrow(df), 1)), paste(fmt_int(solo_autos), "registros"), "red")
    )
  })

  output$product_plot <- renderPlotly({
    bar_plot(top_counts(client_data(), cols()$producto, 10), "#007AB3")
  })

  output$segment_plot <- renderPlotly({
    donut_plot(top_counts(client_data(), cols()$segmento, 8), c("#003781", "#111827", "#7C9CBF", "#B58A00", "#168A6A", "#C23B22", "#8A4FFF", "#667085"))
  })

  output$generation_plot <- renderPlotly({
    bar_plot(top_counts(client_data(), cols()$generacion, 8), "#168A6A")
  })

  output$age_plot <- renderPlotly({
    df <- client_data()
    c <- cols()
    validate(need(!is.na(c$edad), "No se encontro columna Edad"))
    bar_plot(
      hist_counts(
        df[[c$edad]],
        c(18, 30, 40, 50, 60, Inf),
        c("18-29", "30-39", "40-49", "50-59", "60+")
      ),
      "#C27A00",
      FALSE
    )
  })

  output$income_plot <- renderPlotly({
    df <- client_data()
    c <- cols()
    validate(need(!is.na(c$ingresos), "No se encontro columna INGRESOS"))
    bar_plot(
      hist_counts(
        to_millions(df[[c$ingresos]]),
        c(0, 1, 2, 4, 10, 20, 50, Inf),
        c("<1 M", "1-2 M", "2-4 M", "4-10 M", "10-20 M", "20-50 M", "50 M+")
      ),
      "#007AB3",
      FALSE
    )
  })

  output$tenure_plot <- renderPlotly({
    df <- client_data()
    c <- cols()
    validate(need(!is.na(c$antiguedad), "No se encontro columna de antiguedad"))
    bar_plot(hist_counts(df[[c$antiguedad]], c(0, 1, 3, 6, 10, 100), c("<1", "1-2", "3-5", "6-9", "10+")), "#8A4FFF", FALSE)
  })

  output$city_plot <- renderPlotly({
    bar_plot(top_counts(client_data(), cols()$ciudad, 12), "#415A77")
  })

  output$risk_plot <- renderPlotly({
    bar_plot(top_counts(client_data(), cols()$riesgo, 8), "#168A6A", FALSE)
  })

  output$cross_plot <- renderPlotly({
    bar_plot(top_counts(client_data(), cols()$cross, 10), "#C23B22")
  })

  output$brand_plot <- renderPlotly({
    brands <- top_counts(client_data(), cols()$marca, 12)
    brands <- brands[brands$categoria != "Sin dato", , drop = FALSE]
    bar_plot(brands, "#007AB3")
  })

  output$class_plot <- renderPlotly({
    classes <- top_counts(client_data(), cols()$clase, 8)
    classes <- classes[classes$categoria != "Sin dato", , drop = FALSE]
    donut_plot(classes, c("#003781", "#007AB3", "#168A6A", "#C27A00", "#C23B22", "#8A4FFF", "#667085", "#98A2B3"))
  })

  map_data <- reactive({
    shp <- municipalities()
    counts <- client_municipality_counts(client_data(), cols())

    shp <- shp %>%
      left_join(counts$by_dane, by = "dane")

    if (nrow(counts$by_city)) {
      shp <- shp %>%
        left_join(counts$by_city, by = "ciudad_key") %>%
        mutate(clientes = ifelse(is.na(clientes), clientes_sin_dane, clientes)) %>%
        select(-clientes_sin_dane)
    }

    shp$clientes[is.na(shp$clientes)] <- 0
    total <- if ("NUMID" %in% names(client_data())) {
      length(unique(client_data()[["NUMID"]][!is.na(client_data()[["NUMID"]])]))
    } else {
      nrow(client_data())
    }
    shp$proporcion <- if (total > 0) shp$clientes / total else 0
    shp
  })

  output$client_map <- renderLeaflet({
    shp <- map_data()
    values <- shp$proporcion
    domain <- values[is.finite(values)]
    if (!length(domain) || max(domain, na.rm = TRUE) <= 0) domain <- c(0, 1)
    domain <- range(c(0, domain), na.rm = TRUE)
    pal <- colorNumeric("YlGnBu", domain = domain, na.color = "#F0F3F8")

    popup <- paste0(
      "<div class='map-popup'><strong>", htmlEscape(shp$municipio), "</strong>",
      "<span>", htmlEscape(shp$departamento), "</span><hr>",
      "Clientes: <b>", fmt_int(shp$clientes), "</b><br>",
      "Proporcion: <b>", fmt_pct(shp$proporcion), "</b></div>"
    )

    leaflet(shp, options = leafletOptions(preferCanvas = TRUE)) %>%
      addProviderTiles(providers$CartoDB.Positron, options = providerTileOptions(noWrap = TRUE)) %>%
      addPolygons(
        fillColor = ~pal(proporcion),
        fillOpacity = ~ifelse(clientes > 0, 0.82, 0.18),
        color = "#FFFFFF",
        weight = 0.45,
        opacity = 0.85,
        popup = popup,
        highlightOptions = highlightOptions(weight = 2, color = "#003781", fillOpacity = 0.9, bringToFront = TRUE)
      ) %>%
      addLegend(
        position = "bottomright",
        pal = pal,
        values = ~proporcion,
        title = "Proporcion de clientes",
        labFormat = labelFormat(transform = function(x) 100 * x, suffix = "%", digits = 1),
        opacity = 0.9
      )
  })

  opportunity_metrics <- reactive({
    build_opportunity_metrics(quotes_data(), raw_data(), population_data())
  })

  opportunity_metrics_with_geo <- reactive({
    shp_names <- municipalities() %>%
      st_drop_geometry() %>%
      distinct(dane, dane_dept, departamento, dept_key, regional, municipio)
    opportunity_metrics() %>%
      left_join(shp_names, by = "dane") %>%
      mutate(
        departamento = ifelse(is.na(departamento), "Sin departamento", departamento),
        regional = ifelse(is.na(regional), "Sin regional", regional)
      )
  })

  opportunity_current_metrics <- reactive({
    level <- if (is.null(input$opportunity_level)) "municipal" else input$opportunity_level
    x <- opportunity_metrics_with_geo()
    if (identical(level, "regional")) {
      return(aggregate_opportunity_metrics(x, "regional"))
    }
    if (identical(level, "department")) {
      return(aggregate_opportunity_metrics(x, "departamento"))
    }
    x %>% mutate(territorio = municipio)
  })

  opportunity_map_data <- reactive({
    level <- if (is.null(input$opportunity_level)) "municipal" else input$opportunity_level
    muni <- municipalities()
    if (identical(level, "regional")) {
      shp <- muni %>%
        group_by(regional) %>%
        summarise(territorio = first(regional), .groups = "drop")
      metrics <- opportunity_current_metrics()
      out <- shp %>% left_join(metrics, by = "regional")
    } else if (identical(level, "department")) {
      shp <- muni %>%
        group_by(departamento, dane_dept, regional) %>%
        summarise(territorio = first(departamento), .groups = "drop")
      metrics <- opportunity_current_metrics()
      out <- shp %>% left_join(metrics, by = "departamento")
    } else {
      metrics <- opportunity_metrics()
      out <- muni %>%
        left_join(metrics, by = "dane") %>%
        mutate(territorio = municipio)
    }
    numeric_cols <- intersect(
      c(
        "score_prioridad_pauta", "indice_oportunidad", "placas_unicas_cotizadas", "cotizaciones_totales",
        "clientes_vigentes", "prima_promedio_autos_esencial",
        "prima_promedio_autos_esencial_totales", "prima_promedio_autos_plus",
        "prima_promedio_autos_llave_en_mano", "prima_promedio_general",
        "prima_potencial_total", "valor_asegurado_promedio",
        "porcentaje_modelos_2020_2024", "porcentaje_clientes_30_50",
        "poblacion_DANE_30_50", "penetracion_cotizacion_30_50",
        "participacion_canal_directo"
      ),
      names(out)
    )
    for (col in numeric_cols) out[[col]][is.na(out[[col]])] <- 0
    out$categoria_oportunidad[is.na(out$categoria_oportunidad)] <- "Sin datos"
    out$marca_mas_frecuente[is.na(out$marca_mas_frecuente)] <- "Sin datos"
    out$canal_dominante[is.na(out$canal_dominante)] <- "Sin datos"
    out
  })

  output$opportunity_kpis <- renderUI({
    x <- opportunity_current_metrics()
    div(
      class = "metric-grid",
      kpi_card("Placas unicas", fmt_int(sum(x$placas_unicas_cotizadas, na.rm = TRUE)), "Unidad principal del analisis", "blue"),
      kpi_card("Cotizaciones totales", fmt_int(sum(x$cotizaciones_totales, na.rm = TRUE)), "Filas validas de la muestra", "green"),
      kpi_card("Municipios con demanda", fmt_int(sum(x$placas_unicas_cotizadas > 0, na.rm = TRUE)), "Con al menos una placa", "teal"),
      kpi_card("Prima Autos Plus", paste0("$", fmt_int(mean(x$prima_promedio_autos_plus, na.rm = TRUE))), "Promedio municipal", "gold"),
      kpi_card("Modelos 2020-2024", fmt_pct(sum(x$placas_unicas_modelo_2020_2024, na.rm = TRUE) / pmax(sum(x$placas_unicas_cotizadas, na.rm = TRUE), 1)), "Fit vehiculo", "purple"),
      kpi_card("Cotizantes 30-50", fmt_pct(sum(x$placas_unicas_clientes_30_50, na.rm = TRUE) / pmax(sum(x$placas_unicas_cotizadas, na.rm = TRUE), 1)), "Fit edad", "red")
    )
  })

  output$opportunity_map <- renderLeaflet({
    shp <- opportunity_map_data()
    metric <- input$opportunity_metric
    validate(need(metric %in% names(shp), "Indicador no disponible."))
    shp$metric_value <- as.numeric(shp[[metric]])
    values <- shp$metric_value
    values[!is.finite(values)] <- NA_real_
    domain <- values[is.finite(values)]
    if (!length(domain) || max(domain, na.rm = TRUE) <= 0) domain <- c(0, 1)
    domain <- range(c(0, domain), na.rm = TRUE)
    pal <- colorNumeric("YlOrRd", domain = domain, na.color = "#F0F3F8")

    popup <- paste0(
      "<div class='map-popup'><strong>", htmlEscape(shp$territorio), "</strong>",
      if ("departamento" %in% names(shp) && !identical(input$opportunity_level, "department")) paste0("<span>", htmlEscape(shp$departamento), "</span>") else "",
      if ("regional" %in% names(shp) && !identical(input$opportunity_level, "regional")) paste0("<span>", htmlEscape(shp$regional), "</span>") else "",
      "<hr>",
      "Score prioridad pauta: <b>", fmt_dec(shp$score_prioridad_pauta), "</b><br>",
      "Categoria: <b>", htmlEscape(shp$categoria_oportunidad), "</b><br>",
      "Placas unicas: <b>", fmt_int(shp$placas_unicas_cotizadas), "</b><br>",
      "Cotizaciones totales: <b>", fmt_int(shp$cotizaciones_totales), "</b><br>",
      "Clientes vigentes: <b>", fmt_int(shp$clientes_vigentes), "</b><br>",
      "Prima Autos Plus: <b>$", fmt_int(shp$prima_promedio_autos_plus), "</b><br>",
      "% 30-50: <b>", fmt_pct(shp$porcentaje_clientes_30_50), "</b><br>",
      "Poblacion DANE 30-50: <b>", fmt_int(shp$poblacion_DANE_30_50), "</b><br>",
      "% modelos 2020-2024: <b>", fmt_pct(shp$porcentaje_modelos_2020_2024), "</b><br>",
      "Marca frecuente: <b>", htmlEscape(shp$marca_mas_frecuente), "</b><br>",
      "Canal dominante: <b>", htmlEscape(shp$canal_dominante), "</b></div>"
    )

    leaflet(shp, options = leafletOptions(preferCanvas = TRUE)) %>%
      addProviderTiles(providers$CartoDB.Positron, options = providerTileOptions(noWrap = TRUE)) %>%
      addPolygons(
        fillColor = ~pal(metric_value),
        fillOpacity = ~ifelse(is.finite(metric_value) & metric_value > 0, 0.82, 0.14),
        color = "#FFFFFF",
        weight = 0.45,
        opacity = 0.85,
        popup = popup,
        highlightOptions = highlightOptions(weight = 2, color = "#003781", fillOpacity = 0.9, bringToFront = TRUE)
      ) %>%
      addLegend(
        position = "bottomright",
        pal = pal,
        values = values,
        title = names(opportunity_metric_labels)[match(metric, opportunity_metric_labels)],
        opacity = 0.9
      )
  })

  output$opportunity_scatter <- renderPlotly({
    level <- if (is.null(input$opportunity_level)) "municipal" else input$opportunity_level
    x <- opportunity_current_metrics()
    if (identical(level, "municipal")) x <- x %>% filter(dane != "11001")
    level_label <- switch(level, municipal = "municipio", department = "departamento", regional = "regional")
    plot_ly(
      x,
      x = ~placas_unicas_cotizadas,
      y = ~prima_promedio_autos_plus,
      size = ~pmax(poblacion_DANE_30_50, 1),
      color = ~categoria_oportunidad,
      type = "scatter",
      mode = "markers",
      text = ~paste0(
        territorio,
        "<br>Placas unicas: ", fmt_int(placas_unicas_cotizadas),
        "<br>Cotizaciones totales: ", fmt_int(cotizaciones_totales),
        "<br>Prima Autos Plus: $", fmt_int(prima_promedio_autos_plus),
        "<br>Score prioridad pauta: ", fmt_dec(score_prioridad_pauta)
      ),
      hoverinfo = "text",
      marker = list(opacity = 0.78, line = list(color = "white", width = 1))
    ) %>%
      layout(
        xaxis = list(title = "Placas unicas cotizadas", gridcolor = "#E8EDF4"),
        yaxis = list(title = "Prima promedio Autos Plus", gridcolor = "#E8EDF4"),
        annotations = list(
          list(
            x = 1,
            y = 1.08,
            xref = "paper",
            yref = "paper",
            text = if (identical(level, "municipal")) "Bogota excluida del grafico" else paste("Nivel:", level_label),
            showarrow = FALSE,
            font = list(size = 11, color = "#667085"),
            xanchor = "right"
          )
        ),
        legend = list(orientation = "h", y = -0.2),
        margin = list(l = 70, r = 20, t = 10, b = 90),
        paper_bgcolor = "transparent",
        plot_bgcolor = "transparent"
      ) %>%
      config(displayModeBar = FALSE)
  })

  output$opportunity_category_plot <- renderPlotly({
    x <- opportunity_current_metrics() %>%
      count(categoria_oportunidad, name = "clientes") %>%
      rename(categoria = categoria_oportunidad)
    bar_plot(x, "#C27A00", FALSE)
  })

  output$opportunity_table <- renderDT({
    level <- if (is.null(input$opportunity_level)) "municipal" else input$opportunity_level
    x <- opportunity_current_metrics() %>%
      mutate(
        nivel = switch(level, municipal = "Municipio", department = "Departamento", regional = "Regional"),
        regional = if ("regional" %in% names(.)) regional else territorio,
        departamento = if ("departamento" %in% names(.)) departamento else NA_character_
      ) %>%
      transmute(
        Territorio = territorio,
        Nivel = nivel,
        Regional = regional,
        Departamento = departamento,
        `Score prioridad pauta` = round(score_prioridad_pauta, 1),
        Categoria = categoria_oportunidad,
        `Placas unicas` = placas_unicas_cotizadas,
        `Cotizaciones totales` = cotizaciones_totales,
        `Clientes vigentes` = clientes_vigentes,
        `Prima Autos Plus` = prima_promedio_autos_plus,
        `% 30-50` = porcentaje_clientes_30_50,
        `% modelos 2020-2024` = porcentaje_modelos_2020_2024,
        `Participacion canal directo` = participacion_canal_directo,
        `Poblacion DANE 30-50` = poblacion_DANE_30_50
      ) %>%
      arrange(desc(`Placas unicas`))

    datatable(x, rownames = FALSE, filter = "top", options = list(pageLength = 15, scrollX = TRUE, dom = "tip")) %>%
      formatRound(c("Score prioridad pauta", "Placas unicas", "Cotizaciones totales", "Clientes vigentes", "Prima Autos Plus", "Poblacion DANE 30-50"), digits = 0, mark = ".", dec.mark = ",") %>%
      formatPercentage(c("% 30-50", "% modelos 2020-2024", "Participacion canal directo"), digits = 1, dec.mark = ",")
  })

  output$market_kpis <- renderUI({
    x <- sf::st_drop_geometry(market_current())
    total <- sum(x$ventas, na.rm = TRUE)
    hibridos <- sum(x$Hibridos, na.rm = TRUE)
    electricos <- sum(x$Electricos, na.rm = TRUE)
    he <- hibridos + electricos
    div(
      class = "metric-grid",
      kpi_card("Ventas totales", fmt_int(total), "Enero 2025 a marzo 2026", "blue"),
      kpi_card("Hibridos", fmt_int(hibridos), fmt_pct(hibridos / pmax(total, 1)), "green"),
      kpi_card("Electricos", fmt_int(electricos), fmt_pct(electricos / pmax(total, 1)), "teal"),
      kpi_card("Hibridos + electricos", fmt_pct(he / pmax(total, 1)), paste(fmt_int(he), "unidades"), "gold"),
      kpi_card("Gasolina", fmt_pct(sum(x$Gasolina, na.rm = TRUE) / pmax(total, 1)), "Participacion", "purple"),
      kpi_card("Diesel", fmt_pct(sum(x$Diesel, na.rm = TRUE) / pmax(total, 1)), "Participacion", "red")
    )
  })

  output$market_map <- renderLeaflet({
    shp <- market_current()
    metric <- input$market_metric
    validate(need(metric %in% names(shp), "Indicador de mercado no disponible."))
    shp$metric_value <- as.numeric(shp[[metric]])
    values <- shp$metric_value
    values[!is.finite(values)] <- NA_real_
    domain <- values[is.finite(values)]
    if (!length(domain) || max(domain, na.rm = TRUE) <= 0) domain <- c(0, 1)
    domain <- range(c(0, domain), na.rm = TRUE)
    pal <- colorNumeric("YlGnBu", domain = domain, na.color = "#F0F3F8")
    name_col <- if (identical(input$market_level, "regional")) "regional" else "department"

    popup <- paste0(
      "<div class='map-popup'><strong>", htmlEscape(shp[[name_col]]), "</strong>",
      if (!identical(input$market_level, "regional")) paste0("<span>", htmlEscape(shp$regional), "</span>") else "",
      "<hr>Ventas: <b>", fmt_int(shp$ventas), "</b><br>",
      "Hibridos: <b>", fmt_int(shp$Hibridos), " (", fmt_pct(shp$share_hibridos), ")</b><br>",
      "Electricos: <b>", fmt_int(shp$Electricos), " (", fmt_pct(shp$share_electricos), ")</b><br>",
      "Hibridos + electricos: <b>", fmt_pct(shp$share_hibridos_electricos), "</b><br>",
      "Gasolina: <b>", fmt_pct(shp$share_gasolina), "</b><br>",
      "Diesel: <b>", fmt_pct(shp$share_diesel), "</b></div>"
    )

    leaflet(shp, options = leafletOptions(preferCanvas = TRUE)) %>%
      addProviderTiles(providers$CartoDB.Positron, options = providerTileOptions(noWrap = TRUE)) %>%
      addPolygons(
        fillColor = ~pal(metric_value),
        fillOpacity = ~ifelse(is.finite(metric_value) & metric_value > 0, 0.82, 0.18),
        color = "#FFFFFF",
        weight = 0.7,
        opacity = 0.9,
        popup = popup,
        highlightOptions = highlightOptions(weight = 2.2, color = "#003781", fillOpacity = 0.9, bringToFront = TRUE)
      ) %>%
      addLegend(
        position = "bottomright",
        pal = pal,
        values = values,
        title = names(market_metric_labels)[match(metric, market_metric_labels)],
        opacity = 0.9
      )
  })

  output$market_mix_plot <- renderPlotly({
    x <- sf::st_drop_geometry(market_current())
    name_col <- if (identical(input$market_level, "regional")) "regional" else "department"
    x <- x %>% arrange(desc(ventas)) %>% head(12)
    long <- bind_rows(
      transmute(x, territorio = .data[[name_col]], tecnologia = "Hibridos", valor = Hibridos),
      transmute(x, territorio = .data[[name_col]], tecnologia = "Electricos", valor = Electricos),
      transmute(x, territorio = .data[[name_col]], tecnologia = "Gasolina", valor = Gasolina),
      transmute(x, territorio = .data[[name_col]], tecnologia = "Diesel", valor = Diesel),
      transmute(x, territorio = .data[[name_col]], tecnologia = "Gas", valor = Gas)
    )
    plot_ly(
      long,
      x = ~valor,
      y = ~reorder(territorio, valor),
      color = ~tecnologia,
      colors = c(Hibridos = "#78BE20", Electricos = "#00A6A6", Gasolina = "#F28E2B", Diesel = "#59636E", Gas = "#8A4FFF"),
      type = "bar",
      orientation = "h",
      hovertemplate = "%{y}<br>%{fullData.name}: %{x:,.0f}<extra></extra>"
    ) %>%
      layout(
        barmode = "stack",
        xaxis = list(title = "Ventas", gridcolor = "#E8EDF4"),
        yaxis = list(title = ""),
        legend = list(orientation = "h", y = -0.18),
        margin = list(l = 130, r = 20, t = 10, b = 90),
        paper_bgcolor = "transparent",
        plot_bgcolor = "transparent"
      ) %>%
      config(displayModeBar = FALSE)
  })

  output$market_table <- renderDT({
    metric <- input$market_metric
    x <- sf::st_drop_geometry(market_current())
    name_col <- if (identical(input$market_level, "regional")) "regional" else "department"
    regional_values <- if ("regional" %in% names(x)) x$regional else x[[name_col]]
    x <- x %>%
      transmute(
        Territorio = .data[[name_col]],
        Regional = regional_values,
        Ventas = ventas,
        Hibridos = Hibridos,
        Electricos = Electricos,
        `% Hibridos` = share_hibridos,
        `% Electricos` = share_electricos,
        `% Hibridos + electricos` = share_hibridos_electricos,
        Indicador = .data[[metric]]
      ) %>%
      arrange(desc(Indicador))
    datatable(x, rownames = FALSE, options = list(pageLength = 12, scrollX = TRUE, dom = "tip")) %>%
      formatRound(c("Ventas", "Hibridos", "Electricos", "Indicador"), digits = 0, mark = ".", dec.mark = ",") %>%
      formatPercentage(c("% Hibridos", "% Electricos", "% Hibridos + electricos"), digits = 1, dec.mark = ",")
  })
}

shinyApp(ui, server)
