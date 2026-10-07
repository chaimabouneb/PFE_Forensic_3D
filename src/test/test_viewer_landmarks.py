# -*- coding: utf-8 -*-
# ============================================================
# FICHIER        : test_viewer_landmarks.py
# EMPLACEMENT    : src/test/
# ------------------------------------------------------------
# TEST INTERACTIF :
# - Affiche un mesh 3D
# - Ajoute deux templates de landmarks
# - V�rifie les couleurs par �tat
# - Active la s�lection d�un landmark par clic souris
# - Supprime le premier template apr�s 5 secondes
# - Rafra�chit dynamiquement la sc�ne
# ============================================================

import sys
from pathlib import Path
from PySide6.QtWidgets import QApplication
from PySide6.QtCore import QTimer

# Ajout du dossier src/ au PYTHONPATH
sys.path.append(str(Path(__file__).resolve().parents[1]))

from ui.viewer_3d_pyvista import Viewer3DPyVista
from models.landmark_templates import SKULL_TEMPLATE



# ============================================================
# SCRIPT DE TEST
# ============================================================
if __name__ == "__main__":
    app = QApplication(sys.argv)

    viewer = Viewer3DPyVista()
    viewer.show()

    # Charger un mesh 3D
    # mesh_path = "src/data/tete.obj"  # remplacer par votre fichier OBJ
    # viewer.load_model(mesh_path)

    mesh_path = "src/data/tete.obj"
    texture_path = "src/data/tete.jpg"  # ou .png selon votre cas

    viewer.load_model(mesh_path, texture_path)

    # --------------------------------------------------
    # Affichage du template
    # --------------------------------------------------

    viewer.display_landmark_template(SKULL_TEMPLATE)

    print("Survolez un landmark : Nasion, Bregma, Prosthion, ...")
    print("Cliquez sur un landmark pour le sélectionner (jaune)")

    # --------------------------------------------------
    # Activation du picking interactif
    # --------------------------------------------------
    viewer.plotter.disable_picking()
    viewer.enable_landmark_picking()
    print("?? Cliquez sur un landmark pour le selectionner (il devient jaune)")

    # --------------------------------------------------
    # Vérification du signal landmark_selected
    # --------------------------------------------------
    def on_landmark_selected(selected):
        if selected:
            print(f"✅ Landmark sélectionné : {viewer.selected_landmark.name}")
        else:
            print("❌ Aucun landmark sélectionné")

    viewer.landmark_selected.connect(on_landmark_selected)

    # ----------------------------------------------------
    # 3?? Modifier l��tat d�un landmark pour tester les couleurs
    # ----------------------------------------------------
    # Apr�s 3 secondes, on valide un landmark du template1
    def validate_landmark():
       # lm = template1.all()[0]  # LM1
        lm = SKULL_TEMPLATE.all()[0]  # ex: Nasion
        lm.state = "validated"
        viewer.refresh_landmarks()
        print("? Landmark LM1 valid� (vert)")

    QTimer.singleShot(3000, validate_landmark)


    # ============================================================
    # LANCEMENT DE L�APPLICATION
    # ============================================================
    sys.exit(app.exec())
