# ============================================================
# FICHIER        : annotations.py
# EMPLACEMENT    : src/ui/annotations.py
# ------------------------------------------------------------
# R�LE DU FICHIER :
# Ce module est responsable de l�affichage graphique des
# annotations 3D (landmarks) dans un viewer PyVista.
#
# Il constitue une couche UI PURE :
# - aucune logique m�tier
# - aucune logique souris
# - aucun picking
# - aucun calcul de projection
#
# Il se contente de :
# - recevoir des objets Landmark / LandmarkSet
# - g�n�rer les acteurs PyVista correspondants
# - g�rer leur rafra�chissement graphique
#
# D�PENDANCES INTERNES :
# - models.landmarks (Landmark, LandmarkSet)
#
# D�PENDANCES EXTERNES :
# - PyVista
# - NumPy
#
# ARCHITECTURE :
# - Ce module est utilis� par viewer_pyvista.py
# - Il ne conna�t ni Qt, ni la souris, ni les contr�leurs
# ============================================================

# -------------------------
# IMPORT NUMPY
# -------------------------
import numpy as np
# -------------------------
# IMPORT PYVISTA
# -------------------------
import pyvista as pv

# -------------------------
# IMPORTS M�TIER
# -------------------------
from models.landmarks import Landmark, LandmarkSet
from models.landmark_templates import LandmarkTemplate
from services.landmark_projection import LandmarkProjector
from core.transformations import RigidTransform
# ============================================================
# CLASSE : LandmarkAnnotations
# ============================================================
class LandmarkAnnotations:
    """
    Gestionnaire d�annotations 3D (landmarks) pour PyVista.

    Cette classe est responsable UNIQUEMENT du rendu graphique :
    - cr�ation des acteurs
    - suppression / rafra�chissement
    - application des styles selon l��tat m�tier

    Elle ne g�re PAS :
    - la souris
    - le picking
    - le drag
    - la validation
    """
    
    # =========================================================
    # STYLES GRAPHIQUES DES LANDMARKS PAR �TAT
    # =========================================================
    LANDMARK_STYLES = {
        "projected": {"color": "cyan", "opacity": 0.6, "radius": 2.0},
        "selected":  {"color": "yellow", "opacity": 1.0, "radius": 2.8},
        "hover": {"color": "magenta", "opacity": 0.8, "radius": 2.4},
        "adjusted":  {"color": "orange", "opacity": 1.0, "radius": 2.6},
        "validated": {"color": "green", "opacity": 1.0, "radius": 2.5},
        "rejected":  {"color": "red", "opacity": 0.9, "radius": 2.5},
    }

    # =========================================================
    # CONSTRUCTEUR
    # =========================================================
    def __init__(self, plotter: pv.Plotter):
        """
        Initialise le gestionnaire d�annotations.

        Param�tre :
        - plotter : instance PyVista (QtInteractor ou Plotter)
        """
        self.plotter = plotter

        # -----------------------------------------------------
        # STOCKAGE DES LANDMARKS AFFICH�S
        # -----------------------------------------------------
        # Structure :
        # _sets : dict[str, dict]
        #   cl�   : nom logique (ex: "skull", "template_X")
        #   valeur:
        #     - "landmarks": LandmarkSet
        #     - "actors"   : liste des acteurs PyVista
        self._sets: Dict[str, Dict] = {}

        # =========================================================
        # DICTIONNAIRE DE TEMPLATES DE LANDMARKS
        # =========================================================
        # Structure interne :
        # _landmark_templates : dict
        #   clé   : nom du template (os)
        #   valeur : liste des acteurs PyVista représentant les landmarks
        # Permet :
        # - ajout / suppression ciblée de templates
        # - affichage simultané de plusieurs templates
        # - mise à jour centralisée via refresh_landmarks()
        self._landmark_templates = {}  # Déjà présent dans le __init__, ajouté commentaire

        # =========================================================
        # LANDMARKS DYNAMIQUES
        # =========================================================
        # landmark_actors : dictionnaire {actor : landmark}
        #   - utilisé pour relier l’acteur PyVista au landmark métier
        #   - indispensable pour le picking
        # selected_landmark : référence vers le landmark actuellement sélectionné
        #   - garantit qu’un seul landmark est actif à la fois
        #   - utilisé par enable_landmark_picking() et refresh_landmarks()

        self.landmark_pick_map = {}
        self.selected_landmark = None   # Déjà présent dans le __init__, commentaire ajouté

        self._hover_label_actor = None
        self._hover_label_landmark = None

        self.mesh = None
        self._mesh_ready = False


    def set_mesh(self, mesh: pv.PolyData)-> None:
        self.mesh = mesh
        self._mesh_ready = True

    def _get_landmark_style(self, landmark: Landmark) -> dict:
        """
        Retourne le style graphique à appliquer à un landmark
        selon son état métier. Point central pour les futurs ajustements.
        """
        return self.LANDMARK_STYLES.get(
            getattr(landmark, "state", "projected"),
            self.LANDMARK_STYLES["projected"]
        )
    
    def get_landmark_from_actor(self, actor):
        if actor is None:
            return None
        try:
            vtk_id = actor.GetAddressAsString("")
            print("[GET LM] vtk_id:", vtk_id)
            return self.landmark_pick_map.get(vtk_id)
        except Exception as e:
            print("[GET LM] Erreur:", e)
            return None
    # =========================================================
    # AFFICHAGE D’UN TEMPLATE DE LANDMARKS
    # =========================================================
    def display_landmark_template(self, template: LandmarkTemplate) -> None:
        """
        Affiche un unique template de landmarks sur le mesh courant.
        Cette méthode fonctionne en mode « remplacement » :
        - tous les templates de landmarks déjà affichés sont supprimés,
        - le template fourni est ensuite projeté et affiché.

        Elle constitue un raccourci fonctionnel combinant :
        - clear_landmark_templates()
        - add_landmark_template(template)

        Cette approche est adaptée aux cas d’usage suivants :
        - sélection d’un seul os à la fois,
        - visualisation successive de templates,
        - compatibilité avec une interface simple (un template actif).

        Pour un affichage simultané de plusieurs templates,
        utiliser directement add_landmark_template().
        """
        if not self._mesh_ready:
            raise RuntimeError(
                "display_landmark_template() appelé avant que le mesh soit prêt."
            )
        
        # Suppression de tous les templates de landmarks actuellement affichés
        self.clear_landmark_templates()

        # Ajout et affichage du nouveau template
        self.add_landmark_template(template)
   
 # =========================================================
    # GESTION AVANCÉE DES TEMPLATES DE LANDMARKS (MULTI-TEMPLATES)
    # =========================================================
    #
    # Cette section regroupera les méthodes permettant :
    # - l’ajout de plusieurs templates de landmarks simultanément
    # - la différenciation visuelle des templates (couleur, taille)
    # - la suppression ciblée d’un template affiché
    # - le nettoyage global de tous les templates
    #
    # Ces méthodes ne remplacent pas display_landmark_template(),
    # mais la complètent en offrant une gestion plus flexible
    # et adaptée aux interactions utilisateur futures (UI Qt).
    #
    # Méthodes prévues :
    # - add_landmark_template(...)

    def add_landmark_template( self, template: LandmarkTemplate, color: str = "red", radius: float = 2.0) -> None:
        """
        Ajoute un template de landmarks au viewer sans supprimer les autres
        """
        if self.mesh is None:
            raise RuntimeError(
                "add_landmark_template() appelé alors qu’aucun mesh n’est charge."
            )
        
        mesh_points = self.mesh.points

        # ===============================
        # 1. Projection initiale
        # ===============================

        #  projected = LandmarkProjector.project_template(mesh_points, template)
        projected, approx_pts, real_pts = LandmarkProjector.project_template(mesh_points, template, transform=None)
        print("[DEBUG] Nb landmarks:", len(projected.all()))
        
        '''
        # ===============================
        # 2- CALCUL TRANSFORMATION
        # ===============================

        # template_pts = np.vstack([lm.to_array() for lm in template.all()])
        # projected_pts = np.vstack([lm.to_array() for lm in projected.all()])
        #  transform = compute_rigid_transform(template_pts, projected_pts)

        # 👉 soit automatique :
        # transform = compute_rigid_transform(approx_pts, real_pts)

        # 👉 soit ton test manuel :
        R = np.array([
                [ 0.99485176,  0.08635724, -0.05303203],
                [-0.09153391,  0.9903014 , -0.10452121],
                [ 0.04349153,  0.10883734,  0.99310771]
            ])

        t = np.array([58.09498351, 75.44694787, -5.2015891])

        transform = RigidTransform(R, t)

        # ===============================
        # 3. Reprojection avec transform
        # ===============================
        projected, approx_pts, real_pts = LandmarkProjector.project_template(mesh_points, template, transform=transform)
        '''

        print("[DEBUG] Transformation calculée")

       # print("=== DEBUG TRANSFORM ===")
       #  print("R:\n", transform.R)
       # print("t:\n", transform.t)
       # print("=======================")

        # ********************************************************
        # ===============================
        # 4. Stockage
        # ===============================
        #for lm in projected.all():
          #  print("[DEBUG] LM:", lm.name, lm.position)

        landmarks = []
        actors = []

        for lm in projected.all(): 
           # print("[DEBUG LM]", lm.name, lm.position)
            lm.state = "projected"
             # On suppose que le template contient déjà une position 3D
            lm.position = np.array(lm.position, dtype=float)
           # lm.position = lm.position.copy()
            lm.projected_position = lm.position.copy()
            # 🔹 conserver la position template d'origine
            lm.template_position = template.get(lm.name).to_array()
            lm.is_adjusted = False  # <-- flag ajouté
            landmarks.append(lm)

        # ===============================
        # Stockage avec transform identité
        # ===============================

        identity_transform = RigidTransform(np.eye(3), np.zeros(3))
        self._landmark_templates[template.bone_name] = {
            "landmarks": landmarks,
            "actors": [],
            "transform": identity_transform # transform   🔴 IMPORTANT
        }
  
        # ===============================
        # Rafraîchir le rendu
        # ===============================
        self.refresh_landmarks()
 
       
  
    def remove_landmark_template(self, template_name):
        """
        Supprime un template de landmarks affiché
        """
        if template_name not in self._landmark_templates:
            return

        for actor in self._landmark_templates[template_name]["actors"]:
            self.plotter.remove_actor(actor)

        del self._landmark_templates[template_name]
        self.plotter.render()
   
   
    def clear_landmark_templates(self):
            """
            Supprime tous les templates de landmarks
            """
            for template_name in list(self._landmark_templates.keys()):
                self.remove_landmark_template(template_name)
        
    # =========================================================
    # MÉTHODE PRIVÉE : _render_landmark
    # =========================================================
    # Responsable de dessiner un landmark selon son état.
    # 🔹 POINT D’EXTENSION GRAPHIQUE
    # Toutes les modifications visuelles des landmarks (taille, couleur,
    # opacité, label futur, numérotation) doivent passer par cette méthode.
    # Ne jamais ajouter de logique métier ici.

    def _render_landmark(self, landmark: Landmark) -> pv.Actor:
        """
        Rend un landmark selon son état métier.
        Cette méthode est la seule responsable du style graphique.
        """

        style = self._get_landmark_style(landmark)

        sphere = pv.Sphere(
            radius=style["radius"],
            center=landmark.to_array() if hasattr(landmark, "to_array") else landmark.position
        )

       # actor_name = f"{getattr(landmark, 'name', 'lm')}_{id(landmark)}"

        actor = self.plotter.add_mesh(
            sphere,
            color=style["color"],
            opacity=style["opacity"],
            pickable=True,
            #name=actor_name
        )
        actor.Modified()
        self.plotter.render()  # s'assurer que le rendu est forcé
       # print(f"[DEBUG] Landmark rendu: {landmark.name}, pos={landmark.position}")

        # 🔹 Récupération de l’ID VTK stable
        vtk_id = actor.GetAddressAsString("")

        # 🔹 Mapping picking → landmark
        self.landmark_pick_map[vtk_id] = landmark

       # print(  f"RENDER LM {landmark.name} | actor id = {vtk_id}")

        # Stocke le lien acteur → landmark via le nom
        # self.landmark_actors[actor_name] = landmark
        # self.landmark_mesh_map[sphere] = landmark
        # Stocke le lien acteur → landmark pour le picking
        # self.landmark_actors[id(actor)] = landmark
        # self.landmark_actors[actor] = landmark
        # 🔒 verrou visuel
        actor.Modified()
        
        return actor  # 🔹 Important pour refresh_landmarks
  # =========================================================
    # RAFRAÎCHISSEMENT CENTRALISÉ
    # =========================================================
    # Cette méthode :
    # - supprime tous les acteurs graphiques existants
    # - redessine tous les templates actifs selon leur état
    # - garantit que l’affichage est toujours cohérent avec l’état métier
    # - doit être appelée après toute modification d’état (selection, validation, rejet)

    def refresh_landmarks(self):
        """
        Rafraîchit l’affichage de tous les landmarks en fonction de leur état métier.
        """
 
        if not self._mesh_ready or self.plotter is None:
            return
        
        # 1️⃣ Supprimer tous les acteurs existants des landmarks
        for data in self._landmark_templates.values():
            for actor in data.get("actors", []):
                try:
                    self.plotter.remove_actor(actor)
                except Exception:
                    pass

        # 2️⃣ Réinitialiser le mapping mesh → landmark
      
        self.landmark_pick_map.clear()

        # 3️⃣ Redessiner tous les landmarks selon leur état
        for data in self._landmark_templates.values():
            new_actors = []
            for lm in data["landmarks"]:
                actor = self._render_landmark(lm)  # couleur selon état
                new_actors.append(actor)
            data["actors"] = new_actors  # remplace les anciens
        
        self.plotter.reset_camera_clipping_range()
        
        # 4️⃣ Rafraîchir le rendu
        self.plotter.render()
   
    def show_hover_label(self, landmark: Landmark):
        """
        Affiche le nom du landmark en survol (sans refresh global).
        """
        # Éviter recréation inutile
        if self._hover_label_landmark == landmark:
            return

        self.clear_hover_label()

        pos = landmark.to_array()

        self._hover_label_actor = self.plotter.add_point_labels(
            [pos],
            [landmark.name],
            point_size=0,
            font_size=14,
            text_color="black",
            shape_opacity=0.3,
            always_visible=True
        )

        self._hover_label_landmark = landmark

    def clear_hover_label(self):
        """
        Supprime le label de survol.
        """
        if self._hover_label_actor:
            try:
                self.plotter.remove_actor(self._hover_label_actor)
            except Exception:
                pass

        self._hover_label_actor = None
        self._hover_label_landmark = None

    def get_all_landmarks(self) -> list[Landmark]:
        """
        Retourne la liste de tous les landmarks actuellement affichés.
        """
        landmarks = []
        for data in self._landmark_templates.values():
            landmarks.extend(data["landmarks"])
        return landmarks
    
    def get_current_landmarks(self) -> LandmarkSet:
        if not self._landmark_templates:
            return LandmarkSet()

        key = list(self._landmark_templates.keys())[-1]
        landmarks_list = self._landmark_templates[key]["landmarks"]

        lm_set = LandmarkSet()
        for lm in landmarks_list:
            lm_set.add(lm)

        return lm_set
    
    def highlight_landmarks_for_measurement(self, landmark_codes: list[str]):
        """
        Met en évidence les landmarks nécessaires pour une mesure.
        """

        # 🔹 Reset visuel
        self.clear_highlight()
        normalized_codes = [c.lower() for c in landmark_codes]

        for data in self._landmark_templates.values():
            landmarks = data["landmarks"]
            actors = data["actors"]
            print("codes attendus:", landmark_codes)
            for lm, actor in zip(landmarks, actors):
                print("lm.name:", lm.name)
                if lm.name.lower() in normalized_codes:
                    # 🔥 highlight guidage
                    actor.GetProperty().SetColor(1.0, 0.5, 0.0)  # orange
                    actor.GetProperty().SetOpacity(1.0)

                else:
                    # 🔹 atténuer les autres
                    actor.GetProperty().SetOpacity(0.2)

        self.plotter.render()

    def clear_highlight(self):
        """
        Réinitialise l'affichage des landmarks
        """

        for data in self._landmark_templates.values():
            landmarks = data["landmarks"]
            actors = data["actors"]

            for lm, actor in zip(landmarks, actors):
                style = self._get_landmark_style(lm)
                rgb = self._color_to_rgb(style["color"])
                actor.GetProperty().SetColor(*rgb)
                actor.GetProperty().SetOpacity(style["opacity"])

        self.plotter.render()
    
    def _color_to_rgb(self, color):
        """
        Convertit une couleur PyVista (string) en RGB tuple (0-1)
        """
        COLOR_MAP = {
            "red": (1.0, 0.0, 0.0),
            "green": (0.0, 1.0, 0.0),
            "blue": (0.0, 0.0, 1.0),
            "yellow": (1.0, 1.0, 0.0),
            "orange": (1.0, 0.5, 0.0),
            "cyan": (0.0, 1.0, 1.0),
            "magenta": (1.0, 0.0, 1.0),
            "white": (1.0, 1.0, 1.0),
        }

        return COLOR_MAP.get(color, (1.0, 1.0, 1.0))  # fallback blanc
    
    def highlight_guided_landmarks(self, landmark_codes, current_index):

        self.clear_highlight()

        normalized = [c.lower() for c in landmark_codes]

        for data in self._landmark_templates.values():
            landmarks = data["landmarks"]
            actors = data["actors"]

            for lm, actor in zip(landmarks, actors):

                name = lm.name.lower()

                if name not in normalized:
                    actor.GetProperty().SetOpacity(0.1)
                    continue

                idx = normalized.index(name)

                if idx == current_index:
                    # 🔴 prochain attendu
                    actor.GetProperty().SetColor(1, 0, 0)
                    actor.GetProperty().SetOpacity(1)

                elif idx < current_index:
                    # ✅ déjà sélectionné
                    actor.GetProperty().SetColor(0, 1, 0)
                    actor.GetProperty().SetOpacity(1)

                else:
                    # 🟡 suivant
                    actor.GetProperty().SetColor(1, 1, 0)
                    actor.GetProperty().SetOpacity(0.6)

        self.plotter.render()