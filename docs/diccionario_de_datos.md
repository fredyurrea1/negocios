# 📊 Modelo de Datos - Canal Directo

## 📑 Catálogo de Tablas

### 🗂️ crm_hubspot

| Atributo | Detalle |
|----------|---------|
| **Fuente** | PROVEEDOR HUBSPOT |
| **Ruta** | Negocios Autos 2025.xlsx |
| **Keys** | `PLACA`, `NUM_IDENTIFICACION` |
| **Tipo** | Tabla transaccional de negocios |

**Descripción:**
Registro de negocios y leads del CRM HubSpot para seguros de autos nuevos. Incluye información de contacto, seguimiento del pipeline de ventas, tiempos de conversión y atribución de marketing.

**Estadísticas:**
- Total de registros: 34,333
- Total de columnas: 32
- Periodo: Año 2025

## 📖 Diccionario de Datos

### Información del Negocio

| Campo | Tipo | Nulos | Descripción |
|-------|------|-------|-------------|
| `Nombre del negocio` | string | 0% | Identificador del negocio (formato: PLACA + Nombre del cliente) |
| `Etapa del negocio` | string | 0% | Etapa en el pipeline (Lead, Posible cliente, Documentos, Inspección, Pre emisión, Emitido, Cierre perdido) |
| `Valor` | decimal | 85.3% | Valor monetario del negocio |
| `Propietario del negocio` | string | 0% | Asesor asignado |
| `Motivos perdidos (autos)` | string | 9.1% | Razón de cierre perdido |

### Información del Cliente

| Campo | Tipo | Nulos | Descripción |
|-------|------|-------|-------------|
| `Correo` | string | 0% | Email de contacto |
| `Número de identificación` | string | 0.3% | Documento de identidad |
| `Teléfono` | string | 1.6% | Teléfono de contacto |
| `Ciudad` | string | 0.5% | Ciudad de residencia |

### Información del Vehículo

| Campo | Tipo | Nulos | Descripción |
|-------|------|-------|-------------|
| `Placa` | string | 0.4% | Placa del vehículo |
| `Marca` | string | 22.5% | Marca del vehículo |
| `Referencia` | string | 31.0% | Modelo del vehículo |
| `Año del vehiculo` | int | 26.0% | Año del modelo |

### Fechas y Tiempos

| Campo | Tipo | Nulos | Descripción |
|-------|------|-------|-------------|
| `Fecha de creación` | datetime | 0% | Fecha de creación del negocio |
| `Fecha de cotización` | datetime | 0% | Fecha de cotización |
| `Fecha de la primera interacción` | datetime | 0% | Fecha del primer contacto |
| `Último contacto` | datetime | 15.8% | Fecha del último contacto |
| `Tiempo promedio venta Autos (HH:mm:ss)` | string | 88.9% | Tiempo total desde creación hasta cierre |

### Métricas de Seguimiento

| Campo | Tipo | Nulos | Descripción |
|-------|------|-------|-------------|
| `Tipo de pago` | string | 86.1% | Modalidad de pago (Anual, Mensual, Finesa) |
| `Número de veces contactado` | int | 14.0% | Cantidad de contactos realizados |

### Tiempos por Etapa del Pipeline

| Campo | Tipo | Nulos | Descripción |
|-------|------|-------|-------------|
| `Cumulative time in "Lead (Autos (Nuevos))" (HH:mm:ss)` | string | 0.3% | Tiempo en etapa Lead |
| `Cumulative time in "Posible cliente (Autos (Nuevos))" (HH:mm:ss)` | string | 63.7% | Tiempo en etapa Posible cliente |
| `Cumulative time in "Documentos (Autos (Nuevos))" (HH:mm:ss)` | string | 84.0% | Tiempo en etapa Documentos |
| `Cumulative time in "En modificación (Autos (Nuevos))" (HH:mm:ss)` | string | 92.0% | Tiempo en etapa En modificación |
| `Cumulative time in "Inspección  (Autos (Nuevos))" (HH:mm:ss)` | string | 88.4% | Tiempo en etapa Inspección |
| `Cumulative time in "Pre emisión  (Autos (Nuevos))" (HH:mm:ss)` | string | 86.1% | Tiempo en etapa Pre emisión |
| `Cumulative time in "Emitido (Autos (Nuevos))" (HH:mm:ss)` | string | 99.1% | Tiempo en etapa Emitido |
| `Cumulative time in "Cierre perdido (Autos (Nuevos))" (HH:mm:ss)` | string | 96.4% | Tiempo en etapa Cierre perdido |

### Atribución de Marketing (UTM)

| Campo | Tipo | Nulos | Descripción |
|-------|------|-------|-------------|
| `UTM` | string | 9.2% | Parámetros UTM completos |
| `Fuente UTM` | string | 0.1% | Fuente de tráfico (google, facebook, contact, etc.) |
| `Medio UTM` | string | 21.2% | Medio de marketing (cpc, meta, pmax, etc.) |
| `Campaña UTM` | string | 23.0% | Nombre de la campaña |

**Observaciones:**
- Alto porcentaje de nulos en etapas avanzadas indica que muchos leads no completan el pipeline
- Los tiempos por etapa permiten identificar cuellos de botella en el proceso
- La atribución UTM permite análisis de efectividad de campañas de marketing

---

### 🗂️ autos_122025

| Atributo | Detalle |
|----------|---------|
| **Fuente** | SISTEMA INTERNO |
| **Ruta** | Autos_122025.xlsx |
| **Keys** | `PLACA`, `NUMID`, `Key_Doc`, `ID` |
| **Tipo** | Tabla transaccional de pólizas |

**Descripción:**
Registro completo de pólizas de seguros de autos emitidas en diciembre de 2025. Incluye información detallada del cliente, vehículo, intermediario, datos financieros, métricas de valor de cliente y segmentación.

**Estadísticas:**
- Total de registros: 216,164
- Total de columnas: 47
- Periodo: Diciembre 2025

## 📖 Diccionario de Datos

### Identificación del Cliente

| Campo | Tipo | Nulos | Descripción |
|-------|------|-------|-------------|
| `ID` | int | 0% | Identificador único del registro |
| `TIPOID` | string | 0% | Tipo de identificación (Cédula de ciudadanía, NIT, Cédula de extranjería, etc.) |
| `NUMID` | string | 0% | Número de identificación |
| `Key_Doc` | string | 0% | Clave compuesta: TIPOID + NUMID |

### Información del Vehículo y Producto

| Campo | Tipo | Nulos | Descripción |
|-------|------|-------|-------------|
| `PLACA` | string | 0% | Placa del vehículo asegurado |
| `RAMO` | int | 0% | Código de ramo de seguro (1241, 1242, 1243) |
| `LOB` | string | 0% | Línea de negocio (Autos) |
| `PRODUCTO` | string | 0% | Tipo de producto (Autos Plus, Llave en Mano, Todo Riesgo, etc.) |

### Información Comercial

| Campo | Tipo | Nulos | Descripción |
|-------|------|-------|-------------|
| `CLAVE` | int | 0% | Código del intermediario |
| `INTERMEDIARIO` | string | 0% | Nombre del intermediario o asesor |
| `SUCURSAL` | int | 0% | Código de sucursal |
| `TXZONA` | string | 0% | Descripción de la zona/sucursal |
| `TXSUCURS` | string | 0% | Nombre de la sucursal |
| `TXCANAL` | string | 0% | Canal de distribución (Agente, Resto, Corredor) |
| `TXDC` | string | 0% | Dirección Comercial |
| `TXDT` | string | 0% | Dirección Territorial |

### Información Geográfica

| Campo | Tipo | Nulos | Descripción |
|-------|------|-------|-------------|
| `POBLACION` | string | 0.9% | Ciudad de residencia |
| `CODPROV` | decimal | 0.8% | Código de provincia/departamento |
| `CODPAIS` | string | 0.8% | País del cliente |
| `PAISDOM` | string | 0.8% | País de domicilio |
| `CODINE` | decimal | 1.0% | Código DANE del municipio |
| `DOMICILI` | string | 1.0% | Dirección de domicilio |

### Información Personal y Demográfica

| Campo | Tipo | Nulos | Descripción |
|-------|------|-------|-------------|
| `SEXO` | string | 5.0% | Género del cliente (Varón, Hembra, M, F, H) |
| `ECIVIL` | string | 12.1% | Estado civil (Soltero, Casado, Viudo, etc.) |
| `SITULABORAL` | string | 14.5% | Situación laboral (Empleado, Independiente, Ama de casa, etc.) |
| `PROF` | string | 0.8% | Código de profesión |
| `FECHNACI` | string | 0.8% | Fecha de nacimiento (formato DD/MM/YYYY) |
| `Edad` | decimal | 5.7% | Edad del cliente en años |
| `Generacion` | string | 5.7% | Generación demográfica (Generación Y, Baby Boomers, Generación Z, etc.) |

### Información Financiera

| Campo | Tipo | Nulos | Descripción |
|-------|------|-------|-------------|
| `ACTIVOS` | decimal | 0.8% | Total de activos del cliente |
| `PASIVOS` | decimal | 0.8% | Total de pasivos del cliente |
| `INGRESOS` | string | 0.8% | Ingresos mensuales/anuales |
| `EGRESOS` | string | 0.8% | Egresos mensuales/anuales |
| `PATRIMONIO` | decimal | 3.9% | Patrimonio neto (Activos - Pasivos) |
| `CIIU` | decimal | 4.2% | Código de actividad económica |

### Métricas de Cliente

| Campo | Tipo | Nulos | Descripción |
|-------|------|-------|-------------|
| `Antigüedad` | decimal | 5.7% | Años como cliente de Allianz |
| `Nivel_Antig` | string | 5.7% | Nivel de antigüedad (Nivel 1 a 5) |
| `Dens_POL` | decimal | 5.6% | Densidad de pólizas (cantidad de pólizas totales) |
| `Dens_LOB` | decimal | 5.6% | Densidad por línea de negocio (cantidad de LOBs diferentes) |
| `Valor_de_Cliente` | decimal | 5.7% | Valor calculado del cliente |
| `Mix` | string | 5.7% | Combinación de productos contratados (ej: "Autos, Salud") |
| `Cross` | string | 5.7% | Productos candidatos para cross-selling |
| `SEGMENTO_VC` | string | 0% | Segmento de valor de cliente (Black, Blue, Platinum, Gold) |

### Consentimientos y Riesgo

| Campo | Tipo | Nulos | Descripción |
|-------|------|-------|-------------|
| `ROBINSON` | string | 0.8% | Lista Robinson - Opt-out de comunicaciones (S/N) |
| `CONFCOMELE` | string | 4.0% | Consentimiento comercial electrónico (S/N) |
| `CONSEN_PERFILADO` | string | 4.1% | Consentimiento para perfilado (S/N) |
| `NVRIESGO` | string | 9.8% | Nivel de riesgo (A: Alto, M: Medio, B: Bajo) |

**Observaciones:**
- La mayoría de campos tienen baja tasa de nulos (<5%), indicando buena calidad de datos
- Alta cardinalidad en PLACA, NUMID y Key_Doc confirman su rol como identificadores
- 90.5% de las pólizas son del producto "Autos Plus"
- 94.9% de clientes son personas naturales (Cédula de ciudadanía)
- Distribución geográfica concentrada en Bogotá (39.6%) y Antioquia (31.3%)
- Canal principal es Agente (56.2%), seguido por Resto (39.8%)

---

### 🗂️ thunica_autos_col

| Atributo | Detalle |
|----------|---------|
| **Fuente** | TABLA ÚNICA AUTOS COLOMBIA |
| **Ruta** | THUNICA_AUTOS_COL.csv |
| **Keys** | `POLIZA`, `APLICA`, `PLACA`, `TOMADOR` |
| **Tipo** | Tabla única consolidada - Histórico completo |

**Descripción:**
Tabla única consolidada de todas las pólizas de seguros de autos en Colombia. Base de datos histórica que incluye información completa del vehículo, cliente, primas, comisiones, siniestros, reservas técnicas, renovaciones y toda la trazabilidad operativa y financiera de las pólizas.

**Estadísticas:**
- Total de registros: 1,115,988
- Total de columnas: 261
- Periodo: Hasta 31/01/2026
- Memoria: 5.7 GB

## 📖 Diccionario de Datos

### 1. Identificación de Póliza (8 campos)

| Campo | Tipo | Nulos | Descripción |
|-------|------|-------|-------------|
| `FECHA` | string | 0% | Fecha de corte (31/01/2026) |
| `CIA` | int | 0% | Código de compañía (3 = Allianz Colombia) |
| `AGRUPACM` | int | 0% | Agrupación de ramos (1010, 1040, 1050) |
| `RAMO` | int | 0% | Código de ramo (1241-1382) |
| `POLIZA` | int | 0% | Número de póliza |
| `APLICA` | int | 0% | Número de aplicación/suplemento |
| `TOMADOR` | decimal | 5.1% | Código del tomador de la póliza |
| `CARTERA_PROYECTOS` | string | 5.5% | Tipo de cartera (C = Cartera) |

### 2. Información del Vehículo (13 campos)

| Campo | Tipo | Nulos | Descripción |
|-------|------|-------|-------------|
| `PLACA` | string | 5.5% | Placa del vehículo |
| `MODELO` | decimal | 5.5% | Año del modelo |
| `MARCA` | decimal | 5.5% | Código de marca |
| `CLASE` | decimal | 5.5% | Código de clase |
| `TIPO` | decimal | 5.5% | Código de tipo |
| `VERSION` | string | 23.8% | Versión completa con código FASECOLDA |
| `CODFASECOLDA` | decimal | 5.5% | Código FASECOLDA |
| `SERVICIO` / `USO` | string | 5.5% | Tipo de servicio (P0003=Particular, B0002=Público) |
| `CHASIS` | string | 5.6% | Número de chasis |
| `MOTOR` | string | 6.2% | Número de motor |
| `SERIE` | string | 6.4% | Número de serie |
| `NUMERO_VIN` | string | 100.0% | Número VIN |

### 3. Características Técnicas (10 campos)

| Campo | Tipo | Nulos | Descripción |
|-------|------|-------|-------------|
| `PESO` | decimal | 5.5% | Peso en kg |
| `POTENCIA` | decimal | 5.5% | Potencia en HP |
| `CILINDRAJE` / `RANGO_CILINDRAJE` | decimal/string | 5.5%/100% | Cilindraje del motor |
| `TIPO_CAJA` | string | 25.0% | MT=Manual, AT=Automática, TP=Tiptronic |
| `TONELADAS` | decimal | 5.5% | Capacidad en toneladas |
| `PASAJEROS` | decimal | 5.5% | Número de pasajeros |
| `CAP_CARGA` | decimal | 5.5% | Capacidad de carga en kg |
| `VEH_REPOTENCIADO` | string | 62.1% | Vehículo repotenciado (S/N) |
| `VEH_NUEVO` | string | 5.5% | Vehículo nuevo (S/N) |

### 4. Valores Asegurados (6 campos)

| Campo | Tipo | Nulos | Descripción |
|-------|------|-------|-------------|
| `VALOR_ASEGURADO` | decimal | 12.9% | Valor asegurado total |
| `VALOR_SISTEMA_GAS` | decimal | 12.9% | Valor del sistema de gas |
| `VALOR_BLINDAJE` | decimal | 12.9% | Valor del blindaje |
| `VALOR_ACCESORIOS` | decimal | 12.9% | Valor de accesorios |
| `DISPOSITIVO_DE_PROTECCION` | decimal | 24.0% | Código dispositivo protección (0-4) |
| `CAPITAL` | string | 12.9% | Capital asegurado |

### 5. Información del Cliente (4 campos)

| Campo | Tipo | Nulos | Descripción |
|-------|------|-------|-------------|
| `NOMBRE` | string | 5.5% | Nombre del tomador/asegurado |
| `SEXO` | string | 26.0% | Sexo (F/M/J) |
| `FECH_NAC_ASEG` | string | 26.0% | Fecha de nacimiento |
| `ANTI_POLIZA` | decimal | 5.5% | Antigüedad como cliente en años |

### 6. Geográfico (3 campos)

| Campo | Tipo | Nulos | Descripción |
|-------|------|-------|-------------|
| `POBLACION` | decimal | 5.5% | Código DANE población |
| `ORIGENPLACA` | decimal | 5.5% | Origen de placa |
| `CODPOST` | object | 5.9% | Código postal |

### 7. Historial y DPNR (10 campos)

| Campo | Tipo | Nulos | Descripción |
|-------|------|-------|-------------|
| `ASEG_PREV_OTRA_CIA` | string | 5.5% | Asegurado antes en otra CIA (S/N) |
| `CONTINUIDAD` | string | 5.6% | Continuidad de póliza (S/N) |
| `CIA_ORIGEN` / `POLIZA_ORIGEN` / `PROTOCOLO_ORIGEN` | decimal | 5.5% | Datos de origen |
| `ANOS_SIN_SINIESTROS` | decimal | 5.5% | Años sin siniestros |
| `NO_SINIESTROS_VIG_ANO_ANTERIOR` / `_2_ANOS` / `_3_ANOS` | object | 0.5% | Historial siniestros |
| `DPNR_BONUSMALUS` | decimal | 12.9% | Porcentaje bonus-malus (0-50%) |
| `CERTIFICADO_DPNR` | string | 21.3% | Tiene certificado DPNR (S/N) |
| `NIVEL_DPNR` | decimal | 5.5% | Nivel de DPNR (0-50) |

### 8. Estructura Comercial (7 campos)

| Campo | Tipo | Nulos | Descripción |
|-------|------|-------|-------------|
| `DC` | int | 0% | Dirección Comercial |
| `UC` | string | 0% | Unidad Comercial |
| `SUCURSAL` | int | 0% | Código de sucursal |
| `AGENTE` / `agente_old` | int | 0% | Códigos de agente (actual/anterior) |
| `CANAL` | string | 0% | Canal (R=Resto, D=Directo, C=Corredor) |
| `SUBCANAL` | decimal | 100.0% | Subcanal |

### 9. Fechas (10 campos)

| Campo | Tipo | Nulos | Descripción |
|-------|------|-------|-------------|
| `FALTA` / `FALTA1` | string | 5.1% | Fechas de alta |
| `FEFECTO` | string | 5.1% | Fecha de efecto |
| `FTERM` | string | 5.1% | Fecha de término |
| `FCART` | string | 5.1% | Fecha de cartera |
| `FANUL` / `FIANUL` | string | 35.2% | Fechas de anulación |
| `FVTO_AC` | string | 5.1% | Fecha vencimiento actual |
| `motanul` | string | 35.2% | Motivo de anulación |

### 10. Primas - Emisión Cartera (5 campos)

| Campo | Tipo | Nulos | Descripción |
|-------|------|-------|-------------|
| `PRIANUALAC` | string | 12.9% | Prima anual actual cartera |
| `EMISIONCART` / `EMISIONCARTAA` | decimal | 40.1% | Emisión cartera (actual/año anterior) |
| `PRIMAN_CAR` | decimal | 12.9% | Prima neta cartera |

### 11. Primas - Nuevos y Renovaciones (10 campos)

| Campo | Tipo | Nulos | Descripción |
|-------|------|-------|-------------|
| `PREMINEM` / `PREMINET` | decimal | 40.1% | Prima emisión/neta mes |
| `EMISIONNP` / `EMISIONNPAA` | decimal | 40.1% | Emisión NP (actual/año anterior) |
| `PREMINEA` | decimal | 40.1% | Prima emisión acumulada |
| `PREMINET_REN` | decimal | 0% | Prima neta renovaciones |
| `PRIMAN_NP` / `PRIMAN_REN` | decimal | 12.4% | Prima neta NP/renovaciones |
| `PREMINEM_NP` | int | 0% | Prima emisión NP mes |

### 12. Primas - Anuales (9 campos)

| Campo | Tipo | Nulos | Descripción |
|-------|------|-------|-------------|
| `PRANUBRU` / `PRANUBRA` | decimal | 40.1% | Prima anual bruta (actual/año anterior) |
| `PRANUNET` / `PRANUNEA` | decimal | 40.1% | Prima anual neta (actual/acumulada) |
| `PRIANUALAA` | string | 12.9% | Prima anual año anterior |
| `PRIMAN` / `PRIMAS_46` / `PRIMAB` / `BRUTCOAS_47` | string | 12.9% | Diversas primas |

### 13. Comisiones y Descuentos (13 campos)

| Campo | Tipo | Nulos | Descripción |
|-------|------|-------|-------------|
| `COMNETAC` / `COMNETAA` | decimal | 40.1% | Comisión neta (actual/año anterior) |
| `PORC_RETRIBUCION` | decimal | 7.0% | % retribución |
| `COMESP` / `COMISION_ESP` | object/decimal | 26.8%/12.9% | Comisión especial |
| `DESCUENTO_COMERCIAL` / `PCT_DTO_COMERCIAL` | decimal | 12.9% | Descuento comercial |
| `PCT_CLIENTE_AP` / `PCT_DTO_VENTA_CRUZADA` / `PCT_DTO_TRASPASO` | string/decimal | 12.9% | Otros descuentos |
| `BONUS_GLOB` / `DESC_FLOTA` | decimal | 55.2% | Bonus y descuento flota |

### 14. Siniestros - Métricas (15 campos)

| Campo | Tipo | Nulos | Descripción |
|-------|------|-------|-------------|
| `SINIESTRALIDAD` / `SINSINGRA` | string | 98.2% | Siniestralidad (total/sin gravamen) |
| `EXCESOGRA` / `EXCESOOCU` / `EXCESOIBNR` | string | 98.2% | Excesos |
| `NSINOCU` / `SINOCU` | decimal/string | 98.2% | Siniestros ocurridos |
| `NSINSINOCU` / `SINSINOCU` | decimal | 98.2% | Sin siniestros ocurridos |
| `NSINIBNR` / `SINIBNR` / `SINSINIBNR` | decimal/string | 98.2% | Siniestros IBNR |
| `NSINGRA` | decimal | 98.2% | Número siniestros con gravamen |
| `NSINPROT` | int | 0% | Número siniestros en protocolo |

### 15. Reservas y Pagos (20 campos)

| Campo | Tipo | Nulos | Descripción |
|-------|------|-------|-------------|
| `RESERVAANUAL` / `RESERVAACTUAL` / `RESURESE` | string | 98.2% | Reservas |
| `PREVENTIVO` | decimal | 98.2% | Preventivo |
| `PAGOS` / `PAGOACUM` / `PAGOAC` | string/decimal | 98.2% | Pagos |
| `RECOBROS` / `RECOACUM` | string | 98.2% | Recobros |
| `COSTEAC` / `COSTEAA` | string/decimal | 98.2% | Costes |
| `IMPRECLA` | decimal | 98.2% | Importe reclamado |
| `PENDIENTE` | decimal | 40.1% | Pendiente |
| `RESVSIBNR` / `RESVSOCUR` / `RESERAC` / `RESVSEGAC` / `RESVSEGAA` / `RESVSRESURESE` | decimal | 98.2% | Reservas técnicas |
| `STCERAC` / `STROSAC` / `STROSPDTAA` / `ABICERAC` | decimal | 98.2% | Estados |

### 16. Coaseguro y Reaseguro (9 campos)

| Campo | Tipo | Nulos | Descripción |
|-------|------|-------|-------------|
| `ICOAS` | string | 5.9% | Indicador coaseguro (N/C/A) |
| `CIACOA_A` | decimal | 100.0% | Compañía coaseguradora A |
| `PCT_COASEGURO_CEDIDO` / `PCT_COASEGURO` | string | 5.5% | Porcentajes coaseguro |
| `PACRAS` | string | 61.8% | Pago fraccionado (I/Q/M) |
| `PRIMA_RETROCEDIDA` / `PRIMA_COSTE_TRASPASO` / `PRIMA_COSTE_VENTA_CRUZADA` / `PRIMA_COSTE_CAP` | decimal | 0.2% | Primas reaseguro |

### 17. Pólizas Relacionadas (11 campos)

| Campo | Tipo | Nulos | Descripción |
|-------|------|-------|-------------|
| `POLIZAR` / `APLICAR` | decimal | 5.5% | Póliza renovación |
| `POLIZAN` / `APLICAN` | decimal | 5.5% | Póliza nueva |
| `POLIZAO` / `APLICAO` | decimal | 5.5% | Póliza origen |
| `POLIZAF` / `APLICAF` | decimal | 5.5% | Póliza final |
| `POLIZA31` / `APLICA31` | decimal | 5.5%/12.9% | Póliza código 31 |

### 18. Indicadores de Negocio (21 campos)

| Campo | Tipo | Nulos | Descripción |
|-------|------|-------|-------------|
| `IND_NP` / `IND_REN` / `IND_DIF` | int/decimal | 0%/12.4% | Indicadores NP/renovación/diferencia |
| `POLIZAS_45` / `polizas_75` / `POLIZAS_REN` / `POLIZASNP` | decimal/int | 12.9%/14.2%/12.4%/12.9% | Contadores pólizas |
| `PRIMASNP` | int | 0% | Primas nuevo negocio |
| `ANUL_ANT_81` / `CARTE_AN_68/69/87/88` | decimal | 12.9% | Anulaciones y cartera |
| `NUEPR_AN_77/82/83/84/85` / `NUEPR_NR_89` / `NUEPR_RE_90` / `NUEPR_AA_79` | decimal | 12.9% | Nuevos productos |
| `POLANUL_NP` / `POLANUL_CAR` | decimal | 12.9% | Pólizas anuladas |
| `o_gar` / `o_car` / `o_rec` / `o_sin` | decimal/int | 12.4%/0% | Operaciones |

### 19. Forma de Pago (3 campos)

| Campo | Tipo | Nulos | Descripción |
|-------|------|-------|-------------|
| `FP` | decimal | 5.5% | Forma pago (1=Anual, 4=Trimestral, 6=Semestral) |
| `CLCOBRO` | object | 100.0% | Clase cobro |
| `MONEDA` | string | 5.5% | Moneda (COP) |

### 20. Flota, Proyectos y Concesionarios (6 campos)

| Campo | Tipo | Nulos | Descripción |
|-------|------|-------|-------------|
| `FLOTA` | string | 5.1% | Indicador flota (N/D/M) |
| `NUM_PROYECTO` / `LINEA_CONTRATO` | decimal/object | 5.5%/92.9% | Proyecto/línea contrato |
| `NIT_CONCESIONARIO` / `NOMBRE_CONCESIONARIO` | decimal/string | 5.5%/100.0% | Datos concesionario |
| `TALLERREPARACION` | decimal | 99.9% | Código taller |

### 21. Bancario y Financiero (4 campos)

| Campo | Tipo | Nulos | Descripción |
|-------|------|-------|-------------|
| `DST_BANCO` / `DST_OFICINA_BANC` | decimal | 5.5% | Datos bancarios |
| `NIF` / `NIF_TIPO` | object/string | 55.5%/63.0% | NIF |
| `FECSALDO2` | string | 13.7% | Fecha saldo |

### 22. Segmentación (7 campos)

| Campo | Tipo | Nulos | Descripción |
|-------|------|-------|-------------|
| `SUBPRODUCTO` / `SEGMEN` / `PAQUETE_TREN` / `MODALIDAD` | decimal | 5.1% | Segmentación producto |
| `COD_TARIFA` / `COLABORADOR` / `SERVICIO_SOAT` | decimal | 5.5%/12.9%/100.0% | Códigos técnicos |

### 23. Beneficiario Oneroso (3 campos)

| Campo | Tipo | Nulos | Descripción |
|-------|------|-------|-------------|
| `IND_BENEFONEROSO` | string | 100.0% | Indicador (S/N) |
| `NUMIDENTIF_BENEFONEROSO` / `TIPOIDENTIF_BENEFONEROSO` | decimal/string | 5.5%/49.5% | Datos beneficiario |

### 24. Tipo Negocio y Sponsor (6 campos)

| Campo | Tipo | Nulos | Descripción |
|-------|------|-------|-------------|
| `TIPO_NEGOCIO` / `TIP_NEG` | decimal/string | 55.2% | Tipo negocio |
| `SPONSOR` | decimal | 55.2% | Código sponsor |
| `REP_PARTIC_UTILID` / `REP_POLIZA_FINACI` | string | 55.2% | Repartos (S/N) |

### 25. Credit Score (6 campos)

| Campo | Tipo | Nulos | Descripción |
|-------|------|-------|-------------|
| `CREDIT_SCORE` / `CREDIT_SCORE_ANTERIOR` / `CREDIT_SCORE_ACTUAL` | decimal | 55.2% | Scores |
| `FECHA_CONS` | string | 55.6% | Fecha consulta |
| `COD_RAZON` / `LIT_RAZON` | decimal/string | 55.2%/57.4% | Razón score |

### 26. Cotización (7 campos - Mayormente Vacíos)

| Campo | Tipo | Nulos | Descripción |
|-------|------|-------|-------------|
| `PRIMA_MEDIA_COT` / `PRIMA_RIESGO` / `TECH_PRICE` | decimal | 55.2% | Primas cotización |
| `NRO_RIESGOS_COT` / `AJUSTE_TECNICO` / `AJUSTE_COMERCIAL` / `PORC_COMI_COT` | decimal | 55.2% | Datos cotización |

### 27. Pólizas por Mes (9 campos)

| Campo | Tipo | Nulos | Descripción |
|-------|------|-------|-------------|
| `POLIZA_01` a `POLIZA_09` | decimal | 55.2% | Indicadores mensuales |

### 28. Exposición y Periodos (4 campos)

| Campo | Tipo | Nulos | Descripción |
|-------|------|-------|-------------|
| `PRIMA_DEVENGADA_12M` / `TOTAL_EXPUESTO_12M` | object/string | 82.2%/56.3% | Devengamiento 12M |
| `SUMA_ASEG_EXPO` / `FRPOLEXP` | int/string | 0%/12.9% | Exposición |
| `prperiod` / `CMPERIOD` | decimal | 40.1% | Prima/comisión periodo |

### 29. Campos Técnicos y Control (11 campos)

| Campo | Tipo | Nulos | Descripción |
|-------|------|-------|-------------|
| `IND_CUENTA` / `NOTA_COBERTURA` / `FECHA_INICOB` / `FECHA_FINCOB` | decimal | 100.0% | Campos sin uso |
| `PML` / `CAPTOTAL` / `CONCURSO` | decimal/string | 5.5% | Campos técnicos |
| `ENTORNO` / `DISPOSITIVO` / `NO_PAPELERIA` | string | 100.0%/99.9%/100.0% | Datos operativos |
| `CODIGO_CIUU` / `CIUDAD_TOMADOR` / `COMPANIA` / `BUSINESS_FLAG_FLEET` | decimal | 100.0%/55.2% | Campos sin uso |

**Observaciones:**
- Dataset histórico completo con 261 campos para análisis actuarial y financiero profundo
- Alta concentración de nulos (98.2%) en campos de siniestros/reservas (solo poblados cuando aplica)
- Estructura compleja de relaciones entre pólizas (renovaciones, suplementos, anulaciones)
- Múltiples dimensiones de primas: cartera, nuevos negocios, renovaciones, periodos
- Sistema robusto de DPNR (bonus-malus) para gestión de descuentos
- Trazabilidad completa de movimientos: 21 indicadores de negocio y 11 pólizas relacionadas
- Datos preparados para reporting regulatorio (SFC) y análisis de rentabilidad

**Casos de Uso Principales:**
1. Análisis actuarial y tarificación
2. Gestión de siniestralidad y reservas técnicas
3. Seguimiento de renovaciones y retención
4. Análisis de rentabilidad por canal/agente/producto
5. Reporting regulatorio
6. Análisis de cartera y exposición al riesgo

---

### 🗂️ andemos_vvn_2024_oriente

| Atributo | Detalle |
|----------|---------|
| **Fuente** | REPORTE ANDEMOS |
| **Ruta** | Andemos_VVN_2025_Oriente.xlsx |
| **Keys** | `MES` |
| **Tipo** | Tabla resumen - Comparativo de ventas mensual |

**Descripción:**
Reporte de seguimiento de ventas de vehículos nuevos (VVN) de la zona Oriente, comparando el desempeño mensual entre los años 2024 y 2025. Incluye la variación porcentual para análisis de crecimiento o decrecimiento año contra año.

**Estadísticas:**
- Total de registros: 12 (uno por mes)
- Total de columnas: 4
- Periodo: Comparativo 2024-2025
- Granularidad: Mensual

## 📖 Diccionario de Datos

### Información Temporal y Ventas

| Campo | Tipo | Nulos | Descripción |
|-------|------|-------|-------------|
| `MES` | int | 0% | Número del mes (1=Enero, 2=Febrero, ..., 12=Diciembre) |
| `2024` | int | 0% | Cantidad de ventas en el mes correspondiente del año 2024 |
| `2025` | int | 0% | Cantidad de ventas en el mes correspondiente del año 2025 |
| `Var 24/25` | float | 0% | Variación porcentual entre 2024 y 2025 (valor decimal, ej: 0.248136 = 24.8% de incremento) |

### Estadísticas Descriptivas

**MES:**
- Rango: 1 a 12
- Promedio: 6.5 (punto medio del año)

**Ventas 2024:**
- Promedio mensual: 1,232 ventas
- Mínimo: 939 ventas (Enero)
- Máximo: 1,712 ventas (mes pico)
- Desviación estándar: 219.4

**Ventas 2025:**
- Promedio mensual: 1,627 ventas
- Mínimo: 1,172 ventas
- Máximo: 2,130 ventas (mes pico)
- Desviación estándar: 332.0

**Variación 24/25:**
- Promedio: +32.6% de crecimiento
- Rango: -0.8% (Febrero) a +62.3% (mes con mayor crecimiento)
- Mediana: +26.4%

### Datos de Ejemplo (Primeros 5 Meses)

| MES | 2024 | 2025 | Var 24/25 |
|-----|------|------|-----------|
| 1 (Enero) | 939 | 1,172 | +24.8% |
| 2 (Febrero) | 1,193 | 1,184 | -0.8% |
| 3 (Marzo) | 967 | 1,363 | +41.0% |
| 4 (Abril) | 1,156 | 1,414 | +22.3% |
| 5 (Mayo) | 1,154 | 1,478 | +28.1% |

**Observaciones:**
- Dataset completamente poblado sin valores nulos (calidad de datos 100%)
- Cada mes tiene valores únicos, lo que confirma la granularidad mensual correcta
- Crecimiento promedio del 32.6% indica tendencia positiva en ventas para 2025
- Febrero 2025 es el único mes con decrecimiento (-0.8%) respecto a 2024
- Alta variabilidad en crecimiento entre meses (desviación estándar: 18.5 puntos porcentuales)
- Los meses con mejor desempeño superan el 40% de crecimiento

**Casos de Uso Principales:**
1. Análisis de tendencias de ventas año contra año
2. Identificación de estacionalidad en ventas de autos
3. Evaluación de cumplimiento de metas comerciales
4. Proyección de ventas para periodos futuros
5. Benchmarking regional (zona Oriente)
6. Reportes ejecutivos de performance

**Relaciones con otras tablas:**
- Puede cruzarse con `crm_hubspot` usando fecha de creación del negocio para validar conversiones
- Se vincula con `autos_122025` por periodo temporal para análisis de emisiones
- Complementa la información de `thunica_autos_col` para análisis de nuevos negocios por región

---

### 🗂️ asegurados

| Atributo | Detalle |
|----------|---------|
| **Fuente** | SISTEMA CENTRAL - MAESTRO DE CLIENTES |
| **Ruta** | ASEGURADOS.csv |
| **Keys** | `ASEGURADO`, `NIF_ALTER` |
| **Tipo** | Tabla maestra de clientes/asegurados |

**Descripción:**
Tabla maestra consolidada de todos los asegurados y clientes de Allianz Colombia. Contiene información completa de identificación, datos personales, demográficos, geográficos, financieros, de contacto, clasificación de clientes, consentimientos y preferencias. Base fundamental para análisis de clientes, segmentación, marketing y cumplimiento normativo.

**Estadísticas:**
- Total de registros: 4,864,328
- Total de columnas: 46
- Periodo: Hasta 31/01/2026
- Memoria: 7.6 GB

## 📖 Diccionario de Datos

### 1. Identificación (6 campos)

| Campo | Tipo | Nulos | Descripción |
|-------|------|-------|-------------|
| `ASEGURADO` | int | 0% | Código único del asegurado/cliente (key primaria, 4.8M valores únicos) |
| `NIF_ASEGURADO` | object | 97.9% | Número de Identificación Fiscal (NIF) - Alta tasa de nulos |
| `NIF_TIPO_ASEGURADO` | string | 97.9% | Tipo de NIF (N = Nacional) |
| `NIF_ALTER` | object | 2.0% | Número de identificación alternativo (4.6M valores únicos) |
| `TIPODO_ALTER` | string | 2.0% | Tipo de documento alternativo (C=Cédula, B=RUT, I=Cédula extranjería, J=NIT, X, P, S, T, E, L, Q) |
| `ESTADPI` | string | 0% | Estado DPI (IN=Inactivo, AC=Activo) |

### 2. Información Personal (7 campos)

| Campo | Tipo | Nulos | Descripción |
|-------|------|-------|-------------|
| `NOMBRE` | string | 0.00008% | Nombre completo del asegurado (formato: APELLIDO, NOMBRE) |
| `SEXO` | string | 1.9% | Género (Varón=62%, Hembra=36%, F, M, *, J) |
| `FECHNACI` | string | 0.05% | Fecha de nacimiento (formato DD/MM/YYYY, 39,120 valores únicos) |
| `ECIVIL` | string | 21.9% | Estado civil (Casado, Soltero, Unión de hecho, Separado, Viudo, Divorciado, Separado judicial) |
| `SITULABORAL` | string | 58.3% | Situación laboral (Empleado=72%, Independiente=16%, Jubilado, Estudiante, Ama de casa, Militar, etc.) |
| `PROF` | string | 0% | Profesión agrupada (16 categorías desde Agronomía hasta Deportistas) |
| `PUBLICA_EXPUESTA` | string | 79.7% | Persona públicamente expuesta (N=99%, S=1%) |

### 3. Información Geográfica (7 campos)

| Campo | Tipo | Nulos | Descripción |
|-------|------|-------|-------------|
| `DOMICILI` | string | 0.2% | Dirección de domicilio (1.8M direcciones únicas) |
| `CODPOST` | object | 0.2% | Código postal (135 códigos únicos) |
| `POBLACION` | string | 0.4% | Ciudad de residencia (1,193 ciudades únicas) |
| `CODPROV` | int | 0% | Código de provincia/departamento (105 códigos) |
| `CODINE` | float | 2.7% | Código DANE del municipio (1,106 municipios) |
| `PAISDOM` | string | 0% | País de domicilio (89 países, mayoría Colombia) |
| `CODPAIS` | string | 0% | Código del país (143 países únicos) |
| `DOMERR` | string | 12.9% | Error en domicilio (N=71%, E=29%, S=0.2%) |

### 4. Información Financiera (4 campos)

| Campo | Tipo | Nulos | Descripción |
|-------|------|-------|-------------|
| `INGRESOS` | object | 0% | Rango de ingresos mensuales (14 rangos: <$1M, $1M-$3M, $3M-$5M, $5M-$10M, $10M-$20M, >$20M, empresas) |
| `EGRESOS` | object | 0% | Rango de egresos mensuales (30,781 valores únicos con rangos similares) |
| `ACTIVOS` | float | 0% | Total de activos (promedio: $350M, max: $90 billones) |
| `PASIVOS` | float | 0% | Total de pasivos (promedio: $149M, max: $35 billones) |

**Distribución de Ingresos:**
- 97.4% reporta ingresos de $0 o sin información
- 0.9% menos de $1M
- 0.3% entre $1M-$3M
- 0.2% entre $3M-$5M
- Resto distribuido en rangos superiores

### 5. Contacto (3 campos)

| Campo | Tipo | Nulos | Descripción |
|-------|------|-------|-------------|
| `TELEFONO` | object | 37.9% | Teléfono principal (1.6M números únicos) |
| `TELEFONO3` | object | 76.3% | Teléfono alternativo 3 (837K números únicos) |
| `EMAIL` | string | 21.5% | Correo electrónico (1.2M emails únicos) |

### 6. Clasificación y Consentimientos (6 campos)

| Campo | Tipo | Nulos | Descripción |
|-------|------|-------|-------------|
| `VIP` | string | 12.9% | Cliente VIP (N=99.2%, S=0.8%, P=0.0001%) |
| `UGRANCLI` | float | 100.0% | Gran cliente (campo sin uso - 100% nulos) |
| `GRINTIPO` | int | 0% | Tipo de gran cliente (valor único) |
| `ROBINSON` | string | 8.1% | Lista Robinson - Opt-out comunicaciones (N=61%, S=39%) |
| `CLAVECL` | string | 98.1% | Clave de cliente (S=99.9%, M=0.1%) |
| `CLEXTRAN` | string | 1.3% | Cliente extranjero (N=99.8%, S, R, X, F=0.2%) |

### 7. Tipos de Cliente (7 campos)

| Campo | Tipo | Nulos | Descripción |
|-------|------|-------|-------------|
| `TIPO1` | int | 0% | Tipo de cliente 1 (4 valores únicos) |
| `TIPO2` | int | 0% | Tipo de cliente 2 (3 valores únicos) |
| `TIPO3` | int | 0% | Tipo de cliente 3 (1 valor único) |
| `TIPO4` | int | 0% | Tipo de cliente 4 (3 valores únicos) |
| `TIPO5` | int | 0% | Tipo de cliente 5 (3 valores únicos) |
| `TIPO6` | int | 0% | Tipo de cliente 6 (3 valores únicos) |
| `TIPO7` | int | 0% | Tipo de cliente 7 (3 valores únicos) |

**Nota:** Estos campos requieren documentación adicional del negocio para entender su significado específico.

### 8. Campos Técnicos y Control (5 campos)

| Campo | Tipo | Nulos | Descripción |
|-------|------|-------|-------------|
| `FECHA` | string | 0% | Fecha de corte del dato (31/01/2026) |
| `CIA` | int | 0% | Código de compañía (3 = Allianz Colombia) |
| `CNAE` | int | 0% | Código de actividad económica CNAE (2 valores únicos) |
| `CNOCPP` | int | 0% | Código de ocupación CPP (88 códigos, promedio: 34,740) |
| `FMODIF` | string | 0.02% | Fecha de última modificación (7,039 fechas únicas) |

### Distribución Demográfica

**Género:**
- Varón: 62.0% (3,018,760)
- Mujer: 36.0% (1,750,173)
- Otros: 2.0%

**Estado Civil (de los declarados):**
- Casado: 63.0% (2,392,770)
- Soltero: 34.3% (1,303,917)
- Unión de hecho: 1.7% (63,930)
- Otros: 1.0%

**Situación Laboral (de los declarados):**
- Empleado: 71.8% (1,456,472)
- Independiente: 15.8% (319,616)
- Otros: 5.9% (119,544)
- Jubilado: 2.8% (56,210)
- Estudiante: 2.2% (44,433)

**Profesiones Top 5:**
1. Agronomía, Veterinaria y Afines: 27.0%
2. Sin Profesión: 25.8%
3. Ciencias de la Salud: 17.2%
4. Sin Profesión Declarada: 16.1%
5. Ciencias Económicas/Administrativas: 5.0%

### Calidad de Datos

**Campos con Alta Completitud (>95%):**
- ASEGURADO, CIA, FECHA: 100%
- NOMBRE: 99.9999%
- NIF_ALTER, TIPODO_ALTER: 98%
- Campos geográficos básicos: >99%
- Información financiera: 100%

**Campos con Baja Completitud (<50%):**
- UGRANCLI: 0% (campo sin uso)
- CLAVECL: 1.9%
- NIF_ASEGURADO: 2.1%
- PUBLICA_EXPUESTA: 20.3%
- TELEFONO3: 23.7%

**Observaciones:**
- Dataset masivo con 4.8M de clientes únicos
- Alta cardinalidad en ASEGURADO (key primaria perfecta)
- NIF_ALTER es el identificador más utilizado (98% poblado)
- 97.4% de registros con ingresos declarados como $0 o sin info
- Alto porcentaje de nulos en campos de consentimientos (>70% en PUBLICA_EXPUESTA)
- Lista Robinson: 39% de clientes han optado por no recibir comunicaciones
- Campo UGRANCLI completamente vacío (candidato para eliminación)
- Buena cobertura en datos de contacto: 62% con teléfono, 78% con email

**Casos de Uso Principales:**
1. Análisis de segmentación de clientes
2. Campañas de marketing dirigido (respetando Lista Robinson)
3. Análisis demográfico y geográfico
4. Perfil financiero de clientes
5. Cumplimiento normativo (PEPs, consentimientos)
6. Análisis de calidad de datos de contacto
7. Cross-selling y up-selling basado en perfil
8. Gestión de preferencias de comunicación

**Relaciones con otras tablas:**
- Se vincula con `autos_122025` por `NUMID` → `NIF_ALTER` para obtener perfil del cliente
- Se relaciona con `thunica_autos_col` por `TOMADOR` → `ASEGURADO` para datos completos del tomador
- Puede cruzarse con `crm_hubspot` por `Número de identificación` → `NIF_ALTER` para análisis de leads
- Base para enriquecimiento de cualquier tabla que tenga identificación de cliente

---

### 🗂️ clientes

| Atributo | Detalle |
|----------|---------|
| **Fuente** | SISTEMA CENTRAL - MAESTRO DE TOMADORES |
| **Ruta** | CLIENTES.csv |
| **Keys** | `TOMADOR`, `NIF_ALTER` |
| **Tipo** | Tabla maestra de tomadores/clientes |

**Descripción:**
Tabla maestra consolidada de todos los tomadores de pólizas de Allianz Colombia. Es similar a ASEGURADOS pero enfocada en quienes contratan las pólizas. Contiene información exhaustiva de identificación, datos personales y demográficos, geográficos, financieros, contacto, clasificación, consentimientos, estados de validación y trazabilidad completa. Base fundamental para gestión de relaciones con clientes, cumplimiento normativo y calidad de datos.

**Estadísticas:**
- Total de registros: 1,281,069
- Total de columnas: 92
- Periodo: Hasta 31/01/2026
- Memoria: 4.0 GB

## 📖 Diccionario de Datos

### 1. Identificación (6 campos)

| Campo | Tipo | Nulos | Descripción |
|-------|------|-------|-------------|
| `TOMADOR` | int | 0% | Código único del tomador (key primaria, 1.2M valores únicos) |
| `NIF` | object | 93.5% | Número de Identificación Fiscal (NIF) - Alta tasa de nulos |
| `NIF_TIPO` | string | 93.5% | Tipo de NIF (N = Nacional) |
| `NIF_ALTER` | object | 6.3% | Número de identificación alternativo (1.2M valores únicos) |
| `TIPODO_ALTER` | string | 6.3% | Tipo de documento alternativo (C=Cédula 99%, X, P, B, J, T, I, L, E, S, Q) |
| `ESTADPI` | string | 0% | Estado DPI (IN=Inactivo 71%, AC=Activo 29%) |

### 2. Información Personal (11 campos)

| Campo | Tipo | Nulos | Descripción |
|-------|------|-------|-------------|
| `NOMBRE` | string | 0.001% | Nombre completo formateado (formato: APELLIDO, NOMBRE - 1.2M valores únicos) |
| `NOMCLI` | string | 49.2% | Nombre del cliente (147K valores únicos) |
| `APELLIDO1` | string | 0% | Primer apellido (466K valores únicos) |
| `APELLIDO2` | string | 0% | Segundo apellido (37K valores únicos) |
| `SEXO` | string | 0% | Género (Varón=54.7%, Hembra=38.9%, M, F, 0, *) |
| `FECHNACI` | string | 0% | Fecha de nacimiento (formato DD/MM/YYYY, 35,816 fechas únicas) |
| `ECIVIL` | string | 0% | Estado civil (Casado 59.9%, Soltero 33.2%, Unión de hecho, Viudo, Separado, Divorciado) |
| `NROHIJOS` | int | 0% | Número de hijos (0-11+) |
| `IDIOMA` | string | 0.002% | Idioma (Español 63.9%, CO 36.1%, Catalán, Inglés) |
| `PROF` | string | 0% | Profesión agrupada (16 categorías) |
| `SITULABORAL` | string | 0% | Situación laboral (Empleado 62.5%, Independiente 26%, Jubilado 4.6%, etc.) |

### 3. Información Geográfica (11 campos)

| Campo | Tipo | Nulos | Descripción |
|-------|------|-------|-------------|
| `DOMICILI` | string | 0% | Dirección completa de domicilio (1.2M direcciones únicas) |
| `NOMVIA` | string | 0% | Nombre de la vía (formato abreviado, 1.0M valores únicos) |
| `CODPOST` | object | 0% | Código postal (108 códigos únicos) |
| `POBLACION` | string | 0% | Ciudad de residencia (1,074 ciudades únicas) |
| `CODPROV` | int | 0% | Código de provincia/departamento (88 códigos) |
| `CODINE` | float | 0.4% | Código DANE del municipio (1,088 municipios) |
| `CODINEUP` | int | 0% | Código DANE actualizado (1,038 códigos únicos) |
| `CODINESC` | int | 0% | Código DANE sucursal (97 códigos únicos) |
| `CLOCAINE` | int | 0% | Código local DANE (938 códigos únicos) |
| `CODPAIS` | string | 0% | Código del país (142 países únicos) |
| `PAISDOM` | string | 0% | País de domicilio (79 países, mayoría Colombia) |
| `DOMERR` | string | 0% | Error en domicilio (N=60.6%, E=37.2%, S=0.03%) |
| `TIPOMO` | string | 0% | Tipo de domicilio (D-Residencia 91.9%, B-Comercial 5.4%, C-Oficina 3.1%, A, O, E) |

### 4. Información Financiera (4 campos)

| Campo | Tipo | Nulos | Descripción |
|-------|------|-------|-------------|
| `INGRESOS` | string | 0% | Rango de ingresos mensuales (13 rangos de $0 a >$20B) |
| `EGRESOS` | string | 0% | Rango de egresos mensuales (32,701 valores únicos) |
| `ACTIVOS` | float | 0% | Total de activos (114K valores únicos) |
| `PASIVOS` | float | 0% | Total de pasivos (95K valores únicos) |

**Distribución de Ingresos:**
- 93.7% reporta ingresos de $0 o sin información
- 3.4% menos de $1M
- 1.1% entre $1M-$3M
- 0.8% entre $3M-$5M
- 0.4% rango empresarial (<$100M)
- Resto distribuido en rangos superiores

### 5. Información de Contacto (9 campos)

| Campo | Tipo | Nulos | Descripción |
|-------|------|-------|-------------|
| `TELEFONO` | object | 0% | Teléfono principal (1.2M números únicos) |
| `TELEFONO2` | object | 0% | Teléfono secundario (430K números únicos) |
| `TELEFONO3` | object | 0% | Teléfono terciario (691K números únicos) |
| `EMAIL` | string | 18.5% | Correo electrónico (907K emails únicos) |
| `EMAILC` | string | 0% | Estado del email (A-Activo 69.2%, N-Pendiente 25%, I-No deseado 5.7%, E-Erróneo 0.003%) |
| `ESTADO_TELEFONO` | string | 0% | Estado validación tel. principal (N=67%, A=33%, I, E) |
| `ESTADO_TELEFONO2` | string | 0% | Estado validación tel. secundario (N=58.5%, A=41.5%, I, E) |
| `ESTADO_ECLIENTE` | string | 0% | Estado eCliente (Activo 90.2%, Caducada 9.7%, Baja 0.1%, En Vigor 0.09%) |
| `CLIENTE_DIGITAL` | string | 0% | Cliente digital (S/N) |

### 6. Clasificación de Clientes (17 campos)

| Campo | Tipo | Nulos | Descripción |
|-------|------|-------|-------------|
| `VIP` | string | 0% | Cliente VIP (N=98.5%, S=1.5%, P=0.0003%) |
| `NUMHOL` | int | 0% | Número holding (1 valor único) |
| `UGRANCLI` | float | 100.0% | Gran cliente (campo sin uso - 100% nulos) |
| `GRINTIPO` | int | 0% | Tipo gran cliente (1 valor único) |
| `CLAVECL` | string | 0% | Clave cliente (S=99.99%, M=0.01%) |
| `CLEXTRAN` | string | 0.01% | Cliente extranjero (N=99.6%, S, R, F, X=0.4%) |
| `TIPO1` a `TIPO8` | int/string | 0% | Clasificación de cliente (8 dimensiones con 1-4 valores cada una) |
| `TIPO_EMPRESA` | string | 0% | Tipo empresa (P=Persona 77.7%, 0=19.1%, E=Empresa 2.7%, N, M) |
| `NVRIESGO` | string | 0% | Nivel de riesgo (M=Medio 65.1%, B=Bajo 33.6%, A=Alto 1.1%) |
| `MEDIADOR_REFERENCIA` | int | 0% | Código mediador de referencia (6,681 mediadores) |

### 7. Consentimientos y Preferencias (7 campos)

| Campo | Tipo | Nulos | Descripción |
|-------|------|-------|-------------|
| `ROBINSON` | string | 0% | Lista Robinson (S=74.3% Opt-out, N=25.7%) |
| `CONFCOMELE` | string | 0% | Consentimiento comercial electrónico (S=92.1%, N=7.9%) |
| `CONSEN_PERFILADO` | string | 0% | Consentimiento perfilado (S=53.7%, N=46.3%) |
| `CESION_INTRAGRUPO` | string | 0% | Cesión intragrupo (N=99.97%, S=0.03%) |
| `OPT_OUT` | string | 0% | Opt-out general (N=100% - 1 valor único) |
| `AFIANZADO` | object | 0% | Cliente afianzado (N=49.5%, 0=38%, S=7.5%, 0.0=5.5%) |
| `FIDECOMITENTE` | object | 0% | Fidecomitente (N=51.1%, 0=38%, 0.0=5.5%, S=3%) |

**Observación importante:** 74.3% de clientes están en Lista Robinson (no desean comunicaciones comerciales)

### 8. Campos de Actividad Económica (3 campos)

| Campo | Tipo | Nulos | Descripción |
|-------|------|-------|-------------|
| `CNAE` | int | 0% | Código CNAE actividad económica (2 valores únicos) |
| `CIIU` | int | 0% | Código CIIU actividad económica (511 códigos únicos) |
| `IMPSELO` | string | 0% | Impuesto sello (N=100% - sin impuesto) |

### 9. Usuarios y Control (4 campos)

| Campo | Tipo | Nulos | Descripción |
|-------|------|-------|-------------|
| `USERMODI` | string | 0% | Usuario que modificó (13,436 usuarios únicos) |
| `USUROBI` | string | 0% | Usuario Robinson (162 usuarios únicos) |
| `USER_CONFORMIDAD` | string | 0% | Usuario conformidad (10,820 usuarios) |
| `USER_MODIFICA_MAIL` | string | 0% | Usuario modifica mail (14,610 usuarios) |

### 10. Fechas y Trazabilidad (14 campos)

| Campo | Tipo | Nulos | Descripción |
|-------|------|-------|-------------|
| `FECHA` | string | 0% | Fecha de corte (31/01/2026) |
| `FECHNACI` | string | 0% | Fecha de nacimiento |
| `FECHGRAB` | string | 0.0002% | Fecha de grabación (8,073 fechas únicas) |
| `FMODIF` | string | 0.02% | Fecha última modificación (6,709 fechas) |
| `FECSALDO2` | string | 0% | Fecha de saldo (12,510 fechas) |
| `FECHROBI` | string | 0% | Fecha Robinson (899 fechas) |
| `FECHVENCI` | string | 0% | Fecha vencimiento (11,841 fechas) |
| `FECHADPI` | string | 100.0% | Fecha DPI (campo sin uso - 100% nulos) |
| `FECHBAJA` | string | 0% | Fecha de baja (290 fechas) |
| `FECARNET` | string | 100.0% | Fecha carnet (campo sin uso - 100% nulos) |
| `FECARNEM` | string | 100.0% | Fecha carnet emisión (campo sin uso - 100% nulos) |
| `FBAJA_ECLIENTE` | string | 0% | Fecha baja eCliente (131 fechas) |
| `FALTA_ECLIENTE` | string | 0% | Fecha alta eCliente (3,352 fechas) |
| `FECHA_CONFORMIDAD` | string | 0% | Fecha conformidad (4,487 fechas) |
| `FECHA_MODIFICA_MAIL` | string | 0% | Fecha modificación email (4,271 fechas) |

### 11. Campos Técnicos (3 campos)

| Campo | Tipo | Nulos | Descripción |
|-------|------|-------|-------------|
| `CIA` | int | 0% | Código de compañía (3 = Allianz Colombia) |
| `INDICADPI` | int | 0% | Indicador DPI (1 valor único) |
| `TusAllia2` | int | 100.0% | TusAllianz 2 (campo sin uso - 100% nulos) |
| `STATUS_FIDELIZACION` | string | 100.0% | Status fidelización (campo sin uso - 100% nulos) |

### Distribución Demográfica

**Género:**
- Varón: 54.7% (700,759)
- Mujer: 38.9% (498,121)
- Otros: 6.4%

**Estado Civil:**
- Casado: 59.9% (611,034)
- Soltero: 33.2% (338,872)
- Unión de hecho: 4.6% (47,329)
- Otros: 2.3%

**Situación Laboral:**
- Empleado: 62.5% (719,091)
- Independiente: 26.0% (298,427)
- Jubilado: 4.6% (53,286)
- Otros: 5.0% (57,906)
- Ama de casa: 1.3% (15,107)

**Profesiones Top 5:**
1. Sin Profesión: 24.3% (311,195)
2. Sin Profesión Declarada: 21.4% (274,505)
3. Ciencias Económicas/Administrativas: 16.0% (204,874)
4. Profesiones Técnicas: 8.6% (110,294)
5. Ingeniería/Arquitectura: 7.3% (93,010)

**Nivel de Riesgo:**
- Medio (M): 65.1% (199,973)
- Bajo (B): 33.6% (103,145)
- Alto (A): 1.1% (3,261)

### Calidad de Datos

**Campos con Alta Completitud (>95%):**
- TOMADOR, CIA, FECHA: 100%
- NOMBRE, APELLIDO1, APELLIDO2: ~100%
- Información geográfica: >99%
- Información financiera: 100%
- Teléfonos: 100% (aunque algunos valores pueden ser "0" o placeholders)

**Campos con Baja Completitud (<50%):**
- STATUS_FIDELIZACION, TusAllia2, FECHADPI, FECARNET, FECARNEM, UGRANCLI: 0%
- NIF: 6.5%
- NOMCLI: 50.8%

**Estados de Validación de Contactos:**
- Email Activo Verificado: 69.2%
- Email Pendiente Verificar: 25.0%
- Teléfono principal validado: 33.0%
- Teléfono secundario validado: 41.5%

**Observaciones Críticas:**
- Dataset de 1.2M tomadores con alta cardinalidad en key primaria (TOMADOR)
- NIF_ALTER es el identificador más utilizado (93.7% poblado)
- **Lista Robinson muy alta: 74.3%** - Mayoría de clientes NO desea comunicaciones
- Consentimiento comercial electrónico: 92.1% ha dado consentimiento
- Consentimiento perfilado: Solo 53.7% ha dado consentimiento
- 5 campos completamente vacíos (candidatos para eliminación)
- Estado DPI: 71% inactivos vs 29% activos
- Calidad de email: 69% verificados, 25% pendientes, 6% inválidos
- eCliente: 90% activos, 10% caducados/dados de baja
- Nivel de riesgo: Mayoría clasificado como Medio (65%)

**Casos de Uso Principales:**
1. Gestión de relaciones con tomadores de pólizas
2. Campañas de marketing (respetando Lista Robinson y consentimientos)
3. Análisis demográfico y socioeconómico
4. Cumplimiento normativo (GDPR, HABEAS DATA)
5. Gestión de preferencias de comunicación
6. Análisis de calidad y validación de datos de contacto
7. Segmentación de clientes por riesgo
8. Trazabilidad de cambios y auditoría
9. Análisis de penetración digital (eCliente)
10. Cross-selling basado en perfil y consentimientos

**Relaciones con otras tablas:**
- Se vincula con `thunica_autos_col` por `TOMADOR` → `TOMADOR` para obtener perfil completo del tomador
- Se relaciona con `asegurados` por `NIF_ALTER` para comparar datos tomador vs asegurado
- Puede cruzarse con `autos_122025` por `NUMID` → `NIF_ALTER` para análisis de pólizas
- Se complementa con `crm_hubspot` por `Número de identificación` → `NIF_ALTER` para análisis de pipeline

**Diferencias clave vs ASEGURADOS:**
- CLIENTES tiene más campos (92 vs 46)
- Menor cantidad de registros (1.2M vs 4.8M) - enfocado en tomadores activos
- Mayor porcentaje en Lista Robinson (74% vs 39%)
- Mejor calidad de email (69% verificados vs información menos estructurada)
- Incluye estados de validación de contactos
- Tiene información de eCliente y fidelización
- Más detalle en consentimientos específicos
- Información de usuarios que realizaron cambios

---




