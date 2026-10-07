# src/core/measurement_controller.py

import numpy as np
from models.measurements import Measurement
from services.measurement_engine import distance

class MeasurementController:
    """
    Orchestrateur des mesures à partir des landmarks existants.
    """

    def __init__(self, landmark_annotations, measurement_annotations, table_panel=None):
        self.annotations = landmark_annotations
        self.ui = measurement_annotations
        self.table_panel = table_panel 
        self.measurements = []
        self.active_measurement_code = None 
        self.expected_landmarks = []
        self.current_index = 0

        self.measurement_set = None

         # MODE MESURE
        self.measure_mode_active = False
        self._first_landmark = None

    def set_active_measurement(self, code: str):
        self.active_measurement_code = code
        self._first_landmark = None

    def measure_distance(self, lm1_name: str, lm2_name: str, label: str):
        lm1 = self._get_landmark_by_name(lm1_name)
        lm2 = self._get_landmark_by_name(lm2_name)

        if lm1 is None or lm2 is None:
            raise ValueError("Landmark introuvable")

        p1 = np.array(lm1.to_array())
        p2 = np.array(lm2.to_array())

        value = distance(p1, p2)

        m = Measurement(
            name=label,
            landmarks=[lm1_name, lm2_name],
            value=value,
            unit="mm",
            valid=True
        )

        self.measurements.append(m)

        #  AFFICHAGE
        self.ui.draw_distance(
            name=label,
            p1=p1,
            p2=p2,
            label=f"{value:.2f} mm"
        )

        #  MISE A JOUR DE LA TABLE (SI PRÉSENTE)
        if self.table_panel is not None:
            # code = label.split("_")[0]  # ex: GOL_Nasion_Opistho → GOL
            code = label  # ← car label = code
            self.table_panel.update_value(code, value, m.unit)

        return m

    def _get_landmark_by_name(self, name):
        for data in self.annotations._landmark_templates.values():
            for lm in data["landmarks"]:
                if lm.name == name:
                    return lm
        return None

    def toggle_measurement(self, name: str):
        self.ui.toggle(name)

    def enter_measure_mode(self):
        self.measure_mode_active = True
        self._first_landmark = None

    def exit_measure_mode(self):
        self.measure_mode_active = False
        self._first_landmark = None

    def handle_landmark_click(self, landmark):
        """
        Appelée lorsqu’un landmark est cliqué EN MODE MESURE.
        """
        if not self.measure_mode_active:
            return
        
        # 🔒 vérifier qu’une mesure est sélectionnée
        if self.active_measurement_code is None:
            print("[WARN] Sélectionnez une mesure")
            return
        expected = self.expected_landmarks

        # 🔥 sécurité
        if not expected:
            return

        # Vérifier le bon landmark
        expected_name = expected[self.current_index]

        if landmark.name != expected_name:
            print("[WARNING] Mauvais landmark sélectionné")
            return

        # BON LANDMARK

        # 1er point
        if self._first_landmark is None:
            self._first_landmark = landmark
            self.current_index += 1
            return
        # update visuel
        self.annotations.highlight_guided_landmarks(expected, self.current_index)
       # self.ui.statusBar().showMessage( f"Point {self.current_index+1}/{len(expected)}", 2000)
        
    
        # 2e point → mesure
        lm1 = self._first_landmark
        lm2 = landmark
        # pour table mesuree
        value = distance(
            np.array(lm1.to_array()),
            np.array(lm2.to_array())
        )

        #  affichage 3D
        self.ui.draw_distance(
            name=self.active_measurement_code,
            p1=np.array(lm1.to_array()),
            p2=np.array(lm2.to_array()),
            label=f"{value:.2f} mm"
        )

        #  mise à jour table
        if self.table_panel:
            self.table_panel.update_value(
                self.active_measurement_code,
                value
            )

        #  RESET guidage
        self._first_landmark = None
        self.current_index = 0

        self.annotations.clear_highlight()      

    def has_measurements(self) -> bool:
        return len(self.measurements) > 0
    
    def compute_from_template(self, measurement_set):
        """
        Calcule toutes les mesures définies dans un template.
        """
        if measurement_set is None:
            return

        for m in measurement_set.measurements:
            try:
                result = self.measure_distance(
                    m.landmarks[0],
                    m.landmarks[1],
                    m.code   # ← IMPORTANT : utiliser le code
                )
            except Exception as e:
                print(f"[WARN] Impossible de calculer {m.code}: {e}")
   
    def get_landmarks_for_measurement(self, code: str) -> list[str]:
        """
        Retourne les landmarks nécessaires pour une mesure
        """

        if self.measurement_set is None:
            return []

        for m in self.measurement_set.measurements:
            if m.code == code:
                return list(m.landmarks)

        return []
    def remove_measurement(self, code):
        self.measurements = [
            m for m in self.measurements if m.name != code
        ]