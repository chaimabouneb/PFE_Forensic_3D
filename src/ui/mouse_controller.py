# ============================================================
# FICHIER        : mouse_controller.py
# EMPLACEMENT    : src/ui/
# ------------------------------------------------------------
# RoLE :
# Contreleur souris pour le viewer PyVista.
#
# Responsabilites :
# - ecouter les evenements VTK (clic, deplacement, release)
# - convertir les coordonnees ecran ? monde
# - deleguer la logique metier au PickingManager
#
# NE FAIT PAS :
# - selection metier
# - modification directe des landmarks
# - rendu graphique
# ============================================================

import numpy as np
import pyvista as pv

class MouseController:
    """
    Controleur souris pour interaction avec les landmarks.

    - Ne dépend que de PickingManager pour la logique
    - Utilise uniquement les positions 3D du picking PyVista
    """

    # ---------------------------------------------------------
    def __init__(self, plotter: pv.Plotter, picking_manager, mesh_actor=None):
        """
        Parametres :
        - plotter : instance PyVista (QtInteractor ou Plotter)
        - picking_manager : instance de PickingManager
        """
        self.plotter = plotter
        self.pm = picking_manager

        # Référence au mesh pour le picking
        self.mesh_actor = mesh_actor

        # état physique souris
        self._mouse_x = 0
        self._mouse_y = 0
       
       
        # Picker VTK (cell picker = monde reel sur surface)
        self._cell_picker = pv._vtk.vtkCellPicker()
        self._cell_picker.SetTolerance(0.001)

       # Important : activer PickFromList et ajouter le mesh
        self._cell_picker.SetPickFromList(True)
        self._cell_picker.AddPickList(self.mesh_actor)


    # =========================================================
    # ACTIVATION GLOBALE
    # =========================================================
    def enable(self):
        """
        Active les interactions souris.
        """
        # 🔒 Garde-fou : installer UNE SEULE FOIS
        if hasattr(self, "_interaction_observers_installed"):
            return
        self._interaction_observers_installed = True

      
        iren = self.plotter.iren

        iren.add_observer("LeftButtonPressEvent", self._on_left_press)
        iren.add_observer("LeftButtonReleaseEvent", self._on_left_release)
        iren.add_observer("MouseMoveEvent", self._on_mouse_move)

    # =========================================================
    # CALLBACKS VTK  __ # EVENTS
    # =========================================================

    def _on_left_press(self, obj, event):
            """Clic gauche : sélection et début drag"""
            self._left_button_down = True
            x, y = obj.GetEventPosition()
            self._mouse_x, self._mouse_y = x, y
            picked_point = self._project_screen_to_world(x, y)
           
            if picked_point is None:
                return

            # 🔶 SI ON EST EN MODE AJUSTEMENT → FIGER
            if self.pm.is_adjust_mode:
                self.pm.exit_adjust_mode()
                return

            # 🔹 SINON : sélection normale
            # recherche du landmark le plus proche
            closest_lm, min_dist = self.pm.find_pick_candidate(picked_point)
            if closest_lm and min_dist < self.pm.PICK_DISTANCE_THRESHOLD:
                self.pm.pick_direct(closest_lm)
                

    def _on_mouse_move(self, obj, event):
            """Hover ou drag"""
            x, y = obj.GetEventPosition()
            self._mouse_x, self._mouse_y = x, y
            picked_point = self._project_screen_to_world(x, y)
          
          #  picked_point = self._project_screen_to_world(x, y)
          #  if picked_point is None:
           #     return
            if picked_point is None:
                self.pm.clear_hover()
                return
        
        # 🔶 MODE AJUSTEMENT → LE POINT SUIT LA SOURIS
            if self.pm.is_adjust_mode:

                # 1. projection sur le mesh
                projected_pos = self.pick_on_mesh(x, y)
                if projected_pos is None:
                    return
                # 2. ajustement du landmark
                self.pm.adjust_to(projected_pos)
                return
            
        # ======================================================
        # HOVER (uniquement si PAS de drag)
        # ======================================================
            
           # HOVER
            closest_lm, min_dist = self.pm.find_hover_candidate(picked_point)

            if closest_lm and min_dist < self.pm.HOVER_DISTANCE_THRESHOLD:
                # ne jamais hover le landmark sélectionné
                if closest_lm != self.pm.selected_landmark:
                    self.pm.hover_direct(closest_lm)
            else:
                self.pm.clear_hover()

    def _on_left_release(self, obj, event):
        """
        Fin du drag.
        """
       
    # =========================================================
    # OUTIL : eCRAN ? MONDE
    # =========================================================
    
    def _project_screen_to_world(self, x, y):
        
        if not self._cell_picker.Pick(x, y, 0, self.plotter.renderer):
                return None
        return np.array(self._cell_picker.GetPickPosition())
    
    
    def _project_screen_to_world_fixed_z(self, x, y, z_world):
        """
        Projette la souris écran (x, y) dans le monde,
        en conservant une profondeur Z constante.
        """
        renderer = self.plotter.renderer
        camera = renderer.GetActiveCamera()

        # Conversion écran -> monde (near / far)
        renderer.SetDisplayPoint(x, y, 0)
        renderer.DisplayToWorld()
        near = np.array(renderer.GetWorldPoint()[:3])

        renderer.SetDisplayPoint(x, y, 1)
        renderer.DisplayToWorld()
        far = np.array(renderer.GetWorldPoint()[:3])

        # Direction du rayon
        direction = far - near
        if abs(direction[2]) < 1e-6:
            return None

        # Intersection avec le plan Z = z_world
        t = (z_world - near[2]) / direction[2]
        world_pos = near + t * direction

        return world_pos
   
    def pick_on_mesh(self, x, y):
       
        if not self._cell_picker.Pick(x, y, 0, self.plotter.renderer):
            return None

        return np.array(self._cell_picker.GetPickPosition())