# -*- coding: utf-8 -*-
# ============================================================
# FICHIER        : test_viewer_landmarks.py
# EMPLACEMENT    : src/test/
# ------------------------------------------------------------
# TEST INTERACTIF :
# - Affiche un mesh 3D
# - Ajoute deux templates de landmarks
# - V?rifie les couleurs par ?tat
# - Active la s?lection d?un landmark par clic souris
# - Supprime le premier template apr?s 5 secondes
# - Rafra?chit dynamiquement la sc?ne
# ============================================================

import sys
from pathlib import Path
from PySide6.QtWidgets import QApplication
from PySide6.QtCore import QTimer

# Ajout du dossier src/ au PYTHONPATH
sys.path.append(str(Path(__file__).resolve().parents[1]))

from ui.viewer_3d_pyvista import Viewer3DPyVista
from models.landmark_templates import SKULL_TEMPLATE
from ui.annotations import LandmarkAnnotations


# ============================================================
# SCRIPT DE TEST
# ============================================================
if __name__ == "__main__":
    app = QApplication(sys.argv)

    # -------------------------
    # Création du viewer
    # -------------------------
   
    viewer = Viewer3DPyVista()
    viewer.show()

    # -------------------------
    # Charger le mesh et la texture
    # -------------------------
    # Charger un mesh 3D
    # mesh_path = "src/data/tete.obj"  # remplacer par votre fichier OBJ
    # viewer.load_model(mesh_path)

    mesh_path = "src/data/tete.obj"
    texture_path = "src/data/tete.jpg"  # ou .png selon votre cas

    viewer.load_model(mesh_path, texture_path)


    # --------------------------------------------------
    # Créer le gestionnaire d'annotations pour le viewer
    # --------------------------------------------------
    annotations = LandmarkAnnotations(viewer.plotter)  # <- ici on passe le plotter
    annotations.set_mesh(viewer.mesh)  # Assurez-vous que le mesh est prêt

    # Affichage du template
    annotations.display_landmark_template(SKULL_TEMPLATE)

    
    # ============================================================
    # LANCEMENT DE L?APPLICATION
    # ============================================================
    sys.exit(app.exec())
