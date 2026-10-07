# -*- coding: utf-8 -*-
"""
Service de projection automatique des templates de landmarks
sur un modele 3D (nuage de points).
"""

import numpy as np
from scipy.spatial import cKDTree

from models.landmarks import Landmark, LandmarkSet


class LandmarkProjector:
    """
    Projette des landmarks theoriques (templates)
    sur un nuage de points reel.
    """
    
    @staticmethod
    def project_template(mesh_points: np.ndarray, template_landmarks, transform):

        if mesh_points.size == 0:
            raise ValueError("Mesh vide : impossible de projeter les landmarks.")

        projected = LandmarkSet()

        min_bounds = mesh_points.min(axis=0)
        max_bounds = mesh_points.max(axis=0)

        tree = cKDTree(mesh_points)

        approx_points = []
        real_points = []

        for lm in template_landmarks.all():

            #  1. normalisation
            approx_position = min_bounds + lm.to_array() * (max_bounds - min_bounds)

            #  2. projection mesh
            
            # Appliquer, si disponible, la transformation rigide
			# entre l'espace du template et l'espace du mod�le cible.
            if transform is not None:
                approx_position  = transform.world_from_template(approx_position)

            #  Projection sur le sommet le plus proche du maillage cible
            _, idx = tree.query(approx_position , k=1)
            real_position = mesh_points[idx]


            approx_points.append(approx_position)
            real_points.append(real_position)

            projected.add(
                Landmark(
                    name=lm.name,
                    position=real_position
                )
            )

        return projected, np.array(approx_points), np.array(real_points)