lib <- path.expand(Sys.getenv("R_LIBS_USER"))
dir.create(lib, recursive = TRUE, showWarnings = FALSE)

locks <- list.files(lib, pattern = "^00LOCK", full.names = TRUE)
if (length(locks)) unlink(locks, recursive = TRUE, force = TRUE)

options(timeout = 900)

packages <- c("shiny", "bslib", "readxl", "dplyr", "plotly", "DT", "scales", "htmltools", "sf", "leaflet", "arrow")
installed <- rownames(installed.packages(lib.loc = lib))
missing <- setdiff(packages, installed)

if (length(missing)) {
  install.packages(
    missing,
    lib = lib,
    repos = "https://cloud.r-project.org",
    dependencies = c("Depends", "Imports", "LinkingTo")
  )
}

message("Dependencias listas en: ", lib)
