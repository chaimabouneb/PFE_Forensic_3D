# -*- coding: utf-8 -*-
# ============================================================
# TEST SANS SOURIS DU PICKING MANAGER
# ============================================================

import sys
from pathlib import Path
import numpy as np
from PySide6.QtWidgets import QApplication

# ------------------------------------------------------------
# PYTHONPATH
# ------------------------------------------------------------
sys.path.append(str(Path(__file__).resolve().parents[1]))

# ------------------------------------------------------------
# IMPORTS PROJET
# ------------------------------------------------------------
import pyvista as pv

from ui.viewer_3d_pyvista import Viewer3DPyVista
from ui.annotations import LandmarkAnnotations
from ui.picking_manager import PickingManager
from ui.mouse_controller import MouseController
from models.landmark_templates import SKULL_TEMPLATE

from PySide6.QtWidgets import QWidget, QVBoxLayout, QPushButton

# ============================================================
# SCRIPT DE TEST
# ============================================================
if __name__ == "__main__":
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

    # =====================================================
    # Bouton ACTIVER AJUSTEMENT
    # =====================================================
    btn_adjust = QPushButton("Activer ajustement")
    layout.addWidget(btn_adjust)


    # =====================================================
    # Chargement du modèle
    # =====================================================

    mesh_path = "src/data/tete.obj"
    texture_path = "src/data/tete.jpg"  # ou .png selon votre cas

    viewer.load_model(mesh_path, texture_path)
    

    # =====================================================
    # Annotations
    # =====================================================

    annotations = LandmarkAnnotations(viewer.plotter)
    # --------------------------------------------------------
    # 3?? Mesh factice 
    # --------------------------------------------------------
    annotations.set_mesh(viewer.mesh)
    # --------------------------------------------------------
    # 4?? Affichage des landmarks
    # --------------------------------------------------------
    annotations.display_landmark_template(SKULL_TEMPLATE)

     # =====================================================
    # PickingManager
    # =====================================================
    pm = PickingManager(annotations)

    # =====================================================
    # MouseController
    # =====================================================

    mouse_ctrl = MouseController(viewer.plotter, pm, mesh_actor=viewer.mesh_actor)
    mouse_ctrl.enable()

  #  print("✅ Interactions souris activées : sélection / drag / hover")
    
     # =====================================================
    # Connexion du bouton
    # =====================================================
    def on_activate_adjust():
        success = pm.enter_adjust_mode()
        if success:
            print("[INFO] Mode ajustement activé")
        else:
            print("[WARN] Aucun landmark sélectionné")

    btn_adjust.clicked.connect(on_activate_adjust)


 # =====================================================
    main_window.show()

    sys.exit(app.exec())
