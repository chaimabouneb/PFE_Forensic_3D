# src/ui/measurement_annotations.py

import pyvista as pv
import numpy as np

class MeasurementAnnotations:
    """
    Affichage graphique des mesures (lignes + labels).
    """

    def __init__(self, plotter: pv.Plotter):
        self.plotter = plotter
        self._actors = {}  
        self.visible = True
        self.mesh = None
        self._mesh_ready = False


    def draw_distance(self, name: str, p1, p2, label: str):
        if not self.visible or not self._mesh_ready:
            return

        # Remplacer une éventuelle représentation existante de la mesure.
        self.remove(name)

        actors = []
        # Ligne: Segment représentant la mesure.
        line = pv.Line(p1, p2)
        line_actor = self.plotter.add_mesh(
            line,
            color="yellow",
            line_width=2
        )
        actors.append(line_actor)
         
        # Label : Étiquette positionnée au milieu du segment.
        mid = (np.array(p1) + np.array(p2)) / 2
        label_actor = self.plotter.add_point_labels(
            [mid],
            [label],
            font_size=14,
            text_color="black",
            always_visible=True
        )
        actors.append(label_actor)

        self._actors[name] = actors


    def remove(self, name: str):
        actors = self._actors.get(name)
        if not actors:
            return

        for a in actors:
            try:
                self.plotter.remove_actor(a)
            except Exception:
                pass

        del self._actors[name]


    # --------------------------------------------------
    def clear(self):
        """
        Supprime toutes les mesures.
        """
        for name in list(self._actors.keys()):
            self.remove(name)

    # --------------------------------------------------
    def toggle(self, state: bool):
        """
        ON / OFF global.
        """
        self.visible = state
        if not state:
            self.clear()
   
    # --------------------------------------------------
    def set_mesh(self, mesh: pv.PolyData):
        """
        Définit le mesh courant pour les mesures.
        """
        self.mesh = mesh
        self._mesh_ready = True