# ============================================================
# FICHIER        : viewer_factory.py
# EMPLACEMENT    : src/core/viewer_factory.py
# ------------------------------------------------------------
# RÔLE DU FICHIER :
# Ce fichier implémente une factory pour la création
# d’un viewer 3D ou 2D utilisable dans l’application
# Forensic 3D Tool.
#
# Fonctionnalités principales :
# - Détecte automatiquement les moteurs de rendu disponibles
#   (PyVista, Qt3D, fallback 2D ou null viewer)
# - Crée et retourne une instance conforme à Viewer3DInterface
# - Assure une extensibilité future : possibilité d’ajouter
#   de nouveaux viewers sans modifier la logique de l’application
#
# DÉPENDANCES INTERNES :
# - core.viewer_interface.Viewer3DInterface : interface commune
# - ui.viewer_2d_cpu.Viewer2DCPU : fallback 2D
# - ui.viewer_3d_pyvista.Viewer3DPyVista : viewer PyVista 3D
# - ui.viewer_3d.Viewer3D : viewer Qt3D
# - ui.viewer3d_null.Viewer3DNull : viewer “vide” pour fallback
# ============================================================


# -------------------------
# IMPORTS DES INTERFACES
# -------------------------
from core.viewer_interface import Viewer3DInterface
# Interface commune que doit respecter tout viewer

from ui.viewer_2d_cpu import Viewer2DCPU
# Viewer 2D basé CPU, utilisé comme fallback
# lorsqu’aucun moteur 3D n’est disponible


# -------------------------
# IMPORTS FACULTATIFS DES VIEWERS 3D
# -------------------------
try:
    from ui.viewer_3d_pyvista import Viewer3DPyVista
    PYVISTA_AVAILABLE = True
    # Indicateur : PyVista est disponible
except Exception:
    PYVISTA_AVAILABLE = False
    # PyVista non disponible, on passera à un autre viewer


try:
    from ui.viewer_3d import Viewer3D
    QT3D_AVAILABLE = True
    # Indicateur : Qt3D est disponible
except Exception:
    QT3D_AVAILABLE = False
    # Qt3D non disponible, on passera à un autre viewer


from ui.viewer3d_null import Viewer3DNull
# Viewer “vide” utilisé en dernier recours si aucun moteur n’est disponible
# Permet à l’application de fonctionner sans planter


# ============================================================
# FONCTION : create_viewer
# ============================================================
def create_viewer(parent=None) -> Viewer3DInterface:
    """
    Factory pour créer un viewer compatible Viewer3DInterface.

    Logique de sélection :
    1. PyVista 3D si disponible
    2. Qt3D 3D si disponible
    3. Viewer 2D CPU comme fallback
    4. Viewer Null en dernier recours

    Paramètre :
    - parent : widget Qt parent (optionnel)

    Retour :
    - instance d’un viewer conforme à Viewer3DInterface
    """

    # --------------------------------------------------------
    # ESSAI PYVISTA
    # --------------------------------------------------------
    if PYVISTA_AVAILABLE:
        try:
            return Viewer3DPyVista(parent)
        except Exception:
            # Ignorer l’erreur et passer au moteur suivant
            pass

    # --------------------------------------------------------
    # ESSAI QT3D
    # --------------------------------------------------------
    if QT3D_AVAILABLE:
        try:
            return Viewer3D(parent)
        except Exception:
            # Ignorer l’erreur et passer au fallback
            pass

    # --------------------------------------------------------
    # ESSAI VIEWER 2D CPU
    # --------------------------------------------------------
    try:
        return Viewer2DCPU(parent)
    except Exception:
        # En dernier recours, on renvoie le viewer Null
        return Viewer3DNull(parent)
