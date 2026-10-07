					----------------------------------------------------------
					Procédure pour utiliser le projet sur une nouvelle machine
					-----------------------------------------------------------
# Forensic 3D Tool

## 1. Présentation:
-------------------

**Forensic 3D Tool** est un prototype logiciel développé dans le cadre des travaux de recherche du Centre de Recherche et Développement de la Gendarmerie Nationale portant sur l’anthropométrie forensique numérique.

L’objectif général du projet est de disposer d’une plateforme permettant l’exploitation de modèles tridimensionnels d’ossements humains pour la localisation de landmarks anatomiques, la réalisation de mesures ostéométriques et, à terme, l’assistance à l’identification anthropologique.

Le présent dépôt constitue le **noyau logiciel fonctionnel fourni comme base de développement**. Il peut être modifié, restructuré et enrichi dans le cadre des travaux ultérieurs.

## 2. État actuel du prototype:
-------------------------------

La version actuelle permet notamment :

* le chargement et la visualisation interactive de modèles 3D ;
* l’affichage et la gestion de landmarks anatomiques ;
* le positionnement et l’ajustement manuel des landmarks ;
* l’utilisation d’un template de landmarks de référence ;
* la projection de landmarks sur un nouveau modèle 3D ;
* l’application d’une transformation rigide pour le recalage ;
* le calcul de mesures géométriques à partir des landmarks ;
* l’affichage des landmarks et des mesures dans l’interface graphique.

Le développement actuel est principalement centré sur le **crâne**.

L’architecture du projet est toutefois destinée à être progressivement étendue aux huit catégories osseuses retenues dans le cadre du projet :

1. crâne ;
2. mandibule ;
3. fémur ;
4. tibia ;
5. humérus ;
6. radius ;
7. ulna ;
8. os coxal / pelvis.

## 3. Référentiel scientifique:
-------------------------------

Les noms et numéros associés aux landmarks sont basés sur le référentiel utilisé dans **FORDISC 3**.

Exemple :

Nasion_N°52
Glabella_N°53
Bregma_N°55
Porion_L_N°60
```

Les numéros doivent être conservés dans les développements futurs, car ils facilitent la correspondance entre le logiciel, la documentation FORDISC et le travail de validation de l’expert anthropologue.

Les coordonnées actuellement définies dans le template crânien correspondent à des landmarks positionnés sur le modèle 3D de référence et validés avec l’expert anthropologue de l’équipe.

Ces coordonnées sont propres au modèle de référence et ne doivent pas être interprétées comme des coordonnées anatomiques universelles.

Toute extension ou modification des landmarks doit faire l’objet d’une validation scientifique.

## 4. Principe général de fonctionnement:
-----------------------------------------

Le fonctionnement actuel peut être résumé par la chaîne suivante :

Modèle 3D
   |
   v
Visualisation
   |
   v
Template de landmarks
   |
   v
Recalage / transformation
   |
   v
Projection sur le modèle cible
   |
   v
Ajustement et validation expert
   |
   v
Calcul des mesures anthropométriques
```

L’approche actuelle de recalage et de projection constitue une première méthode d’assistance au positionnement des landmarks.

Elle pourra servir de référence et de point de comparaison pour le développement ultérieur de méthodes basées sur l’intelligence artificielle.

## 5. Organisation du projet:
----------------------------

forensic_3d_tool/
|
+-- src/
¦   +-- app.py
¦   ¦
¦   +-- core/
¦   ¦   +-- file_loader.py
¦   ¦   +-- measurement_controller.py
¦   ¦   +-- transformations.py
¦   ¦   +-- viewer_factory.py
¦   ¦   +-- viewer_interface.py
¦   ¦
¦   +-- models/
¦   ¦   +-- landmarks.py
¦   ¦   +-- landmark_templates.py
¦   ¦   +-- measurements.py
¦   ¦   +-- measurement_templates.py
¦   ¦
¦   +-- services/
¦   ¦   +-- landmark_projection.py
¦   ¦   +-- measurement_engine.py
¦   ¦
¦   +-- ui/
¦   ¦   +-- main_window.py
¦   ¦   +-- viewer_3d_pyvista.py
¦   ¦   +-- annotations.py
¦   ¦   +-- picking_manager.py
¦   ¦   +-- mouse_controller.py
¦   ¦   +-- measurement_annotations.py
¦   ¦   +-- panels/
¦   ¦
¦   +-- data/
¦   ¦   +-- tete.obj
¦   ¦   +-- tete.jpg
¦   ¦
¦   +-- test/
¦
+-- requirements.txt
+-- setup_env.ps1
+-- setup_env.sh
+-- README.md
```

### `core` : Contient les composants centraux de l’application : transformations géométriques, orchestration des mesures, chargement de fichiers et abstraction du viewer.

### `models` : Contient les structures de données et les référentiels utilisés par le logiciel, notamment les landmarks et les templates de mesures.

### `services`: Contient les traitements spécialisés, notamment la projection des landmarks et les calculs géométriques.

### `ui`: Contient l’interface utilisateur, le viewer 3D et les gestionnaires d’interaction.

### `data` : Contient les données de démonstration fournies avec le prototype.

Le fichier `tete.obj` constitue actuellement le modèle crânien de référence utilisé pour les essais et le positionnement des landmarks.

### `test`: Contient les tests et scripts expérimentaux utilisés pendant le développement du prototype.

## 6. Environnement recommandé
-------------------------------
Environnement de référence : Python 3.10.11

Il est recommandé d’utiliser un environnement virtuel Python spécifique au projet.

## 7. Installation sous Windows:
---------------------------------

Ouvrir PowerShell puis se placer dans le dossier du projet :
```powershell
cd C:\chemin\vers\forensic_3d_tool
```
Exécuter :
```powershell
.\setup_env.ps1
```
Le script :
* vérifie la présence de Python ;
* crée l’environnement virtuel `venv` ;
* active cet environnement ;
* met à jour `pip` ;
* installe les dépendances du projet.

Pour réactiver ultérieurement l’environnement :
```powershell
.\venv\Scripts\Activate.ps1
```
## 8. Installation sous Linux / macOS:
----------------------------------------
Dans un terminal :
```bash
cd /chemin/vers/forensic_3d_tool
chmod +x setup_env.sh
./setup_env.sh
```
Pour réactiver ultérieurement l’environnement :
```bash
source venv/bin/activate
```

## 9. Lancement de l’application:
-----------------------------------

Après activation de l’environnement virtuel :

```bash
python src/app.py
```

## 10. Dépendances principales:
------------------------------------

Le prototype repose principalement sur :

* **PySide6** : interface graphique ;
* **PyVista / VTK** : visualisation et manipulation des modèles 3D ;
* **NumPy** : calculs numériques ;
* **SciPy** : traitements scientifiques et recherche spatiale ;
* **Trimesh** : manipulation de modèles maillés ;
* **Pillow** : traitement des textures et images ;
* **pytest** : tests logiciels.

Les versions utilisées sont définies dans `requirements.txt`.

## 11. Données de démonstration:
------------------------------------

Les fichiers présents dans :

src/data/

sont fournis pour permettre la prise en main et les tests du prototype.

Ils peuvent être remplacés ou complétés par d’autres modèles 3D au cours du développement.

## 12. Orientations de développement:
--------------------------------------

Les principales extensions envisagées comprennent :

* extension des templates aux autres os retenus ;
* intégration progressive de l’ensemble des mesures ostéométriques FORDISC applicables ;
* amélioration des méthodes de recalage ;
* assistance automatique à la localisation des landmarks ;
* développement et évaluation de méthodes d’intelligence artificielle ;
* gestion de bases de données anthropométriques ;
* archivage et reporting ;
* préparation de l’architecture à l’intégration ultérieure de données issues de l’imagerie médicale, notamment TDM/DICOM ;
* développement ultérieur d’outils statistiques adaptés aux données anthropométriques de populations de référence.

## 13. Règles de développement:
---------------------------------

Lors de l’évolution du projet :

* conserver la nomenclature scientifique des landmarks et les numéros FORDISC ;
* ne pas modifier les coordonnées des landmarks de référence sans traçabilité ;
* distinguer les landmarks validés par l’expert des landmarks expérimentaux ;
* préserver la possibilité de validation ou de correction manuelle par l’expert ;
* privilégier une architecture modulaire afin de faciliter l’intégration de nouveaux os, formats de données et méthodes d’analyse ;
* documenter toute nouvelle méthode scientifique ou algorithmique introduite dans le logiciel.

## 14. Statut:
-----------------

Ce logiciel est un **prototype de recherche et développement**.

Il constitue un socle de travail destiné à être complété, testé et validé dans le cadre du projet d’anthropométrie forensique numérique.

					
					

	
Configuration du chemin Python (PATH)

Vérifier que Python 3.10.11 est installé :

python --version

					-----------------------------------------------------------------------
					Ajouter Python et Scripts à la variable d’environnement PATH (Windows) :
					-----------------------------------------------------------------------
C:\Python310\;C:\Python310\Scripts\

Sur Linux/macOS, ajouter à .bashrc ou .zshrc :

export PATH="/usr/local/python3.10/bin:$PATH"
