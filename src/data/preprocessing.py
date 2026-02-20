"""
Funciones para limpieza y transformación de datos.

Este módulo proporciona herramientas para:
- Limpieza básica (duplicados, valores faltantes)
- Transformación de tipos de datos
- Optimización de memoria
- Estandarización de textos e identificadores
- Pre-procesamiento integral para archivos grandes
"""

import pandas as pd
import numpy as np
from typing import List, Optional, Dict, Tuple
import warnings


def clean_data(df: pd.DataFrame,
               drop_duplicates: bool = False,
               handle_missing: Optional[str] = None) -> pd.DataFrame:
    """
    Limpia un DataFrame aplicando operaciones básicas.

    Parameters
    ----------
    df : pd.DataFrame
        DataFrame a limpiar
    drop_duplicates : bool, optional
        Si True, elimina filas duplicadas, by default False
    handle_missing : Optional[str], optional
        Estrategia para valores faltantes: 'drop', 'fill_mean', 'fill_median',
        'fill_mode', None, by default None

    Returns
    -------
    pd.DataFrame
        DataFrame limpio

    Examples
    --------
    >>> df_clean = clean_data(df, drop_duplicates=True, handle_missing='drop')
    """
    df_clean = df.copy()

    if drop_duplicates:
        initial_rows = len(df_clean)
        df_clean = df_clean.drop_duplicates()
        print(f"Duplicados eliminados: {initial_rows - len(df_clean)}")

    if handle_missing:
        if handle_missing == 'drop':
            df_clean = df_clean.dropna()
        elif handle_missing == 'fill_mean':
            numeric_cols = df_clean.select_dtypes(include=[np.number]).columns
            df_clean[numeric_cols] = df_clean[numeric_cols].fillna(df_clean[numeric_cols].mean())
        elif handle_missing == 'fill_median':
            numeric_cols = df_clean.select_dtypes(include=[np.number]).columns
            df_clean[numeric_cols] = df_clean[numeric_cols].fillna(df_clean[numeric_cols].median())
        elif handle_missing == 'fill_mode':
            for col in df_clean.columns:
                if df_clean[col].isnull().any():
                    df_clean[col].fillna(df_clean[col].mode()[0], inplace=True)

    return df_clean


def transform_data(df: pd.DataFrame,
                   date_columns: Optional[List[str]] = None,
                   categorical_columns: Optional[List[str]] = None) -> pd.DataFrame:
    """
    Transforma tipos de datos en el DataFrame.

    Parameters
    ----------
    df : pd.DataFrame
        DataFrame a transformar
    date_columns : Optional[List[str]], optional
        Lista de columnas a convertir a datetime, by default None
    categorical_columns : Optional[List[str]], optional
        Lista de columnas a convertir a category, by default None

    Returns
    -------
    pd.DataFrame
        DataFrame transformado

    Examples
    --------
    >>> df_transformed = transform_data(
    ...     df,
    ...     date_columns=['FECHA_CREACION', 'FECHA_COTIZACION'],
    ...     categorical_columns=['ETAPA_NEGOCIO', 'MARCA']
    ... )
    """
    df_transformed = df.copy()

    # Convertir columnas de fecha
    if date_columns:
        for col in date_columns:
            if col in df_transformed.columns:
                try:
                    df_transformed[col] = pd.to_datetime(df_transformed[col], errors='coerce')
                    print(f"[OK] Columna {col} convertida a datetime")
                except Exception as e:
                    print(f"[ERROR] Error convirtiendo {col} a datetime: {e}")

    # Convertir columnas categóricas
    if categorical_columns:
        for col in categorical_columns:
            if col in df_transformed.columns:
                try:
                    df_transformed[col] = df_transformed[col].astype('category')
                    print(f"[OK] Columna {col} convertida a category")
                except Exception as e:
                    print(f"[ERROR] Error convirtiendo {col} a category: {e}")

    return df_transformed


def normalize_identifiers(df: pd.DataFrame,
                         id_columns: List[str]) -> pd.DataFrame:
    """
    Normaliza columnas de identificadores (cédulas, NITs, etc.).

    Limpia espacios, convierte a mayúsculas y estandariza formato.

    Parameters
    ----------
    df : pd.DataFrame
        DataFrame con columnas de identificadores
    id_columns : List[str]
        Lista de columnas que contienen identificadores

    Returns
    -------
    pd.DataFrame
        DataFrame con identificadores normalizados

    Examples
    --------
    >>> df_normalized = normalize_identifiers(
    ...     df,
    ...     id_columns=['NUM_IDENTIFICACION', 'NUMID', 'NIF_ALTER']
    ... )
    """
    df_normalized = df.copy()

    for col in id_columns:
        if col in df_normalized.columns:
            # Convertir a string y limpiar
            df_normalized[col] = (
                df_normalized[col]
                .astype(str)
                .str.strip()
                .str.upper()
                .str.replace(r'\s+', '', regex=True)
                .replace('NAN', np.nan)
            )
            print(f"[OK] Columna {col} normalizada")

    return df_normalized


def optimize_memory(df: pd.DataFrame, verbose: bool = True) -> pd.DataFrame:
    """
    Optimiza el uso de memoria de un DataFrame reduciendo tipos de datos.

    Estrategias:
    - int64 → int8/int16/int32 según rango de valores
    - float64 → float32 si es posible
    - object → category para columnas con baja cardinalidad

    Parameters
    ----------
    df : pd.DataFrame
        DataFrame a optimizar
    verbose : bool, optional
        Si True, imprime reducción de memoria, by default True

    Returns
    -------
    pd.DataFrame
        DataFrame optimizado

    Examples
    --------
    >>> df_optimized = optimize_memory(df)
    >>> # Memoria reducida de 500 MB a 150 MB (70% reducción)
    """
    start_mem = df.memory_usage(deep=True).sum() / 1024**2  # MB

    df_optimized = df.copy()

    # Optimizar columnas numéricas
    for col in df_optimized.columns:
        col_type = df_optimized[col].dtype

        # Optimizar enteros
        if col_type == 'int64':
            c_min = df_optimized[col].min()
            c_max = df_optimized[col].max()

            if c_min > np.iinfo(np.int8).min and c_max < np.iinfo(np.int8).max:
                df_optimized[col] = df_optimized[col].astype(np.int8)
            elif c_min > np.iinfo(np.int16).min and c_max < np.iinfo(np.int16).max:
                df_optimized[col] = df_optimized[col].astype(np.int16)
            elif c_min > np.iinfo(np.int32).min and c_max < np.iinfo(np.int32).max:
                df_optimized[col] = df_optimized[col].astype(np.int32)

        # Optimizar floats
        elif col_type == 'float64':
            df_optimized[col] = df_optimized[col].astype(np.float32)

        # Convertir object a category si tiene baja cardinalidad
        elif col_type == 'object':
            num_unique = df_optimized[col].nunique()
            num_total = len(df_optimized[col])

            # Si tiene menos del 50% de valores únicos, convertir a category
            if num_unique / num_total < 0.5:
                df_optimized[col] = df_optimized[col].astype('category')

    end_mem = df_optimized.memory_usage(deep=True).sum() / 1024**2  # MB
    reduction = 100 * (start_mem - end_mem) / start_mem

    if verbose:
        print(f"[OK] Memoria reducida: {start_mem:.2f} MB -> {end_mem:.2f} MB "
              f"({reduction:.1f}% reducción)")

    return df_optimized


def select_columns(df: pd.DataFrame,
                  columns_to_keep: Optional[List[str]] = None,
                  columns_to_drop: Optional[List[str]] = None) -> pd.DataFrame:
    """
    Selecciona o elimina columnas de un DataFrame.

    Parameters
    ----------
    df : pd.DataFrame
        DataFrame original
    columns_to_keep : Optional[List[str]], optional
        Lista de columnas a mantener (si se especifica, se eliminan las demás)
    columns_to_drop : Optional[List[str]], optional
        Lista de columnas a eliminar

    Returns
    -------
    pd.DataFrame
        DataFrame con columnas seleccionadas

    Examples
    --------
    >>> # Mantener solo columnas específicas
    >>> df_filtered = select_columns(df, columns_to_keep=['ID', 'NOMBRE', 'EDAD'])
    >>>
    >>> # Eliminar columnas innecesarias
    >>> df_filtered = select_columns(df, columns_to_drop=['COL_TEMP_1', 'COL_TEMP_2'])
    """
    df_filtered = df.copy()

    if columns_to_keep is not None:
        # Verificar que las columnas existan
        missing_cols = [col for col in columns_to_keep if col not in df.columns]
        if missing_cols:
            warnings.warn(f"Columnas no encontradas: {missing_cols}")

        # Mantener solo las columnas especificadas que existan
        existing_cols = [col for col in columns_to_keep if col in df.columns]
        df_filtered = df_filtered[existing_cols]
        print(f"[OK] Columnas seleccionadas: {len(existing_cols)} de {len(df.columns)}")

    elif columns_to_drop is not None:
        # Eliminar columnas especificadas
        existing_drop = [col for col in columns_to_drop if col in df.columns]
        df_filtered = df_filtered.drop(columns=existing_drop)
        print(f"[OK] Columnas eliminadas: {len(existing_drop)}")

    return df_filtered


def standardize_text_columns(df: pd.DataFrame,
                            text_columns: Optional[List[str]] = None,
                            operation: str = 'upper') -> pd.DataFrame:
    """
    Estandariza columnas de texto (mayúsculas, minúsculas, título).

    Parameters
    ----------
    df : pd.DataFrame
        DataFrame con columnas de texto
    text_columns : Optional[List[str]], optional
        Lista de columnas a estandarizar. Si None, aplica a todas las columnas object
    operation : str, optional
        Operación: 'upper', 'lower', 'title', 'strip', by default 'upper'

    Returns
    -------
    pd.DataFrame
        DataFrame con texto estandarizado

    Examples
    --------
    >>> df_clean = standardize_text_columns(
    ...     df,
    ...     text_columns=['NOMBRE', 'MARCA', 'MODELO'],
    ...     operation='upper'
    ... )
    """
    df_clean = df.copy()

    # Si no se especifican columnas, usar todas las object
    if text_columns is None:
        text_columns = df_clean.select_dtypes(include=['object']).columns.tolist()

    for col in text_columns:
        if col in df_clean.columns:
            try:
                if operation == 'upper':
                    df_clean[col] = df_clean[col].str.upper()
                elif operation == 'lower':
                    df_clean[col] = df_clean[col].str.lower()
                elif operation == 'title':
                    df_clean[col] = df_clean[col].str.title()
                elif operation == 'strip':
                    df_clean[col] = df_clean[col].str.strip()

                print(f"[OK] Columna {col} estandarizada ({operation})")
            except Exception as e:
                print(f"[ERROR] Error estandarizando {col}: {e}")

    return df_clean


def preprocess_dataframe(df: pd.DataFrame,
                        config: Optional[Dict] = None) -> Tuple[pd.DataFrame, Dict]:
    """
    Pre-procesamiento integral de un DataFrame.

    Aplica todas las transformaciones en el orden correcto:
    1. Selección de columnas
    2. Limpieza de duplicados
    3. Transformación de tipos de datos
    4. Estandarización de textos
    5. Normalización de identificadores
    6. Optimización de memoria

    Parameters
    ----------
    df : pd.DataFrame
        DataFrame original
    config : Optional[Dict], optional
        Diccionario con configuración de pre-procesamiento:
        {
            'columns_to_keep': [...],  # Opcional
            'columns_to_drop': [...],  # Opcional
            'drop_duplicates': True/False,
            'date_columns': [...],
            'categorical_columns': [...],
            'text_columns': [...],
            'id_columns': [...],
            'optimize_memory': True/False
        }

    Returns
    -------
    Tuple[pd.DataFrame, Dict]
        DataFrame procesado y diccionario con estadísticas del proceso

    Examples
    --------
    >>> config = {
    ...     'columns_to_drop': ['COL_TEMP'],
    ...     'drop_duplicates': True,
    ...     'date_columns': ['FECHA_CREACION'],
    ...     'categorical_columns': ['ETAPA'],
    ...     'optimize_memory': True
    ... }
    >>> df_processed, stats = preprocess_dataframe(df, config)
    >>> print(f"Filas procesadas: {stats['final_rows']}")
    """
    if config is None:
        config = {}

    stats = {
        'initial_rows': len(df),
        'initial_cols': len(df.columns),
        'initial_memory_mb': df.memory_usage(deep=True).sum() / 1024**2
    }

    df_processed = df.copy()

    print("="*60)
    print("INICIANDO PRE-PROCESAMIENTO")
    print("="*60)
    print(f"Filas iniciales: {stats['initial_rows']:,}")
    print(f"Columnas iniciales: {stats['initial_cols']:,}")
    print(f"Memoria inicial: {stats['initial_memory_mb']:.2f} MB\n")

    # 1. Selección de columnas
    if 'columns_to_keep' in config or 'columns_to_drop' in config:
        print("[1/6] Seleccionando columnas...")
        df_processed = select_columns(
            df_processed,
            columns_to_keep=config.get('columns_to_keep'),
            columns_to_drop=config.get('columns_to_drop')
        )
        print()

    # 2. Limpieza de duplicados
    if config.get('drop_duplicates', False):
        print("[2/6] Eliminando duplicados...")
        df_processed = clean_data(df_processed, drop_duplicates=True)
        print()

    # 3. Transformación de tipos de datos
    if 'date_columns' in config or 'categorical_columns' in config:
        print("[3/6] Transformando tipos de datos...")
        df_processed = transform_data(
            df_processed,
            date_columns=config.get('date_columns'),
            categorical_columns=config.get('categorical_columns')
        )
        print()

    # 4. Estandarización de textos
    if 'text_columns' in config:
        print("[4/6] Estandarizando textos...")
        df_processed = standardize_text_columns(
            df_processed,
            text_columns=config.get('text_columns'),
            operation=config.get('text_operation', 'upper')
        )
        print()

    # 5. Normalización de identificadores
    if 'id_columns' in config:
        print("[5/6] Normalizando identificadores...")
        df_processed = normalize_identifiers(
            df_processed,
            id_columns=config.get('id_columns')
        )
        print()

    # 6. Optimización de memoria
    if config.get('optimize_memory', True):
        print("[6/6] Optimizando memoria...")
        df_processed = optimize_memory(df_processed, verbose=True)
        print()

    # Estadísticas finales
    stats['final_rows'] = len(df_processed)
    stats['final_cols'] = len(df_processed.columns)
    stats['final_memory_mb'] = df_processed.memory_usage(deep=True).sum() / 1024**2
    stats['memory_reduction_pct'] = 100 * (
        stats['initial_memory_mb'] - stats['final_memory_mb']
    ) / stats['initial_memory_mb']
    stats['rows_removed'] = stats['initial_rows'] - stats['final_rows']
    stats['cols_removed'] = stats['initial_cols'] - stats['final_cols']

    print("="*60)
    print("PRE-PROCESAMIENTO COMPLETADO")
    print("="*60)
    print(f"Filas finales: {stats['final_rows']:,} ({stats['rows_removed']:,} eliminadas)")
    print(f"Columnas finales: {stats['final_cols']:,} ({stats['cols_removed']:,} eliminadas)")
    print(f"Memoria final: {stats['final_memory_mb']:.2f} MB "
          f"({stats['memory_reduction_pct']:.1f}% reducción)")

    return df_processed, stats
