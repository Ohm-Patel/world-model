"""A1 local: the pinned CPU environment gives a known float64 result.

This checks the environment only. It implements no camera geometry (A3).
"""
import numpy as np

# Worked by hand: A @ [1, -2, 3] = [2, -2, 4] and det(A) = 4*(3*2 - 1*1) - 1*(1*2 - 0) = 18.
A = np.array([[4, 1, 0], [1, 3, 1], [0, 1, 2]], dtype=np.float64)
B = np.array([2, -2, 4], dtype=np.float64)
EXPECTED_X = np.array([1, -2, 3], dtype=np.float64)
EXPECTED_DET = 18.0


def test_linear_solve_matches_hand_computed_result():
    x = np.linalg.solve(A, B)
    assert x.dtype == np.float64
    np.testing.assert_allclose(x, EXPECTED_X, rtol=0, atol=1e-12)
    np.testing.assert_allclose(np.linalg.det(A), EXPECTED_DET, rtol=0, atol=1e-12)


def test_repeated_solve_is_bitwise_identical():
    first = np.linalg.solve(A, B).tobytes()
    assert all(np.linalg.solve(A, B).tobytes() == first for _ in range(10))
