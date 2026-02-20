"""
Script de pre-procesamiento de datos.

Este script procesa los archivos crudos de SharePoint y genera versiones
limpias y optimizadas en formato Parquet.

Uso:
    # Procesar un dataset específico
    python scripts/preprocess_data.py --dataset crm_hubspot

    # Procesar múltiples datasets
    python scripts/preprocess_data.py --dataset crm_hubspot autos_122025

    # Procesar todos los datasets de motor
    python scripts/preprocess_data.py --product motor --all

    # Procesar con configuración personalizada
    python scripts/preprocess_data.py --dataset crm_hubspot --config custom_config.yaml
"""

import argparse
import sys
from pathlib import Path
import yaml
import pandas as pd
from typing import Dict, List, Optional

# Agregar src al path para importar módulos
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

from src.utils.paths import (
    get_file_path,
    get_processed_file_path,
    get_motor_input_path,
    get_motor_processed_path
)
from src.data.loader import load_data
from src.data.preprocessing import preprocess_dataframe


def load_config(config_path: Optional[Path] = None) -> Dict:
    """
    Carga la configuración de esquemas de datos.

    Args:
        config_path: Ruta al archivo de configuración. Si None, usa el default.

    Returns:
        Diccionario con la configuración
    """
    if config_path is None:
        config_path = project_root / "config" / "data_schema.yaml"

    with open(config_path, 'r', encoding='utf-8') as f:
        config = yaml.safe_load(f)

    return config


def get_available_datasets(product: str = "motor") -> List[str]:
    """
    Obtiene la lista de datasets disponibles para un producto.

    Args:
        product: "motor" o "hogar"

    Returns:
        Lista de nombres de datasets
    """
    config = load_config()
    return list(config.get(product, {}).keys())


def preprocess_dataset(dataset_name: str,
                       product: str = "motor",
                       config: Optional[Dict] = None,
                       force: bool = False) -> bool:
    """
    Pre-procesa un dataset específico.

    Args:
        dataset_name: Nombre del dataset (ej: 'crm_hubspot')
        product: "motor" o "hogar"
        config: Configuración de pre-procesamiento
        force: Si True, sobrescribe archivos existentes

    Returns:
        True si el procesamiento fue exitoso, False en caso contrario
    """
    print("\n" + "="*70)
    print(f"PRE-PROCESANDO: {dataset_name}")
    print("="*70)

    # Cargar configuración si no se proporciona
    if config is None:
        all_config = load_config()
        config = all_config.get(product, {}).get(dataset_name)

        if config is None:
            print(f"[ERROR] No se encontró configuración para {dataset_name}")
            return False

    # Obtener configuración global
    all_config = load_config()
    global_config = all_config.get('global', {})

    # Obtener rutas
    try:
        # Buscar el archivo en la configuración de config_example.yaml
        config_file_path = project_root / "config" / "config_example.yaml"
        with open(config_file_path, 'r', encoding='utf-8') as f:
            file_config = yaml.safe_load(f)

        filename = file_config.get('data', {}).get(product, {}).get(dataset_name)

        if filename is None:
            print(f"[ERROR] No se encontró el nombre de archivo para {dataset_name} en config_example.yaml")
            return False

        input_path = get_file_path(filename, product=product)
        output_path = get_processed_file_path(filename, product=product)

    except Exception as e:
        print(f"[ERROR] Error obteniendo rutas: {e}")
        return False

    # Verificar si ya existe el archivo procesado
    if output_path.exists() and not force:
        print(f"[INFO] El archivo procesado ya existe: {output_path.name}")
        print(f"[INFO] Usa --force para sobrescribir")
        return True

    # Cargar datos crudos
    print(f"\n[1/3] Cargando datos desde: {input_path.name}")
    try:
        df = load_data(input_path)
        print(f"[OK] Datos cargados: {len(df):,} filas x {len(df.columns):,} columnas")
    except Exception as e:
        print(f"[ERROR] Error cargando datos: {e}")
        return False

    # Pre-procesar
    print(f"\n[2/3] Aplicando pre-procesamiento...")
    try:
        df_processed, stats = preprocess_dataframe(df, config)
    except Exception as e:
        print(f"[ERROR] Error en pre-procesamiento: {e}")
        return False

    # Guardar datos procesados
    print(f"\n[3/3] Guardando datos procesados...")
    try:
        compression = global_config.get('parquet_compression', 'snappy')
        df_processed.to_parquet(
            output_path,
            compression=compression,
            index=False
        )
        print(f"[OK] Archivo guardado: {output_path}")
        print(f"[OK] Tamaño del archivo: {output_path.stat().st_size / 1024**2:.2f} MB")
    except Exception as e:
        print(f"[ERROR] Error guardando archivo: {e}")
        return False

    print("\n" + "="*70)
    print(f"[OK] Pre-procesamiento completado exitosamente")
    print("="*70)

    return True


def main():
    """Función principal del script."""
    parser = argparse.ArgumentParser(
        description="Pre-procesa archivos de datos crudos y genera versiones optimizadas",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Ejemplos:
  python scripts/preprocess_data.py --dataset crm_hubspot
  python scripts/preprocess_data.py --dataset crm_hubspot autos_122025
  python scripts/preprocess_data.py --product motor --all
  python scripts/preprocess_data.py --dataset crm_hubspot --force
        """
    )

    parser.add_argument(
        '--dataset',
        nargs='+',
        help='Nombre(s) del dataset a procesar (ej: crm_hubspot)'
    )

    parser.add_argument(
        '--product',
        choices=['motor', 'hogar'],
        default='motor',
        help='Producto: motor o hogar (default: motor)'
    )

    parser.add_argument(
        '--all',
        action='store_true',
        help='Procesar todos los datasets del producto'
    )

    parser.add_argument(
        '--config',
        type=Path,
        help='Ruta a archivo de configuración personalizado'
    )

    parser.add_argument(
        '--force',
        action='store_true',
        help='Sobrescribir archivos procesados existentes'
    )

    parser.add_argument(
        '--list',
        action='store_true',
        help='Listar datasets disponibles y salir'
    )

    args = parser.parse_args()

    # Listar datasets disponibles
    if args.list:
        available = get_available_datasets(args.product)
        print(f"\nDatasets disponibles para {args.product}:")
        for dataset in available:
            print(f"  - {dataset}")
        return

    # Determinar qué datasets procesar
    if args.all:
        datasets = get_available_datasets(args.product)
        print(f"\n[INFO] Procesando todos los datasets de {args.product}: {len(datasets)} datasets")
    elif args.dataset:
        datasets = args.dataset
    else:
        parser.error("Debes especificar --dataset o --all")

    # Procesar cada dataset
    results = {}
    for dataset in datasets:
        success = preprocess_dataset(
            dataset_name=dataset,
            product=args.product,
            config=None,  # Usa la configuración del YAML
            force=args.force
        )
        results[dataset] = success

    # Resumen final
    print("\n" + "="*70)
    print("RESUMEN DE PRE-PROCESAMIENTO")
    print("="*70)

    successful = [k for k, v in results.items() if v]
    failed = [k for k, v in results.items() if not v]

    print(f"Exitosos: {len(successful)}/{len(results)}")
    if successful:
        for dataset in successful:
            print(f"  [OK] {dataset}")

    if failed:
        print(f"\nFallidos: {len(failed)}/{len(results)}")
        for dataset in failed:
            print(f"  [ERROR] {dataset}")

    print("="*70)


if __name__ == "__main__":
    main()
