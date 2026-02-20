"""
Funciones para cargar datos de las diferentes fuentes del proyecto.

Este módulo proporciona funciones para:
- Cargar archivos en múltiples formatos (CSV, Excel, Parquet)
- Cargar datos procesados con fallback a datos crudos
- Cargar conjuntos completos de datasets por producto
"""

import pandas as pd
from pathlib import Path
from typing import Optional, Dict
import warnings


def load_dataset(dataset_name: str,
                product: str = "motor",
                use_processed: bool = True,
                fallback_to_raw: bool = True) -> pd.DataFrame:
    """
    Carga un dataset con preferencia por datos procesados.

    Estrategia:
    1. Intenta cargar la versión procesada (parquet optimizado)
    2. Si no existe y fallback_to_raw=True, carga el archivo crudo
    3. Si no existe, lanza un error

    Parameters
    ----------
    dataset_name : str
        Nombre del dataset (ej: 'crm_hubspot', 'autos_122025')
    product : str, optional
        Producto: 'motor' o 'hogar', by default 'motor'
    use_processed : bool, optional
        Si True, intenta cargar datos procesados, by default True
    fallback_to_raw : bool, optional
        Si True, carga datos crudos si no existen procesados, by default True

    Returns
    -------
    pd.DataFrame
        DataFrame con los datos

    Raises
    ------
    FileNotFoundError
        Si no se encuentra el dataset

    Examples
    --------
    >>> # Cargar datos procesados (rápido)
    >>> df = load_dataset('crm_hubspot')
    >>>
    >>> # Forzar carga de datos crudos
    >>> df = load_dataset('crm_hubspot', use_processed=False)
    """
    # Importar aquí para evitar dependencias circulares
    try:
        from src.utils.paths import (
            get_file_path,
            get_processed_file_path,
            get_path_manager
        )
    except ImportError:
        from utils.paths import (
            get_file_path,
            get_processed_file_path,
            get_path_manager
        )

    import yaml
    from pathlib import Path as PathLib

    # Obtener el nombre del archivo desde la configuración
    project_root = PathLib(__file__).parent.parent.parent
    config_path = project_root / "config" / "config_example.yaml"

    with open(config_path, 'r', encoding='utf-8') as f:
        config = yaml.safe_load(f)

    filename = config.get('data', {}).get(product, {}).get(dataset_name)
    if filename is None:
        raise ValueError(
            f"Dataset '{dataset_name}' no encontrado en la configuración "
            f"para el producto '{product}'"
        )

    # Intentar cargar datos procesados
    if use_processed:
        try:
            processed_path = get_processed_file_path(filename, product=product)
            if processed_path.exists():
                df = pd.read_parquet(processed_path)
                print(f"[OK] Datos procesados cargados: {dataset_name} "
                      f"({len(df):,} filas x {len(df.columns):,} columnas)")
                return df
            else:
                if not fallback_to_raw:
                    raise FileNotFoundError(
                        f"No se encontró el archivo procesado: {processed_path}\n"
                        f"Ejecuta: python scripts/preprocess_data.py --dataset {dataset_name}"
                    )
                else:
                    warnings.warn(
                        f"No se encontró archivo procesado para {dataset_name}. "
                        f"Cargando datos crudos...\n"
                        f"Sugerencia: Ejecuta 'python scripts/preprocess_data.py --dataset {dataset_name}' "
                        f"para mejorar el rendimiento."
                    )
        except Exception as e:
            if not fallback_to_raw:
                raise
            warnings.warn(f"Error cargando datos procesados: {e}. Intentando datos crudos...")

    # Cargar datos crudos (fallback)
    raw_path = get_file_path(filename, product=product)
    df = load_data(raw_path)
    print(f"[OK] Datos crudos cargados: {dataset_name} "
          f"({len(df):,} filas x {len(df.columns):,} columnas)")

    return df


def load_data(file_path: str, **kwargs) -> pd.DataFrame:
    """
    Carga un archivo de datos y retorna un DataFrame.

    Parameters
    ----------
    file_path : str
        Ruta al archivo de datos (soporta .csv, .xlsx, .parquet)
    **kwargs
        Argumentos adicionales para pandas read_* functions

    Returns
    -------
    pd.DataFrame
        DataFrame con los datos cargados

    Examples
    --------
    >>> df = load_data('data/motor/crm_hubspot.xlsx')
    >>> df = load_data('data/motor/thunica.csv', sep=';', encoding='utf-8')
    """
    file_path = Path(file_path)

    if not file_path.exists():
        raise FileNotFoundError(f"El archivo {file_path} no existe")

    # Detectar tipo de archivo y cargar apropiadamente
    if file_path.suffix == '.csv':
        return pd.read_csv(file_path, **kwargs)
    elif file_path.suffix in ['.xlsx', '.xls']:
        return pd.read_excel(file_path, **kwargs)
    elif file_path.suffix == '.parquet':
        return pd.read_parquet(file_path, **kwargs)
    else:
        raise ValueError(f"Formato de archivo no soportado: {file_path.suffix}")


def load_motor_data(data_dir: str = 'data/motor') -> Dict[str, pd.DataFrame]:
    """
    Carga todas las tablas del motor de autos.

    Parameters
    ----------
    data_dir : str, optional
        Directorio donde están los archivos del motor, by default 'data/motor'

    Returns
    -------
    Dict[str, pd.DataFrame]
        Diccionario con los DataFrames de cada tabla:
        - 'crm_hubspot': Negocios del CRM HubSpot
        - 'autos_122025': Pólizas diciembre 2025
        - 'thunica_autos_col': Tabla única consolidada
        - 'andemos_vvn': Ventas vehículos nuevos
        - 'asegurados': Maestro de asegurados
        - 'clientes': Maestro de clientes/tomadores

    Examples
    --------
    >>> data = load_motor_data()
    >>> crm = data['crm_hubspot']
    >>> print(f"Registros CRM: {len(crm)}")
    """
    data_path = Path(data_dir)
    datasets = {}

    # Mapeo de nombres de archivo con parámetros específicos
    file_mapping = {
        'crm_hubspot': ('crm_hubspot.xlsx', {}),
        'autos_122025': ('Autos_122025.xlsx', {}),
        'thunica_autos_col': ('THUNICA_AUTOS_COL.csv', {'encoding': 'latin-1', 'sep': ';'}),
        'andemos_vvn': ('andemos_vvn_2024_oriente.xlsx', {}),
        'asegurados': ('ASEGURADOS.csv', {'encoding': 'latin-1', 'sep': ';'}),
        'clientes': ('CLIENTES.csv', {'encoding': 'latin-1', 'sep': ';'})
    }

    for key, (filename, params) in file_mapping.items():
        file_path = data_path / filename
        if file_path.exists():
            print(f"Cargando {key}...")
            try:
                datasets[key] = load_data(file_path, **params)
                print(f"[OK] {key}: {len(datasets[key]):,} registros, {len(datasets[key].columns)} columnas")
            except Exception as e:
                print(f"[ERROR] Error cargando {key}: {e}")
        else:
            print(f"[WARN] Archivo no encontrado: {filename}")

    return datasets
