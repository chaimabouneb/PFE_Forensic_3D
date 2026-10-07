import numpy as np

class RigidTransform:
    """
    Transformation rigide 3D :
    - rotation R
    - translation t
    """

    def __init__(self, R: np.ndarray, t: np.ndarray):
        self.R = R
        self.t = t

    # -----------------------------------
    def world_from_template(self, p):
        """Template → Monde"""
        return self.R @ p + self.t

    def template_from_world(self, p):
        """Monde → Template (INVERSE)"""
        return self.R.T @ (p - self.t)
        # Pour une matrice de rotation orthogonale : R^-1 = R.T

def compute_rigid_transform(A: np.ndarray, B: np.ndarray) -> RigidTransform:
    """
    A = template (Nx3)
    B = projected (Nx3)
    """

    centroid_A = A.mean(axis=0)
    centroid_B = B.mean(axis=0)

    AA = A - centroid_A
    BB = B - centroid_B

    H = AA.T @ BB
    U, S, Vt = np.linalg.svd(H)

    R = Vt.T @ U.T

    if np.linalg.det(R) < 0:
        Vt[2, :] *= -1
        R = Vt.T @ U.T

    t = centroid_B - R @ centroid_A

    return RigidTransform(R, t)