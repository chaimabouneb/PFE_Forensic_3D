
# -*- coding: utf-8 -*-
# ============================================================
# FICHIER        : main_window.py
# EMPLACEMENT    : src/ui/main_window.py
# ------------------------------------------------------------
# RÔLE DU FICHIER :
# Ce fichier définit la fenêtre principale (MainWindow) de
# l’application Forensic 3D Tool.
#
# Il constitue le cœur de l’interface utilisateur et assure :
# - l’organisation globale de l’UI (viewer central, docks, menus)
# - la gestion des interactions utilisateur de haut niveau
# - le lien entre les actions UI et le viewer 3D
#
# Cette classe ne contient pas de logique 3D directe :
# elle délègue toute visualisation et manipulation au viewer.
#
# DÉPENDANCES EXTERNES :
# - PySide6.QtWidgets : composants graphiques Qt
# - PySide6.QtGui     : actions et éléments UI
# - PySide6.QtCore    : gestion des zones et signaux
#
# DÉPENDANCES INTERNES :
# - ui.viewer_3d_pyvista.Viewer3DPyVista : viewer 3D central
#
# ARCHITECTURE :
# MainWindow agit comme :
# - contrôleur UI principal
# - point de convergence des menus, docks et viewers
# ============================================================


# -------------------------
# IMPORTS QT – WIDGETS
# -------------------------
from PySide6.QtWidgets import (
    QMainWindow,
    QWidget,
    QHBoxLayout,
    QVBoxLayout,
    QListWidget,
    QStackedWidget,
    QLabel,
    QStatusBar,
    QFileDialog,     
    QMessageBox,
    QPushButton   
)


# QMainWindow : fenêtre principale avec support natif des menus,
#               docks et status bar
# QDockWidget : panneaux latéraux détachables
# QFileDialog : boîtes de dialogue de sélection de fichiers
# QMessageBox : affichage des messages d’erreur
# QListWidget : liste simple d’outils (dock latéral)


# -------------------------
# IMPORTS QT – UI & CORE
# -------------------------
from PySide6.QtGui import QAction
# QAction représente une action utilisateur déclenchable
# depuis un menu, une barre d’outils ou un raccourci clavier

from PySide6.QtCore import Qt
# Qt fournit les constantes globales :
# - positionnement des docks
# - alignements
# - comportements standards

from PySide6.QtWidgets import QSizePolicy

# -------------------------
# IMPORT DU VIEWER 3D
# -------------------------
from ui.viewer_3d_pyvista import Viewer3DPyVista
from ui.annotations import LandmarkAnnotations
from ui.panels.os_type_panel import OsTypePanel
from models.landmark_templates import LANDMARK_TEMPLATES
from core.measurement_controller import MeasurementController
from ui.measurement_annotations import MeasurementAnnotations
from ui.panels.measurement_table_panel import MeasurementTablePanel
from models.measurement_templates import MEASUREMENT_TEMPLATES
from ui.panels.landmark_table_panel import LandmarkTablePanel
from ui.picking_manager import PickingManager
from ui.mouse_controller import MouseController

# Viewer3DPyVista est le composant responsable de :
# - l’affichage du modèle 3D
# - la gestion du rendu PyVista
# - le chargement des fichiers OBJ et textures

OS_TO_TEMPLATE_KEY = {
    "crane": "SKULL",
}
# ============================================================
# CLASSE PRINCIPALE : MainWindow
# ============================================================
class MainWindow(QMainWindow):
    """
    Fenêtre principale de l’application.

    Elle hérite de QMainWindow afin de bénéficier nativement :
    - d’un widget central
    - de menus
    - de docks latéraux
    - d’une barre de statut
    """

    def __init__(self, user: str, role: str):
        """
        Constructeur de la fenêtre principale.

        Paramètres :
        - user : nom de l’utilisateur connecté
        - role : rôle ou niveau d’autorisation
        """
        self.current_os: str | None = None
      
        super().__init__()
        # Initialisation de la classe parente QMainWindow

        # ----------------------------------------------------
        # CONTEXTE UTILISATEUR
        # ----------------------------------------------------
        self.user = user
        self.role = role
        # Ces attributs permettent :
        # - d’afficher l’identité utilisateur
        # - d’adapter ultérieurement les droits d’accès

              
        # ----------------------------------------------------
        # PARAMÈTRES GÉNÉRAUX DE LA FENÊTRE
        # ----------------------------------------------------
        self.setWindowTitle("Forensic 3D Tool")
        # Titre affiché dans la barre de la fenêtre

        self.resize(1300, 850)
        # Dimensions initiales de la fenêtre
        # adaptées à un usage professionnel (viewer 3D + docks)

        # ==============================
        # Zone 1 — Menu bar
        # ==============================
        self._create_menu_bar()

        # ==============================
        # Zone centrale
        # ==============================
        central = QWidget()
        self.setCentralWidget(central)

        main_layout = QHBoxLayout(central)
        main_layout.setContentsMargins(4, 4, 4, 4)

        # ==============================
        # Zone 2 — Panneau latéral gauche (conteneur)
        # ==============================
        LEFT_WIDTH = 320  # ou 340 si tu veux plus confortable
        left_container = QWidget()
        left_container.setFixedWidth(LEFT_WIDTH)

        left_layout = QVBoxLayout(left_container)
        left_layout.setContentsMargins(0, 0, 0, 0)
        left_layout.setSpacing(4)
        left_layout.setAlignment(Qt.AlignTop)
        # --- Navigation ---
        self.left_panel = QListWidget()
        self.left_panel.addItems([
            "Type d’OS",
            "Pré-traitement",
            "Landmarks",
            "Mesures"
        ])

        self.left_panel.setFixedHeight(100)
        self.left_panel.setVerticalScrollBarPolicy(Qt.ScrollBarAlwaysOff)

        self.left_panel.setFixedWidth(LEFT_WIDTH)
       # left_layout.addWidget(self.left_panel)
        left_layout.addWidget(self.left_panel, alignment=Qt.AlignTop)
        # --- Tableau des landmarks ---
        self.landmark_table = LandmarkTablePanel()
        self.landmark_table.setVisible(False)
        #left_layout.addWidget(self.landmark_table)
        left_layout.addWidget(self.landmark_table, stretch=2)
        # --- Tableau des mesures ---
        self.measurement_table = MeasurementTablePanel()
        self.measurement_table.setVisible(False)  # caché tant qu’aucun OS

        left_layout.addWidget(self.measurement_table, stretch=1)
        main_layout.addWidget(left_container)

        # ==============================
        # Zone droite (context + viewer)
        # ==============================
        right_panel = QWidget()
        right_layout = QVBoxLayout(right_panel)
        right_layout.setContentsMargins(0, 0, 0, 0)
        right_layout.setSpacing(4)
        # ==============================
        # Zone 3 — Panneau contextuel
        # ==============================
        self.context_panel = QStackedWidget()
        self.context_panel.setFixedHeight(100)
        self.context_panel.setCurrentIndex(0)

        # Pages vides (placeholders)
        # Types d'OS panel
        self.os_type_panel = OsTypePanel()
        self.context_panel.addWidget(self.os_type_panel)
        self.os_type_panel.os_selected.connect(self.on_os_selected)
        # pretraitement panel
        self.context_panel.addWidget(self._build_placeholder("Pré-traitement"))
        # landmarks pannel
        self.context_panel.addWidget(self._build_landmarks_panel())     
        self.context_panel.addWidget(self._build_measure_panel())

        right_layout.addWidget(self.context_panel)
        
        # ==============================
        # Panneau Mesures
        # ==============================
        #  title = QLabel("Mesures ostéométriques")
        # title.setStyleSheet("font-size: 14px; font-weight: bold;")
        self.measurement_table.measurement_selected_callback = self.on_measurement_selected

        # ==============================
        # Viewer 3D
        # ==============================
        self.viewer = Viewer3DPyVista()
        self.plotter = self.viewer.plotter

        right_layout.addWidget(self.viewer, stretch=1)

        main_layout.addWidget(right_panel, stretch=1)

        # Landmarks (UI)
        self.landmark_annotations = LandmarkAnnotations(self.plotter)

        # Mesures (UI)
        self.measurement_annotations = MeasurementAnnotations(self.plotter)
       
        # Contrôleur métier
        # Contrôleur métier (UTILISE LA TABLE EXISTANTE)
        self.measurement_controller = MeasurementController(
            self.landmark_annotations,
            self.measurement_annotations,
            self.measurement_table   # ← celle du panneau gauche
        )

        self.viewer.mesh_ready.connect(self.setup_interaction_pipeline)
       

        # ==============================
        # Zone 4 — Barre de statut
        # ==============================
        self.status = QStatusBar()
        self.setStatusBar(self.status)
        self.status.showMessage("Prêt. Veuillez charger un modèle 3D.")

        # ==============================
        # Connexions UI (navigation)
        # ==============================

        self.left_panel.currentRowChanged.connect(self.on_navigation_changed)

        self.measurement_table.controller = self.measurement_controller
        self.clear_measure_btn.clicked.connect(self.measurement_table.clear_selected_measurement)

        # --------------------------------------------------
        # Menu bar
        # --------------------------------------------------
    def _create_menu_bar(self):
        menubar = self.menuBar()

        # --- Menu Fichier ---
        menu_file = menubar.addMenu("File")

        # Action Importer modèle
        action_import = QAction("Importer modèle", self)
        action_import.triggered.connect(self.import_model)
        menu_file.addAction(action_import)

        menu_file.addSeparator()

        # Action Quitter
        action_quit = QAction("Quitter", self)
        action_quit.triggered.connect(self.close)
        menu_file.addAction(action_quit)

        # --- autres menus ---
        menubar.addMenu("Edit")
        menubar.addMenu("Selection")
        menubar.addMenu("View")
        menubar.addMenu("Help")

        # --------------------------------------------------
        # Placeholder panels
        # --------------------------------------------------
    def _build_placeholder(self, title: str) -> QWidget:
        """
        Panneau temporaire en attendant les widgets réels.
        """
        w = QWidget()
        layout = QVBoxLayout(w)

        label = QLabel(f"[ {title} ]")
        label.setStyleSheet(
                "font-size: 16px; font-weight: bold; color: #444;"
         )

        hint = QLabel("Contenu à implémenter")
        hint.setStyleSheet("color: #777;")

        layout.addWidget(label)
        layout.addWidget(hint)
        layout.addStretch()

        return w

    def _build_landmarks_panel(self) -> QWidget:
        w = QWidget()
        layout = QVBoxLayout(w)

        title = QLabel("Landmarks")
        title.setStyleSheet("font-size: 14px; font-weight: bold;")

        self.btn_adjust = QPushButton("Mode ajustement")

        self.btn_adjust.setCheckable(True)
        self.btn_adjust.setFixedHeight(35)
        
        # ✅ taille compacte
        self.btn_adjust.setSizePolicy(QSizePolicy.Fixed, QSizePolicy.Fixed)
        self.btn_adjust.adjustSize()
        # ✅ STYLE VISUEL
        self.btn_adjust.setStyleSheet("""
            QPushButton {
                padding: 6px 12px;
                border-radius: 6px;
                background-color: #2c2c2c;
                color: white;
                border: 1px solid #555;
            }
            QPushButton:hover {
                background-color: #3a3a3a;
            }
            QPushButton:checked {
                background-color: #28a745;
                border: 2px solid #5cd65c;
                font-weight: bold;
            }
        """)
        
        layout.addWidget(title)
        layout.addWidget(self.btn_adjust, alignment=Qt.AlignLeft)
        layout.addStretch()

        self.btn_adjust.clicked.connect(self.toggle_adjust_mode)

        return w
    
    def _build_measure_panel(self) -> QWidget:
        w = QWidget()
        main_layout = QVBoxLayout(w)

        # 🔹 Titre
        title = QLabel("Mesures")
        title.setStyleSheet("font-size: 14px; font-weight: bold;")
        main_layout.addWidget(title)

        # 🔹 Layout horizontal pour les boutons
        btn_layout = QHBoxLayout()
        btn_layout.setSpacing(10)  # distance entre les boutons

        # 🔹 Bouton Mode mesure
        self.btn_measure = QPushButton("Mode mesure")
        self.btn_measure.setCheckable(True)
        self.btn_measure.setFixedHeight(35)
        self.btn_measure.setSizePolicy(QSizePolicy.Fixed, QSizePolicy.Fixed)
        self.btn_measure.adjustSize()
        self.btn_measure.setStyleSheet("""
            QPushButton {
                padding: 6px 12px;
                border-radius: 6px;
                background-color: #2c2c2c;
                color: white;
                border: 1px solid #555;
            }
            QPushButton:hover {
                background-color: #3a3a3a;
            }
            QPushButton:checked {
                background-color: #0078d7;
                border: 2px solid #00aaff;
                font-weight: bold;
            }
        """)
        self.btn_measure.clicked.connect(self.toggle_measure_mode)

        # 🔹 Bouton Effacer mesure
        self.clear_measure_btn = QPushButton("Effacer mesure")
        self.clear_measure_btn.setFixedHeight(35)
        self.clear_measure_btn.setSizePolicy(QSizePolicy.Fixed, QSizePolicy.Fixed)
        self.clear_measure_btn.clicked.connect(self.measurement_table.clear_selected_measurement)

        # 🔹 Ajouter les deux boutons dans le layout horizontal
        btn_layout.addWidget(self.btn_measure)
        btn_layout.addWidget(self.clear_measure_btn)
        btn_layout.addStretch()  # pousse les boutons vers la gauche

        # 🔹 Ajouter le layout horizontal au layout principal
        main_layout.addLayout(btn_layout)

        # 🔹 Étirement pour occuper l'espace restant
        main_layout.addStretch()

        return w

    def toggle_adjust_mode(self):
        if not hasattr(self, "picking_manager"):
            return
        active = self.btn_adjust.isChecked()
        if active:
            success = self.picking_manager.enter_adjust_mode()

            if success:
                self.btn_adjust.setText("Adjust ON")
                self.statusBar().showMessage("Mode ajustement activé", 3000)
            else:
                self.statusBar().showMessage(
                    "Sélectionnez un landmark avant d'activer l’ajustement",
                    4000
                )
                self.btn_adjust.setChecked(False)
        else:
            self.btn_adjust.setText("Adjust OFF")
            self.picking_manager.exit_adjust_mode()
            self.statusBar().showMessage("Mode ajustement désactivé", 3000)


    def on_os_selected(self, os_name: str):
        os_name = os_name.strip()

        # ❌ RÈGLE FORENSIC : mesures existantes
        if self.measurement_controller.has_measurements():
            self.statusBar().showMessage(
                "Impossible de changer le type d’OS : des mesures existent.",
                5000
            )

            # ↩️ revenir à l’ancien bouton
            self.os_type_panel.blockSignals(True)
            self.os_type_panel.select_os(self.current_os)
            self.os_type_panel.blockSignals(False)
            return

        # ✔ OK → changement accepté
        self.current_os = os_name

        self.statusBar().showMessage(
            f"Type d’OS sélectionné : {os_name}",
            3000
        )

        # Masquer la table tant que l'utilisateur
        # n'est pas sur l'onglet "Mesures"
        self.measurement_table.setVisible(False)

        # Forcer la navigation sur "Type d’OS"
        self.left_panel.setCurrentRow(0)

        # Réinitialiser complètement les anciennes mesures
        self.measurement_table.clear()

        if self.viewer.mesh is not None and self.viewer.mesh_actor is not None and self.landmark_annotations._mesh_ready:
            self.load_landmarks_for_os(os_name)
        else:
            print("[DEBUG] Mesh non prêt, les landmarks seront chargés après")


    def load_landmarks_for_os(self, os_name: str):

        print("[DEBUG] OS demandé :", os_name)
        # 🔥 NORMALISATION
        os_key = os_name.strip().lower()

        template_key = OS_TO_TEMPLATE_KEY.get(os_key)

        print("[DEBUG] Clé normalisée :", os_key)
        print("[DEBUG] Templates disponibles :", list(LANDMARK_TEMPLATES.keys()))

       
        if self.viewer.mesh is None:
            print("[DEBUG] Mesh non chargé")
            return
        
        # ---------------------------
        # LANDMARKS
        # ---------------------------

        template = LANDMARK_TEMPLATES.get(template_key)

        if template:
            print("[DEBUG] Template trouvé :", os_key)
            self.landmark_annotations.clear_landmark_templates()
            self.landmark_annotations.display_landmark_template(template)

            projected_set = self.landmark_annotations.get_current_landmarks()
            self.landmark_table.load_landmark_set(projected_set)

        else:
                print("[DEBUG] Template NON trouvé pour :", os_key)
                self.statusBar().showMessage(
                    f"Aucun template de landmarks pour {os_name}",
                    5000
                )
                return
        # ---------------------------
        # MESURES
        # ---------------------------

        measurement_set = MEASUREMENT_TEMPLATES.get(os_key)
        print("[DEBUG] measurement_set =", measurement_set)
        if measurement_set:
            self.measurement_table.load_measurement_set(measurement_set)
            self.measurement_controller.measurement_set = measurement_set  
            # 🔥 Calcul automatique des mesures

            self.measurement_table.setVisible(True)
        else:
            self.statusBar().showMessage(
            f"Aucun jeu de mesures défini pour {os_name}",
            5000
        )   

             
    def import_model(self):
            """
            Ouvre les boîtes de dialogue pour importer un modèle OBJ
            avec texture optionnelle, et charge le modèle dans le viewer.
            """
            # Sélection du fichier OBJ
            obj_path, _ = QFileDialog.getOpenFileName(
                self,
                "Importer un modèle 3D",
                "",
                "Fichiers OBJ (*.obj)"
            )
            if not obj_path:
                return  # annulation

            # Sélection optionnelle de la texture
            texture_path, _ = QFileDialog.getOpenFileName(
                self,
                "Texture (optionnelle)",
                "",
                "Images (*.jpg *.png)"
            )
            if texture_path == "":
                texture_path = None

            try:
               
                # --- délégation au viewer 3D ---
                self.viewer.load_model(obj_path, texture_path)
                self.statusBar().showMessage(f"Modèle chargé : {obj_path}", 3000)

            except Exception as e:
                QMessageBox.critical(self, "Erreur", f"Impossible de charger le modèle :\n{str(e)}")   

    def on_navigation_changed(self, index: int):
        """
        Gère le changement de panneau de navigation
        et la visibilité du tableau des mesures.
        """

        # Changer le panneau contextuel
        self.context_panel.setCurrentIndex(index)

       # Index correspondant à "landmark"
        LANDMARKS_INDEX = 2
        
        # Index correspondant à "Mesures"
        MESURES_INDEX = 3

        # Landmarks
        if index == LANDMARKS_INDEX and self.current_os is not None:
            self.landmark_table.setVisible(True)
        else:
            self.landmark_table.setVisible(False)


        # Mesures
        if index == MESURES_INDEX and self.current_os is not None:
            # Afficher seulement si un OS est sélectionné
            self.measurement_table.setVisible(True)
        else:
            self.measurement_table.setVisible(False)      

        

    def setup_interaction_pipeline(self):
        """
        Initialise toute la chaîne d’interaction 3D
        après chargement du modèle.
        """
        print("[DEBUG] Pipeline interaction initialisé")

        if self.viewer.mesh is None or self.viewer.mesh_actor is None:
            return

        # 🔹 Mise à jour mesh côté annotations
        self.landmark_annotations.set_mesh(self.viewer.mesh)
        self.measurement_annotations.set_mesh(self.viewer.mesh)

        # 🔥 RECHARGER les landmarks si OS déjà choisi
        if self.current_os:
            print(f"[DEBUG] Chargement des landmarks pour OS: {self.current_os}")
            self.load_landmarks_for_os(self.current_os)

        # 🔹 Picking Manager
        self.picking_manager = PickingManager(
            self.landmark_annotations,
            measurement_controller=self.measurement_controller
        )

        # 🔹 Mouse Controller
        self.mouse_controller = MouseController(
            self.plotter,
            self.picking_manager,
            mesh_actor=self.viewer.mesh_actor
        )

        self.mouse_controller.enable()

        self.statusBar().showMessage("Interaction 3D activée", 3000)


    def toggle_measure_mode(self):
        if not hasattr(self, "measurement_controller"):
            return
        
        active = self.btn_measure.isChecked()
        if active:
            self.btn_measure.setText("Mesure ON")
            self.statusBar().showMessage("Mode mesure activé", 2000)
            self.measurement_controller.enter_measure_mode()
        else:
            self.btn_measure.setText("Mesure OFF")
            self.measurement_controller.exit_measure_mode()
            self.landmark_annotations.clear_highlight()  # 🔥 RESET
            self.statusBar().showMessage("Mode mesure désactivé", 3000)

    def on_measurement_selected(self, code: str):
        print(f"[DEBUG] Mesure sélectionnée : {code}")

        # 🔹 Activer la mesure
        self.measurement_controller.set_active_measurement(code)

        # 🔹 Récupérer les landmarks nécessaires
        landmarks = self.measurement_controller.get_landmarks_for_measurement(code)

        # 🔹 initialiser guidage intelligent
        self.measurement_controller.expected_landmarks = landmarks
        self.measurement_controller.current_index = 0

        # 🔹 Guidage visuel
        # self.landmark_annotations.highlight_landmarks_for_measurement(landmarks)
        self.landmark_annotations.highlight_guided_landmarks(landmarks, current_index=0)
        # 🔹 Feedback utilisateur
        self.statusBar().showMessage(
            f"Sélectionnez {len(landmarks)} landmarks pour la mesure {code}",
            4000
    )