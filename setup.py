"""
Setup para instalar el paquete src como módulo.

Uso:
    pip install -e .
"""

from setuptools import setup, find_packages

setup(
    name='nuevos-negocios-canal-directo',
    version='0.1.0',
    description='Proyecto de ciencia de datos para aumentar conversión en canal directo Allianz',
    author='Equipo Data Science',
    packages=find_packages(),
    python_requires='>=3.8',
    install_requires=[
        'pandas>=2.0.0',
        'numpy>=1.24.0',
        'matplotlib>=3.7.0',
        'seaborn>=0.12.0',
        'scikit-learn>=1.3.0',
        'openpyxl>=3.1.0',
    ],
    extras_require={
        'dev': [
            'pytest>=7.4.0',
            'black>=23.0.0',
            'flake8>=6.0.0',
            'jupyter>=1.0.0',
        ]
    }
)
