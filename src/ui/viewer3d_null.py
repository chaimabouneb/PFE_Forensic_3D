# ============================================================
# FICHIER        : viewer3d_null.py
# EMPLACEMENT    : src/ui/viewer3d_null.py
# ------------------------------------------------------------
# RÔLE DU FICHIER :
# Ce fichier implémente un viewer universel de fallback
# ("null viewer") pour les environnements où PyVista, Qt3D
# ou OpenGL ne sont pas disponibles.
#
# Fonctionnalités principales :
# - Permet de charger des modèles OBJ et textures
#   sans rendu graphique
# - Utile pour tester la pipeline de chargement et les
#   fonctionnalités backend sans dépendances graphiques
# - Fournit une interface compatible avec Viewer3DInterface
#
# DÉPENDANCES EXTERNES :
# - PySide6.QtWidgets : composants graphiques Qt (QWidget, QLabel, QVBoxLayout)
#
# DÉPENDANCES INTERNES :
# - core.viewer_interface.Viewer3DInterface
# ============================================================

# -------------------------
# IMPORTS QT
# -------------------------
from PySide6.QtWidgets import QLabel, QVBoxLayout
from core.viewer_interface import Viewer3DInterface


# ============================================================
# CLASSE : Viewer3DNull
# ============================================================
class Viewer3DNull(Viewer3DInterface):
    """
    Viewer de fallback universel.

    Ce viewer ne rend aucun graphique, mais :
    - permet de charger des modèles OBJ et textures
    - maintient la compatibilité avec l’interface Viewer3DInterface
    - facilite le test de la pipeline sans dépendances 3D
    """

    def __init__(self, parent=None):
        """
        Constructeur du viewer de fallback.
        """
        super().__init__(parent)

        # ----------------------------------------------------
        # LAYOUT ET MESSAGE UTILISATEUR
        # ----------------------------------------------------
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)

        label = QLabel(
            "Viewer 3D not available\n"
            "Using null fallback (no graphics)"
        )
        label.setStyleSheet("color: red; font-weight: bold;")
        label.setAlignment(Qt.AlignCenter)
        layout.addWidget(label)
        # Message rouge pour signaler que le rendu 3D n’est pas disponible

        # ----------------------------------------------------
        # PLACEHOLDERS INTERNES
        # ----------------------------------------------------
        self.model = None
        self.texture = None
        # Ces attributs simulent la présence d’un modèle et d’une texture


    # =========================================================
    # CHARGEMENT D’UN MODÈLE
    # =========================================================
    def load_model(self, model_path: str, texture_path: str | None = None):
        """
        Simule le chargement d’un modèle OBJ et d’une texture
        sans rendu graphique.

        Paramètres :
        - model_path    : chemin vers le fichier OBJ
        - texture_path  : chemin vers la texture optionnelle
        """
        self.model = model_path
        self.texture = texture_path


    # =========================================================
    # NETTOYAGE DE LA SCÈNE
    # =========================================================
    def clear_scene(self):
        """
        Réinitialise les attributs internes du viewer.
        """
        self.model = None
        self.texture = None


    # =========================================================
    # RÉINITIALISATION DE LA VUE
    # =========================================================
    def reset_view(self):
        """
        Méthode compatible avec l’interface mais sans effet.
        """
        pass


    # =========================================================
    # GESTION DE L’INTERACTION
    # =========================================================
    def enable_interaction(self, enabled: bool):
        """
        Méthode stub pour l’activation/désactivation des interactions,
        sans effet dans le viewer null.
        """
        pass
