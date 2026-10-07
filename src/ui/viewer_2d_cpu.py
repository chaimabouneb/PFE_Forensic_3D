# ============================================================
# FICHIER        : viewer_2d_cpu.py
# EMPLACEMENT    : src/ui/viewer_2d_cpu.py
# ------------------------------------------------------------
# RÔLE DU FICHIER :
# Ce fichier implémente un viewer 2D simulant un affichage 3D
# minimal pour les stations limitées où PyVista ou Qt3D ne sont pas disponibles.
#
# Fonctionnalités principales :
# - Affichage d’un modèle via une image fixe (texture ou OBJ)
# - Simulation d’un zoom et rotation via la souris et le clavier
# - Réinitialisation de la vue
#
# DÉPENDANCES EXTERNES :
# - PySide6.QtWidgets : composants graphiques Qt
# - PySide6.QtGui     : gestion des images et transformations
# - PySide6.QtCore    : constantes et événements
#
# DÉPENDANCES INTERNES :
# - core.viewer_interface.Viewer3DInterface
# ============================================================

# -------------------------
# IMPORTS QT
# -------------------------
from PySide6.QtWidgets import QVBoxLayout, QLabel, QGraphicsView, QGraphicsScene, QGraphicsPixmapItem
from PySide6.QtGui import QPixmap, QTransform
from PySide6.QtCore import Qt
from core.viewer_interface import Viewer3DInterface


# ============================================================
# CLASSE : Viewer2DCPU
# ============================================================
class Viewer2DCPU(Viewer3DInterface):
    """
    Viewer 2D simulant un affichage 3D minimal.

    Fonctionnalités :
    - Affichage d’un modèle via image fixe (texture ou secours)
    - Zoom avec molette de la souris
    - Rotation avec touches clavier (R/L)
    - Réinitialisation de la vue
    """

    def __init__(self, parent=None):
        """
        Constructeur du viewer 2D CPU.
        """
        super().__init__(parent)

        # ----------------------------------------------------
        # LAYOUT PRINCIPAL
        # ----------------------------------------------------
        self.layout = QVBoxLayout(self)
        self.layout.setContentsMargins(0, 0, 0, 0)
        # Suppression des marges pour maximiser la zone d’affichage

        # ----------------------------------------------------
        # MESSAGE PAR DÉFAUT
        # ----------------------------------------------------
        self.label = QLabel("Viewer 2D CPU (station limitée)\nAucun modèle chargé")
        self.label.setAlignment(Qt.AlignCenter)
        self.layout.addWidget(self.label)
        # Affichage initial pour informer l’utilisateur qu’aucun modèle n’est chargé

        # ----------------------------------------------------
        # SCÈNE ET VIEW
        # ----------------------------------------------------
        self.scene = QGraphicsScene(self)
        self.view = QGraphicsView(self.scene)
        self.view.setRenderHints(self.view.renderHints() | Qt.SmoothTransformation)
        self.layout.addWidget(self.view)
        self.pixmap_item = None
        # pixmap_item contiendra l’image du modèle chargé

        # ----------------------------------------------------
        # VARIABLES DE TRANSFORMATION
        # ----------------------------------------------------
        self.current_scale = 1.0
        self.current_rotation = 0.0
        # Valeurs initiales pour zoom et rotation


    # =========================================================
    # CHARGEMENT D’UN MODÈLE
    # =========================================================
    def load_model(self, model_path: str, texture_path: str | None = None):
        """
        Charge un modèle simulé via image (texture ou image secours).

        Paramètres :
        - model_path    : chemin vers le modèle OBJ ou image
        - texture_path  : chemin vers la texture optionnelle
        """
        if texture_path:
            pixmap = QPixmap(texture_path)
        else:
            pixmap = QPixmap(model_path)  # fallback si pas de texture

        if pixmap.isNull():
            # Gestion des erreurs de chargement
            self.label.setText("Impossible de charger le modèle")
            return

        # Nettoyage et ajout du pixmap à la scène
        self.scene.clear()
        self.pixmap_item = QGraphicsPixmapItem(pixmap)
        self.pixmap_item.setTransformationMode(Qt.SmoothTransformation)
        self.scene.addItem(self.pixmap_item)

        # Ajustement automatique pour tenir dans la vue
        self.view.fitInView(self.pixmap_item, Qt.KeepAspectRatio)
        self.label.hide()

        # Réinitialisation des transformations
        self.current_scale = 1.0
        self.current_rotation = 0.0


    # =========================================================
    # ZOOM AVEC LA MOLETTE
    # =========================================================
    def wheelEvent(self, event):
        """
        Zoom avant/arrière avec molette souris.

        - Zoom avant si molette vers le haut
        - Zoom arrière si molette vers le bas
        """
        if not self.pixmap_item:
            return
        zoom_factor = 1.25 if event.angleDelta().y() > 0 else 0.8
        self.current_scale *= zoom_factor
        self._apply_transform()
        event.accept()


    # =========================================================
    # ROTATION AVEC CLAVIER
    # =========================================================
    def keyPressEvent(self, event):
        """
        Rotation du modèle avec touches clavier :
        - R : rotation horaire
        - L : rotation antihoraire
        """
        if not self.pixmap_item:
            return
        if event.key() == Qt.Key_R:
            self.current_rotation += 15
            self._apply_transform()
        elif event.key() == Qt.Key_L:
            self.current_rotation -= 15
            self._apply_transform()


    # =========================================================
    # APPLICATION DES TRANSFORMATIONS
    # =========================================================
    def _apply_transform(self):
        """
        Applique la rotation et le zoom à l’image.
        """
        transform = QTransform()
        transform.rotate(self.current_rotation)
        transform.scale(self.current_scale, self.current_scale)
        self.pixmap_item.setTransform(transform)


    # =========================================================
    # RÉINITIALISATION DE LA VUE
    # =========================================================
    def reset_view(self):
        """
        Réinitialise la vue aux valeurs par défaut.
        """
        if self.pixmap_item:
            self.current_scale = 1.0
            self.current_rotation = 0.0
            self._apply_transform()
