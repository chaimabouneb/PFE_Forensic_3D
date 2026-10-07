#!/bin/bash

# ============================================================
# Forensic 3D Tool
# Configuration de l'environnement Python sous Linux/macOS
# Environnement de référence : Python 3.10.11
# ============================================================

set -e

echo "=== Configuration de Forensic 3D Tool ==="

# Vérifier Python
if ! command -v python3 >/dev/null 2>&1; then
    echo "ERREUR : Python 3 n'est pas installé."
    exit 1
fi

python3 --version

PYTHON_VERSION=$(python3 -c \
    "import sys; print(f'{sys.version_info.major}.{sys.version_info.minor}')")

if [ "$PYTHON_VERSION" != "3.10" ]; then
    echo "ATTENTION : Python 3.10 est recommandé."
    echo "Version détectée : $PYTHON_VERSION"
    echo "Environnement de référence : Python 3.10.11"
fi

# Créer l'environnement virtuel
if [ ! -d "venv" ]; then
    echo "Création de l'environnement virtuel..."
    python3 -m venv venv
else
    echo "L'environnement virtuel 'venv' existe déjà."
fi

# Activer l'environnement
source venv/bin/activate

# Mettre pip à jour
echo "Mise à jour de pip..."
python -m pip install --upgrade pip

# Installer les dépendances
echo "Installation des dépendances..."
python -m pip install -r requirements.txt

echo ""
echo "Configuration terminée."
echo "Pour lancer l'application :"
echo "python src/app.py"