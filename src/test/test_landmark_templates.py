import sys
from pathlib import Path

# Ajout de src/ au PYTHONPATH
sys.path.append(str(Path(__file__).resolve().parents[1]))

from models.landmark_templates import LANDMARK_TEMPLATES

def test_skull_template():
    skull = LANDMARK_TEMPLATES["SKULL"]
    assert skull.bone_name == "SKULL"
    assert "Nasion" in [lm.name for lm in skull.all()]

if __name__ == "__main__":
    test_skull_template()
    print("Template SKULL OK")
