# src/models/measurements.py

from dataclasses import dataclass
from typing import List

@dataclass
class Measurement:
    """
    Objet métier représentant une mesure anthropométrique.
    """
    name: str
    landmarks: List[str]     # Noms des landmarks impliqués dans la mesure
    value: float | None = None
    unit: str = "mm"
    valid: bool = False

    def set_value(self, value: float):
        self.value = float(value)
        self.valid = True