# -*- coding: utf-8 -*-
"""
Définition des templates de landmarks ostéométriques par type d'os.

Les coordonnées du template crânien correspondent aux positions de référence
définies sur le modèle 3D de démonstration et validées avec l'expert
anthropologue. Elles servent de référence initiale pour les opérations de
recalage et de projection sur de nouveaux modèles 3D.
"""

from typing import Dict, List
import numpy as np
from models.landmarks import Landmark


class LandmarkTemplate:
    """
    Template de landmarks pour un os donne (ex : SKULL, FEMUR).
    """

    def __init__(self, bone_name: str, landmarks: List[Landmark]):
        self.bone_name = bone_name.upper()
        self.landmarks = {lm.name: lm for lm in landmarks}

    def get(self, name: str) -> Landmark:
        return self.landmarks[name]

    def all(self) -> List[Landmark]:
        return list(self.landmarks.values())
    
    def __len__(self):
        return len(self.landmarks)
    
# ============================================================
# TEMPLATE CRÂNIEN — LANDMARKS UTILISÉS POUR LES MESURES FORDISC
# ============================================================

SKULL_TEMPLATE = LandmarkTemplate(
    bone_name="Crane",
    landmarks=[
          # ===============================
        # AXE SAGITTAL (FIABLE)
        # ===============================
        Landmark("Glabella_N°53",        np.array([0.31610579, 0.70996053, 0.09864586])),
        Landmark("Basion_N°54",          np.array([0.32610579, 0.80996053, 0.09864586])),
        Landmark("Nasion_N°52",          np.array([0.31925631, 0.64184552, 0.09755813])),
        Landmark("Bregma_N°55",          np.array([0.35711986, 0.9863082,  0.41461087])),
        Landmark("Lambda_N°56",          np.array([0.54071772, 0.62658127, 0.97242906])),
        Landmark("Opisthocranion_N°106", np.array([0.55966459, 0.48680977, 0.99958293])),
        Landmark("Prosthion_N°1",        np.array([0.32520951, 0.31261957, 0.03270174])),

        # ===============================
        # ORBITES
        # ===============================
        Landmark("Orbitale_L_N°18",      np.array([0.19093856, 0.49366511, 0.16450312])),
        Landmark("Orbitale_R_N°18",      np.array([0.52204193, 0.50193711, 0.06905164])), 

        Landmark("Supraorbitale_L_N°19", np.array([0.10408186, 0.65294269, 0.19506086])),
        Landmark("Supraorbitale_R_N°19", np.array([0.53198377, 0.68883911, 0.07134754])), 

        # ===============================
        # REGION NASALE
        # ===============================
        Landmark("Alare_L_N°4",          np.array([0.220, 0.420, 0.090])),
        Landmark("Alare_R_N°7",          np.array([0.41925384, 0.43161172, 0.06134075])),

        Landmark("NasaleInf_L_N°9",      np.array([0.28061433, 0.5481922, 0.09257623])),
        Landmark("NasaleInf_R_N°10",     np.array([0.38497136, 0.55985662, 0.07317374])),

        # ===============================
        # REGION ORBITALE DETAIL
        # ===============================
        Landmark("Dacryon_L_N°23",       np.array([0.28833564, 0.61424529, 0.1514187])),
        Landmark("Dacryon_R_N°24",       np.array([0.43681094, 0.62964603, 0.14734062])),

        Landmark("Ectoconchion_L_N°22",  np.array([0.06737549, 0.54727657, 0.25103695])),
        Landmark("Ectoconchion_R_N°25",  np.array([0.65653082, 0.56058957, 0.09505726])),

        # ===============================
        # FACE LATERALE
        # ===============================
        Landmark("Zygion_L_N°33",        np.array([0.00847275, 0.40418225, 0.34202526])),
        Landmark("Zygion_R_N°26",        np.array([0.82280734, 0.44689666, 0.23093404])),

        Landmark("Jugale_L_N°34",        np.array([0.00180983, 0.42534816, 0.38240572])),
        Landmark("Jugale_R_N°51",        np.array([0.820, 0.430, 0.180])),

        Landmark("Zygomaxillare_L_N°30", np.array([0.06020528, 0.36477033, 0.26634784])),
        Landmark("Zygomaxillare_R_N°29", np.array([0.73352617, 0.39197035, 0.14156752])),

        # ===============================
        # NEUROCRANE LATERAL
        # ===============================
        Landmark("Eurion_L_N°58",        np.array([0.15506231, 0.57753101, 0.83843186])),
        Landmark("Eurion_R_N°67",        np.array([0.99807272, 0.61415781, 0.59608058])),

        Landmark("Asterion_L_N°57",      np.array([0.17906311, 0.43764779, 0.83005241])),
        Landmark("Asterion_R_N°68",      np.array([0.850, 0.550, 0.850])),

        # ===============================
        # BASE DU CRANE                  
        # ===============================
		# Landmarks non encore positionnés définitivement sur le modèle de référence. Leur localisation doit être validée par l'expert anthropologue avant activation dans le template.
		
        # Landmark("Basion_N°70",          np.array([0.500, 0.250, 0.300])),
        # Landmark("Opisthion_N°69",       np.array([0.500, 0.220, 0.420])),

        #  Landmark("FOB_L_N°72",           np.array([0.460, 0.240, 0.350])),
        #  Landmark("FOB_R_N°71",           np.array([0.540, 0.240, 0.350])),

        # ===============================
        # OREILLE 
        # ===============================
        Landmark("Porion_L_N°60",        np.array([0.08493583, 0.42727246, 0.60514265])),
        Landmark("Porion_R_N°65",        np.array([0.91555368, 0.45141007, 0.42425852])),

    ]
)

# Registre global des templates
LANDMARK_TEMPLATES: Dict[str, LandmarkTemplate] = {
    "SKULL": SKULL_TEMPLATE,
}
