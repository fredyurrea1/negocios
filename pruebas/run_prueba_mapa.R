# Ejecutar desde la raiz del repo:
# source("pruebas/run_prueba_mapa.R")
#
# O copiar estas dos lineas en la consola de RStudio:
# setwd("C:/Users/furre/OneDrive/Documentos/nuevos-negocios-canal-directo")
# shiny::runApp("pruebas", launch.browser = TRUE)

required_packages <- c(
  "shiny",
  "bslib",
  "sf",
  "dplyr",
  "readr",
  "stringr",
  "leaflet",
  "scales",
  "htmltools"
)

missing_packages <- required_packages[
  !vapply(required_packages, requireNamespace, logical(1), quietly = TRUE)
]

if (length(missing_packages) > 0) {
  stop(
    "Faltan paquetes de R: ",
    paste(missing_packages, collapse = ", "),
    "\nInstalalos primero y vuelve a correr esta prueba."
  )
}

this_file <- tryCatch(
  normalizePath(sys.frame(1)$ofile, winslash = "/", mustWork = TRUE),
  error = function(e) NA_character_
)

if (is.na(this_file)) {
  repo_root <- normalizePath(getwd(), winslash = "/", mustWork = TRUE)
} else {
  repo_root <- normalizePath(file.path(dirname(this_file), ".."), winslash = "/", mustWork = TRUE)
}

setwd(repo_root)
shiny::runApp("pruebas", launch.browser = TRUE)
