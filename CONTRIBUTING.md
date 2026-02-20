# Guía de Contribución

Esta guía describe cómo contribuir al proyecto **nuevos-negocios-canal-directo**.

## 📋 Flujo de Trabajo con Git

### 1. Crear una rama para tu trabajo

```bash
# Actualizar main
git checkout main
git pull origin main

# Crear una nueva rama
git checkout -b nombre-descriptivo-rama
```

Convenciones para nombres de ramas:
- `feature/nombre-funcionalidad` - Para nuevas funcionalidades
- `eda-motor`, `eda-hogar` - Para análisis exploratorio
- `fix/descripcion-bug` - Para corrección de errores
- `docs/descripcion` - Para documentación

### 2. Hacer commits

```bash
# Agregar cambios
git add archivo1 archivo2

# Hacer commit con mensaje descriptivo
git commit -m "Descripción clara del cambio"
```

Convenciones para mensajes de commit:
- Usar verbos en imperativo: "Agrega", "Corrige", "Actualiza"
- Primera línea: resumen en 50 caracteres o menos
- Línea en blanco seguida de descripción detallada si es necesario

Ejemplos:
```
Agrega función de carga de datos del motor

- Implementa load_motor_data() en src/data/loader.py
- Incluye manejo de errores para archivos faltantes
- Agrega logs informativos del proceso de carga
```

### 3. Subir cambios al repositorio

```bash
# Primera vez
git push -u origin nombre-rama

# Subsecuentes
git push
```

### 4. Crear Pull Request

1. Ir a GitHub y crear un Pull Request (PR)
2. Describir los cambios realizados
3. Asignar reviewers del equipo
4. Esperar revisión y aprobación

## 🐍 Estándares de Código Python

### Estilo de código

- Seguir [PEP 8](https://pep8.org/)
- Usar `black` para formateo automático
- Líneas de máximo 100 caracteres
- 4 espacios para indentación (no tabs)

### Documentación

Todas las funciones deben tener docstrings siguiendo formato NumPy:

```python
def mi_funcion(param1: str, param2: int) -> pd.DataFrame:
    """
    Breve descripción de la función.

    Descripción más detallada si es necesario.

    Parameters
    ----------
    param1 : str
        Descripción del parámetro
    param2 : int
        Descripción del parámetro

    Returns
    -------
    pd.DataFrame
        Descripción del retorno

    Examples
    --------
    >>> resultado = mi_funcion("ejemplo", 42)
    >>> print(resultado)
    """
    # Implementación
    pass
```

### Nombres de variables

- Variables y funciones: `snake_case`
- Clases: `PascalCase`
- Constantes: `UPPER_CASE`
- Variables privadas: `_prefijo_underscore`

## 📓 Notebooks

### Estructura recomendada

```python
# 1. Título y descripción
"""
# Análisis Exploratorio - Motor Autos
Descripción del análisis
Autor: Nombre
Fecha: YYYY-MM-DD
"""

# 2. Imports
import pandas as pd
import numpy as np
from src.data import load_motor_data
from src.visualization import plot_distribution

# 3. Configuración
%load_ext autoreload
%autoreload 2

# 4. Carga de datos
data = load_motor_data()

# 5. Análisis (secciones con Markdown)

# 6. Conclusiones
```

### Buenas prácticas

- Limpiar outputs antes de hacer commit (excepto gráficos importantes)
- Usar celdas de Markdown para documentar el análisis
- Mantener notebooks < 100 celdas (dividir si es necesario)
- Exportar funciones reutilizables a `src/`

## 🧪 Testing

Agregar tests para funciones nuevas:

```python
# tests/test_loader.py
import pytest
from src.data import load_data

def test_load_data_csv():
    df = load_data('tests/fixtures/test_data.csv')
    assert len(df) > 0
    assert 'columna_esperada' in df.columns
```

Ejecutar tests:
```bash
pytest tests/
```

## 📦 Gestión de Dependencias

### Agregar nuevas librerías

1. Instalar localmente:
```bash
pip install nombre-libreria
```

2. Agregar a `requirements.txt` con versión:
```bash
pip freeze | grep nombre-libreria >> requirements.txt
```

3. Documentar para qué se usa la librería

### Actualizar dependencias del equipo

```bash
pip install -r requirements.txt
```

## 🔍 Code Review

### Como autor del PR

- Hacer self-review antes de solicitar revisión
- Responder a comentarios de manera constructiva
- Hacer commits adicionales para cambios solicitados

### Como reviewer

- Ser constructivo y específico en comentarios
- Aprobar solo si el código está listo para producción
- Verificar:
  - Código sigue estándares
  - Tiene documentación adecuada
  - No rompe funcionalidad existente

## ❓ ¿Dudas?

Contacta al líder del proyecto o abre un issue en GitHub.
