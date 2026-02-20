"""
Funciones auxiliares y utilidades generales.
"""

import pandas as pd
import numpy as np
from typing import Optional


def get_memory_usage(df: pd.DataFrame, deep: bool = True) -> str:
    """
    Obtiene el uso de memoria de un DataFrame.

    Parameters
    ----------
    df : pd.DataFrame
        DataFrame a analizar
    deep : bool, optional
        Si True, calcula memoria profunda, by default True

    Returns
    -------
    str
        String con el uso de memoria formateado

    Examples
    --------
    >>> memory = get_memory_usage(df)
    >>> print(memory)
    """
    memory_bytes = df.memory_usage(deep=deep).sum()

    if memory_bytes < 1024:
        return f"{memory_bytes} bytes"
    elif memory_bytes < 1024**2:
        return f"{memory_bytes / 1024:.2f} KB"
    elif memory_bytes < 1024**3:
        return f"{memory_bytes / 1024**2:.2f} MB"
    else:
        return f"{memory_bytes / 1024**3:.2f} GB"


def reduce_memory_usage(df: pd.DataFrame, verbose: bool = True) -> pd.DataFrame:
    """
    Reduce el uso de memoria de un DataFrame optimizando tipos de datos.

    Parameters
    ----------
    df : pd.DataFrame
        DataFrame a optimizar
    verbose : bool, optional
        Si True, imprime información sobre la reducción, by default True

    Returns
    -------
    pd.DataFrame
        DataFrame optimizado

    Examples
    --------
    >>> df_optimized = reduce_memory_usage(df)
    """
    start_mem = df.memory_usage(deep=True).sum() / 1024**2

    for col in df.columns:
        col_type = df[col].dtype

        if col_type != object:
            c_min = df[col].min()
            c_max = df[col].max()

            if str(col_type)[:3] == 'int':
                if c_min > np.iinfo(np.int8).min and c_max < np.iinfo(np.int8).max:
                    df[col] = df[col].astype(np.int8)
                elif c_min > np.iinfo(np.int16).min and c_max < np.iinfo(np.int16).max:
                    df[col] = df[col].astype(np.int16)
                elif c_min > np.iinfo(np.int32).min and c_max < np.iinfo(np.int32).max:
                    df[col] = df[col].astype(np.int32)
                elif c_min > np.iinfo(np.int64).min and c_max < np.iinfo(np.int64).max:
                    df[col] = df[col].astype(np.int64)
            else:
                if c_min > np.finfo(np.float32).min and c_max < np.finfo(np.float32).max:
                    df[col] = df[col].astype(np.float32)
                else:
                    df[col] = df[col].astype(np.float64)

    end_mem = df.memory_usage(deep=True).sum() / 1024**2

    if verbose:
        print(f'Memoria inicial: {start_mem:.2f} MB')
        print(f'Memoria final: {end_mem:.2f} MB')
        print(f'Reducción: {100 * (start_mem - end_mem) / start_mem:.1f}%')

    return df


def print_dataframe_info(df: pd.DataFrame,
                        name: str = "DataFrame",
                        show_nulls: bool = True,
                        show_memory: bool = True) -> None:
    """
    Imprime información resumida de un DataFrame.

    Parameters
    ----------
    df : pd.DataFrame
        DataFrame a analizar
    name : str, optional
        Nombre del DataFrame, by default "DataFrame"
    show_nulls : bool, optional
        Si True, muestra porcentaje de nulos, by default True
    show_memory : bool, optional
        Si True, muestra uso de memoria, by default True

    Examples
    --------
    >>> print_dataframe_info(df, name="CRM HubSpot")
    """
    print("\n" + "="*60)
    print(f"INFORMACIÓN DE: {name}")
    print("="*60)
    print(f"\nShape: {df.shape[0]:,} filas x {df.shape[1]} columnas")

    if show_memory:
        memory = get_memory_usage(df)
        print(f"Memoria: {memory}")

    if show_nulls:
        print("\n--- Valores Nulos ---")
        null_counts = df.isnull().sum()
        null_pct = (null_counts / len(df) * 100).round(2)
        null_df = pd.DataFrame({
            'Nulos': null_counts,
            'Porcentaje': null_pct
        })
        null_df = null_df[null_df['Nulos'] > 0].sort_values('Nulos', ascending=False)

        if len(null_df) > 0:
            print(null_df.head(10))
        else:
            print("✓ No hay valores nulos")

    print("\n--- Tipos de Datos ---")
    print(df.dtypes.value_counts())
    print("\n" + "="*60)
