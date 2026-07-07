# 📊 Modelo de Datos - Canal Directo

## 📑 Catálogo de Tablas

## Índice rápido

### Fuentes internas y operativas

- [crm_hubspot](#crm_hubspot)
- [CLIENTESVIGENTES](#clientesvigentes)
- [COTIZACIONES_AUTOS_NEW](#cotizaciones_autos_new)
- [ANDEMOS](#andemos)

### Fuentes externas territoriales

- [raw_2026_poblacion_dane](#raw_2026_poblacion_dane)
- [CRECIMIENTO_DEL_PARQUE_AUTOMOTOR_RUNT2.0](#crecimiento_del_parque_automotor_runt20)
- [SHAPES_GEOGRAFIA](#shapes_geografia)

---

<a id="crm_hubspot"></a>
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

---

<a id="clientesvigentes"></a>
### 🗂️ CLIENTESVIGENTES

| Atributo | Detalle |
|----------|---------|
| **Fuente** | Base interna de clientes vigentes |
| **Ruta** | CLIENTESVIGENTES.xlsx |
| **Keys** | `ID`, `TIPOID`, `NUMID`, `POLIZA`, `APLICA`, `Key_doc`, `Key` |
| **Tipo** | Tabla de clientes vigentes y pólizas asociadas |

**Descripción:**
Base de clientes vigentes usada para construir perfiles de cliente, comparar el
intermediario `CLAVE DIRECTA LEADS` frente a otros intermediarios y analizar
características demográficas, financieras, profesionales, geográficas y de
vehículo.

**Granularidad:**
Una fila por combinación de cliente, póliza, aplicación y atributos comerciales
disponibles en la fuente.

## 📖 Diccionario de Datos

### Identificación

| Campo | Tipo | Descripción |
|-------|------|-------------|
| `ID` | string/int | Identificador interno del registro. |
| `TIPOID` | category/string | Tipo de documento o identificación del cliente. |
| `NUMID` | string/int | Número de identificación del cliente. Debe tratarse como identificador. |
| `POLIZA` | string/int | Número de póliza asociada al cliente. |
| `APLICA` | string/int | Número de aplicación o suplemento asociado a la póliza. |
| `Key_doc` | string | Llave documental construida para cruces por cliente/documento. |
| `Key` | string | Llave compuesta o técnica de la fuente. |

### Producto y Póliza

| Campo | Tipo | Descripción |
|-------|------|-------------|
| `RAMO` | category/int | Código del ramo de la póliza. |
| `LOB` | category/string | Línea de negocio. |
| `FIGURA` | category/string | Figura del cliente dentro de la relación con la póliza. |
| `PRODUCTO` | category/string | Producto asociado a la póliza o cliente. |
| `FEFECTO` | date/string | Fecha de efecto de la póliza. |
| `FANUL` | date/string | Fecha de anulación, cuando aplique. |

### Intermediario y Estructura Comercial

| Campo | Tipo | Descripción |
|-------|------|-------------|
| `CLAVE` | string/int | Clave comercial o código asociado al intermediario. |
| `INTERMEDIARIO` | string/category | Nombre del intermediario. Campo principal para filtrar `CLAVE DIRECTA LEADS`. |
| `SUCURSAL` | category/int | Código de sucursal. |
| `TXCANAL` | category/string | Canal comercial reportado por la fuente. |
| `TXSUCURS` | string/category | Nombre o descripción de la sucursal. |
| `TXDC` | string/category | Dirección comercial. |
| `TXDT` | string/category | Dirección territorial. |
| `TXZONA` | string/category | Zona comercial o territorial. |
| `AGENTE` | string/int | Código de agente asociado. |
| `Canal` | string/category | Canal comercial normalizado o derivado. |
| `CLAVE2` | string/int | Clave comercial alternativa o secundaria. |
| `UC` | string/category | Unidad comercial. |
| `KEY_UC` | string | Llave asociada a la unidad comercial. |
| `Regional` | string/category | Regional comercial asociada al cliente o póliza. |

### Ubicación

| Campo | Tipo | Descripción |
|-------|------|-------------|
| `POBLACION` | string/category | Municipio o población asociada al cliente. |
| `CODPROV` | string/int | Código de provincia, departamento o división territorial según la fuente. |
| `CODPAIS` | string/int | Código de país. |
| `PAISDOM` | string/category | País de domicilio. |
| `CODINE` | string/int | Código DANE municipal para cruces geográficos y mapas. |
| `DOMICILI` | string | Dirección de domicilio del cliente. |

### Perfil del Cliente

| Campo | Tipo | Descripción |
|-------|------|-------------|
| `SEXO` | category/string | Sexo o género reportado para el cliente. |
| `ECIVIL` | category/string | Estado civil del cliente. |
| `SITULABORAL` | category/string | Situación laboral del cliente. |
| `PROF` | category/string | Profesión u ocupación del cliente. |
| `FECHNACI` | date/string | Fecha de nacimiento. |
| `Edad` | int | Edad del cliente. |
| `Generacion` | category/string | Generación demográfica asignada al cliente. |
| `SEGMENTO_VC` | category/string | Segmento de valor de cliente. |

### Perfil Financiero y Riesgo

| Campo | Tipo | Descripción |
|-------|------|-------------|
| `ACTIVOS` | currency/numeric | Valor de activos del cliente. |
| `PASIVOS` | currency/numeric | Valor de pasivos del cliente. |
| `INGRESOS` | currency/numeric | Ingresos del cliente reportados por la fuente. |
| `EGRESOS` | currency/numeric | Egresos del cliente reportados por la fuente. |
| `PATRIMONIO` | currency/numeric | Patrimonio del cliente. |
| `CIIU` | string/int | Código de actividad económica. |
| `NVRIESGO` | category/string | Nivel de riesgo asignado al cliente. |

### Consentimientos y Restricciones

| Campo | Tipo | Descripción |
|-------|------|-------------|
| `ROBINSON` | category/string | Indicador de restricción de comunicaciones comerciales. |
| `CONFCOMELE` | category/string | Consentimiento comercial electrónico. |
| `CONSEN_PERFILADO` | category/string | Consentimiento para perfilamiento del cliente. |

### Valor, Antigüedad y Relación con Allianz

| Campo | Tipo | Descripción |
|-------|------|-------------|
| `Antigüedad` | numeric | Antigüedad del cliente o relación con Allianz. |
| `Nivel_Antig` | category/string | Nivel o tramo de antigüedad asignado. |
| `Dens_POL` | numeric | Densidad o conteo de pólizas asociadas al cliente. |
| `Dens_LOB` | numeric | Densidad de líneas de negocio asociadas al cliente. |
| `Valor_de_Cliente` | numeric | Valor calculado del cliente. |
| `Mix` | string/category | Mezcla de productos asociados al cliente. |
| `Cross` | string/category | Variable asociada a venta cruzada o productos potenciales. |

### Vehículo

| Campo | Tipo | Descripción |
|-------|------|-------------|
| `PLACA` | string | Placa del vehículo asociado. |
| `CODFASECOLDA` | string/int | Código Fasecolda del vehículo. |
| `Marca` | category/string | Marca comercial del vehículo. |
| `Clase` | category/string | Clase del vehículo. |
| `Referencia1` | string/category | Referencia o línea principal del vehículo. |
| `Referencia2` | string/category | Referencia o versión secundaria del vehículo. |

### Reglas de Tipado Recomendadas

| Grupo | Variables | Recomendación |
|-------|-----------|---------------|
| Identificadores | `ID`, `TIPOID`, `NUMID`, `POLIZA`, `APLICA`, `Key_doc`, `Key`, `PLACA`, `CODFASECOLDA`, `CODINE` | Cargar como texto cuando se requiera preservar formato o evitar notación científica. |
| Perfil cliente | `SEXO`, `ECIVIL`, `SITULABORAL`, `PROF`, `Generacion`, `SEGMENTO_VC` | Cargar como texto/categoría para filtros y segmentación. |
| Geografía | `POBLACION`, `CODINE`, `Regional`, `TXZONA` | Normalizar nombres y usar `CODINE` como llave principal para mapas municipales. |
| Montos | `ACTIVOS`, `PASIVOS`, `INGRESOS`, `EGRESOS`, `PATRIMONIO` | Cargar como numérico/currency. |
| Fechas | `FECHNACI`, `FEFECTO`, `FANUL` | Parsear como fecha cuando el formato de origen sea consistente. |

---

<a id="cotizaciones_autos_new"></a>
### 🗂️ COTIZACIONES_AUTOS_NEW

| Atributo | Detalle |
|----------|---------|
| **Fuente** | SISTEMA DE COTIZACIONES |
| **Ruta** | AZURE |
| **Keys** | `NRO_OPERACION` |
| **Tipo** | Tabla transaccional de cotizaciones |

**Descripción:**
Fuente de cotizaciones de autos/motos con información de producto, póliza,
sucursal, agente, tomador, asegurado, vehículo, canal, valor asegurado,
primas cotizadas por plan y score crediticio. Contiene cotizaciones que entran
por todos los canales y agentes.

**Granularidad:**
Una fila por operación de cotización.

## 📖 Diccionario de Datos

### Identificación de la Cotización

| Campo | Tipo | Descripción |
|-------|------|-------------|
| `NRO_OPERACION` | string/int | Identificador de la operación de cotización. Se recomienda usarlo como llave técnica de la cotización. |
| `PRODUCTO` | category/int | Código del producto o ramo cotizado. |
| `POLIZA` | string/int | Número de póliza asociado a la cotización, cuando exista relación con una póliza emitida o previa. |

### Canal, Sucursal y Agente

| Campo | Tipo | Descripción |
|-------|------|-------------|
| `SUCURSAL` | category/int | Código de la sucursal asociada a la cotización. |
| `AGENTE` | string/int | Código del agente, intermediario o asesor asociado a la cotización. |
| `NOM_AGENTE` | string | Nombre del agente, agencia, corredor o intermediario. |
| `CANAL` | category/string | Canal por el cual ingresa o se gestiona la cotización. |

### Tomador y Asegurado

| Campo | Tipo | Descripción |
|-------|------|-------------|
| `DOC_TOMADOR` | string | Documento de identificación del tomador de la cotización. Debe tratarse como identificador. |
| `DOC_ASEGURADO` | string | Documento de identificación del asegurado. Puede coincidir o diferir del tomador. |
| `GENERO` | category/string | Género o tipo de persona asociado al tomador/asegurado, según definición de la fuente. |
| `EDAD` | int | Edad asociada al tomador/asegurado usado en la cotización. |
| `CREDIT_SCORE` | int | Score crediticio asociado al cliente para evaluación o tarificación. |

### Vehículo

| Campo | Tipo | Descripción |
|-------|------|-------------|
| `PLACA` | string | Placa del vehículo cotizado. |
| `COD_FASECOLDA` | string/int | Código Fasecolda del vehículo; identifica referencia técnica/comercial. |
| `MARCA` | category/string | Marca del vehículo. |
| `CLASE` | category/string | Clase del vehículo, por ejemplo automóvil, camioneta, campero o motocicleta. |
| `MODELO` | int | Año modelo del vehículo. |
| `TIPO` | string | Línea, referencia o versión comercial del vehículo. |
| `CODIGO_DANE` | string/int | Código DANE geográfico asociado a la cotización, según la regla de negocio de la fuente. |
| `VALOR_ASEGURADO` | currency/numeric | Valor asegurado del vehículo en pesos. |
| `ANTIGUEDAD` | int | Antigüedad usada en la cotización. Requiere definición funcional si corresponde al vehículo, cliente u otra regla técnica. |
| `COMBUS` | category/string | Tipo de combustible del vehículo. |

### Resultado o Razón de Cotización

| Campo | Tipo | Descripción |
|-------|------|-------------|
| `LIT_RAZON` | string/category | Razón literal asociada al resultado, restricción, rechazo o condición de la cotización. |

### Primas Cotizadas

| Campo | Tipo | Descripción |
|-------|------|-------------|
| `PRIMA_COTIZADA` | currency/numeric | Prima anual cotizada en pesos para el plan Autos Esencial. |
| `PRIMA_COTIZADA_2` | currency/numeric | Prima anual cotizada en pesos para el plan Autos Esencial + Totales. |
| `PRIMA_COTIZADA_3` | currency/numeric | Prima anual cotizada en pesos para el plan Autos Plus. |
| `PRIMA_COTIZADA_4` | currency/numeric | Prima anual cotizada en pesos para el plan Auto Llave en Mano. |

### Reglas de Tipado Recomendadas

| Grupo | Variables | Recomendación |
|-------|-----------|---------------|
| Identificadores | `NRO_OPERACION`, `POLIZA`, `AGENTE`, `DOC_TOMADOR`, `DOC_ASEGURADO`, `PLACA`, `COD_FASECOLDA`, `CODIGO_DANE` | Cargar como texto cuando se requiera preservar formato, ceros a la izquierda o evitar notación científica. |
| Códigos categóricos | `PRODUCTO`, `SUCURSAL`, `CANAL`, `GENERO`, `MARCA`, `CLASE`, `TIPO`, `COMBUS` | Cargar como categoría/string según necesidad analítica. |
| Montos | `VALOR_ASEGURADO`, `PRIMA_COTIZADA`, `PRIMA_COTIZADA_2`, `PRIMA_COTIZADA_3`, `PRIMA_COTIZADA_4` | Cargar como numérico/currency en pesos. |
| Numéricos | `EDAD`, `MODELO`, `ANTIGUEDAD`, `CREDIT_SCORE` | Cargar como entero, validando el significado funcional de dominios especiales. |

### Pendientes de Definición Funcional

- Confirmar el significado operativo de `POLIZA` cuando no existe póliza emitida.
- Confirmar el dominio de `GENERO`, especialmente códigos no estándar.
- Confirmar si `ANTIGUEDAD` corresponde a antigüedad del vehículo, del cliente
  o a otra regla técnica de cotización.
- Confirmar si `CODIGO_DANE` corresponde a ciudad de residencia, circulación,
  expedición u otra ubicación usada por tarifa.
- Confirmar el significado de valores especiales o por defecto en
  `CREDIT_SCORE`.

---

<a id="andemos"></a>
### 🗂️ ANDEMOS

| Atributo | Detalle |
|----------|---------|
| **Fuente** | ANDEMOS |
| **Ruta** | tabla_maestra.csv |
| **Keys** | `departamento`, `periodo`, `marca`, `linea`, `tecnologia` |
| **Tipo** | Tabla agregada de ventas de vehículos |

**Descripción:**
Base de ventas de vehículos reportadas por ANDEMOS. Contiene ventas
agregadas por departamento, periodo, marca, línea y tecnología del vehículo.

**Granularidad:**
Una fila por combinación de departamento, periodo, marca, línea y tecnología.

## 📖 Diccionario de Datos

### Ubicación y Tiempo

| Campo | Tipo | Descripción |
|-------|------|-------------|
| `departamento` | string/category | Departamento de Colombia donde se vendió el vehículo. |
| `mes` | string/category | Nombre del mes asociado al registro de ventas. |
| `anio` | int | Año calendario del registro. |
| `periodo` | string/int | Periodo de reporte en formato `AAAAMM`, construido a partir de año y mes. |

### Vehículo

| Campo | Tipo | Descripción |
|-------|------|-------------|
| `marca` | string/category | Marca comercial del vehículo vendido. |
| `linea` | string/category | Línea, modelo o referencia comercial del vehículo. |
| `tecnologia` | string/category | Tecnología o tipo de propulsión/combustible del vehículo. |

### Ventas

| Campo | Tipo | Descripción |
|-------|------|-------------|
| `unidades` | int | Cantidad de matrículas nuevas registradas para la combinación de departamento, periodo, marca, línea y tecnología. |

### Reglas de Tipado Recomendadas

| Grupo | Variables | Recomendación |
|-------|-----------|---------------|
| Dimensiones geográficas | `departamento` | Cargar como texto/categoría y normalizar nombres si se cruza con otras fuentes territoriales. |
| Dimensiones temporales | `mes`, `anio`, `periodo` | Mantener `periodo` como texto o entero `AAAAMM`; usar `anio` y `mes` para agregaciones calendario. |
| Dimensiones del vehículo | `marca`, `linea`, `tecnologia` | Cargar como texto/categoría para análisis de participación por marca, línea o tecnología. |
| Métrica | `unidades` | Cargar como entero; representa conteo de matrículas nuevas registradas. |

### Pendientes de Definición Funcional

- Confirmar la taxonomía oficial de `tecnologia` para homologarla con otras
  fuentes internas.

---

<a id="raw_2026_poblacion_dane"></a>
### 🗂️ raw_2026_poblacion_dane

| Atributo | Detalle |
|----------|---------|
| **Fuente** | DANE - Proyecciones de población municipal |
| **Ruta** | raw_2026_poblacion_dane.csv |
| **Keys** | `MPIO`, `AREA_GEOGRAFICA`, `ANIO` |
| **Tipo** | Tabla demográfica municipal |

**Descripción:**
Fuente de población municipal proyectada para 2026. Contiene población por
municipio, sexo, edad simple y área geográfica. Se usa como denominador
territorial para construir grupos poblacionales y tasas frente a cotizaciones,
clientes y parque automotor.

**Granularidad:**
Una fila por municipio y área geográfica para el año 2026.

## 📖 Diccionario de Datos

### Ubicación y Área

| Campo | Tipo | Descripción |
|-------|------|-------------|
| `DP` | string | Código DANE del departamento. |
| `DPNOM` | string | Nombre del departamento. |
| `MPIO` | string | Código DANE municipal de 5 dígitos. |
| `DPMP` | string | Nombre del municipio. |
| `AREA_GEOGRAFICA` | category/string | Área geográfica del registro: total municipal, cabecera municipal o centros poblados y rural disperso. |

### Tiempo

| Campo | Tipo | Descripción |
|-------|------|-------------|
| `ANIO` | int | Año de la proyección poblacional. Para esta fuente corresponde a 2026. |

### Población General

| Campo | Tipo | Descripción |
|-------|------|-------------|
| `TOTAL` | int | Población total proyectada para el municipio y área geográfica. |
| `HOMBRES` | int | Población masculina proyectada. |
| `MUJERES` | int | Población femenina proyectada. |

### Población por Edad y Sexo

| Campo | Tipo | Descripción |
|-------|------|-------------|
| `H_0` ... `H_100_mas` | int | Población masculina por edad simple. |
| `M_0` ... `M_100_mas` | int | Población femenina por edad simple. |
| `T_0` ... `T_100_mas` | int | Población total por edad simple. |

### Grupos Derivados para Análisis

| Campo derivado | Variables origen | Descripción |
|----------------|------------------|-------------|
| `pob_18_29` | `T_18` a `T_29` | Población objetivo joven-adulta de 18 a 29 años. |
| `pob_30_40` | `T_30` a `T_40` | Población objetivo de 30 a 40 años. |
| `pob_41_50` | `T_41` a `T_50` | Población objetivo de 41 a 50 años. |
| `pob_51_65` | `T_51` a `T_65` | Población objetivo de 51 a 65 años. |
| `pob_66_mas` | `T_66` a `T_100_mas` | Población objetivo mayor de 65 años. |

### Reglas de Tipado Recomendadas

| Grupo | Variables | Recomendación |
|-------|-----------|---------------|
| Identificadores territoriales | `DP`, `MPIO` | Cargar como texto para preservar ceros a la izquierda y facilitar cruces con shapefiles. |
| Dimensiones | `DPNOM`, `DPMP`, `AREA_GEOGRAFICA` | Cargar como texto/categoría; normalizar tildes para cruces. |
| Conteos poblacionales | `TOTAL`, `HOMBRES`, `MUJERES`, `H_*`, `M_*`, `T_*` | Cargar como enteros. |

---

<a id="crecimiento_del_parque_automotor_runt20"></a>
### 🗂️ CRECIMIENTO_DEL_PARQUE_AUTOMOTOR_RUNT2.0

| Atributo | Detalle |
|----------|---------|
| **Fuente** | RUNT 2.0 / Ministerio de Transporte - MinTransporte |
| **Ruta** | CRECIMIENTO_DEL_PARQUE_AUTOMOTOR_RUNT2.0_20260706.csv |
| **Recurso** | Parque-automotor |
| **Keys** | `NOMBRE_DEPARTAMENTO`, `NOMBRE_MUNICIPIO`, `NOMBRE_SERVICIO`, `ESTADO_DEL_VEHICULO`, `NOMBRE_DE_LA_CLASE`, `FECHA DE REGISTRO`, `MES DE PUBLICACION`, `AÑO DE PUBLICACIÓN` |
| **Tipo** | Tabla agregada del parque automotor matriculado |
| **Cobertura geográfica** | Nacional |
| **Frecuencia de actualización** | Mensual |
| **Licencia** | Creative Commons Attribution Share Alike 4.0 International |
| **Enlace de la fuente** | https://www.runt.gov.co/ |

**Descripción:**
Conjunto de datos del parque automotor de vehículos matriculados en RUNT 2.0 a
nivel nacional. Incluye vehículos en estado activo e inconsistente, clase del
vehículo, servicio, departamento y municipio donde se registró el vehículo.

**Entidad responsable:**
Ministerio de Transporte - MinTransporte, Bogotá D.C. Dataset propietario de
RUNT 2.0, sector Transporte.

**Actualización:**
- Fecha de creación: 18 de junio de 2024.
- Última actualización de datos: 3 de junio de 2026.
- Última actualización de metadatos: 3 de junio de 2026.
- Fecha de actualización publicada: 3 de junio de 2026.

**Granularidad:**
Una fila por combinación de ubicación, servicio, estado, clase de vehículo,
año de registro y periodo de publicación.

## 📖 Diccionario de Datos

### Ubicación

| Campo | Campo API | Tipo | Descripción |
|-------|-----------|------|-------------|
| `NOMBRE_DEPARTAMENTO` | `nombre_departamento` | string | Nombre del departamento donde se registró el vehículo. |
| `NOMBRE_MUNICIPIO` | `nombre_municipio` | string | Nombre del municipio donde se registró el vehículo. |

### Características del Vehículo

| Campo | Campo API | Tipo | Descripción |
|-------|-----------|------|-------------|
| `NOMBRE_SERVICIO` | `nombre_servicio` | string/category | Servicio al que pertenece el vehículo, por ejemplo público, particular, oficial, otro o no registra. |
| `ESTADO_DEL_VEHICULO` | `estado_del_vehiculo` | string/category | Estado del vehículo en RUNT 2.0. El conjunto contempla vehículos activos e inconsistentes. |
| `NOMBRE_DE_LA_CLASE` | `nombre_de_la_clase` | string/category | Clase del vehículo, por ejemplo automóvil, moto, camión, bus, buseta, campero o camioneta. |

### Tiempo y Publicación

| Campo | Campo API | Tipo | Descripción |
|-------|-----------|------|-------------|
| `FECHA DE REGISTRO` | `fecha_de_registro` | int | Año de registro del vehículo. |
| `MES DE PUBLICACION` | `mes_de_publicacion` | string/category | Mes en el que se publican los datos. Este campo es informativo. |
| `AÑO DE PUBLICACIÓN` | `a_o_de_publicacion` | int | Año en el que se publican los datos. Este campo es informativo. |

### Métrica

| Campo | Campo API | Tipo | Descripción |
|-------|-----------|------|-------------|
| `CANTIDAD` | `cantidad` | int | Cantidad de vehículos registrados por año para la combinación de dimensiones del registro. |

### Reglas de Tipado Recomendadas

| Grupo | Variables | Recomendación |
|-------|-----------|---------------|
| Dimensiones geográficas | `NOMBRE_DEPARTAMENTO`, `NOMBRE_MUNICIPIO` | Cargar como texto/categoría; normalizar tildes y nombres si se cruza con otras fuentes territoriales. |
| Dimensiones del vehículo | `NOMBRE_SERVICIO`, `ESTADO_DEL_VEHICULO`, `NOMBRE_DE_LA_CLASE` | Cargar como categoría/string para análisis por servicio, estado y clase. |
| Dimensiones temporales | `FECHA DE REGISTRO`, `MES DE PUBLICACION`, `AÑO DE PUBLICACIÓN` | Mantener `FECHA DE REGISTRO` y `AÑO DE PUBLICACIÓN` como enteros; tratar `MES DE PUBLICACION` como categoría ordenable. |
| Métrica | `CANTIDAD` | Cargar como entero; representa cantidad de vehículos registrados. |

### Pendientes de Definición Funcional

- Confirmar si `FECHA DE REGISTRO` debe tratarse estrictamente como año de
  registro o si puede evolucionar a una fecha completa en futuras versiones.
- Definir tabla de homologación territorial para cruces con Andemos, cartera y
  cotizaciones.
- Definir tabla de homologación de clases de vehículo frente a fuentes internas
  como cotizaciones y pólizas.

---

<a id="shapes_geografia"></a>
### 🗂️ SHAPES_GEOGRAFIA

| Atributo | Detalle |
|----------|---------|
| **Fuente** | Marco Geoestadístico Nacional / capas geográficas Colombia |
| **Ruta** | shapes/ |
| **Keys** | `MPIO_CCNCT`, `DPTO_CCDGO` |
| **Tipo** | Capas geográficas para mapas |

**Descripción:**
Archivos geográficos usados para pintar mapas de Colombia a nivel municipal,
departamental y nacional. La capa municipal es la base principal para cruzar
cotizaciones, población DANE, clientes, parque automotor y ventas.

**Archivos requeridos por capa shapefile:**
`.shp`, `.dbf`, `.shx`, `.prj` y `.CPG`.

## 📖 Diccionario de Datos

### Capa Municipal: MGN_MPIO_POLITICO

| Campo | Tipo | Descripción |
|-------|------|-------------|
| `DPTO_CCDGO` | string | Código DANE del departamento. |
| `MPIO_CCDGO` | string | Código DANE del municipio dentro del departamento. |
| `MPIO_CCNCT` | string | Código DANE municipal completo de 5 dígitos. Llave principal para cruces municipales. |
| `MPIO_CNMBR` | string | Nombre del municipio. |
| `MPIO_CRSLC` | string | Nombre o referencia cartográfica del municipio. |
| `MPIO_NAREA` | numeric | Área de la geometría municipal según la fuente geográfica. |
| `MPIO_NANO` | int | Año o versión asociada al registro municipal. |
| `DPTO_CNMBR` | string | Nombre del departamento. |
| `SHAPE_AREA` | numeric | Área geométrica de la entidad espacial. |
| `SHAPE_LEN` | numeric | Longitud o perímetro geométrico de la entidad espacial. |
| `ORIG_FID` | int | Identificador técnico de origen de la geometría. |
| `geometry` | geometry | Geometría poligonal del municipio. |

### Capa Departamental: MGN_DPTO_POLITICO

| Campo | Tipo | Descripción |
|-------|------|-------------|
| `DPTO_CCDGO` | string | Código DANE del departamento. |
| `DPTO_CNMBR` | string | Nombre del departamento. |
| `DPTO_NANO` | int | Año o versión asociada al registro departamental. |
| `DPTO_CACTO` | string | Campo descriptivo o administrativo de la capa departamental. |
| `SHAPE_AREA` | numeric | Área geométrica del departamento. |
| `SHAPE_LEN` | numeric | Longitud o perímetro geométrico del departamento. |
| `geometry` | geometry | Geometría poligonal del departamento. |

### Reglas de Tipado Recomendadas

| Grupo | Variables | Recomendación |
|-------|-----------|---------------|
| Llaves geográficas | `MPIO_CCNCT`, `DPTO_CCDGO`, `MPIO_CCDGO` | Cargar como texto para preservar ceros a la izquierda. |
| Nombres territoriales | `MPIO_CNMBR`, `DPTO_CNMBR` | Cargar como texto y normalizar tildes si se cruza por nombre. |
| Geometría | `geometry` | Transformar a CRS WGS84 (`EPSG:4326`) para visualización en Leaflet/Shiny. |

