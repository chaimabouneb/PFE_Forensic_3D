# ============================================================
# FICHIER        : viewer_interface.py
# EMPLACEMENT    : src/core/viewer_interface.py
# ------------------------------------------------------------
# RÔLE DU FICHIER :
# Ce fichier définit une interface abstraite pour tout viewer 3D.
#
# Il sert de contrat minimal à respecter pour tout moteur de rendu 3D
# intégré à l’application Forensic 3D Tool.
#
# Chaque viewer concret (ex : Viewer3DPyVista) doit implémenter
# les méthodes définies ici :
# - load_model : chargement d’un modèle 3D
# - clear_scene : nettoyage de la scène
# - reset_view : réinitialisation de la vue
#
# DÉPENDANCES EXTERNES :
# - PySide6.QtWidgets.QWidget : widget Qt de base
#
# ARCHITECTURE :
# - Classe abstraite héritant de QWidget
# - Fournit une structure commune à tous les viewers 3D
# - Facilite le remplacement du moteur de rendu sans impacter le reste de l’application
# ============================================================


# -------------------------
# IMPORTS QT – WIDGETS
# -------------------------
from PySide6.QtWidgets import QWidget
# QWidget : widget de base Qt
# Permet à l’interface 3D d’être intégrée dans n’importe quel parent Qt
# (ex : MainWindow) et de bénéficier du cycle de vie Qt


# ============================================================
# CLASSE ABSTRAITE : Viewer3DInterface
# ============================================================
class Viewer3DInterface(QWidget):
    """
    Interface pour tout viewer 3D.

    Cette classe définit les méthodes “abstraites” que chaque viewer
    concret doit implémenter :
    - load_model : charger un modèle 3D et optionnellement une texture
    - clear_scene : supprimer tous les objets présents dans la scène
    - reset_view : réinitialiser la caméra et l’orientation
    """

    def __init__(self, parent=None):
        """
        Constructeur de l’interface 3D.

        Paramètre :
        - parent : widget Qt parent (optionnel), typiquement la fenêtre principale
        """

        super().__init__(parent)
        # Initialisation du QWidget parent
        # Permet à l’interface d’être correctement intégrée dans le layout Qt


    # ============================================================
    # MÉTHODE ABSTRAITE : CHARGEMENT DE MODÈLE 3D
    # ============================================================
    def load_model(self, model_path: str, texture_path: str | None = None):
        """
        Charge un modèle 3D avec une texture optionnelle.

        Paramètres :
        - model_path : chemin vers le fichier du modèle 3D (ex : OBJ)
        - texture_path : chemin vers la texture associée (optionnel)

        Remarque :
        - Doit être implémentée dans le viewer concret
        - Lève NotImplementedError si non surchargée
        """
        raise NotImplementedError("load_model doit être implémenté")


    # ============================================================
    # MÉTHODE ABSTRAITE : NETTOYAGE DE LA SCÈNE
    # ============================================================
    def clear_scene(self):
        """
        Supprime tous les éléments présents dans le viewer.

        Remarque :
        - Permet de réinitialiser la scène avant de charger un nouveau modèle
        - Doit être implémentée dans le viewer concret
        """
        raise NotImplementedError("clear_scene doit être implémenté")


    # ============================================================
    # MÉTHODE ABSTRAITE : RÉINITIALISATION DE LA VUE
    # ============================================================
    def reset_view(self):
        """
        Réinitialise la caméra et l’orientation de la scène.

        Remarque :
        - Facilite la navigation et le recentrage du modèle
        - Doit être implémentée dans le viewer concret
        """
        raise NotImplementedError("reset_view doit être implémenté")
