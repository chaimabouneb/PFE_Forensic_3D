# ============================================================
# FICHIER        : viewer_3d.py
# EMPLACEMENT    : src/ui/viewer_3d.py
# ------------------------------------------------------------
# RÔLE DU FICHIER :
# Ce fichier implémente un viewer 3D basé sur Qt3D.
# Il permet d’afficher des modèles 3D en utilisant
# le moteur Qt3D, offrant :
# - rendu 3D natif sans PyVista
# - contrôle caméra orbitale
# - support de matériaux simples (Phong)
#
# Fonctionnalités actuelles :
# - Chargement d’un modèle 3D (fichier mesh)
# - Visualisation avec contrôle caméra orbitale
# - Mise en place d’une scène 3D minimale
#
# DÉPENDANCES EXTERNES :
# - PySide6.QtWidgets : QWidget, QVBoxLayout
# - PySide6.Qt3DExtras : Qt3DWindow, QOrbitCameraController,
#                         QCuboidMesh, QPhongMaterial
# - PySide6.Qt3DCore   : QEntity
# - PySide6.Qt3DRender : QMesh
# - PySide6.QtGui      : QVector3D
# - PySide6.QtCore     : Qt
#
# DÉPENDANCES INTERNES :
# - None
# ============================================================

# -------------------------
# IMPORTS QT / QT3D
# -------------------------
from PySide6.QtWidgets import QWidget, QVBoxLayout
from PySide6.Qt3DExtras import (
    Qt3DWindow,
    QOrbitCameraController,
    QPhongMaterial
)
from PySide6.Qt3DCore import QEntity
from PySide6.QtGui import QVector3D
from PySide6.QtCore import Qt
from PySide6.Qt3DRender import QMesh


# ============================================================
# CLASSE : Viewer3D
# ============================================================
class Viewer3D(QWidget):
    """
    Viewer 3D basé sur Qt3D.

    Fonctionnalités :
    - Affichage de modèles 3D
    - Caméra orbitale avec contrôle de l’utilisateur
    - Support de matériaux simples (Phong)
    - Scène 3D intégrée dans un widget Qt
    """

    def __init__(self, parent=None):
        """
        Constructeur du viewer Qt3D.
        """
        super().__init__(parent)

        # ----------------------------------------------------
        # INITIALISATION DE LA FENÊTRE 3D
        # ----------------------------------------------------
        self.view = Qt3DWindow()
        self.view.defaultFrameGraph().setClearColor(Qt.gray)
        # Qt3DWindow : fenêtre dédiée au rendu 3D
        # Couleur de fond grise pour lisibilité du modèle

        # ----------------------------------------------------
        # INTÉGRATION DANS UN WIDGET QT STANDARD
        # ----------------------------------------------------
        self.container = QWidget.createWindowContainer(self.view)
        self.container.setMinimumSize(400, 300)
        # Conversion de la fenêtre Qt3D en widget Qt
        # pour insertion dans le layout classique

        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.addWidget(self.container)
        # Layout vertical pour occuper tout l’espace

        # ----------------------------------------------------
        # ENTITÉ RACINE DE LA SCÈNE
        # ----------------------------------------------------
        self.root_entity = QEntity()
        self.view.setRootEntity(self.root_entity)
        # Root entity : conteneur de tous les objets 3D
        # dans la scène Qt3D

        # ----------------------------------------------------
        # INITIALISATION DE LA CAMÉRA ET DE L’ÉCLAIRAGE
        # ----------------------------------------------------
        self._init_camera()
        self._init_light()


    # =========================================================
    # INITIALISATION DE LA CAMÉRA
    # =========================================================
    def _init_camera(self):
        """
        Configure la caméra principale et le contrôleur orbitale.
        """
        camera = self.view.camera()
        camera.lens().setPerspectiveProjection(45.0, 16 / 9, 0.1, 1000.0)
        camera.setPosition(QVector3D(0, 0, 10))
        camera.setViewCenter(QVector3D(0, 0, 0))
        # Caméra perspective avec position initiale et point de focus

        controller = QOrbitCameraController(self.root_entity)
        controller.setCamera(camera)
        # Contrôleur orbital : permet rotation et zoom
        # autour du centre de la scène par interactions utilisateur


    # =========================================================
    # INITIALISATION DE L’ÉCLAIRAGE
    # =========================================================
    def _init_light(self):
        """
        Gestion minimale de l’éclairage.
        Qt3DExtras applique implicitement un éclairage
        via le matériau Phong. Cette méthode peut être
        étendue pour des lumières personnalisées.
        """
        pass


    # =========================================================
    # CHARGEMENT D’UN MODÈLE 3D
    # =========================================================
    def load_model(self, file_path: str):
        """
        Charge un modèle 3D à partir d’un fichier mesh.

        Paramètre :
        - file_path : chemin vers le fichier mesh (ex: OBJ)
        """
        entity = QEntity(self.root_entity)
        # Création d’une entité enfant de la racine

        mesh = QMesh()
        mesh.setSource(file_path)
        # Chargement du fichier mesh 3D

        material = QPhongMaterial(self.root_entity)
        # Matériau Phong simple pour rendu avec lumière

        entity.addComponent(mesh)
        entity.addComponent(material)
        # Ajout du mesh et du matériau à l’entité
