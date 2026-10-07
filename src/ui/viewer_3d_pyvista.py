# ============================================================
# FICHIER        : viewer_3d_pyvista.py
# EMPLACEMENT    : src/ui/viewer_3d_pyvista.py
# ------------------------------------------------------------
# RÔLE DU FICHIER :
# Ce fichier implémente un viewer 3D basé sur PyVista,
# intégré dans une interface Qt (PySide6).
#
# Il est responsable de :
# - l’initialisation du moteur de rendu 3D
# - l’intégration du rendu PyVista dans un widget Qt
# - le chargement et l’affichage de modèles 3D (OBJ)
# - l’application optionnelle de textures
#
# Ce viewer constitue la couche de visualisation 3D
# de l’application, appelée par la fenêtre principale.
#
# DÉPENDANCES EXTERNES :
# - PySide6 (UI Qt)
# - PyVista (visualisation scientifique 3D)
# - pyvistaqt (pont Qt ↔ PyVista)
# - NumPy (prévu pour les traitements géométriques futurs)
#
# DÉPENDANCES INTERNES :
# - core.viewer_interface.Viewer3DInterface
#
# ARCHITECTURE :
# - Cette classe implémente une interface générique de viewer 3D
# - Elle permet ultérieurement de changer de moteur 3D
#   sans modifier le reste de l’application
# 
# GESTION DES COULEURS PAR ÉTAT
# =========================================================
# Cette table centralise l’aspect graphique des landmarks selon leur état métier.
# Elle permet de :
# - garder un code cohérent pour l’affichage
# - facilement changer la couleur / taille des points
# - intégrer la logique de sélection, validation et rejet

# -------------------------
# IMPORTS QT – WIDGETS
# -------------------------
from PySide6.QtWidgets import QVBoxLayout, QLabel
# QVBoxLayout : gestion de la disposition verticale du widget
# QLabel      : utilisé pour le mode fallback (message d’erreur)

from PySide6.QtCore import Qt, Signal
# Qt fournit les constantes d’alignement et de comportement UI


# -------------------------
# IMPORT NUMPY
# -------------------------
import numpy as np
# NumPy est importé pour des usages futurs :
# - calculs géométriques
# - manipulation de coordonnées 3D
# - landmarks, distances, transformations

# -------------------------
# IMPORTS PYVISTA (OPTIONNELS)
# -------------------------
try:
    import pyvista as pv
    # PyVista : moteur de visualisation 3D basé sur VTK

    from pyvistaqt import QtInteractor
    # QtInteractor : composant permettant
    # d’intégrer PyVista dans une application Qt

    PYVISTA_AVAILABLE = True
    # Indicateur global signalant que PyVista est utilisable

except Exception:
    PYVISTA_AVAILABLE = False
    # En cas d’échec (dépendance manquante, erreur binaire, etc.)
    # l’application bascule automatiquement en mode fallback


# -------------------------
# IMPORT INTERFACE ABSTRAITE
# -------------------------
from core.viewer_interface import Viewer3DInterface
from ui.measurement_annotations import MeasurementAnnotations
from ui.annotations import LandmarkAnnotations
from core.measurement_controller import MeasurementController
# Viewer3DInterface définit le contrat minimal
# que tout viewer 3D doit respecter dans l’application :
# - chargement de modèle
# - nettoyage de scène
# - intégration Qt cohérente

 # ==============================
    # Conversion monde -> pixel pour PyVista/VTK
    # ==============================
# ============================================================
# CLASSE : Viewer3DPyVista
# ============================================================
class Viewer3DPyVista(Viewer3DInterface):
    """
    Viewer 3D basé sur PyVista.

     Responsabilités UNIQUES :
    - Initialiser PyVista dans Qt
    - Charger et afficher un mesh
    - Appliquer une texture optionnelle
    - Gérer la caméra et le rendu

    Toute interaction (souris, picking, annotations)
    est volontairement exclue de cette classe.
    """

    # 🔹 SIGNALS QT
    
    mesh_ready = Signal()

        
    def __init__(self, parent=None):
        """
        Constructeur du viewer 3D.

        Paramètre :
        - parent : widget Qt parent (généralement MainWindow)
        """

        super().__init__(parent)
        # Initialisation de la classe abstraite Viewer3DInterface

        # ----------------------------------------------------
        # LAYOUT PRINCIPAL
        # ----------------------------------------------------
        self.layout = QVBoxLayout(self)
        # Le viewer occupe tout l’espace disponible
        # dans son widget parent

        self.layout.setContentsMargins(0, 0, 0, 0)
        # Suppression des marges pour un rendu plein écran
      
        # ----------------------------------------------------
        # ATTRIBUTS PRINCIPAUX DU VIEWER
        # ----------------------------------------------------
        self.plotter: QtInteractor | None = None
        # plotter correspond à l’instance PyVista QtInteractor

        self.mesh = None
        self.mesh_actor = None
        
        # mesh contient le modèle 3D chargé (OBJ)
        self._mesh_ready = False

        self.texture = None
        # texture contient la texture associée au modèle (si présente)


      
        # ----------------------------------------------------
        # INITIALISATION CONDITIONNELLE DE PYVISTA
        # ----------------------------------------------------
        if PYVISTA_AVAILABLE:
            try:
                self._init_3d()
                # Initialisation normale du viewer 3D
            except Exception as e:
                # En cas d’erreur interne à PyVista
                self._init_fallback(str(e))
        else:
            # PyVista non disponible sur le système
            self._init_fallback("PyVista non disponible")


    # =========================================================
    # INITIALISATION DU VIEWER 3D
    # =========================================================
    def _init_3d(self):
        """
        Initialise le moteur de rendu PyVista
        et l’intègre dans l’interface Qt.
        """

        pv.global_theme.allow_empty_mesh = True
        # Autorise l’existence d’un plotter sans mesh
        # (important lors des phases de chargement)

        self.plotter = QtInteractor(self)
        # Création du composant PyVista intégré à Qt

        self.layout.addWidget(self.plotter.interactor)
        # Insertion du widget de rendu dans le layout Qt

        self.plotter.set_background("white")
        # Définition du fond du viewer (lisible pour l’ostéologie)

        self.plotter.add_text(
            "Viewer 3D (PyVista)",
            position="upper_left",
            font_size=10
        )
        # Texte informatif affiché dans le viewer
        # (utile en phase de développement)
       
     # =========================================================
    # MODE FALLBACK (ERREUR / PYVISTA INDISPONIBLE)
    # =========================================================
    def _init_fallback(self, message):
        """
        Initialise un affichage de secours lorsque
        le viewer 3D ne peut pas être chargé.
        """

        label = QLabel("Viewer 3D indisponible\n\n" + message)
        # Message explicite affiché à l’utilisateur

        label.setAlignment(Qt.AlignCenter)
        # Centrage du texte dans le widget

        label.setStyleSheet(
            "color: red; font-weight: bold;"
        )
        # Mise en évidence visuelle de l’erreur

        self.layout.addWidget(label)
        # Insertion du message dans le layout

        self.plotter = None
        # Indique explicitement que le viewer 3D est inactif

    # =========================================================
    # CHARGEMENT D’UN MODÈLE 3D
    # =========================================================
    def load_model(self, obj_path: str, texture_path: str | None = None):
        """
        Charge un modèle 3D au format OBJ,
        avec une texture optionnelle.

        Paramètres :
        - obj_path     : chemin vers le fichier OBJ
        - texture_path: chemin vers l image de texture (optionnel)
        """

        if self.plotter is None:
            # Si le viewer n’est pas initialisé
            return


        # ----------------------------------------------------
        # NETTOYAGE DE LA SCÈNE AVANT CHARGEMENT
        # ----------------------------------------------------
        self.clear_scene()
        # Suppression de tout objet précédemment affiché


        # ----------------------------------------------------
        # LECTURE DU MODÈLE 3D
        # ----------------------------------------------------
        self.mesh = pv.read(obj_path)
        # Chargement du fichier OBJ via PyVista

        # ----------------------------------------------------
        # APPLICATION DE LA TEXTURE (SI PRÉSENTE)
        # ----------------------------------------------------

        if texture_path:
            self.texture = pv.read_texture(texture_path)
            # 🟢 On stocke le mesh_actor pour le picking
            self.mesh_actor = self.plotter.add_mesh(
                self.mesh,
                texture=self.texture,
                name="model_mesh"
            )
        else:
            self.mesh_actor = self.plotter.add_mesh(
                self.mesh,
                color="lightgray",
                name="model_mesh"
            )

            # Affichage du mesh sans texture
            # Couleur neutre adaptée aux analyses visuelles

        self.plotter.reset_camera()
        self.plotter.render()

        # 🔔 Notifier l’extérieur que le viewer est prêt
        self.mesh_ready.emit()


    # =========================================================
    # NETTOYAGE DE LA SCÈNE
    # =========================================================
    def clear_scene(self):
        """
        Supprime tous les éléments présents dans le viewer.
        """

        if self.plotter:
            self.plotter.clear()
            # Nettoyage complet de la scène PyVista
