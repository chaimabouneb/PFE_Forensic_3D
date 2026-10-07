
import sys
from pathlib import Path

# Ajout de src/ au PYTHONPATH
sys.path.append(str(Path(__file__).resolve().parents[1]))




import numpy as np
from models.landmark_templates import LANDMARK_TEMPLATES
from services.landmark_projection import LandmarkProjector

# Faux nuage de points (cube)
mesh = np.random.rand(1000, 3)

template = LANDMARK_TEMPLATES["SKULL"]

projected = LandmarkProjector.project_template(mesh, template)

assert len(projected) == len(template)

print("Projection landmarks OK")
