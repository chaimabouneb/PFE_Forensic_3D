# src/services/measurement_engine.py

import numpy as np

def distance(p1: np.ndarray, p2: np.ndarray) -> float:
    """
    Calcule la distance euclidienne entre deux points tridimensionnels.

    Parameters
    ----------
    p1, p2 : np.ndarray
        Coordonnées 3D des deux landmarks.

    Returns
    -------
    float
        Distance entre les deux points, exprimée dans l'unité
        du modèle 3D chargé.
    """
    return float(np.linalg.norm(p2 - p1))
