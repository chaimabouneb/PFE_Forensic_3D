# -*- coding: utf-8 -*-
# ============================================================
# FICHIER        : test_viewer_multiple_templates.py
# EMPLACEMENT    : src/test/
# ------------------------------------------------------------
# TEST INTERACTIF :
# - Charger un mesh 3D
# - Afficher plusieurs templates de landmarks successivement
# - Vérifier que l'ancien template est bien supprimé
# ============================================================

import sys
from pathlib import Path

# Ajout de src/ au PYTHONPATH
sys.path.append(str(Path(__file__).resolve().parents[1]))

from PySide6.QtWidgets import QApplication
from PySide6.QtCore import QTimer

from ui.viewer_3d_pyvista import Viewer3DPyVista


# ============================================================
# MOCKS DE TEST
# ============================================================

class MockLandmark:
    def __init__(self, name, x, y, z):
        self.name = name
        self.coords = [x, y, z]

    def to_array(self):
        return self.coords


class MockTemplate:
    def __init__(self, bone_name, points):
        self.bone_name = bone_name
        self.points = points

    def all(self):
        return self.points


# ============================================================
# CRÉATION DE 2 TEMPLATES FICTIFS
# ============================================================

template1 = MockTemplate(
    "Template_1",
    [
        MockLandmark("LM1", 10, 0, 0),
        MockLandmark("LM2", 0, 10, 0),
        MockLandmark("LM3", 0, 0, 10),
    ],
)

template2 = MockTemplate(
    "Template_2",
    [
        MockLandmark("LM4", -10, 0, 0),
        MockLandmark("LM5", 0, -10, 0),
        MockLandmark("LM6", 0, 0, -10),
    ],
)


# ============================================================
# MAIN
# ============================================================

if __name__ == "__main__":
    app = QApplication(sys.argv)

    viewer = Viewer3DPyVista()
    viewer.show()

    # Charger un mesh 3D
    mesh_path = "src/data/tete.obj"
    viewer.load_model(mesh_path)

    # Afficher le premier template
    viewer.display_landmark_template(template1)
    print("Template 1 affiché")

    # Après 5 secondes, afficher le second template
    def switch_template():
        print("Changement vers Template 2")
        viewer.display_landmark_template(template2)
        print("Template 2 affiché (doit remplacer le premier)")

    QTimer.singleShot(5000, switch_template)

    sys.exit(app.exec())
