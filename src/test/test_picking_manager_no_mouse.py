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


# ============================================================
# SCRIPT DE TEST
# ============================================================
if __name__ == "__main__":
    app = QApplication(sys.argv)

    viewer = Viewer3DPyVista()
    viewer.show()


    # Charger le modèle 3D

    mesh_path = "src/data/tete.obj"
    texture_path = "src/data/tete.jpg"  # ou .png selon votre cas

    viewer.load_model(mesh_path, texture_path)
    

    # --------------------------------------------------------
    # 2?? Annotations
    # --------------------------------------------------------
    annotations = LandmarkAnnotations(viewer.plotter)
    # --------------------------------------------------------
    # 3?? Mesh factice SIMPLE (sph�re)
    # --------------------------------------------------------
    annotations.set_mesh(viewer.mesh)
    # --------------------------------------------------------
    # 4?? Affichage des landmarks
    # --------------------------------------------------------
    annotations.display_landmark_template(SKULL_TEMPLATE)

    print("\n--- LANDMARKS INITIAUX ---")
    for lm in SKULL_TEMPLATE.all():
        print(lm.name, lm.state, lm.position)



    # --------------------------------------------------------
    # 5?? PickingManager
    # --------------------------------------------------------
    pm = PickingManager(annotations)


    # ========================================================
    # ✅ TEST 1 : PICK (SANS SOURIS, POSITION RÉELLE)
    # ========================================================
    print("\n>>> TEST PICK")

    # On récupère UN landmark réellement projeté
    template_data = annotations._landmark_templates["SKULL"]
    test_landmark = template_data["landmarks"][0]  # ex: Nasion

   # pick_pos = np.array(test_landmark.position)

    pick_pos = np.array(test_landmark.position) + np.array([0.01, 0.01, 0.01])


    print("Pick position utilisée :", pick_pos)

    picked = pm.pick(pick_pos)

    print("Picked:", picked.name if picked else None)


    # ========================================================
    # ✅ TEST 2 : DRAG
    # ========================================================
    print("\n>>> TEST DRAG")

    if pm.start_drag():
        pm.drag_to(pick_pos + np.array([1.0, 1.0, 1.0]))
        pm.drag_to(pick_pos + np.array([2.0, 2.0, 2.0]))
        pm.end_drag()
    else:
        print("❌ Drag non démarré (aucun landmark sélectionné)")

    # --------------------------------------------------------
    # �tat final
    # --------------------------------------------------------
   
    print("\n--- ETAT FINAL (LANDMARKS PROJETÉS RÉELS) ---")

    for lm in annotations._landmark_templates["SKULL"]["landmarks"]:
        print(lm.name, lm.state, lm.position)

    # --------------------------------------------------------
    print("\n? Test termin� � Fermez la fen�tre PyVista")
    sys.exit(app.exec())
