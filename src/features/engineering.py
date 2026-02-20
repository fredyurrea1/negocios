"""
Funciones para creación de features.
"""

import pandas as pd
import numpy as np
from typing import List, Optional, Dict


def create_time_features(df: pd.DataFrame,
                        date_column: str,
                        prefix: str = '') -> pd.DataFrame:
    """
    Crea features temporales a partir de una columna de fecha.

    Parameters
    ----------
    df : pd.DataFrame
        DataFrame con columna de fecha
    date_column : str
        Nombre de la columna de fecha
    prefix : str, optional
        Prefijo para los nombres de las nuevas columnas, by default ''

    Returns
    -------
    pd.DataFrame
        DataFrame con features temporales agregados

    Examples
    --------
    >>> df_with_features = create_time_features(df, 'FECHA_CREACION', prefix='creacion_')
    """
    df_features = df.copy()

    if date_column not in df_features.columns:
        raise ValueError(f"Columna {date_column} no existe en el DataFrame")

    # Asegurar que es datetime
    df_features[date_column] = pd.to_datetime(df_features[date_column], errors='coerce')

    # Crear features
    df_features[f'{prefix}year'] = df_features[date_column].dt.year
    df_features[f'{prefix}month'] = df_features[date_column].dt.month
    df_features[f'{prefix}day'] = df_features[date_column].dt.day
    df_features[f'{prefix}dayofweek'] = df_features[date_column].dt.dayofweek
    df_features[f'{prefix}quarter'] = df_features[date_column].dt.quarter
    df_features[f'{prefix}is_weekend'] = df_features[date_column].dt.dayofweek.isin([5, 6]).astype(int)
    df_features[f'{prefix}is_month_start'] = df_features[date_column].dt.is_month_start.astype(int)
    df_features[f'{prefix}is_month_end'] = df_features[date_column].dt.is_month_end.astype(int)

    return df_features


def create_aggregated_features(df: pd.DataFrame,
                               group_by_cols: List[str],
                               agg_cols: Dict[str, List[str]]) -> pd.DataFrame:
    """
    Crea features agregados agrupando por columnas específicas.

    Parameters
    ----------
    df : pd.DataFrame
        DataFrame fuente
    group_by_cols : List[str]
        Columnas por las que agrupar
    agg_cols : Dict[str, List[str]]
        Diccionario con columna: [lista de agregaciones]
        Agregaciones: 'mean', 'sum', 'count', 'min', 'max', 'std', 'median'

    Returns
    -------
    pd.DataFrame
        DataFrame con features agregados

    Examples
    --------
    >>> df_agg = create_aggregated_features(
    ...     df,
    ...     group_by_cols=['INTERMEDIARIO'],
    ...     agg_cols={'VALOR': ['mean', 'sum', 'count']}
    ... )
    """
    agg_dict = {}

    for col, agg_funcs in agg_cols.items():
        if col in df.columns:
            for func in agg_funcs:
                agg_dict[f'{col}_{func}'] = (col, func)

    if not agg_dict:
        raise ValueError("No se encontraron columnas válidas para agregar")

    df_agg = df.groupby(group_by_cols).agg(**agg_dict).reset_index()

    return df_agg


def create_features(df: pd.DataFrame,
                   feature_config: Optional[Dict] = None) -> pd.DataFrame:
    """
    Función principal para crear múltiples features.

    Parameters
    ----------
    df : pd.DataFrame
        DataFrame fuente
    feature_config : Optional[Dict], optional
        Configuración de features a crear, by default None

    Returns
    -------
    pd.DataFrame
        DataFrame con features creados

    Examples
    --------
    >>> config = {
    ...     'time_features': {'date_column': 'FECHA_CREACION', 'prefix': 'creacion_'},
    ...     'custom_features': True
    ... }
    >>> df_features = create_features(df, config)
    """
    df_features = df.copy()

    if feature_config is None:
        return df_features

    # Crear features temporales si están configurados
    if 'time_features' in feature_config:
        time_config = feature_config['time_features']
        df_features = create_time_features(
            df_features,
            time_config.get('date_column'),
            time_config.get('prefix', '')
        )

    return df_features
