"""Student work. Preserve the inputs, including noncontiguous views."""

import numpy as np
from numpy.typing import NDArray

Matrix = NDArray[np.float64]


def project_rows(x: Matrix, direction: Matrix) -> tuple[Matrix, Matrix]:
    """Return projections of each row onto a nonzero direction and residuals."""
    raise NotImplementedError("Project rows without requiring a unit direction")


def compress_rank_one(x: Matrix) -> tuple[Matrix, float]:
    """Return a best rank-at-most-one matrix and the Frobenius norm of the error."""
    raise NotImplementedError("Approximate an uncentered matrix using its leading singular triplet")
