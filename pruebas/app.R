library(shiny)
library(bslib)
library(sf)
library(dplyr)
library(readr)
library(stringr)
library(leaflet)
library(scales)
library(htmltools)

find_repo_root <- function() {
  current <- normalizePath(getwd(), winslash = "/", mustWork = TRUE)
  for (i in seq_len(6)) {
    if (
      file.exists(file.path(current, "muestra_cotizaciones.csv")) &&
        file.exists(file.path(current, "raw_2026_poblacion_dane.csv")) &&
        file.exists(file.path(current, "shapes", "Copia de MGN_MPIO_POLITICO.shp"))
    ) {
      return(current)
    }
    parent <- dirname(current)
    if (identical(parent, current)) {
      break
    }
    current <- parent
  }
  stop("No se encontro la raiz del repo con las fuentes requeridas.")
}

clean_dane <- function(x) {
  x <- as.character(x)
  x <- str_replace(x, "\\.0$", "")
  x <- str_extract(x, "\\d+")
  str_pad(x, width = 5, pad = "0")
}

safe_row_sum <- function(data, cols) {
  available <- intersect(cols, names(data))
  if (length(available) == 0) {
    return(rep(0, nrow(data)))
  }
  rowSums(as.data.frame(lapply(data[available], as.numeric)), na.rm = TRUE)
}

col_or_na <- function(data, col) {
  if (col %in% names(data)) {
    data[[col]]
  } else {
    rep(NA, nrow(data))
  }
}

repo_root <- find_repo_root()

municipios <- st_read(
  file.path(repo_root, "shapes", "Copia de MGN_MPIO_POLITICO.shp"),
  quiet = TRUE
) %>%
  st_transform(4326) %>%
  mutate(
    codigo_dane = clean_dane(MPIO_CCNCT),
    municipio_shape = str_to_title(MPIO_CNMBR),
    departamento_shape = str_to_title(DPTO_CNMBR)
  )

cotizaciones_raw <- read_csv(
  file.path(repo_root, "muestra_cotizaciones.csv"),
  show_col_types = FALSE,
  locale = locale(encoding = "UTF-8")
)

cotizaciones <- cotizaciones_raw %>%
  mutate(
    codigo_dane = clean_dane(CODIGO_DANE),
    placa = str_squish(str_to_upper(as.character(PLACA))),
    marca = str_squish(str_to_upper(as.character(MARCA))),
    canal = str_squish(str_to_upper(as.character(CANAL))),
    modelo = suppressWarnings(as.integer(MODELO)),
    grupo_modelo = case_when(
      is.na(modelo) ~ "Sin modelo",
      modelo <= 2010 ~ "2010 o anteriores",
      modelo >= 2011 ~ as.character(modelo)
    )
  ) %>%
  filter(
    !is.na(placa),
    placa != "",
    !is.na(codigo_dane),
    codigo_dane != "00000"
  )

autos_unicos <- cotizaciones %>%
  arrange(placa, codigo_dane) %>%
  distinct(placa, .keep_all = TRUE)

poblacion_raw <- read_csv(
  file.path(repo_root, "raw_2026_poblacion_dane.csv"),
  show_col_types = FALSE,
  locale = locale(encoding = "UTF-8")
)

poblacion_total <- poblacion_raw %>%
  filter(AREA_GEOGRAFICA == "Total") %>%
  mutate(
    codigo_dane = clean_dane(MPIO),
    poblacion_total_2026 = as.numeric(TOTAL)
  )

poblacion_total$pob_18_29 <- safe_row_sum(poblacion_total, paste0("T_", 18:29))
poblacion_total$pob_30_40 <- safe_row_sum(poblacion_total, paste0("T_", 30:40))
poblacion_total$pob_41_50 <- safe_row_sum(poblacion_total, paste0("T_", 41:50))
poblacion_total$pob_51_65 <- safe_row_sum(poblacion_total, paste0("T_", 51:65))
poblacion_total$pob_66_mas <- safe_row_sum(
  poblacion_total,
  c(paste0("T_", 66:99), "T_100_mas")
)

poblacion_total <- poblacion_total %>%
  select(
    codigo_dane,
    poblacion_total_2026,
    pob_18_29,
    pob_30_40,
    pob_41_50,
    pob_51_65,
    pob_66_mas
  )

modelos_choices <- c(
  "Todos",
  "2010 o anteriores",
  sort(unique(autos_unicos$grupo_modelo[autos_unicos$grupo_modelo %in% as.character(2011:2027)])),
  "Sin modelo"
)

marcas_choices <- c(
  "Todas",
  sort(unique(autos_unicos$marca[!is.na(autos_unicos$marca) & autos_unicos$marca != ""]))
)

edad_choices <- c(
  "18-29" = "pob_18_29",
  "30-40" = "pob_30_40",
  "41-50" = "pob_41_50",
  "51-65" = "pob_51_65",
  "66+" = "pob_66_mas"
)

clientes_file <- file.path(repo_root, "CLIENTESVIGENTES.xlsx")
clientes_sample_n <- as.integer(Sys.getenv("CLIENTES_SAMPLE_N", "20000"))
clientes_status <- NULL

if (!file.exists(clientes_file)) {
  clientes_status <- "No se encontro CLIENTESVIGENTES.xlsx en la raiz del repo."
  clientes <- tibble()
} else if (!requireNamespace("readxl", quietly = TRUE)) {
  clientes_status <- "Para leer CLIENTESVIGENTES.xlsx instala el paquete readxl."
  clientes <- tibble()
} else {
  clientes_status <- paste0(
    "Muestra cargada desde CLIENTESVIGENTES.xlsx: primeras ",
    comma(clientes_sample_n),
    " filas."
  )

  clientes_raw <- readxl::read_excel(
    clientes_file,
    sheet = 1,
    n_max = clientes_sample_n,
    .name_repair = "minimal"
  )

  clientes <- clientes_raw %>%
    mutate(
      intermediario = str_squish(str_to_upper(as.character(col_or_na(cur_data_all(), "INTERMEDIARIO")))),
      segmento_intermediario = ifelse(
        intermediario == "CLAVE DIRECTA LEADS",
        "CLAVE DIRECTA LEADS",
        "OTROS INTERMEDIARIOS"
      ),
      codigo_dane = clean_dane(col_or_na(cur_data_all(), "CODINE")),
      sexo = str_squish(str_to_upper(as.character(col_or_na(cur_data_all(), "SEXO")))),
      estado_civil = str_squish(str_to_upper(as.character(col_or_na(cur_data_all(), "ECIVIL")))),
      situacion_laboral = str_squish(str_to_upper(as.character(col_or_na(cur_data_all(), "SITULABORAL")))),
      profesion = str_squish(str_to_upper(as.character(col_or_na(cur_data_all(), "PROF")))),
      poblacion_cliente = str_squish(str_to_title(as.character(col_or_na(cur_data_all(), "POBLACION")))),
      zona_cliente = str_squish(str_to_upper(as.character(col_or_na(cur_data_all(), "TXZONA")))),
      regional_cliente = str_squish(str_to_upper(as.character(col_or_na(cur_data_all(), "Regional")))),
      marca_cliente = str_squish(str_to_upper(as.character(col_or_na(cur_data_all(), "Marca")))),
      clase_cliente = str_squish(str_to_upper(as.character(col_or_na(cur_data_all(), "Clase")))),
      edad_cliente = suppressWarnings(as.numeric(col_or_na(cur_data_all(), "Edad"))),
      ingresos_cliente = suppressWarnings(as.numeric(col_or_na(cur_data_all(), "INGRESOS"))),
      grupo_edad_cliente = case_when(
        !is.na(edad_cliente) & edad_cliente >= 18 & edad_cliente <= 29 ~ "18-29",
        !is.na(edad_cliente) & edad_cliente >= 30 & edad_cliente <= 40 ~ "30-40",
        !is.na(edad_cliente) & edad_cliente >= 41 & edad_cliente <= 50 ~ "41-50",
        !is.na(edad_cliente) & edad_cliente >= 51 & edad_cliente <= 65 ~ "51-65",
        !is.na(edad_cliente) & edad_cliente >= 66 ~ "66+",
        TRUE ~ "Sin edad"
      )
    ) %>%
    filter(!is.na(intermediario), intermediario != "")
}

cliente_segmento_choices <- c("CLAVE DIRECTA LEADS", "OTROS INTERMEDIARIOS")
cliente_edad_choices <- c("18-29", "30-40", "41-50", "51-65", "66+", "Sin edad")
cliente_profesion_choices <- c(
  "Todas",
  sort(unique(clientes$profesion[!is.na(clientes$profesion) & clientes$profesion != ""]))
)
cliente_regional_choices <- c(
  "Todas",
  sort(unique(clientes$regional_cliente[!is.na(clientes$regional_cliente) & clientes$regional_cliente != ""]))
)

selected_labels <- function(selected, choices, all_value = NULL) {
  if (length(selected) == 0 || (!is.null(all_value) && all_value %in% selected)) {
    return(all_value %||% "Todos")
  }
  labels <- names(choices)[match(selected, choices)]
  labels <- labels[!is.na(labels)]
  if (length(labels) == 0) {
    labels <- selected
  }
  paste(labels, collapse = ", ")
}

`%||%` <- function(x, y) {
  if (is.null(x) || length(x) == 0 || all(is.na(x))) {
    y
  } else {
    x
  }
}

ui <- page_sidebar(
  title = "Prueba mapa autos y poblacion",
  theme = bs_theme(version = 5, bootswatch = "flatly"),
  sidebar = sidebar(
    width = 320,
    selectInput(
      "marca_filtro",
      "Marca",
      choices = marcas_choices,
      selected = "Todas",
      multiple = TRUE
    ),
    selectInput(
      "modelo_filtro",
      "Modelo del vehiculo",
      choices = modelos_choices,
      selected = "Todos",
      multiple = TRUE
    ),
    selectInput(
      "grupo_edad",
      "Grupo poblacional",
      choices = edad_choices,
      selected = "pob_30_40",
      multiple = TRUE
    ),
    selectInput(
      "metrica_mapa",
      "Variable del mapa",
      choices = c(
        "Autos unicos cotizados" = "autos_unicos",
        "Poblacion del grupo" = "poblacion_grupo",
        "Autos por 1.000 personas" = "autos_por_1000"
      ),
      selected = "autos_unicos"
    ),
    tags$hr(),
    tags$h5("Filtros clientes"),
    selectInput(
      "cliente_segmento",
      "Intermediario",
      choices = cliente_segmento_choices,
      selected = "CLAVE DIRECTA LEADS",
      multiple = TRUE
    ),
    selectInput(
      "cliente_grupo_edad",
      "Edad cliente",
      choices = cliente_edad_choices,
      selected = c("30-40", "41-50"),
      multiple = TRUE
    ),
    selectizeInput(
      "cliente_profesion",
      "Profesion",
      choices = cliente_profesion_choices,
      selected = "Todas",
      multiple = TRUE
    ),
    selectInput(
      "cliente_regional",
      "Regional",
      choices = cliente_regional_choices,
      selected = "Todas",
      multiple = TRUE
    ),
    tags$hr(),
    verbatimTextOutput("resumen_filtros")
  ),
  layout_column_wrap(
    width = 1,
    card(
      full_screen = TRUE,
      card_header("Mapa municipal"),
      leafletOutput("mapa_autos_poblacion", height = "720px")
    ),
    card(
      full_screen = TRUE,
      card_header("Perfil clientes"),
      layout_column_wrap(
        width = 1 / 2,
        card(
          card_header("Mapa clientes"),
          leafletOutput("mapa_clientes", height = "520px")
        ),
        card(
          card_header("Resumen"),
          verbatimTextOutput("resumen_clientes")
        ),
        card(
          card_header("Distribucion por edad"),
          plotOutput("plot_clientes_edad", height = "320px")
        ),
        card(
          card_header("Ingresos"),
          plotOutput("plot_clientes_ingresos", height = "320px")
        ),
        card(
          card_header("Profesiones"),
          plotOutput("plot_clientes_profesion", height = "360px")
        ),
        card(
          card_header("Ubicacion"),
          plotOutput("plot_clientes_ubicacion", height = "360px")
        )
      )
    )
  )
)

server <- function(input, output, session) {
  datos_mapa <- reactive({
    autos_filtrados <- autos_unicos

    marcas_seleccionadas <- input$marca_filtro %||% character(0)
    modelos_seleccionados <- input$modelo_filtro %||% character(0)
    grupos_edad_seleccionados <- input$grupo_edad %||% character(0)

    if (length(marcas_seleccionadas) > 0 && !"Todas" %in% marcas_seleccionadas) {
      autos_filtrados <- autos_filtrados %>%
        filter(marca %in% marcas_seleccionadas)
    }

    if (length(modelos_seleccionados) > 0 && !"Todos" %in% modelos_seleccionados) {
      autos_filtrados <- autos_filtrados %>%
        filter(grupo_modelo %in% modelos_seleccionados)
    }

    autos_municipio <- autos_filtrados %>%
      group_by(codigo_dane) %>%
      summarise(
        autos_unicos = n_distinct(placa),
        marcas = n_distinct(marca, na.rm = TRUE),
        modelos = n_distinct(modelo, na.rm = TRUE),
        canales = n_distinct(canal, na.rm = TRUE),
        .groups = "drop"
      )

    if (length(grupos_edad_seleccionados) == 0) {
      grupos_edad_seleccionados <- unname(edad_choices)
    }

    poblacion_grupo <- poblacion_total %>%
      transmute(
        codigo_dane,
        poblacion_grupo = rowSums(
          as.data.frame(across(all_of(grupos_edad_seleccionados))),
          na.rm = TRUE
        )
      )

    municipios %>%
      left_join(autos_municipio, by = "codigo_dane") %>%
      left_join(poblacion_grupo, by = "codigo_dane") %>%
      mutate(
        autos_unicos = ifelse(is.na(autos_unicos), 0, autos_unicos),
        marcas = ifelse(is.na(marcas), 0, marcas),
        modelos = ifelse(is.na(modelos), 0, modelos),
        canales = ifelse(is.na(canales), 0, canales),
        poblacion_grupo = ifelse(is.na(poblacion_grupo), 0, poblacion_grupo),
        autos_por_1000 = ifelse(
          poblacion_grupo > 0,
          autos_unicos / poblacion_grupo * 1000,
          0
        ),
        valor_mapa = .data[[input$metrica_mapa]]
      )
  })

  output$resumen_filtros <- renderText({
    datos <- datos_mapa() %>% st_drop_geometry()
    paste0(
      "Autos unicos: ", comma(sum(datos$autos_unicos, na.rm = TRUE)), "\n",
      "Municipios con autos: ", comma(sum(datos$autos_unicos > 0, na.rm = TRUE)), "\n",
      "Poblacion grupo: ", comma(sum(datos$poblacion_grupo, na.rm = TRUE)), "\n",
      "Tasa nacional aprox.: ",
      round(
        sum(datos$autos_unicos, na.rm = TRUE) /
          sum(datos$poblacion_grupo, na.rm = TRUE) * 1000,
        2
      ),
      " autos por 1.000 personas"
    )
  })

  output$mapa_autos_poblacion <- renderLeaflet({
    datos <- datos_mapa()

    pal <- colorNumeric(
      palette = "YlOrRd",
      domain = datos$valor_mapa,
      na.color = "#f0f0f0"
    )

    legend_title <- switch(
      input$metrica_mapa,
      autos_unicos = "Autos unicos",
      poblacion_grupo = "Poblacion",
      autos_por_1000 = "Autos por 1.000"
    )

    leaflet(datos) %>%
      addProviderTiles(providers$CartoDB.Positron) %>%
      addPolygons(
        fillColor = ~pal(valor_mapa),
        fillOpacity = 0.78,
        color = "#ffffff",
        weight = 0.35,
        smoothFactor = 0.2,
        highlightOptions = highlightOptions(
          weight = 2,
          color = "#2c3e50",
          fillOpacity = 0.9,
          bringToFront = TRUE
        ),
        popup = ~HTML(paste0(
          "<b>", municipio_shape, "</b><br>",
          "Departamento: ", departamento_shape, "<br>",
          "Marca: ", selected_labels(input$marca_filtro, marcas_choices, "Todas"), "<br>",
          "Modelo: ", selected_labels(input$modelo_filtro, modelos_choices, "Todos"), "<br>",
          "Grupo edad: ", selected_labels(input$grupo_edad, edad_choices), "<br>",
          "Autos unicos: ", comma(autos_unicos), "<br>",
          "Poblacion grupo: ", comma(poblacion_grupo), "<br>",
          "Autos por 1.000 personas: ", round(autos_por_1000, 2), "<br>",
          "Marcas distintas: ", marcas, "<br>",
          "Modelos distintos: ", modelos, "<br>",
          "Canales distintos: ", canales
        )),
        label = ~paste0(
          municipio_shape,
          ": ",
          comma(round(valor_mapa, 2))
        )
      ) %>%
      addLegend(
        position = "bottomright",
        pal = pal,
        values = ~valor_mapa,
        title = legend_title,
        opacity = 0.85
      )
  })

  clientes_filtrados <- reactive({
    validate(
      need(nrow(clientes) > 0, clientes_status)
    )

    x <- clientes

    segmentos <- input$cliente_segmento %||% character(0)
    grupos_edad <- input$cliente_grupo_edad %||% character(0)
    profesiones <- input$cliente_profesion %||% character(0)
    regionales <- input$cliente_regional %||% character(0)

    if (length(segmentos) > 0) {
      x <- x %>% filter(segmento_intermediario %in% segmentos)
    }

    if (length(grupos_edad) > 0) {
      x <- x %>% filter(grupo_edad_cliente %in% grupos_edad)
    }

    if (length(profesiones) > 0 && !"Todas" %in% profesiones) {
      x <- x %>% filter(profesion %in% profesiones)
    }

    if (length(regionales) > 0 && !"Todas" %in% regionales) {
      x <- x %>% filter(regional_cliente %in% regionales)
    }

    x
  })

  output$resumen_clientes <- renderText({
    x <- clientes_filtrados()

    ingresos_validos <- x$ingresos_cliente[!is.na(x$ingresos_cliente)]
    edad_valida <- x$edad_cliente[!is.na(x$edad_cliente)]

    paste0(
      clientes_status, "\n",
      "Clientes en filtro: ", comma(nrow(x)), "\n",
      "Intermediario: ", paste(input$cliente_segmento %||% "Sin seleccion", collapse = ", "), "\n",
      "Edad promedio: ", ifelse(length(edad_valida) > 0, round(mean(edad_valida), 1), "NA"), "\n",
      "Ingreso promedio: ", ifelse(length(ingresos_validos) > 0, dollar(mean(ingresos_validos), prefix = "$", accuracy = 1), "NA"), "\n",
      "Municipios con clientes: ", comma(n_distinct(x$codigo_dane[!is.na(x$codigo_dane) & x$codigo_dane != "00000"])), "\n",
      "Profesiones distintas: ", comma(n_distinct(x$profesion[!is.na(x$profesion) & x$profesion != ""]))
    )
  })

  output$mapa_clientes <- renderLeaflet({
    x <- clientes_filtrados()

    clientes_municipio <- x %>%
      filter(!is.na(codigo_dane), codigo_dane != "00000") %>%
      group_by(codigo_dane) %>%
      summarise(
        clientes = n(),
        edad_promedio = mean(edad_cliente, na.rm = TRUE),
        ingreso_promedio = mean(ingresos_cliente, na.rm = TRUE),
        .groups = "drop"
      )

    mapa <- municipios %>%
      left_join(clientes_municipio, by = "codigo_dane") %>%
      mutate(
        clientes = ifelse(is.na(clientes), 0, clientes),
        edad_promedio = ifelse(is.nan(edad_promedio), NA, edad_promedio),
        ingreso_promedio = ifelse(is.nan(ingreso_promedio), NA, ingreso_promedio)
      )

    pal <- colorNumeric(
      palette = "PuRd",
      domain = mapa$clientes,
      na.color = "#f0f0f0"
    )

    leaflet(mapa) %>%
      addProviderTiles(providers$CartoDB.Positron) %>%
      addPolygons(
        fillColor = ~pal(clientes),
        fillOpacity = 0.78,
        color = "#ffffff",
        weight = 0.35,
        smoothFactor = 0.2,
        highlightOptions = highlightOptions(
          weight = 2,
          color = "#2c3e50",
          fillOpacity = 0.9,
          bringToFront = TRUE
        ),
        popup = ~HTML(paste0(
          "<b>", municipio_shape, "</b><br>",
          "Departamento: ", departamento_shape, "<br>",
          "Clientes: ", comma(clientes), "<br>",
          "Edad promedio: ", round(edad_promedio, 1), "<br>",
          "Ingreso promedio: ", dollar(ingreso_promedio, prefix = "$", accuracy = 1)
        )),
        label = ~paste0(municipio_shape, ": ", comma(clientes), " clientes")
      ) %>%
      addLegend(
        position = "bottomright",
        pal = pal,
        values = ~clientes,
        title = "Clientes",
        opacity = 0.85
      )
  })

  output$plot_clientes_edad <- renderPlot({
    x <- clientes_filtrados()
    grupos <- factor(x$grupo_edad_cliente, levels = cliente_edad_choices)
    conteo <- table(grupos, useNA = "no")

    par(mar = c(5, 4, 2, 1))
    barplot(
      conteo,
      col = "#2f80ed",
      border = NA,
      ylab = "Clientes",
      las = 1
    )
  })

  output$plot_clientes_ingresos <- renderPlot({
    x <- clientes_filtrados()
    ingresos <- x$ingresos_cliente[!is.na(x$ingresos_cliente) & x$ingresos_cliente >= 0]

    validate(need(length(ingresos) > 0, "No hay ingresos validos para el filtro."))

    cortes <- quantile(ingresos, probs = seq(0, 1, 0.2), na.rm = TRUE)
    cortes <- unique(cortes)

    if (length(cortes) < 2) {
      hist(
        ingresos,
        col = "#27ae60",
        border = "white",
        main = "",
        xlab = "Ingresos"
      )
    } else {
      rangos <- cut(ingresos, breaks = cortes, include.lowest = TRUE, dig.lab = 12)
      par(mar = c(7, 4, 2, 1))
      barplot(
        table(rangos),
        col = "#27ae60",
        border = NA,
        ylab = "Clientes",
        las = 2
      )
    }
  })

  output$plot_clientes_profesion <- renderPlot({
    x <- clientes_filtrados() %>%
      mutate(profesion = ifelse(is.na(profesion) | profesion == "", "SIN DATO", profesion)) %>%
      count(profesion, sort = TRUE) %>%
      slice_head(n = 12)

    par(mar = c(5, 11, 2, 1))
    barplot(
      rev(x$n),
      names.arg = rev(str_trunc(x$profesion, 32)),
      horiz = TRUE,
      col = "#f2994a",
      border = NA,
      xlab = "Clientes",
      las = 1
    )
  })

  output$plot_clientes_ubicacion <- renderPlot({
    x <- clientes_filtrados() %>%
      mutate(poblacion_cliente = ifelse(is.na(poblacion_cliente) | poblacion_cliente == "", "SIN DATO", poblacion_cliente)) %>%
      count(poblacion_cliente, sort = TRUE) %>%
      slice_head(n = 12)

    par(mar = c(5, 11, 2, 1))
    barplot(
      rev(x$n),
      names.arg = rev(str_trunc(x$poblacion_cliente, 32)),
      horiz = TRUE,
      col = "#9b51e0",
      border = NA,
      xlab = "Clientes",
      las = 1
    )
  })
}

shinyApp(ui, server)
