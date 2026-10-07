# -*- coding: utf-8 -*-
# test_viewer_with_ui.py

import sys
from pathlib import Path
from PySide6.QtWidgets import QApplication, QWidget, QVBoxLayout, QPushButton
from PySide6.QtCore import QTimer

# Ajout du dossier src/ au PYTHONPATH
sys.path.append(str(Path(__file__).resolve().parents[1]))

from ui.viewer_3d_pyvista import Viewer3DPyVista
from models.landmark_templates import SKULL_TEMPLATE


class TestWindow(QWidget):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Test Viewer 3D + Bouton")

        # Layout vertical
        layout = QVBoxLayout(self)

        # Viewer 3D
        self.viewer = Viewer3DPyVista(self)
        layout.addWidget(self.viewer)

        # Bouton pour valider le landmark sélectionné
        self.validate_btn = QPushButton("Valider Landmark")
        self.cancel_btn = QPushButton("Annuler ajustement")
        self.save_btn = QPushButton("Sauvegarder")

        layout.addWidget(self.validate_btn)
        layout.addWidget(self.cancel_btn)
        layout.addWidget(self.save_btn)


        self.validate_btn.clicked.connect(self.validate_landmark)

        self.validate_btn.clicked.connect(self.viewer.validate_selected_landmark)
        self.cancel_btn.clicked.connect(self.viewer.cancel_landmark_adjustment)
        self.save_btn.clicked.connect(self.viewer.save_validated_landmarks)

        # Charger un mesh 3D
        mesh_path = "src/data/tete.obj"
        texture_path = "src/data/tete.jpg"
        self.viewer.load_model(mesh_path, texture_path)

        self.viewer.mesh_ready.connect(self._on_mesh_ready)

        #Affichage du template
        self.viewer.display_landmark_template(SKULL_TEMPLATE)
        

       # Activation du picking
       # self.viewer.plotter.disable_picking()
       # self.viewer.enable_landmark_picking()
        

       # self.viewer.enable_landmark_drag()

        # Signal pour debug
        self.viewer.landmark_selected.connect(self.on_landmark_selected)

        # Validation automatique d’un landmark après 3s (pour test)
        QTimer.singleShot(3000, self.auto_validate)

    def _on_mesh_ready(self):
        print("✅ Mesh prêt – initialisation landmarks et interactions")

        # Affichage du template
        self.viewer.display_landmark_template(SKULL_TEMPLATE)

        # Activation interactions
        self.viewer.enable_landmark_picking()
        self.viewer.enable_landmark_hover()

    def on_landmark_selected(self, selected):
        if selected:
            print(f"✅ Landmark sélectionné : {self.viewer.selected_landmark.name}")
        else:
            print("❌ Aucun landmark sélectionné")

    def validate_landmark(self):
        """Bouton : valide le landmark sélectionné"""
        if self.viewer.validate_selected_landmark():
            print("✅ Landmark validé via le bouton")
        else:
            print("❌ Aucun landmark à valider")

    def auto_validate(self):
        """Validation automatique pour test"""
        lm = SKULL_TEMPLATE.all()[0]  # ex: Nasion
        lm.state = "validated"
        self.viewer.refresh_landmarks()
        print("⚡ Landmark auto-validé (vert)")


if __name__ == "__main__":
    app = QApplication(sys.argv)
    win = TestWindow()
    win.resize(800, 600)
    win.show()
    sys.exit(app.exec())
