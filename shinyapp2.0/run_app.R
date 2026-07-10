app_dir <- normalizePath(getwd(), winslash = "/", mustWork = TRUE)
if (!file.exists(file.path(app_dir, "app.R"))) {
  app_dir <- normalizePath(file.path(getwd(), "shinyapp2.0"), winslash = "/", mustWork = TRUE)
}

user_lib <- path.expand(Sys.getenv("R_LIBS_USER"))
if (dir.exists(user_lib)) .libPaths(c(user_lib, .libPaths()))

shiny::runApp(app_dir, host = "127.0.0.1", port = 3839, launch.browser = FALSE)
