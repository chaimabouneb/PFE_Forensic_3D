# -*- coding: utf-8 -*-
"""
Modèle de données pour les landmarks ostéométriques.
Compatible FORDISC et traitement 3D (PyVista, NumPy, KDTree).
"""

from dataclasses import dataclass
from typing import Dict, Iterable
import numpy as np


@dataclass
class Landmark:
    """
    Représente un landmark anatomique en 3D.

    Le landmark est stocké sous forme de vecteur 3D (position),
    ce qui facilite :
    - les calculs de distances (avec NumPy)
    - l'utilisation avec KDTree ou autres algorithmes 3D
    - la projection sur des nuages de points
    """
    name: str
    position: np.ndarray              # <-- Champ unique pour stocker x, y, z ensemble
    state: str = "projected"          # <-- état métier par défaut
  
    def __post_init__(self):
        """
        Validation automatique après initialisation.
        Transforme la position en np.array et vérifie qu'elle est bien 3D.
        """
        self.position = np.asarray(self.position, dtype=float)
        if self.position.shape != (3,):
            raise ValueError(
                f"Landmark '{self.name}' must be initialized with a 3D position (x, y, z)"
            )
        
        self.template_position = None
        
    # --- Accesseurs aux coordonnées cartésiennes ---
    @property
    def x(self) -> float:
        return float(self.position[0])

    @property
    def y(self) -> float:
        return float(self.position[1])

    @property
    def z(self) -> float:
        return float(self.position[2])

    def to_array(self) -> np.ndarray:
        """
        Retourne la position sous forme de tableau NumPy (3,)
        """
        return self.position.copy()

    def __repr__(self):
        return f"Landmark(name='{self.name}', position={self.position.tolist()})"


class LandmarkSet:
    """
    Conteneur logique pour un ensemble de landmarks.

    Permet :
    - stocker les landmarks sélectionnés ou projetés
    - gérer les ensembles par os (crâne, fémur, etc.)
    - préparer les calculs ostéométriques (distances point->point, point->surface)
    """

    def __init__(self):
        self._landmarks: Dict[str, Landmark] = {}

    def add(self, landmark: Landmark):
        """
        Ajoute ou remplace un landmark par son nom.
        """
        self._landmarks[landmark.name] = landmark

    def get(self, name: str) -> Landmark | None:
        """
        Récupère un landmark par son nom.
        """
        return self._landmarks.get(name)

    def all(self) -> Iterable[Landmark]:
        """
        Retourne tous les landmarks.
        """
        return self._landmarks.values()

    def names(self) -> list[str]:
        """
        Retourne la liste des noms des landmarks.
        """
        return list(self._landmarks.keys())

    def as_array(self) -> np.ndarray:
        """
        Retourne tous les landmarks sous forme de tableau NumPy (N, 3)
        Utile pour KDTree, PCA, ICP, calcul distances.
        """
        if not self._landmarks:
            return np.empty((0, 3))

        return np.vstack([lm.to_array() for lm in self._landmarks.values()])

    def __len__(self):
        return len(self._landmarks)

    def __repr__(self):
        return f"LandmarkSet(n={len(self)})"
