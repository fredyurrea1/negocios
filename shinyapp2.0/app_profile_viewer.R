app_dir <- normalizePath(getwd(), winslash = "/", mustWork = TRUE)
if (!file.exists(file.path(app_dir, "app_profile_viewer.R"))) {
  app_dir <- normalizePath(file.path(getwd(), "shinyapp2.0"), winslash = "/", mustWork = TRUE)
}

user_lib <- path.expand(Sys.getenv("R_LIBS_USER"))
if (dir.exists(user_lib)) .libPaths(c(user_lib, .libPaths()))

suppressPackageStartupMessages({
  library(shiny)
  library(bslib)
  library(DT)
  library(plotly)
  library(scales)
})

profile_dir <- file.path(app_dir, "data", "profile")
read_profile <- function(name) {
  path <- file.path(profile_dir, name)
  validate(need(file.exists(path), paste("No existe", path, "- corre primero profile_clientes.py")))
  read.csv(path, stringsAsFactors = FALSE, fileEncoding = "UTF-8")
}

ui <- page_navbar(
  title = "Cliente 2.0 | Perfil Python",
  theme = bs_theme(version = 5, bootswatch = "flatly", primary = "#003781"),
  nav_panel(
    "Columnas",
    layout_columns(
      col_widths = c(12),
      card(
        card_header("Diccionario de variables"),
        DTOutput("schema_table")
      )
    )
  ),
  nav_panel(
    "Categoricas",
    layout_columns(
      col_widths = c(4, 8),
      card(
        card_header("Variable"),
        uiOutput("category_selector")
      ),
      card(
        card_header("Distribucion"),
        plotlyOutput("category_plot", height = "520px")
      )
    )
  ),
  nav_panel(
    "Numericas",
    card(
      card_header("Resumen numerico"),
      DTOutput("numeric_table")
    )
  )
)

server <- function(input, output, session) {
  schema <- reactive(read_profile("03_schema_intermediario.csv"))
  categories <- reactive(read_profile("04_categoricas_intermediario.csv"))
  numerics <- reactive(read_profile("05_numericas_intermediario.csv"))

  output$schema_table <- renderDT({
    datatable(
      schema(),
      rownames = FALSE,
      filter = "top",
      options = list(pageLength = 20, scrollX = TRUE)
    ) %>%
      formatPercentage("pct_nulos", digits = 1)
  })

  output$category_selector <- renderUI({
    choices <- sort(unique(categories()$columna))
    selectInput("category_col", "Columna", choices = choices, selected = choices[[1]])
  })

  output$category_plot <- renderPlotly({
    req(input$category_col)
    df <- categories()
    df <- df[df$columna == input$category_col, , drop = FALSE]
    df <- df[order(df$n, decreasing = FALSE), , drop = FALSE]
    plot_ly(
      df,
      x = ~n,
      y = ~reorder(categoria, n),
      type = "bar",
      orientation = "h",
      marker = list(color = "#007AB3")
    ) %>%
      layout(
        xaxis = list(title = "Filas"),
        yaxis = list(title = ""),
        margin = list(l = 150, r = 20, t = 10, b = 50)
      ) %>%
      config(displayModeBar = FALSE)
  })

  output$numeric_table <- renderDT({
    datatable(
      numerics(),
      rownames = FALSE,
      filter = "top",
      options = list(pageLength = 20, scrollX = TRUE)
    ) %>%
      formatRound(c("media", "mediana", "p25", "p75", "min", "max"), digits = 2)
  })
}

shinyApp(ui, server)
