
import sys
from pathlib import Path

# Ajout du dossier src/ au PYTHONPATH
sys.path.append(str(Path(__file__).resolve().parents[1]))


import numpy as np
from services.measurement_engine import distance

def test_distance():
    p1 = np.array([0, 0, 0])
    p2 = np.array([3, 4, 0])

    assert distance(p1, p2) == 5.0
