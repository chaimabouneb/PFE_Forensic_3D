# ============================================================
# Forensic 3D Tool
# Configuration de l'environnement Python sous Windows
# Environnement de référence : Python 3.10.11
# ============================================================

Write-Host "=== Configuration de Forensic 3D Tool ==="

# Vérifier la présence de Python
python --version
if ($LASTEXITCODE -ne 0) {
    Write-Host "ERREUR : Python n'est pas installé ou n'est pas accessible depuis le PATH."
    exit 1
}

# Vérifier Python 3.10
$pythonVersion = python -c "import sys; print(f'{sys.version_info.major}.{sys.version_info.minor}')"

if ($pythonVersion -ne "3.10") {
    Write-Host "ATTENTION : Python 3.10 est recommandé."
    Write-Host "Version détectée : $pythonVersion"
    Write-Host "Environnement de référence du projet : Python 3.10.11"
}

# Créer l'environnement virtuel s'il n'existe pas
if (-Not (Test-Path "venv")) {
    Write-Host "Création de l'environnement virtuel..."
    python -m venv venv

    if ($LASTEXITCODE -ne 0) {
        Write-Host "ERREUR : impossible de créer l'environnement virtuel."
        exit 1
    }
}
else {
    Write-Host "L'environnement virtuel 'venv' existe déjà."
}

# Activer l'environnement virtuel
Write-Host "Activation de l'environnement virtuel..."
. .\venv\Scripts\Activate.ps1

# Mettre pip à jour
Write-Host "Mise à jour de pip..."
python -m pip install --upgrade pip

# Installer les dépendances
Write-Host "Installation des dépendances..."
python -m pip install -r requirements.txt

if ($LASTEXITCODE -ne 0) {
    Write-Host "ERREUR : l'installation des dépendances a échoué."
    exit 1
}

Write-Host ""
Write-Host "Configuration terminée."
Write-Host "Pour lancer l'application :"
Write-Host "python src/app.py"