"""
Gestión de rutas de datos para el proyecto.

Este módulo maneja la configuración de rutas de forma flexible para permitir
que diferentes usuarios accedan a los datos sin modificar el código.

Estrategia:
1. Intenta cargar rutas desde archivo .env
2. Si no existe .env, detecta automáticamente el usuario de Windows
3. Construye rutas basadas en la estructura estándar de SharePoint
"""

import os
from pathlib import Path
from typing import Dict, Optional
import warnings

# Intentar importar dotenv, si no está instalado, continuar sin él
try:
    from dotenv import load_dotenv
    DOTENV_AVAILABLE = True
except ImportError:
    DOTENV_AVAILABLE = False
    warnings.warn(
        "python-dotenv no está instalado. Se usará detección automática de usuario. "
        "Instala con: pip install python-dotenv"
    )


class DataPathManager:
    """
    Gestiona las rutas de datos del proyecto de forma flexible.

    Uso:
        >>> path_manager = DataPathManager()
        >>> motor_path = path_manager.get_motor_input_path()
        >>> hogar_path = path_manager.get_hogar_input_path()
    """

    def __init__(self, env_file: Optional[str] = None):
        """
        Inicializa el gestor de rutas.

        Args:
            env_file: Ruta al archivo .env (por defecto busca en la raíz del proyecto)
        """
        self.project_root = self._find_project_root()
        self.env_file = env_file or self.project_root / ".env"
        self.base_path = self._get_base_path()

    def _find_project_root(self) -> Path:
        """Encuentra la raíz del proyecto (donde está setup.py o .git)."""
        current = Path(__file__).resolve().parent
        while current != current.parent:
            if (current / "setup.py").exists() or (current / ".git").exists():
                return current
            current = current.parent
        # Si no encuentra, usa el directorio actual
        return Path.cwd()

    def _get_base_path(self) -> Path:
        """
        Obtiene la ruta base de los datos.

        Estrategia:
        1. Intenta cargar desde .env
        2. Si no existe, usa detección automática del usuario
        """
        # Intentar cargar desde .env
        if DOTENV_AVAILABLE and self.env_file.exists():
            load_dotenv(self.env_file)
            base_path_str = os.getenv("DATA_BASE_PATH")
            if base_path_str:
                base_path = Path(base_path_str)
                if base_path.exists():
                    print(f"[OK] Rutas cargadas desde {self.env_file}")
                    return base_path
                else:
                    warnings.warn(
                        f"La ruta en .env no existe: {base_path}\n"
                        f"Usando detección automática..."
                    )

        # Fallback: Detección automática
        return self._auto_detect_base_path()

    def _auto_detect_base_path(self) -> Path:
        """
        Detecta automáticamente la ruta base usando el usuario de Windows.

        Returns:
            Path: Ruta base construida automáticamente

        Raises:
            FileNotFoundError: Si la ruta construida no existe
        """
        # Obtener usuario de Windows
        username = os.getenv("USERNAME") or os.getenv("USER")
        if not username:
            raise ValueError(
                "No se pudo detectar el usuario de Windows. "
                "Por favor crea un archivo .env siguiendo las instrucciones en .env.example"
            )

        # Construir ruta base
        base_path = Path(f"C:/Users/{username}/Allianz/CoE Data Analitica e IA - Squad Nuevos Clientes")

        if not base_path.exists():
            raise FileNotFoundError(
                f"No se encontró la carpeta de datos en: {base_path}\n\n"
                f"Por favor:\n"
                f"1. Asegúrate de que SharePoint esté sincronizado\n"
                f"2. O crea un archivo .env con tu ruta personalizada (ver .env.example)\n"
            )

        print(f"[OK] Detección automática: usando datos de {username}")
        return base_path

    def get_motor_input_path(self) -> Path:
        """Obtiene la ruta de datos de entrada para Motor."""
        motor_path = self.base_path / "Motor" / "Input"
        if not motor_path.exists():
            raise FileNotFoundError(
                f"No se encontró la carpeta Motor/Input en: {motor_path}\n"
                f"Verifica tu configuración de SharePoint."
            )
        return motor_path

    def get_hogar_input_path(self) -> Path:
        """Obtiene la ruta de datos de entrada para Hogar."""
        hogar_path = self.base_path / "Hogar" / "Input"
        if not hogar_path.exists():
            warnings.warn(
                f"No se encontró la carpeta Hogar/Input en: {hogar_path}\n"
                f"Esto es normal si aún no tienes datos de Hogar."
            )
        return hogar_path

    def get_motor_output_path(self) -> Path:
        """Obtiene la ruta de salida para resultados de Motor."""
        output_path = self.base_path / "Motor" / "Output"
        output_path.mkdir(parents=True, exist_ok=True)
        return output_path

    def get_hogar_output_path(self) -> Path:
        """Obtiene la ruta de salida para resultados de Hogar."""
        output_path = self.base_path / "Hogar" / "Output"
        output_path.mkdir(parents=True, exist_ok=True)
        return output_path

    def get_motor_processed_path(self) -> Path:
        """Obtiene la ruta de datos procesados para Motor."""
        processed_path = self.base_path / "Motor" / "Processed"
        processed_path.mkdir(parents=True, exist_ok=True)
        return processed_path

    def get_hogar_processed_path(self) -> Path:
        """Obtiene la ruta de datos procesados para Hogar."""
        processed_path = self.base_path / "Hogar" / "Processed"
        processed_path.mkdir(parents=True, exist_ok=True)
        return processed_path

    def get_processed_file_path(self, filename: str, product: str = "motor") -> Path:
        """
        Obtiene la ruta de un archivo procesado (formato parquet).

        Args:
            filename: Nombre del archivo original (ej: "Negocios Autos 2025.xlsx")
            product: "motor" o "hogar"

        Returns:
            Path al archivo procesado (con extensión .parquet)
        """
        if product.lower() == "motor":
            processed_path = self.get_motor_processed_path()
        elif product.lower() == "hogar":
            processed_path = self.get_hogar_processed_path()
        else:
            raise ValueError(f"Producto no válido: {product}. Usa 'motor' o 'hogar'")

        # Convertir el nombre del archivo a .parquet
        base_name = Path(filename).stem
        return processed_path / f"{base_name}.parquet"

    def list_available_files(self, product: str = "motor") -> Dict[str, list]:
        """
        Lista los archivos disponibles en la carpeta de input.

        Args:
            product: "motor" o "hogar"

        Returns:
            Dict con tipos de archivo y sus rutas
        """
        if product.lower() == "motor":
            input_path = self.get_motor_input_path()
        elif product.lower() == "hogar":
            input_path = self.get_hogar_input_path()
        else:
            raise ValueError(f"Producto no válido: {product}. Usa 'motor' o 'hogar'")

        files = {
            "excel": list(input_path.glob("*.xlsx")) + list(input_path.glob("*.xls")),
            "csv": list(input_path.glob("*.csv")),
            "parquet": list(input_path.glob("*.parquet")),
        }

        return files

    def get_file_path(self, filename: str, product: str = "motor") -> Path:
        """
        Obtiene la ruta completa de un archivo en la carpeta de input.

        Args:
            filename: Nombre del archivo (ej: "Negocios Autos 2025.xlsx")
            product: "motor" o "hogar"

        Returns:
            Path completo al archivo

        Raises:
            FileNotFoundError: Si el archivo no existe
        """
        if product.lower() == "motor":
            input_path = self.get_motor_input_path()
        elif product.lower() == "hogar":
            input_path = self.get_hogar_input_path()
        else:
            raise ValueError(f"Producto no válido: {product}. Usa 'motor' o 'hogar'")

        file_path = input_path / filename

        if not file_path.exists():
            # Buscar archivos similares
            similar = [f.name for f in input_path.glob("*") if filename.lower() in f.name.lower()]
            error_msg = f"No se encontró el archivo: {filename}\n"
            if similar:
                error_msg += f"Archivos similares encontrados:\n" + "\n".join(f"  - {f}" for f in similar)
            raise FileNotFoundError(error_msg)

        return file_path


# Instancia global para uso conveniente
_default_manager = None

def get_path_manager() -> DataPathManager:
    """Obtiene la instancia global del gestor de rutas."""
    global _default_manager
    if _default_manager is None:
        _default_manager = DataPathManager()
    return _default_manager


# Funciones de conveniencia
def get_motor_input_path() -> Path:
    """Obtiene la ruta de datos de entrada para Motor."""
    return get_path_manager().get_motor_input_path()


def get_hogar_input_path() -> Path:
    """Obtiene la ruta de datos de entrada para Hogar."""
    return get_path_manager().get_hogar_input_path()


def get_motor_output_path() -> Path:
    """Obtiene la ruta de salida para Motor."""
    return get_path_manager().get_motor_output_path()


def get_hogar_output_path() -> Path:
    """Obtiene la ruta de salida para Hogar."""
    return get_path_manager().get_hogar_output_path()


def get_file_path(filename: str, product: str = "motor") -> Path:
    """
    Obtiene la ruta completa de un archivo de datos.

    Args:
        filename: Nombre del archivo
        product: "motor" o "hogar"

    Returns:
        Path completo al archivo
    """
    return get_path_manager().get_file_path(filename, product)


def get_motor_processed_path() -> Path:
    """Obtiene la ruta de datos procesados para Motor."""
    return get_path_manager().get_motor_processed_path()


def get_hogar_processed_path() -> Path:
    """Obtiene la ruta de datos procesados para Hogar."""
    return get_path_manager().get_hogar_processed_path()


def get_processed_file_path(filename: str, product: str = "motor") -> Path:
    """
    Obtiene la ruta de un archivo procesado.

    Args:
        filename: Nombre del archivo original
        product: "motor" o "hogar"

    Returns:
        Path al archivo procesado (formato parquet)
    """
    return get_path_manager().get_processed_file_path(filename, product)


if __name__ == "__main__":
    # Demo de uso
    print("=" * 60)
    print("Sistema de gestión de rutas")
    print("=" * 60)

    try:
        manager = DataPathManager()
        print(f"\nRuta base: {manager.base_path}")
        print(f"\nMotor Input: {manager.get_motor_input_path()}")
        print(f"Motor Output: {manager.get_motor_output_path()}")

        print("\nArchivos disponibles en Motor:")
        files = manager.list_available_files("motor")
        for file_type, file_list in files.items():
            if file_list:
                print(f"\n  {file_type.upper()}:")
                for f in file_list[:5]:  # Mostrar solo los primeros 5
                    print(f"    - {f.name}")
                if len(file_list) > 5:
                    print(f"    ... y {len(file_list) - 5} más")

    except Exception as e:
        print(f"\n[ERROR] Error: {e}")
