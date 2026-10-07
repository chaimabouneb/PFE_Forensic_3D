
import sys
from pathlib import Path

# Ajout de src/ au PYTHONPATH
sys.path.append(str(Path(__file__).resolve().parents[1]))

from models.landmarks import Landmark, LandmarkSet


def test_basic_landmark():
    lm = Landmark("Nasion", 0.0, 1.2, 3.4)
    assert lm.to_array().tolist() == [0.0, 1.2, 3.4]


def test_landmark_set():
    s = LandmarkSet()
    s.add(Landmark("Nasion", 0, 0, 0))
    s.add(Landmark("Bregma", 1, 1, 1))

    assert s.get("Nasion") is not None
    assert len(s.all()) == 2