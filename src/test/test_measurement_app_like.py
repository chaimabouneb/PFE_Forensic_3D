# -*- coding: utf-8 -*-
"""
Test d'intégration MANUEL du module de mesure.
Ce test reproduit exactement le comportement attendu dans app.py
(sans UI, sans bouton).
"""

import sys
from pathlib import Path
import numpy as np
from PySide6.QtWidgets import QApplication

# ------------------------------------------------------------------
# Ajustement du PYTHONPATH pour exécution directe
# ------------------------------------------------------------------
ROOT = Path(__file__).resolve().parents[2]
sys.path.append(str(ROOT / "src"))

# ------------------------------------------------------------------
# Imports projet
# ------------------------------------------------------------------
import pyvista as pv
from ui.viewer_3d_pyvista import Viewer3DPyVista
from ui.annotations import LandmarkAnnotations
from ui.measurement_annotations import MeasurementAnnotations
from core.measurement_controller import MeasurementController
from ui.mouse_controller import MouseController
from ui.picking_manager import PickingManager
from models.landmark_templates import SKULL_TEMPLATE

from PySide6.QtWidgets import QWidget, QVBoxLayout, QPushButton
# ------------------------------------------------------------------
# MAIN
# ------------------------------------------------------------------
if __name__ == "__main__":

    print("[TEST] Démarrage test mesure (mode app-like)")

    app = QApplication(sys.argv)

    # =====================================================
    # Fenêtre principale
    # =====================================================
    main_window = QWidget()
    main_window.setWindowTitle("Forensic 3D Tool – Test Ajustement")
    main_window.resize(1200, 800)

    layout = QVBoxLayout(main_window)

    # =====================================================
    # Viewer PyVista
    # =====================================================

    viewer = Viewer3DPyVista()
    layout.addWidget(viewer)
    viewer.show()

    viewer.load_model(
        "src/data/tete.obj",
        "src/data/tete.jpg"
    )

    plotter = viewer.plotter
    mesh_actor = viewer.mesh_actor
    mesh = viewer.mesh

    # --------------------------------------------------------------
    # Landmarks
    # --------------------------------------------------------------
    annotations = LandmarkAnnotations(viewer.plotter)
    annotations.set_mesh(viewer.mesh)
    annotations.display_landmark_template(SKULL_TEMPLATE)

    print("[TEST] Landmarks chargés")

    # --------------------------------------------------------------
    # Mesures
    # --------------------------------------------------------------
    measurement_annotations = MeasurementAnnotations(viewer.plotter)

    measurement_controller = MeasurementController(
        annotations,
        measurement_annotations
    )

    # ============================================================
    # 4. PICKING + SOURIS
    # ============================================================

    picking_manager = PickingManager(
        annotations,
        measurement_controller=measurement_controller
    )

    mouse_controller = MouseController(
        plotter,
        picking_manager,
        mesh_actor=mesh_actor
    )

    mouse_controller.enable()

    print("[TEST] Souris activée")


    # =====================================================
    # Bouton MODE MESURE (Qt)
    # =====================================================

    btn_measure = QPushButton("Mode mesure")
    btn_measure.setFixedHeight(40)

    def activate_measure_mode():
        print("[TEST] Mode mesure ACTIVÉ")
        measurement_controller.enter_measure_mode()

    btn_measure.clicked.connect(activate_measure_mode)

    layout.addWidget(btn_measure)


    '''
    # --------------------------------------------------------------
    # TEST DIRECT (comme dans app.py)
    # --------------------------------------------------------------
    m = measurement_controller.measure_distance(
        "Nasion",
        "Opisthocranion",
        "cranial_length"
    )

    print(
        f"[TEST] Mesure créée : {m.name} = {m.value:.2f} {m.unit}"
    )

    # --------------------------------------------------------------
    # Boucle de rendu (important)
    # --------------------------------------------------------------
    viewer.plotter.render()
    viewer.plotter.show()
'''

# ------------------------------------------------------------------
main_window.show()
  
sys.exit(app.exec())
