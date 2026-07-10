app_dir <- normalizePath(getwd(), winslash = "/", mustWork = TRUE)
if (!file.exists(file.path(app_dir, "profile_clientes.R"))) {
  app_dir <- normalizePath(file.path(getwd(), "shinyapp2.0"), winslash = "/", mustWork = TRUE)
}

user_lib <- path.expand(Sys.getenv("R_LIBS_USER"))
if (dir.exists(user_lib)) .libPaths(c(user_lib, .libPaths()))

required <- c("readxl")
missing <- required[!vapply(required, requireNamespace, logical(1), quietly = TRUE)]
if (length(missing)) {
  stop(
    "Faltan paquetes de R: ",
    paste(missing, collapse = ", "),
    ". Instale con: install.packages('readxl')"
  )
}

args <- commandArgs(trailingOnly = TRUE)
source_path <- if (length(args) >= 1) {
  args[[1]]
} else {
  "C:/Users/furre/OneDrive/Documentos/datacanal/CLIENTESVIGENTES.xlsx"
}

target_intermediary <- if (length(args) >= 2) args[[2]] else "CLAVE DIRECTA"
sheet_name <- if (length(args) >= 3) args[[3]] else "Hoja1"

out_dir <- file.path(app_dir, "data", "profile_r")
dir.create(out_dir, recursive = TRUE, showWarnings = FALSE)

clean_text <- function(x) {
  x <- trimws(as.character(x))
  x[x == "" | is.na(x)] <- NA_character_
  x
}

ascii_text <- function(x) {
  x <- as.character(x)
  iconv(x, from = "", to = "ASCII//TRANSLIT", sub = "")
}

safe_write <- function(x, filename) {
  text_cols <- vapply(x, is.character, logical(1))
  x[text_cols] <- lapply(x[text_cols], ascii_text)
  write.csv(
    x,
    file = file.path(out_dir, filename),
    row.names = FALSE,
    na = "",
    fileEncoding = "UTF-8"
  )
}

tipo_sugerido <- function(x) {
  total <- length(x)
  n_unicos <- length(unique(x[!is.na(x)]))
  ratio_unicos <- n_unicos / max(total, 1)

  if (inherits(x, c("Date", "POSIXct", "POSIXlt"))) return("fecha")
  if (is.numeric(x)) {
    if (n_unicos <= 20) return("numerica_discreta")
    return("numerica_continua")
  }
  if (is.logical(x)) return("logica")
  if (n_unicos <= 2) return("binaria_texto")
  if (n_unicos <= 30) return("categorica")
  if (ratio_unicos > 0.85) return("identificador_o_texto_libre")
  "texto_categorico_alta_cardinalidad"
}

schema_table <- function(df) {
  data.frame(
    columna = names(df),
    dtype_r = vapply(df, function(x) paste(class(x), collapse = "|"), character(1)),
    tipo_sugerido = vapply(df, tipo_sugerido, character(1)),
    filas = nrow(df),
    no_nulos = vapply(df, function(x) sum(!is.na(x)), integer(1)),
    nulos = vapply(df, function(x) sum(is.na(x)), integer(1)),
    pct_nulos = vapply(df, function(x) mean(is.na(x)), numeric(1)),
    valores_unicos = vapply(df, function(x) length(unique(x[!is.na(x)])), integer(1)),
    ejemplos = vapply(
      df,
      function(x) paste(head(clean_text(x[!is.na(x)]), 5), collapse = " | "),
      character(1)
    ),
    stringsAsFactors = FALSE
  )
}

categorical_profile <- function(df, max_unique = 30) {
  tables <- list()

  for (col in names(df)) {
    values <- clean_text(df[[col]])
    n_unique <- length(unique(values[!is.na(values)]))
    if (n_unique == 0 || n_unique > max_unique) next

    values[is.na(values)] <- "Sin dato"
    counts <- as.data.frame(table(values, useNA = "no"), stringsAsFactors = FALSE)
    names(counts) <- c("categoria", "n")
    counts <- counts[order(counts$n, decreasing = TRUE), , drop = FALSE]
    counts$columna <- col
    counts$pct <- counts$n / sum(counts$n)
    tables[[col]] <- counts[, c("columna", "categoria", "n", "pct")]
  }

  if (!length(tables)) {
    return(data.frame(columna = character(), categoria = character(), n = integer(), pct = numeric()))
  }

  do.call(rbind, tables)
}

numeric_profile <- function(df) {
  numeric_cols <- names(df)[vapply(df, is.numeric, logical(1))]
  rows <- lapply(numeric_cols, function(col) {
    x <- df[[col]]
    data.frame(
      columna = col,
      n = sum(!is.na(x)),
      media = mean(x, na.rm = TRUE),
      mediana = median(x, na.rm = TRUE),
      p25 = as.numeric(stats::quantile(x, 0.25, na.rm = TRUE)),
      p75 = as.numeric(stats::quantile(x, 0.75, na.rm = TRUE)),
      min = min(x, na.rm = TRUE),
      max = max(x, na.rm = TRUE),
      stringsAsFactors = FALSE
    )
  })

  if (!length(rows)) {
    return(data.frame(columna = character(), n = integer(), media = numeric(), mediana = numeric()))
  }

  do.call(rbind, rows)
}

message("Leyendo: ", source_path)
clientes <- readxl::read_excel(source_path, sheet = sheet_name)
clientes <- as.data.frame(clientes, stringsAsFactors = FALSE)

safe_write(
  data.frame(
    campo = c("archivo", "hoja", "filas_total", "columnas_total", "intermediario_objetivo"),
    valor = c(source_path, sheet_name, nrow(clientes), ncol(clientes), target_intermediary),
    stringsAsFactors = FALSE
  ),
  "00_resumen.csv"
)

safe_write(schema_table(clientes), "01_schema_todos.csv")

if (!"INTERMEDIARIO" %in% names(clientes)) {
  stop("No existe la columna INTERMEDIARIO. Columnas disponibles: ", paste(names(clientes), collapse = ", "))
}

intermediarios <- clean_text(clientes$INTERMEDIARIO)
intermediarios[is.na(intermediarios)] <- "Sin dato"
intermediarios_count <- as.data.frame(table(intermediarios), stringsAsFactors = FALSE)
names(intermediarios_count) <- c("intermediario", "filas")
intermediarios_count <- intermediarios_count[order(intermediarios_count$filas, decreasing = TRUE), ]
safe_write(intermediarios_count, "02_intermediarios.csv")

clientes_filtrados <- clientes[toupper(clean_text(clientes$INTERMEDIARIO)) == toupper(target_intermediary), , drop = FALSE]

safe_write(
  data.frame(
    campo = c("intermediario_filtrado", "filas_intermediario", "clientes_unicos", "polizas_unicas"),
    valor = c(
      target_intermediary,
      nrow(clientes_filtrados),
      if ("NUMID" %in% names(clientes_filtrados)) length(unique(clientes_filtrados$NUMID[!is.na(clientes_filtrados$NUMID)])) else NA,
      if ("POLIZA" %in% names(clientes_filtrados)) length(unique(clientes_filtrados$POLIZA[!is.na(clientes_filtrados$POLIZA)])) else NA
    ),
    stringsAsFactors = FALSE
  ),
  "03_resumen_intermediario.csv"
)

safe_write(schema_table(clientes_filtrados), "04_schema_intermediario.csv")
safe_write(categorical_profile(clientes_filtrados), "05_categoricas_intermediario.csv")
safe_write(numeric_profile(clientes_filtrados), "06_numericas_intermediario.csv")

message("Perfil listo en: ", out_dir)
message("Filas para ", target_intermediary, ": ", nrow(clientes_filtrados))
