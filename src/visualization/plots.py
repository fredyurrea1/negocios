"""
Funciones de visualización de datos.
"""

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
from typing import Optional, List, Tuple


def plot_distribution(df: pd.DataFrame,
                     column: str,
                     bins: int = 30,
                     figsize: Tuple[int, int] = (10, 6),
                     color: str = 'skyblue') -> None:
    """
    Visualiza la distribución de una variable numérica.

    Parameters
    ----------
    df : pd.DataFrame
        DataFrame con los datos
    column : str
        Nombre de la columna a visualizar
    bins : int, optional
        Número de bins para el histograma, by default 30
    figsize : Tuple[int, int], optional
        Tamaño de la figura, by default (10, 6)
    color : str, optional
        Color del gráfico, by default 'skyblue'

    Examples
    --------
    >>> plot_distribution(df, 'Edad', bins=20)
    """
    if column not in df.columns:
        raise ValueError(f"Columna {column} no existe en el DataFrame")

    fig, axes = plt.subplots(1, 2, figsize=figsize)

    # Histograma
    axes[0].hist(df[column].dropna(), bins=bins, color=color, edgecolor='black', alpha=0.7)
    axes[0].set_xlabel(column)
    axes[0].set_ylabel('Frecuencia')
    axes[0].set_title(f'Distribución de {column}')
    axes[0].grid(axis='y', alpha=0.3)

    # Boxplot
    axes[1].boxplot(df[column].dropna(), vert=True, patch_artist=True,
                    boxprops=dict(facecolor=color, alpha=0.7))
    axes[1].set_ylabel(column)
    axes[1].set_title(f'Boxplot de {column}')
    axes[1].grid(axis='y', alpha=0.3)

    plt.tight_layout()
    plt.show()


def plot_categorical_counts(df: pd.DataFrame,
                           column: str,
                           top_n: Optional[int] = None,
                           figsize: Tuple[int, int] = (12, 6),
                           color: str = 'steelblue') -> None:
    """
    Visualiza el conteo de categorías de una variable.

    Parameters
    ----------
    df : pd.DataFrame
        DataFrame con los datos
    column : str
        Nombre de la columna categórica
    top_n : Optional[int], optional
        Número de categorías top a mostrar, by default None (todas)
    figsize : Tuple[int, int], optional
        Tamaño de la figura, by default (12, 6)
    color : str, optional
        Color de las barras, by default 'steelblue'

    Examples
    --------
    >>> plot_categorical_counts(df, 'ETAPA_NEGOCIO', top_n=10)
    """
    if column not in df.columns:
        raise ValueError(f"Columna {column} no existe en el DataFrame")

    counts = df[column].value_counts()

    if top_n is not None:
        counts = counts.head(top_n)
        title_suffix = f' (Top {top_n})'
    else:
        title_suffix = ''

    fig, ax = plt.subplots(figsize=figsize)
    counts.plot(kind='barh', ax=ax, color=color, edgecolor='black')
    ax.set_xlabel('Cantidad')
    ax.set_ylabel(column)
    ax.set_title(f'Distribución de {column}{title_suffix}')
    ax.grid(axis='x', alpha=0.3)

    # Agregar valores en las barras
    for i, v in enumerate(counts.values):
        ax.text(v, i, f' {v:,}', va='center')

    plt.tight_layout()
    plt.show()


def plot_correlation_matrix(df: pd.DataFrame,
                           columns: Optional[List[str]] = None,
                           figsize: Tuple[int, int] = (12, 10),
                           cmap: str = 'coolwarm') -> None:
    """
    Visualiza la matriz de correlación de variables numéricas.

    Parameters
    ----------
    df : pd.DataFrame
        DataFrame con los datos
    columns : Optional[List[str]], optional
        Lista de columnas a incluir, by default None (todas numéricas)
    figsize : Tuple[int, int], optional
        Tamaño de la figura, by default (12, 10)
    cmap : str, optional
        Mapa de colores, by default 'coolwarm'

    Examples
    --------
    >>> plot_correlation_matrix(df, columns=['Edad', 'VALOR', 'Antigüedad'])
    """
    if columns is None:
        numeric_df = df.select_dtypes(include=[np.number])
    else:
        numeric_df = df[columns]

    correlation = numeric_df.corr()

    fig, ax = plt.subplots(figsize=figsize)
    sns.heatmap(correlation, annot=True, fmt='.2f', cmap=cmap,
                center=0, square=True, linewidths=1, ax=ax,
                cbar_kws={"shrink": 0.8})
    ax.set_title('Matriz de Correlación', fontsize=16, pad=20)

    plt.tight_layout()
    plt.show()


def plot_time_series(df: pd.DataFrame,
                    date_column: str,
                    value_column: str,
                    agg_func: str = 'sum',
                    figsize: Tuple[int, int] = (14, 6),
                    color: str = 'steelblue') -> None:
    """
    Visualiza una serie de tiempo.

    Parameters
    ----------
    df : pd.DataFrame
        DataFrame con los datos
    date_column : str
        Nombre de la columna de fecha
    value_column : str
        Nombre de la columna con valores
    agg_func : str, optional
        Función de agregación ('sum', 'mean', 'count'), by default 'sum'
    figsize : Tuple[int, int], optional
        Tamaño de la figura, by default (14, 6)
    color : str, optional
        Color de la línea, by default 'steelblue'

    Examples
    --------
    >>> plot_time_series(df, 'FECHA_CREACION', 'VALOR', agg_func='sum')
    """
    if date_column not in df.columns or value_column not in df.columns:
        raise ValueError("Las columnas especificadas no existen en el DataFrame")

    df_plot = df.copy()
    df_plot[date_column] = pd.to_datetime(df_plot[date_column])

    # Agregar por fecha
    if agg_func == 'sum':
        ts_data = df_plot.groupby(date_column)[value_column].sum()
    elif agg_func == 'mean':
        ts_data = df_plot.groupby(date_column)[value_column].mean()
    elif agg_func == 'count':
        ts_data = df_plot.groupby(date_column)[value_column].count()
    else:
        raise ValueError(f"Función de agregación no soportada: {agg_func}")

    fig, ax = plt.subplots(figsize=figsize)
    ts_data.plot(ax=ax, color=color, linewidth=2)
    ax.set_xlabel('Fecha')
    ax.set_ylabel(f'{value_column} ({agg_func})')
    ax.set_title(f'Serie de Tiempo: {value_column} por {date_column}')
    ax.grid(alpha=0.3)

    plt.tight_layout()
    plt.show()
