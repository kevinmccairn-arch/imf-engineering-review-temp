import numpy as np

Q = np.linalg.qr(np.random.default_rng(20260401).normal(size=(6, 6)))[0]
s = np.geomspace(1, 1000, 6)
s[3] = s[2] + 1e-6
K = (Q * s) @ Q.T
x = 0.52
h = x / np.sqrt(1000)
a = (1 - h*h/4) / (1 + h*h/4)
b = h / (1 + h*h/4)

def energy(p, q):
    return (0.5*(p*p + q*(q @ K)) + 0.25*q**4).sum(axis=1)

def gradient(q):
    return q @ K + q**3

def replay(z, steps, cayley):
    p, q = np.split(z.copy(), 2, axis=1)
    initial = energy(p, q)
    worst = np.zeros_like(initial)
    for j in range(steps):
        if cayley:
            r = p - h/2*(gradient(q) - q)
            r, q = a*r - b*q, b*r + a*q
            p = r - h/2*(gradient(q) - q)
            if j == 0:
                p0, q0 = np.split(z, 2, axis=1)
                half = p0 - h/2*gradient(q0)
                target = q0 + b*half
                np.testing.assert_allclose(q, target, rtol=1e-12, atol=1e-12)
                np.testing.assert_allclose(p, half - h/2*gradient(target),
                                           rtol=1e-12, atol=1e-12)
        else:
            p -= h/2*gradient(q)
            q += h*p
            p -= h/2*gradient(q)
        worst = np.maximum(worst, np.abs(energy(p, q)/initial - 1))
    if not np.isfinite(worst).all():
        raise ArithmeticError("Nonfinite trajectory in replay")
    return worst

print("NumPy", np.__version__)
for i, T in enumerate(np.geomspace(1, 100, 5)):
    z = np.array([np.random.default_rng(700000 + 100*i + j).normal(size=12)
                  for j in range(100)])
    steps = round(T/h)
    for method in ("Cayley", "Verlet"):
        errors = replay(z, steps, method == "Cayley")
        print(round(T, 2), steps, method, round(np.median(errors)/x**2, 5),
              int((errors <= 0.05).sum()))
