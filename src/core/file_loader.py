# ============================================================
# FICHIER        : file_loader.py
# EMPLACEMENT    : src/core/file_loader.py
# ------------------------------------------------------------
# RÔLE DU FICHIER :
# Ce fichier fournit des fonctions utilitaires pour le chargement
# et la validation des fichiers nécessaires à l’application
# Forensic 3D Tool.
#
# Fonctionnalités principales :
# - Résolution des chemins de fichiers (absolus ou relatifs)
# - Vérification de l’existence des fichiers
# - Lecture des sommets d’un fichier OBJ
# - Chargement complet d’un modèle OBJ avec texture optionnelle
#
# DÉPENDANCES EXTERNES :
# - pathlib.Path  : gestion des chemins de fichiers
# - numpy         : manipulation des tableaux de coordonnées
# - PIL.Image     : lecture des images de texture
# - trimesh       : chargement et manipulation de modèles 3D
# ============================================================


# -------------------------
# IMPORTS STANDARD ET LIB
# -------------------------
from pathlib import Path
# Path : manipulation des chemins de fichiers (absolus/relatifs)

import numpy as np
# numpy : structures de données optimisées pour les calculs numériques
# ici utilisé pour stocker les coordonnées des vertices

from PIL import Image
# PIL.Image : lecture et traitement des images (textures)

import trimesh
# trimesh : manipulation avancée des fichiers 3D (OBJ, STL, etc.)


# ============================================================
# UTILITAIRES DE GESTION DE CHEMIN ET FICHIER
# ============================================================
def resolve_data_path(file_path: str) -> Path:
    """
    Résout un chemin relatif ou absolu vers un fichier de données.

    Paramètre :
    - file_path : chemin fourni (relatif ou absolu)

    Retour :
    - Path complet vers le fichier
    """
    path = Path(file_path)
    if path.is_absolute():
        # Si le chemin est déjà absolu, on le retourne tel quel
        return path
    # Sinon, on résout le chemin relatif par rapport au dossier 'data' du projet
    project_root = Path(__file__).resolve().parents[1]
    data_dir = project_root / "data"
    return data_dir / path


def check_file_exists(path: Path):
    """
    Vérifie l’existence du fichier.

    Paramètre :
    - path : chemin du fichier à vérifier

    Comportement :
    - Lève FileNotFoundError si le fichier n’existe pas
    """
    if not path.exists():
        raise FileNotFoundError(f"Fichier introuvable : {path}")


# ============================================================
# CHARGEMENT DES SOMMETS D’UN FICHIER OBJ
# ============================================================
def load_obj_vertices(file_path: str) -> np.ndarray:
    """
    Lit les coordonnées des sommets d’un fichier OBJ.

    Paramètre :
    - file_path : chemin du fichier OBJ

    Retour :
    - np.ndarray de forme (N, 3) contenant les coordonnées des sommets

    Exceptions :
    - ValueError si aucun sommet n’est trouvé
    """
    path = resolve_data_path(file_path)
    check_file_exists(path)

    vertices = []
    with open(path, "r", encoding="utf-8") as f:
        for line in f:
            if line.startswith("v "):
                # Extraction des coordonnées x, y, z
                parts = line.strip().split()
                x, y, z = map(float, parts[1:4])
                vertices.append([x, y, z])

    if not vertices:
        # Aucun sommet détecté dans le fichier
        raise ValueError("Aucun sommet trouvé")

    return np.array(vertices, dtype=np.float64)


# ============================================================
# CHARGEMENT COMPLET D’UN OBJ AVEC TEXTURE OPTIONNELLE
# ============================================================
def load_obj_with_texture(obj_file: str, texture_file: str | None = None):
    """
    Charge un modèle 3D OBJ et une texture optionnelle.

    Paramètres :
    - obj_file : chemin vers le fichier OBJ
    - texture_file : chemin vers le fichier de texture (optionnel)

    Retour :
    - model   : objet trimesh représentant le mesh
    - texture : objet PIL.Image si fourni, sinon None
    """
    obj_path = resolve_data_path(obj_file)
    check_file_exists(obj_path)

    # Chargement du modèle 3D avec trimesh
    model = trimesh.load(obj_path, force='mesh')

    texture = None
    if texture_file:
        # Si une texture est fournie, on la charge
        texture_path = resolve_data_path(texture_file)
        check_file_exists(texture_path)
        texture = Image.open(texture_path)

    return model, texture
