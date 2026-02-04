# 🔗 Modelo Relacional de Datos - Canal Directo Allianz Colombia

## 📊 Diagrama Entidad-Relación

```mermaid
erDiagram
    CRM_HUBSPOT ||--o{ ASEGURADOS : "NUM_IDENTIFICACION = NIF_ALTER"
    CRM_HUBSPOT ||--o{ THUNICA_AUTOS_COL : "PLACA = PLACA"

    AUTOS_122025 ||--o{ ASEGURADOS : "NUMID = NIF_ALTER"
    AUTOS_122025 ||--o{ CLIENTES : "NUMID = NIF_ALTER"
    AUTOS_122025 ||--o{ THUNICA_AUTOS_COL : "PLACA = PLACA"

    THUNICA_AUTOS_COL ||--o{ CLIENTES : "TOMADOR = TOMADOR"
    THUNICA_AUTOS_COL ||--o{ ASEGURADOS : "TOMADOR = ASEGURADO"

    CLIENTES ||--o{ ASEGURADOS : "NIF_ALTER = NIF_ALTER"

    CRM_HUBSPOT {
        string PLACA PK
        string NUM_IDENTIFICACION PK
        string NOMBRE_NEGOCIO
        string ETAPA_NEGOCIO
        decimal VALOR
        string CORREO
        datetime FECHA_CREACION
        string FUENTE_UTM
    }

    AUTOS_122025 {
        int ID PK
        string PLACA FK
        string NUMID FK
        string Key_Doc UK
        int RAMO
        string PRODUCTO
        string INTERMEDIARIO
        string POBLACION
        decimal Edad
        string SEGMENTO_VC
    }

    THUNICA_AUTOS_COL {
        int POLIZA PK
        int APLICA PK
        string PLACA FK
        decimal TOMADOR FK
        int CIA
        int RAMO
        decimal MODELO
        string FEFECTO
        string FTERM
        decimal PRIANUALAC
    }

    CLIENTES {
        int TOMADOR PK
        object NIF_ALTER UK
        string NOMBRE
        string DOMICILI
        string POBLACION
        string SEXO
        string ECIVIL
        string SITULABORAL
        string ROBINSON
        string EMAIL
    }

    ASEGURADOS {
        int ASEGURADO PK
        object NIF_ALTER UK
        string NOMBRE
        string DOMICILI
        string POBLACION
        string SEXO
        string ECIVIL
        string SITULABORAL
        string ROBINSON
        string EMAIL
    }

    ANDEMOS_VVN_2024_ORIENTE {
        int MES PK
        int 2024
        int 2025
        float Var_24_25
    }
```

---

## 🔑 Catálogo de Llaves

### Llaves Primarias (PK)

| Tabla | Llave Primaria | Tipo | Cardinalidad | Descripción |
|-------|---------------|------|--------------|-------------|
| **crm_hubspot** | `PLACA` + `NUM_IDENTIFICACION` | Compuesta | 34,333 | Identificador único del negocio en CRM |
| **autos_122025** | `ID` | Simple | 216,164 | Identificador único de registro de póliza |
| **thunica_autos_col** | `POLIZA` + `APLICA` | Compuesta | 1,115,988 | Número de póliza + suplemento |
| **clientes** | `TOMADOR` | Simple | 1,281,069 | Código único del tomador |
| **asegurados** | `ASEGURADO` | Simple | 4,864,328 | Código único del asegurado |
| **andemos_vvn_2024_oriente** | `MES` | Simple | 12 | Mes del año (1-12) |

### Llaves Foráneas (FK) y Alternativas (UK)

| Tabla | Campo | Tipo | Uso | Referencia | Descripción |
|-------|-------|------|-----|-----------|-------------|
| **crm_hubspot** | `NUM_IDENTIFICACION` | string | FK/UK | → asegurados.NIF_ALTER | Documento de identidad |
| **crm_hubspot** | `PLACA` | string | FK/UK | → thunica_autos_col.PLACA | Placa del vehículo |
| **autos_122025** | `NUMID` | string | FK/UK | → asegurados.NIF_ALTER | Documento de identidad |
| **autos_122025** | `PLACA` | string | FK | → thunica_autos_col.PLACA | Placa del vehículo |
| **autos_122025** | `Key_Doc` | string | UK | Clave única | TIPOID + NUMID |
| **thunica_autos_col** | `PLACA` | string | FK | Múltiples tablas | Placa del vehículo |
| **thunica_autos_col** | `TOMADOR` | decimal | FK | → clientes.TOMADOR | Código tomador |
| **clientes** | `NIF_ALTER` | object | UK | → asegurados.NIF_ALTER | Documento alternativo |
| **asegurados** | `NIF_ALTER` | object | UK | Múltiples tablas | Documento alternativo |

---

## 🔀 Relaciones entre Tablas

### 1️⃣ CRM_HUBSPOT → ASEGURADOS
**Tipo:** Uno a Muchos (1:N)
**Campo de relación:** `NUM_IDENTIFICACION` = `NIF_ALTER`
**Cardinalidad:** 1 negocio CRM puede tener 1 asegurado
**Propósito:** Enriquecer datos de leads con información completa del cliente

```sql
-- Ejemplo de JOIN
SELECT
    h.NOMBRE_NEGOCIO,
    h.ETAPA_NEGOCIO,
    a.NOMBRE,
    a.SEXO,
    a.ECIVIL,
    a.POBLACION
FROM crm_hubspot h
LEFT JOIN asegurados a ON h.NUM_IDENTIFICACION = a.NIF_ALTER
```

**Casos de uso:**
- Análisis de conversión de leads
- Perfil demográfico de prospectos
- Identificación de clientes existentes en pipeline

---

### 2️⃣ CRM_HUBSPOT → THUNICA_AUTOS_COL
**Tipo:** Uno a Muchos (1:N)
**Campo de relación:** `PLACA` = `PLACA`
**Cardinalidad:** 1 negocio puede relacionarse con múltiples pólizas históricas
**Propósito:** Validar si un lead ya tiene historial de pólizas

```sql
-- Ejemplo de JOIN
SELECT
    h.NOMBRE_NEGOCIO,
    h.PLACA,
    t.POLIZA,
    t.FEFECTO,
    t.FTERM,
    t.PRIANUALAC
FROM crm_hubspot h
LEFT JOIN thunica_autos_col t ON h.PLACA = t.PLACA
WHERE t.FECHA = '31/01/2026'
```

**Casos de uso:**
- Identificación de renovaciones en pipeline
- Análisis de siniestralidad previa
- Tarificación basada en historial

---

### 3️⃣ AUTOS_122025 → ASEGURADOS
**Tipo:** Uno a Uno (1:1) o Uno a Muchos (1:N)
**Campo de relación:** `NUMID` = `NIF_ALTER`
**Cardinalidad:** 1 póliza puede tener 1 asegurado, pero 1 asegurado puede tener múltiples pólizas
**Propósito:** Obtener perfil completo del asegurado de una póliza

```sql
-- Ejemplo de JOIN
SELECT
    a.PLACA,
    a.PRODUCTO,
    a.INTERMEDIARIO,
    s.NOMBRE,
    s.EDAD,
    s.Generacion,
    s.SITULABORAL,
    s.EMAIL
FROM autos_122025 a
INNER JOIN asegurados s ON a.NUMID = s.NIF_ALTER
```

**Casos de uso:**
- Enriquecimiento de datos de pólizas
- Análisis demográfico de cartera
- Campañas de marketing segmentadas

---

### 4️⃣ AUTOS_122025 → CLIENTES
**Tipo:** Uno a Uno (1:1) o Uno a Muchos (1:N)
**Campo de relación:** `NUMID` = `NIF_ALTER`
**Cardinalidad:** 1 póliza puede tener 1 tomador, pero 1 tomador puede tener múltiples pólizas
**Propósito:** Obtener información del tomador de la póliza

```sql
-- Ejemplo de JOIN
SELECT
    a.PLACA,
    a.PRODUCTO,
    c.NOMBRE,
    c.ROBINSON,
    c.CONFCOMELE,
    c.CONSEN_PERFILADO,
    c.EMAIL,
    c.EMAILC
FROM autos_122025 a
INNER JOIN clientes c ON a.NUMID = c.NIF_ALTER
WHERE c.ROBINSON = 'N'  -- Solo clientes que aceptan comunicaciones
```

**Casos de uso:**
- Validación de consentimientos para campañas
- Análisis de calidad de datos de contacto
- Segmentación por nivel de riesgo

---

### 5️⃣ AUTOS_122025 → THUNICA_AUTOS_COL
**Tipo:** Uno a Muchos (1:N)
**Campo de relación:** `PLACA` = `PLACA`
**Cardinalidad:** 1 póliza actual puede tener múltiples registros históricos
**Propósito:** Análisis histórico de una póliza actual

```sql
-- Ejemplo de JOIN
SELECT
    a.PLACA,
    a.PRODUCTO AS PRODUCTO_ACTUAL,
    t.POLIZA,
    t.FEFECTO,
    t.FTERM,
    t.ANOS_SIN_SINIESTROS,
    t.NIVEL_DPNR
FROM autos_122025 a
LEFT JOIN thunica_autos_col t ON a.PLACA = t.PLACA
ORDER BY t.FEFECTO DESC
```

**Casos de uso:**
- Historial de renovaciones
- Análisis de antigüedad del cliente
- Evolución de primas en el tiempo

---

### 6️⃣ THUNICA_AUTOS_COL → CLIENTES
**Tipo:** Muchos a Uno (N:1)
**Campo de relación:** `TOMADOR` = `TOMADOR`
**Cardinalidad:** Múltiples pólizas pueden tener 1 tomador
**Propósito:** Obtener información completa del tomador desde el histórico

```sql
-- Ejemplo de JOIN
SELECT
    t.POLIZA,
    t.PLACA,
    t.FEFECTO,
    t.PRIANUALAC,
    c.NOMBRE,
    c.EMAIL,
    c.POBLACION,
    c.NVRIESGO
FROM thunica_autos_col t
INNER JOIN clientes c ON t.TOMADOR = c.TOMADOR
WHERE t.FECHA = '31/01/2026'
```

**Casos de uso:**
- Enriquecimiento de datos históricos
- Análisis de valor de cliente (LTV)
- Segmentación de cartera por perfil

---

### 7️⃣ THUNICA_AUTOS_COL → ASEGURADOS
**Tipo:** Muchos a Uno (N:1)
**Campo de relación:** `TOMADOR` = `ASEGURADO`
**Cardinalidad:** Múltiples pólizas pueden tener 1 asegurado
**Propósito:** Obtener información del asegurado desde el histórico

```sql
-- Ejemplo de JOIN
SELECT
    t.POLIZA,
    t.PLACA,
    t.FEFECTO,
    a.NOMBRE,
    a.SEXO,
    a.EDAD,
    a.POBLACION
FROM thunica_autos_col t
INNER JOIN asegurados a ON t.TOMADOR = a.ASEGURADO
WHERE t.FECHA = '31/01/2026'
```

**Casos de uso:**
- Perfil demográfico de cartera histórica
- Análisis de comportamiento por segmento
- Identificación de patrones de renovación

---

### 8️⃣ CLIENTES ↔ ASEGURADOS
**Tipo:** Muchos a Muchos (N:M) con relación indirecta
**Campo de relación:** `NIF_ALTER` = `NIF_ALTER`
**Cardinalidad:** Un documento puede estar en ambas tablas
**Propósito:** Comparación y validación de datos entre tomadores y asegurados

```sql
-- Ejemplo de JOIN - Comparación de datos
SELECT
    c.TOMADOR,
    a.ASEGURADO,
    c.NIF_ALTER,
    c.NOMBRE AS NOMBRE_CLIENTE,
    a.NOMBRE AS NOMBRE_ASEGURADO,
    c.EMAIL AS EMAIL_CLIENTE,
    a.EMAIL AS EMAIL_ASEGURADO,
    c.ROBINSON AS ROBINSON_CLIENTE,
    a.ROBINSON AS ROBINSON_ASEGURADO
FROM clientes c
INNER JOIN asegurados a ON c.NIF_ALTER = a.NIF_ALTER
WHERE c.EMAIL != a.EMAIL  -- Identificar discrepancias
```

**Casos de uso:**
- Validación de calidad de datos
- Identificación de duplicados
- Consolidación de datos de contacto
- Análisis de diferencias en consentimientos

---

### 9️⃣ ANDEMOS_VVN_2024_ORIENTE (Tabla independiente)
**Tipo:** Sin relaciones directas
**Cardinalidad:** 12 registros (datos mensuales agregados)
**Propósito:** Contexto de mercado y benchmarking

```sql
-- Uso independiente para análisis de mercado
SELECT
    MES,
    `2024` AS VENTAS_2024,
    `2025` AS VENTAS_2025,
    `Var 24/25` * 100 AS VARIACION_PORCENTUAL
FROM andemos_vvn_2024_oriente
ORDER BY MES
```

**Casos de uso:**
- Análisis de tendencias de mercado
- Identificación de estacionalidad
- Benchmarking de performance
- Proyecciones de ventas

---

## 📈 Modelo de Datos Consolidado

### Jerarquía de Relaciones

```
┌─────────────────────────┐
│  ANDEMOS_VVN_2024      │  (Independiente - Contexto de mercado)
│  ORIENTE               │
└─────────────────────────┘

┌─────────────────────────┐
│    CRM_HUBSPOT         │  ◄─── Pipeline de ventas (34K leads)
└─────────────────────────┘
           │
           ├─────────────► PLACA ──────────┐
           │                                │
           └─────────────► NUM_ID ─────┐   │
                                       │   │
┌─────────────────────────┐            │   │
│   AUTOS_122025         │  ◄─── Cartera Dic 2025 (216K pólizas)
└─────────────────────────┘            │   │
           │                           │   │
           ├─────────────► NUMID ──────┤   │
           │                           │   │
           └─────────────► PLACA ──────┤   │
                                       │   │
┌─────────────────────────┐            │   │
│  THUNICA_AUTOS_COL     │  ◄─── Histórico completo (1.1M registros)
└─────────────────────────┘            │   │
           │                           │   │
           ├─────────────► TOMADOR ────┤   │
           │                           │   │
           └─────────────► PLACA ──────┘   │
                                           │
┌─────────────────────────┐                │
│      CLIENTES          │  ◄─── Maestro de tomadores (1.2M)
└─────────────────────────┘                │
           │                               │
           └─────────────► NIF_ALTER ──────┤
                                           │
┌─────────────────────────┐                │
│     ASEGURADOS         │  ◄─── Maestro de asegurados (4.8M)
└─────────────────────────┘                │
           │                               │
           └─────────────► NIF_ALTER ──────┘
```

---

## 🎯 Campos Clave para Relaciones

### Documento de Identidad (NIF_ALTER)
- **Formato:** Numérico (cédula, NIT, etc.)
- **Presente en:** CRM_HUBSPOT, AUTOS_122025, CLIENTES, ASEGURADOS
- **Uso principal:** Unión entre tablas operacionales y maestros
- **Tasa de población:**
  - CRM_HUBSPOT: 99.7%
  - AUTOS_122025: 100%
  - CLIENTES: 93.7%
  - ASEGURADOS: 98%

### Placa del Vehículo (PLACA)
- **Formato:** Alfanumérico (ABC123)
- **Presente en:** CRM_HUBSPOT, AUTOS_122025, THUNICA_AUTOS_COL
- **Uso principal:** Seguimiento de vehículo a través del tiempo
- **Tasa de población:**
  - CRM_HUBSPOT: 99.6%
  - AUTOS_122025: 100%
  - THUNICA_AUTOS_COL: 94.5%

### Código de Tomador (TOMADOR)
- **Formato:** Numérico entero
- **Presente en:** CLIENTES, THUNICA_AUTOS_COL
- **Uso principal:** Identificación del contratante de la póliza
- **Tasa de población:**
  - CLIENTES: 100%
  - THUNICA_AUTOS_COL: 94.9%

### Código de Asegurado (ASEGURADO)
- **Formato:** Numérico entero
- **Presente en:** ASEGURADOS, (implícito en THUNICA_AUTOS_COL)
- **Uso principal:** Identificación de quien está asegurado
- **Tasa de población:** 100%

---

## 💡 Consideraciones Técnicas

### Integridad Referencial
⚠️ **Advertencia:** No existe integridad referencial forzada a nivel de base de datos. Las relaciones se establecen mediante JOINs en tiempo de consulta.

**Recomendaciones:**
1. Validar existencia de keys foráneas antes de JOINs
2. Usar LEFT JOIN cuando la relación es opcional
3. Usar INNER JOIN solo cuando se requiere match exacto
4. Manejar valores NULL en campos de relación

### Cardinalidad y Performance

| Relación | Tipo | Volumen Estimado | Índices Recomendados | Performance |
|----------|------|------------------|---------------------|-------------|
| CRM → ASEGURADOS | 1:1 | 34K matches | NIF_ALTER, NUM_IDENTIFICACION | Alta |
| CRM → THUNICA | 1:N | ~50K matches | PLACA | Media |
| AUTOS → ASEGURADOS | N:1 | 216K matches | NUMID, NIF_ALTER | Alta |
| AUTOS → CLIENTES | N:1 | 216K matches | NUMID, NIF_ALTER | Alta |
| AUTOS → THUNICA | 1:N | ~500K matches | PLACA | Baja |
| THUNICA → CLIENTES | N:1 | 1.1M matches | TOMADOR | Media |
| THUNICA → ASEGURADOS | N:1 | 1.1M matches | TOMADOR, ASEGURADO | Media |
| CLIENTES ↔ ASEGURADOS | N:M | ~1M matches | NIF_ALTER | Baja |

### Tipos de Datos y Compatibilidad

⚠️ **Inconsistencias detectadas:**

| Campo | Tabla 1 | Tipo 1 | Tabla 2 | Tipo 2 | Acción Requerida |
|-------|---------|--------|---------|--------|------------------|
| NIF_ALTER | CLIENTES | object | ASEGURADOS | object | ✅ Compatible - Usar CAST si necesario |
| PLACA | CRM_HUBSPOT | string | THUNICA | string | ✅ Compatible |
| TOMADOR | CLIENTES | int | THUNICA | decimal | ⚠️ CAST a decimal en JOIN |
| NUMID | AUTOS_122025 | string | ASEGURADOS | object | ⚠️ Normalizar antes de JOIN |

**Ejemplo de normalización:**
```sql
-- Normalización para JOINS seguros
SELECT
    a.*,
    s.*
FROM autos_122025 a
INNER JOIN asegurados s
    ON CAST(a.NUMID AS VARCHAR) = CAST(s.NIF_ALTER AS VARCHAR)
```

---

## 🔍 Queries de Validación de Relaciones

### Validar Integridad: CRM → ASEGURADOS
```sql
-- Leads en CRM sin match en ASEGURADOS
SELECT
    COUNT(*) AS leads_sin_asegurado,
    COUNT(*) * 100.0 / (SELECT COUNT(*) FROM crm_hubspot) AS porcentaje
FROM crm_hubspot h
LEFT JOIN asegurados a ON h.NUM_IDENTIFICACION = a.NIF_ALTER
WHERE a.ASEGURADO IS NULL;
```

### Validar Integridad: AUTOS_122025 → CLIENTES
```sql
-- Pólizas sin tomador en CLIENTES
SELECT
    COUNT(*) AS polizas_sin_tomador,
    COUNT(*) * 100.0 / (SELECT COUNT(*) FROM autos_122025) AS porcentaje
FROM autos_122025 a
LEFT JOIN clientes c ON a.NUMID = c.NIF_ALTER
WHERE c.TOMADOR IS NULL;
```

### Validar Duplicados en Relaciones
```sql
-- Identificar duplicados en relación PLACA
SELECT
    PLACA,
    COUNT(*) AS cantidad_polizas
FROM thunica_autos_col
WHERE FECHA = '31/01/2026'
GROUP BY PLACA
HAVING COUNT(*) > 1
ORDER BY cantidad_polizas DESC;
```

---

## 📊 Resumen Ejecutivo

| Tabla | Registros | Rol en Modelo | Relaciones | Campos Clave |
|-------|-----------|---------------|------------|--------------|
| **crm_hubspot** | 34,333 | Fuente (Pipeline) | 2 salientes | PLACA, NUM_IDENTIFICACION |
| **autos_122025** | 216,164 | Operacional (Corte mensual) | 3 salientes | ID, PLACA, NUMID |
| **thunica_autos_col** | 1,115,988 | Histórica (Central) | 2 salientes, 3 entrantes | POLIZA, APLICA, PLACA, TOMADOR |
| **clientes** | 1,281,069 | Maestra (Tomadores) | 3 entrantes | TOMADOR, NIF_ALTER |
| **asegurados** | 4,864,328 | Maestra (Asegurados) | 4 entrantes | ASEGURADO, NIF_ALTER |
| **andemos_vvn** | 12 | Contexto (Mercado) | 0 (independiente) | MES |

**Total de relaciones activas:** 8 relaciones directas

---

*Documento generado: 2026-02-04*
*Versión: 1.0*
