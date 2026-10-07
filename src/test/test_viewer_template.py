# -*- coding: utf-8 -*-
"""
Test d'affichage d'un template de landmarks dans Viewer3DPyVista
"""
import sys
from pathlib import Path

# Ajout de src/ au PYTHONPATH
sys.path.append(str(Path(__file__).resolve().parents[1]))


import numpy as np
from PySide6.QtWidgets import QApplication
import pyvista as pv

from ui.viewer_3d_pyvista import Viewer3DPyVista
from models.landmark_templates import SKULL_TEMPLATE  # Assurez-vous que le template existe

# ========================
# Cr�ation d'un mesh simple pour test
# ========================
# Cube simple centr� � l'origine
mesh_points = np.array([
    [-1, -1, -1],
    [1, -1, -1],
    [1, 1, -1],
    [-1, 1, -1],
    [-1, -1, 1],
    [1, -1, 1],
    [1, 1, 1],
    [-1, 1, 1]
])
mesh = pv.PolyData(mesh_points)
mesh = mesh.delaunay_3d()  # G�n�re des faces pour le cube

# ========================
# Application Qt
# ========================
app = QApplication(sys.argv)

viewer = Viewer3DPyVista()
viewer.show()

# On injecte notre mesh pour test
viewer.mesh = mesh
viewer.plotter.add_mesh(viewer.mesh, color="lightgray")

# ========================
# Affichage du template
# ========================
viewer.display_landmark_template(SKULL_TEMPLATE)

# ========================
# Lancement de l'app
# ========================
sys.exit(app.exec())
