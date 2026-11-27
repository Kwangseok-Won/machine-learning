"""MIT 18.S096 notes, chapter 3: the Jacobian of f(A) = A^2 and A^3 via vec and Kronecker products.

vec stacks columns (column-major), so NumPy needs order="F" when flattening and reshaping.
"""
import numpy as np


def vec(M):
    return M.reshape(-1, order="F")


def unvec(v, m):
    return v.reshape(m, m, order="F")


def numerical_jacobian(f, A, h=1e-6):
    """Central differences of vec(f(A)) with respect to vec(A)."""
    m = A.shape[0]
    a = vec(A)
    J = np.zeros((m * m, m * m))
    for k in range(m * m):
        step = np.zeros(m * m)
        step[k] = h
        J[:, k] = (vec(f(unvec(a + step, m))) - vec(f(unvec(a - step, m)))) / (2 * h)
    return J


np.set_printoptions(suppress=True, precision=3)
p, q, r, s = 1.0, 2.0, 3.0, 4.0
A = np.array([[p, r], [q, s]])          # vec A = (p, q, r, s)
I = np.eye(2)
by_formula = np.array([[2 * p, r, q, 0], [q, p + s, 0, q], [r, 0, p + s, r], [0, r, q, 2 * s]])
by_kron = np.kron(I, A) + np.kron(A.T, I)
by_numbers = numerical_jacobian(lambda X: X @ X, A)
print("A =\n", A)
print("Jacobian of vec(A^2), I(x)A + A^T(x)I:\n", by_kron)
print("equals the notes' 4x4 matrix:", np.allclose(by_kron, by_formula))
print("equals central differences:", np.allclose(by_kron, by_numbers, atol=1e-6))

rng = np.random.default_rng(1)
B, C, M = rng.normal(size=(3, 3)), rng.normal(size=(3, 3)), rng.normal(size=(3, 3))
print("\n(A (x) B) vec C == vec(B C A^T):", np.allclose(np.kron(M, B) @ vec(C), vec(B @ C @ M.T)))
I3 = np.eye(3)
cube = np.kron((M @ M).T, I3) + np.kron(M.T, M) + np.kron(I3, M @ M)
print("Jacobian of vec(A^3) matches differences:",
      np.allclose(cube, numerical_jacobian(lambda X: X @ X @ X, M), atol=1e-5))
