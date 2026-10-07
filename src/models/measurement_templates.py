# -*- coding: utf-8 -*-

from dataclasses import dataclass
from typing import List, Dict

@dataclass
class MeasurementTemplate:
    code: str
    landmarks: tuple[str, str]
    unit: str = "mm"


@dataclass
class BoneMeasurementSet:
    bone_name: str
    measurements: List[MeasurementTemplate]


# -------------------------------
# TEMPLATES STANDARD (FORDISC)
# -------------------------------

SKULL_MEASUREMENTS = BoneMeasurementSet(
    bone_name="crane",
    measurements=[
	
	# Statuts :
	# - IMPLÉMENTÉ : landmarks disponibles dans le template actuel.
	# - À COMPLÉTER : au moins un landmark reste à positionner/valider.

        # --- Dimensions globales ---
        MeasurementTemplate("GOL", ("Glabella_N°53", "Opisthocranion_N°106")),    # # IMPLÉMENTÉ
        MeasurementTemplate("BBH", ("Bregma_N°55", "Basion_N°70")),               # # À COMPLÉTER : Basion_N°70
 
        MeasurementTemplate("XCB", ("Euryon_L_N°58", "Euryon_R_N°67")),           # # IMPLÉMENTÉ
        MeasurementTemplate("FRC", ("Nasion_N°52", "Bregma_N°55")),               # # IMPLÉMENTÉ

        # --- Face ---
        MeasurementTemplate("NPH", ("Nasion_N°52", "Prosthion_N°1")),             # # IMPLÉMENTÉ
        MeasurementTemplate("ZYB", ("Zygion_L_N°33", "Zygion_R_N°26")),           # # IMPLÉMENTÉ
        MeasurementTemplate("UFBR", ("Frontomalare_temporale_L_N°36", "Frontomalare_temporale_R_N°49")),   # À COMPLÉTER 

        # --- Base ---
        MeasurementTemplate("BNL", ("Basion_N°54", "Nasion_N°52")),               # # IMPLÉMENTÉ
        MeasurementTemplate("BPL", ("Basion_N°54", "Prosthion_N°1")),             # # IMPLÉMENTÉ

        # --- Latéral ---
        MeasurementTemplate("MDH", ("Porion_L_N°60", "Porion_R_N°65")),            # # IMPLÉMENTÉ
        MeasurementTemplate("MDH", ("Mastoidale_L_N°61", "Mastoidale_R_N°66")),    # # À COMPLÉTER 
        MeasurementTemplate("ASB", ("Asterion_L_N°57", "Asterion_R_N°68")),        # # IMPLÉMENTÉ

        # --- Orbite ---
        MeasurementTemplate("OBH", ("Upper_Orbital_N°19", "Lower_Orbital_N°18")),  # # IMPLÉMENTÉ
    ]
)

MEASUREMENT_TEMPLATES: Dict[str, BoneMeasurementSet] = {
    "crane": SKULL_MEASUREMENTS,
}
