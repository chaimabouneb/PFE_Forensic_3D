# ============================================================
# FICHIER        : app.py
# EMPLACEMENT    : src/app.py
# ------------------------------------------------------------
# RÔLE DU FICHIER :
# Ce fichier constitue le point d’entrée principal de
# l’application (entry point).
#
# Il est responsable de :
# - l’initialisation de l’environnement Qt (QApplication)
# - la création de la fenêtre principale (MainWindow)
# - le lancement de la boucle événementielle Qt
#
# Ce fichier ne contient aucune logique métier, ni logique 3D :
# il se limite volontairement à l’orchestration globale.
#
# DÉPENDANCES EXTERNES :
# - PySide6.QtWidgets.QApplication : moteur de l’interface Qt
#
# DÉPENDANCES INTERNES :
# - ui.main_window.MainWindow : fenêtre principale de l’application
# - core.viewer_factory.create_viewer : factory de viewers 3D
#   (importée ici pour initialisation globale ou extensions futures)
#
# CONDITIONS D’EXÉCUTION :
# - Python 3.10.x
# - Environnement virtuel actif
# - PySide6 correctement installé
# ============================================================


# -------------------------
# IMPORTS SYSTÈME ET UI
# -------------------------

from PySide6.QtWidgets import QApplication
# QApplication est la classe centrale de toute application Qt.
# Elle gère :
# - la boucle événementielle
# - les interactions utilisateur
# - la communication entre widgets

from ui.main_window import MainWindow
# Import de la fenêtre principale de l’application.
# MainWindow encapsule :
# - l’interface utilisateur globale
# - les menus
# - l’intégration du viewer 3D
# - la logique de haut niveau liée à l’utilisateur

# from core.viewer_factory import create_viewer
# Import de la factory de création des viewers 3D.
# Même si elle n’est pas appelée directement dans ce fichier,
# cet import garantit :
# - la disponibilité du backend 3D
# - une initialisation cohérente du module
# - une extensibilité future (choix dynamique du viewer)

import sys
# Module système utilisé ici pour :
# - transmettre les arguments de la ligne de commande à Qt
# - gérer la sortie propre de l’application (sys.exit)


# ============================================================
# FONCTION PRINCIPALE DE L’APPLICATION
# ============================================================
def main():
    """
    Fonction principale de lancement de l’application.

    Cette fonction :
    - instancie QApplication
    - définit le contexte utilisateur (login simulé)
    - crée la fenêtre principale
    - lance la boucle événementielle Qt
    """

    # --------------------------------------------------------
    # INITIALISATION DE L’APPLICATION QT
    # --------------------------------------------------------
    app = QApplication(sys.argv)
    # Création de l’objet QApplication.
    # sys.argv permet à Qt d’interpréter d’éventuels paramètres
    # passés en ligne de commande (ex: mode debug, options UI).


    # --------------------------------------------------------
    # CONTEXTE UTILISATEUR (LOGIN SIMULÉ)
    # --------------------------------------------------------
    user = "admin"
    role = "admin"
    # Ces variables représentent un mécanisme de contrôle
    # d’accès simplifié.
    #
    # Dans une version évoluée :
    # - elles pourraient provenir d’un système d’authentification
    # - elles conditionneraient l’accès à certaines fonctionnalités
    #   (menus, import/export, outils avancés, etc.)


    # --------------------------------------------------------
    # CRÉATION DE LA FENÊTRE PRINCIPALE
    # --------------------------------------------------------
    main_window = MainWindow(user, role)
    # Instanciation de la fenêtre principale.
    #
    # Les paramètres user et role sont injectés afin de :
    # - personnaliser l’interface
    # - adapter les droits utilisateur
    # - centraliser la gestion du contexte applicatif


    # --------------------------------------------------------
    # AFFICHAGE ET BOUCLE ÉVÉNEMENTIELLE
    # --------------------------------------------------------
    main_window.show()
    # Affichage de la fenêtre principale à l’écran.

    sys.exit(app.exec())
    # Lancement de la boucle événementielle Qt.
    #
    # app.exec() bloque l’exécution tant que l’application
    # est ouverte.
    # sys.exit garantit une sortie propre du processus Python
    # avec le code de retour approprié.


# ============================================================
# POINT D’ENTRÉE DU SCRIPT
# ============================================================
if __name__ == "__main__":
    # Cette condition garantit que :
    # - main() est appelée uniquement lorsque ce fichier est
    #   exécuté directement
    # - le code n’est pas exécuté lors d’un import du module
    main()
