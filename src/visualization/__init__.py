"""
Módulo de visualización de datos.
"""

from .plots import (
    plot_distribution,
    plot_correlation_matrix,
    plot_time_series,
    plot_categorical_counts
)

__all__ = [
    'plot_distribution',
    'plot_correlation_matrix',
    'plot_time_series',
    'plot_categorical_counts'
]
