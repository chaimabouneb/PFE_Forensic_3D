# -*- coding: utf-8 -*-
# ============================================================
# FICHIER        : test_viewer_template_overlay.py
# EMPLACEMENT    : src/test/
# ------------------------------------------------------------
# TEST INTERACTIF :
# - Charger un mesh 3D
# - Mesh affich�
# Deux templates visibles simultan�ment, Couleurs diff�rentes, 
# Apr�s 5 secondes : le Template 1 dispara�t, le Template 2 reste affich�
# ============================================================

import sys
from pathlib import Path

# Ajout de src/ au PYTHONPATH
sys.path.append(str(Path(__file__).resolve().parents[1]))


from PySide6.QtWidgets import QApplication
from PySide6.QtCore import QTimer
import sys
from ui.viewer_3d_pyvista import Viewer3DPyVista
from test_viewer_multiple_templates import template1, template2
        
app = QApplication(sys.argv)

viewer = Viewer3DPyVista()
viewer.show()

viewer.load_model("src/data/tete.obj")

viewer.add_landmark_template(template1, color="red", radius=2)
viewer.add_landmark_template(template2, color="blue", radius=3)

def remove_first():
    print("Suppression Template 1")
    viewer.remove_landmark_template("Template_1")

QTimer.singleShot(5000, remove_first)

sys.exit(app.exec())
