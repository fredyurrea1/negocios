"""
Funciones para entrenamiento y evaluación de modelos.
"""

import pandas as pd
import numpy as np
from typing import Any, Dict, Optional, Tuple
from sklearn.model_selection import train_test_split
from sklearn.metrics import classification_report, confusion_matrix


def train_model(X: pd.DataFrame,
               y: pd.Series,
               model: Any,
               test_size: float = 0.2,
               random_state: int = 42,
               **fit_params) -> Tuple[Any, Dict]:
    """
    Entrena un modelo de machine learning.

    Parameters
    ----------
    X : pd.DataFrame
        Features de entrenamiento
    y : pd.Series
        Variable objetivo
    model : Any
        Modelo de sklearn o similar con método .fit()
    test_size : float, optional
        Proporción del conjunto de prueba, by default 0.2
    random_state : int, optional
        Semilla aleatoria, by default 42
    **fit_params
        Parámetros adicionales para el método .fit()

    Returns
    -------
    Tuple[Any, Dict]
        Tupla con (modelo entrenado, diccionario con conjuntos de datos)

    Examples
    --------
    >>> from sklearn.ensemble import RandomForestClassifier
    >>> model = RandomForestClassifier()
    >>> trained_model, data = train_model(X, y, model)
    """
    # Split de datos
    X_train, X_test, y_train, y_test = train_test_split(
        X, y,
        test_size=test_size,
        random_state=random_state,
        stratify=y if y.dtype == 'object' or len(y.unique()) < 10 else None
    )

    print(f"Conjunto de entrenamiento: {len(X_train)} registros")
    print(f"Conjunto de prueba: {len(X_test)} registros")

    # Entrenar modelo
    print("\nEntrenando modelo...")
    model.fit(X_train, y_train, **fit_params)
    print("✓ Modelo entrenado exitosamente")

    # Guardar conjuntos de datos
    data_splits = {
        'X_train': X_train,
        'X_test': X_test,
        'y_train': y_train,
        'y_test': y_test
    }

    return model, data_splits


def evaluate_model(model: Any,
                  X_test: pd.DataFrame,
                  y_test: pd.Series,
                  print_report: bool = True) -> Dict:
    """
    Evalúa un modelo entrenado.

    Parameters
    ----------
    model : Any
        Modelo entrenado con método .predict()
    X_test : pd.DataFrame
        Features de prueba
    y_test : pd.Series
        Variable objetivo de prueba
    print_report : bool, optional
        Si True, imprime reporte de clasificación, by default True

    Returns
    -------
    Dict
        Diccionario con métricas de evaluación

    Examples
    --------
    >>> metrics = evaluate_model(trained_model, X_test, y_test)
    >>> print(f"Accuracy: {metrics['accuracy']:.3f}")
    """
    # Predicciones
    y_pred = model.predict(X_test)

    # Calcular métricas
    from sklearn.metrics import accuracy_score, precision_score, recall_score, f1_score

    metrics = {
        'accuracy': accuracy_score(y_test, y_pred),
        'predictions': y_pred,
        'confusion_matrix': confusion_matrix(y_test, y_pred)
    }

    # Para clasificación
    if y_test.dtype == 'object' or len(y_test.unique()) < 10:
        try:
            metrics['precision'] = precision_score(y_test, y_pred, average='weighted')
            metrics['recall'] = recall_score(y_test, y_pred, average='weighted')
            metrics['f1'] = f1_score(y_test, y_pred, average='weighted')
        except:
            pass

    if print_report:
        print("\n" + "="*50)
        print("EVALUACIÓN DEL MODELO")
        print("="*50)
        print(f"\nAccuracy: {metrics['accuracy']:.4f}")
        if 'precision' in metrics:
            print(f"Precision: {metrics['precision']:.4f}")
            print(f"Recall: {metrics['recall']:.4f}")
            print(f"F1-Score: {metrics['f1']:.4f}")
        print("\nReporte de Clasificación:")
        print(classification_report(y_test, y_pred))
        print("\nMatriz de Confusión:")
        print(metrics['confusion_matrix'])

    return metrics
