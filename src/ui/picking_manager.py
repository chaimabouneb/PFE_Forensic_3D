# ============================================================
# FICHIER        : picking_manager.py
# EMPLACEMENT    : src/ui/
# ------------------------------------------------------------
# R�LE :
# Gestionnaire M�TIER de la s�lection / drag / hover des
# landmarks � partir de positions 3D monde.
#
# AUCUNE d�pendance :
# - souris
# - Qt
# - PyVista
#
# Ce module ne fait que D�CIDER.
# ============================================================

import numpy as np
from typing import Optional
from models.landmarks import Landmark


class PickingManager:
    """
    Gestionnaire de picking 3D des landmarks.

    Responsabilites :
    - selection du landmark le plus proche
    - gestion du drag (debut / deplacement / fin)
    - gestion du hover
    - application des etats metier

    Ce module ne dessine rien.
    """

    # ---------------------------------------------------------
    # PARAM�TRES M�TIER (CENTRALIS�S)
    # ---------------------------------------------------------
    PICK_DISTANCE_THRESHOLD = 3.0    # mm
    HOVER_DISTANCE_THRESHOLD = 3.0   # mm

    # ---------------------------------------------------------
    def __init__(self, annotations, measurement_controller=None):
        """
        annotations : instance de LandmarkAnnotations
        """
        self.annotations = annotations
        self.measurement_controller = measurement_controller

        self.selected_landmark: Optional[Landmark] = None
        self._dragging = False
        self._dragged_landmark: Optional[Landmark] = None
        self.hovered_landmark: Optional[Landmark] = None

        self.is_adjust_mode = False
        self.adjusting_landmark: Optional[Landmark] = None

    # =========================================================
    # SeLECTION (CLICK)
    # =========================================================
    def pick(self, world_pos: np.ndarray) -> Optional[Landmark]:
        """
        S�lectionne le landmark le plus proche d'une position monde.
        """
        closest_lm, min_dist = self._find_closest_landmark(world_pos)

        # Trop loin ? d�s�lection
        if closest_lm is None or min_dist > self.PICK_DISTANCE_THRESHOLD:
            if self.selected_landmark:
                self.selected_landmark.state = "projected"
                self.selected_landmark = None
                self.annotations.refresh_landmarks()
            return None

        # D�s�lection pr�c�dente
        if self.selected_landmark:
            self.selected_landmark.state = "projected"

        # Nouvelle s�lection
        closest_lm.state = "selected"
        self.selected_landmark = closest_lm

        self.annotations.refresh_landmarks()
        return closest_lm

    # =========================================================
    # DRAG
    # =========================================================
    def start_drag(self) -> bool:
        """
        D�marre un drag si un landmark est s�lectionn�.
        """
        if self.selected_landmark is None:
            return False

        self._dragging = True
        self._dragged_landmark = self.selected_landmark

        self._dragged_landmark.state = "adjusted"
        self.annotations.refresh_landmarks()

        return True

    def drag_to(self, world_pos: np.ndarray) -> None:
        """
        Deplace le landmark selectionne.
        """
        if not self._dragging or self._dragged_landmark is None:
            return

        self._dragged_landmark.position = world_pos.tolist()
        # self._dragged_landmark.state = "adjusted"
        self.annotations.refresh_landmarks()

    def end_drag(self) -> None:
        """
        Termine le drag.
        """
        if not self._dragging:
            return

        self._dragging = False

        if self._dragged_landmark:
                self._dragged_landmark.state = "adjusted"

        self._dragged_landmark = None
        self.annotations.refresh_landmarks()

    # =========================================================
    # HOVER
    # =========================================================
    def hover(self, world_pos: np.ndarray) -> Optional[Landmark]:
        """Gestion du survol (hover) strictement visuel."""

        # ❌ Pas de hover pendant un drag
        if self._dragging:
            return None

        closest_lm, min_dist = self._find_closest_landmark(world_pos)

        # 🔹 Aucun landmark valide sous la souris
        if closest_lm is None or min_dist > self.HOVER_DISTANCE_THRESHOLD:
            self.clear_hover()
            return None

        # 🔹 Ne jamais hover le landmark sélectionné
        if closest_lm == self.selected_landmark:
            self.clear_hover()
            return None

        # 🔹 Déjà en hover → rien à faire
        if closest_lm == self.hovered_landmark:
            return closest_lm

        # 🔹 Changement de hover
        self.clear_hover()

        closest_lm.state = "hover"
        self.hovered_landmark = closest_lm
        self.annotations.refresh_landmarks()

        return closest_lm


    def hover_direct(self, landmark: Landmark):
        """Hover direct à partir d’un landmark déjà identifié."""

        # ❌ Pas de hover pendant drag
        if self._dragging:
            return

        # ❌ Jamais de hover sur le sélectionné
        if landmark == self.selected_landmark:
           # self.clear_hover()
            return

        # 🔹 Déjà hover → rien à faire
        if landmark == self.hovered_landmark:
            return

        self.clear_hover()

        landmark.state = "hover"
        self.hovered_landmark = landmark
        self.annotations.refresh_landmarks()
        self.annotations.show_hover_label(landmark)

    def clear_hover(self):
        """Supprime le hover sans jamais toucher à la sélection."""

        if not self.hovered_landmark:
            return

        # ❌ Ne jamais modifier le landmark sélectionné
        if self.hovered_landmark != self.selected_landmark:
            self.hovered_landmark.state = "projected"

        self.hovered_landmark = None
        self.annotations.refresh_landmarks()
        self.annotations.clear_hover_label()

    # =========================================================
    # OUTILS INTERNES
    # =========================================================
    def _find_closest_landmark(self, world_pos: np.ndarray):
        """
        Recherche du landmark le plus proche.
        """
        closest_lm = None
        min_dist = float("inf")

        for data in self.annotations._landmark_templates.values():
            for lm in data["landmarks"]:
                lm_pos = np.array(lm.to_array())
                dist = np.linalg.norm(world_pos - lm_pos)
                if dist < min_dist:
                    min_dist = dist
                    closest_lm = lm

        return closest_lm, min_dist

    def pick_direct(self, landmark: Landmark):

        if self.selected_landmark:
            self.selected_landmark.state = "projected"

        landmark.state = "selected"
        self.selected_landmark = landmark
        self.annotations.refresh_landmarks()
        self.annotations.clear_hover_label()

        # 🔹 NOTIFICATION MODE MESURE
        if self.measurement_controller:
            self.measurement_controller.handle_landmark_click(landmark)
    # =========================================================
    # INTERFACE PUBLIQUE POUR LE HOVER
    # =========================================================
    def find_hover_candidate(self, world_pos: np.ndarray):
        """
        Interface publique pour identifier un landmark candidat au hover.
        Retourne (landmark, distance).
        """
        return self._find_closest_landmark(world_pos)
    
    # =========================================================
    # INTERFACE PUBLIQUE POUR LE PICK (CLICK)
    # =========================================================
    def find_pick_candidate(self, world_pos: np.ndarray):
        """
        Interface publique pour identifier un landmark candidat à la sélection.
        Retourne (landmark, distance).
        """
        return self._find_closest_landmark(world_pos)
    
    # =========================================================
    # AJUSTEMENT (MODE EXPLICITE)
    # =========================================================

    def enter_adjust_mode(self) -> bool:
        if self.selected_landmark is None:
            return False
			
        self.adjusting_landmark = self.selected_landmark
        self.is_adjust_mode = True

        self.adjusting_landmark.state = "adjusted"
        self.annotations.refresh_landmarks()
        return True


    def adjust_to(self, world_pos: np.ndarray):
        if not self.is_adjust_mode or self.adjusting_landmark is None:
            return

        # 🔹 1. Mise à jour monde 
        self.adjusting_landmark.position = np.array(world_pos, dtype=float)

        # 🔹 2. Conversion inverse → TEMPLATE
        bone_name = self._find_bone_of_landmark(self.adjusting_landmark)

        if bone_name:
            transform = self.annotations._landmark_templates[bone_name].get("transform", None)

            if transform is None:
                print(f"[WARN] Transform manquant pour le landmark {self.adjusting_landmark.name} (bone={bone_name})")
                return  # ou skip cette étape

           # 🔹 Conversion inverse : WORLD → APPROX
            approx_pos = transform.template_from_world(world_pos)

            # 🔹 Bounding box du mesh
            min_bounds = self.annotations.mesh.points.min(axis=0)
            max_bounds = self.annotations.mesh.points.max(axis=0)

            # 🔹 Conversion APPROX → NORMALIZED (0–1)
            normalized = (approx_pos - min_bounds) / (max_bounds - min_bounds)

            # 🔹 Sécurisation (IMPORTANT)
            normalized = np.clip(normalized, 0.0, 1.0)

            # 🔹 Stockage
            self.adjusting_landmark.template_position = normalized
            self.adjusting_landmark.is_adjusted = True  # <-- FLAG AJOUTÉ

        # 🔹 refresh
        self.annotations.refresh_landmarks()
        # 🔹 print global
        # self.print_template_landmarks()   # appel temporaire seulement pour ajuster les landmarks template

    def exit_adjust_mode(self):
        if self.adjusting_landmark:
            self.adjusting_landmark.state = "selected"

        self.adjusting_landmark = None
        self.is_adjust_mode = False
        self.annotations.refresh_landmarks()

    def select_landmark_from_ui(self, landmark: Landmark):
        """
        Sélection déclenchée depuis l’UI (tableau).
        """
        self.pick_direct(landmark)

    # =========================================================
    # ADAPTATEURS UI (Table → PickingManager)
    # =========================================================

    def select_landmark(self, name: str):
        """
        Sélection d’un landmark depuis l’UI (table).
        """
        landmark = self._find_landmark_by_name(name)
        if landmark:
            self.select_landmark_from_ui(landmark)


    def highlight_landmark(self, name: str):
        """
        Hover déclenché depuis l’UI (survol de ligne).
        """
        landmark = self._find_landmark_by_name(name)
        if landmark:
            self.hover_direct(landmark)


    def clear_highlight(self):
        """
        Fin de hover depuis l’UI.
        """
        self.clear_hover()


    # ---------------------------------------------------------
    # OUTIL INTERNE
    # ---------------------------------------------------------
    def _find_landmark_by_name(self, name: str) -> Optional[Landmark]:
        """
        Recherche d’un landmark par son nom dans les templates chargés.
        """
        for data in self.annotations._landmark_templates.values():
            for lm in data["landmarks"]:
                if lm.name == name:
                    return lm
        return None

    def _find_bone_of_landmark(self, landmark):
        for bone_name, data in self.annotations._landmark_templates.items():
            if landmark in data["landmarks"]:
                return bone_name
        return None

    def print_template_landmarks(self):
        """
        Affiche tous les landmarks dans l’espace TEMPLATE (normalisé)
        """
        for bone_name, data in self.annotations._landmark_templates.items():
            transform = data.get("transform", None)

            if transform is None:
                print(f"[WARN] Pas de transformation pour {bone_name}")
                continue

            print(f"\n===== {bone_name} (TEMPLATE SPACE) =====")

            for lm in data["landmarks"]:

                if hasattr(lm, "template_position"):
                    tag = "[MODIFIED]" if getattr(lm, "is_adjusted", False) else "[DEFAULT]"
                    print(f"{lm.name}: {lm.template_position} {tag}")
                    # print(f"{lm.name}: {lm.template_position}")
                else:
                    print(f"{lm.name}: [DEFAULT] {lm.to_array()}")