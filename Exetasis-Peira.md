# Exetasis-Peira | Mathematical and engineering review for Nick

[Stratum Research Group · reviewed source at 46a0445](https://github.com/Stratum-Research-Group/Exetasis-Peira/tree/46a04456cee60632421d0650d5b8d0976172cab4) · [Published results](https://github.com/Stratum-Research-Group/Exetasis-Peira/blob/46a0445/RESULTS.md) · [Independent replay](#independent-replay)

**Nick, I would keep developing the validation instrument.** Its strongest result is a reproducible measurement of how energy error behaves in a particular family of stiff oscillators. The next question is whether the clutch buys more accuracy, a larger usable time step or lower computational cost than a simpler method.

I independently reconstructed the headline test in NumPy. The clutch and ordinary velocity Verlet each passed **257 of 500** trajectories at the 5% energy tolerance. The mean coefficients differed by about **0.13%**. There is a mathematical reason for the close agreement. In this configuration the clutch changes just one coefficient in Verlet.

**My first three changes would be to protect the evidence ledger, publish the paired baseline and test a split that puts the stiff modes inside the Cayley solve.** For IMF, the most important separate experiment is to measure the Jacobian and causal behavior of the learned gate.

## What the method does

A simulation advances in discrete steps. A method can look accurate for a few steps and gradually inject energy, damp oscillations or lose phase. Exetasis-Peira checks which properties survive repeated updates. A useful mental model is a clock whose pendulum keeps the right amplitude but slowly loses time. Energy and timing need separate tests.

The [oscillator harness](https://github.com/Stratum-Research-Group/Exetasis-Peira/blob/46a0445/harness.py#L374-L400) uses positions $q$, momenta $p$, a symmetric stiffness matrix $K$ and a quartic interaction of strength $\lambda$. Its Hamiltonian is

$$
H(p,q)=\tfrac12 p^T p+\tfrac12 q^T Kq+\tfrac{\lambda}{4}\sum_i q_i^4.
$$

Write $F(q)=Kq+\lambda q^{\circ3}$ for the gradient of the potential. The cube acts on each coordinate. The equations are $\dot q=p$ and $\dot p=-F(q)$. Different eigenvalues of $K$ produce different linear frequencies. The fastest mode can force an explicit integrator to use tiny steps even when the slow modes are the ones of interest.

### What the geometric tests mean

With the repository's ordering $z=(p,q)$, use $J=\begin{pmatrix}0&-I\\I&0\end{pmatrix}$. A symplectic map preserves the canonical pairing between perturbations of position and momentum. In one degree of freedom this means preserving signed area in phase space. In higher dimensions it is stronger than volume preservation.

| Question | Test | What a pass establishes |
|---|---|---|
| Is the generator Hamiltonian? | $\Omega^T J+J\Omega=0$ | Its linear flow preserves the canonical symplectic form. |
| Is the update symplectic? | $M^TJM=J$ | The update preserves that form. For a nonlinear map use its full Jacobian for $M$. |
| Does a real update preserve length? | $M^TM=I$ | Euclidean norm is conserved. This alone cannot establish symplecticity in general. |
| Can the step be undone? | $M_{-h}M_h=I$ | The reverse step recovers the starting state when both maps exist. |
| Is the simulation accurate? | Energy deviation, phase error and state error against a reference | These measure different consequences of discretization. No single structural test answers all three. |

Explicit Euler grows the amplitude of a harmonic oscillator. Damping shrinks it, which can be appropriate for a dissipative model. Symplectic schemes often keep energy errors bounded over long intervals under suitable assumptions. They can still become unstable or accumulate large phase errors. [Hairer, Lubich and Wanner explain the long-time behavior through backward error analysis](https://www.cambridge.org/core/journals/acta-numerica/article/abs/geometric-numerical-integration-illustrated-by-the-stormerverlet-method/E55395D5DD7A4E0526D10EA74DA6C46B).

### The Cayley step

For $\dot z=\Omega z$, the exact flow is $e^{h\Omega}z$. Applying implicit midpoint gives

$$
(I-\tfrac h2\Omega)z_{n+1}=(I+\tfrac h2\Omega)z_n,
\qquad
C_h=(I-\tfrac h2\Omega)^{-1}(I+\tfrac h2\Omega).
$$

The [implementation](https://github.com/Stratum-Research-Group/Exetasis-Peira/blob/46a0445/clutch/symplectic_clutch.py#L228-L238) solves a linear system. It needs no eigenvector basis, which is useful for defective matrices without a complete set of eigenvectors. Conditioning of the solve still matters. An exact solve of this equation has local error $O(h^3)$ relative to the exponential and ordinarily gives second-order global accuracy over fixed time.

For a fixed Hamiltonian generator the map is symplectic. For a real skew-symmetric generator it is orthogonal. Both statements follow by expanding the two quadratic forms with $I\pm h\Omega/2$ and cancelling the cross terms. Replacing $h$ by $-h$ exchanges the factors, giving the inverse when both exist.

For the unit oscillator $\Omega=J$, the step is a rotation through $2\arctan(h/2)$ instead of the exact angle $h$. The squared norm stays constant in exact arithmetic, while the angle lags by about $h^3/12$ per step. For a mode with eigenvalue $i\omega$ the multiplier is

$$
\mu=\frac{1+ih\omega/2}{1-ih\omega/2},\qquad |\mu|=1.
$$

This is useful for oscillatory linear modes. As $h\omega$ grows, the angle approaches $\pi$ and the multiplier approaches $-1$. That explains the distance-to-minus-one diagnostic. A singular forward solve is a different event. It occurs when $I-h\Omega/2$ is singular. Unit-modulus eigenvalues alone also cannot exclude growth from Jordan blocks.

## Why the flagship experiment tracks Verlet

The [fixed configuration](https://github.com/Stratum-Research-Group/Exetasis-Peira/blob/46a0445/harness.py#L192-L224) sets the coupling effectively to one, uses identity cross-coupling and zero within-block rotations, and selects the linear solve. The [symmetric split](https://github.com/Stratum-Research-Group/Exetasis-Peira/blob/46a0445/harness.py#L563-L611) applies half a kick from $F(q)-q$, a unit oscillator Cayley step and the remaining half kick.

Here is a short derivation for this review. Define $B_g(p,q)=(p-hg(q)/2,q)$ and $D_b(p,q)=(p,q+bp)$. Let $u(q)=q$. Direct multiplication gives

$$
C_h(J)=
\frac{1}{1+h^2/4}
\begin{pmatrix}(1-h^2/4)I&-hI\\hI&(1-h^2/4)I\end{pmatrix}
= B_u\circ D_b\circ B_u,\qquad b=\frac{h}{1+h^2/4}.
$$

Adjacent kicks add because they leave $q$ unchanged. Combining $B_{F-u}$ with $B_u$ on each side gives the entire nonlinear update

$$
\begin{aligned}
p_{n+1/2}&=p_n-\tfrac h2F(q_n),\\
q_{n+1}&=q_n+b\,p_{n+1/2},\\
p_{n+1}&=p_{n+1/2}-\tfrac h2 F(q_{n+1}).
\end{aligned}
$$

**Velocity Verlet uses $b=h$.** At $h=0.52/\sqrt{1000}$ the clutch uses $b/h=0.9999324$, a drift reduction of just 0.00676%. The reduction holds even for the nonlinear potential in this experiment. It assumes the fixed unit generator and ideal arithmetic. Arbitrary generators, learned gates and the approximate solver require separate analysis.

There is also a testable linear prediction. For a harmonic mode with stiffness $k$, the step matrix has determinant one and trace $2-hbk$. The oscillatory interior is $0<hbk<4$. For $k>1$ the upper edge is $h\sqrt{k}=2\sqrt{k/(k-1)}$, compared with $2$ for Verlet. At $k=1000$ the predicted edges are about 2.001 and 2.000. A sweep spaced by 0.025 cannot resolve that difference. Check it first with $\lambda=0$ and a single eigenmode. The nonlinear failure threshold is a separate measurement.

## What the experiments establish

The [time sweep](https://github.com/Stratum-Research-Group/Exetasis-Peira/blob/46a0445/a5_t_exponent.py#L30-L90) uses six coordinates, a fixed orthogonal basis, $\kappa=1000$, a near-degenerate eigenvalue gap of $10^{-6}$, $\lambda=1$ and 100 disjoint Gaussian starts per duration. Define

$$
x=h\sqrt{\kappa},\quad E_{\max}=\max_n\frac{|H_n-H_0|}{|H_0|},\quad C=\frac{\operatorname{median}(E_{\max})}{x^2}.
$$

At $x=0.52$ a pass means $E_{\max}\le 0.05$ in this sweep. The [broader A5 classifier](https://github.com/Stratum-Research-Group/Exetasis-Peira/blob/46a0445/harness_v3.py#L519-L529) also compares against Verlet. Keep the two labels distinct in reports.

| Target time | Steps | Clutch C | Verlet C | Clutch passes | Verlet passes |
|---:|---:|---:|---:|---:|---:|
| 1 | 61 | 0.18693 | 0.18715 | 50 | 50 |
| 3.16 | 192 | 0.17390 | 0.17418 | 52 | 52 |
| 10 | 608 | 0.16644 | 0.16661 | 54 | 54 |
| 31.62 | 1,923 | 0.18317 | 0.18339 | 52 | 52 |
| 100 | 6,081 | 0.19028 | 0.19055 | 49 | 49 |
| **Mean C and total passes** | | **0.18015** | **0.18038** | **257/500** | **257/500** |

These are independent formula-level NumPy results. The clutch column reproduces the published values to their displayed precision. Equal counts alone do not establish identical trajectories or statistical equivalence. A 50% pass rate is a useful calibration point but a poor default for a user who needs reliable accuracy.

The [authors report](https://github.com/Stratum-Research-Group/Exetasis-Peira/blob/46a0445/RESULTS.md) a mean $C$ of about 0.1801 with sample standard deviation 0.0089 over five durations. Taking $C=0.180$ suggests $x\approx\sqrt{0.05/0.180}=0.527$ at the median threshold. The five durations all use the same $x$, so this experiment alone cannot estimate the exponent of $x$. The separate off-contour study reports 9 of 12 predicted brackets, with all three misses in one ensemble. That is a reason to investigate dependence on initial conditions.

The authors fit $\operatorname{median}(E_{\max})\propto T^\alpha$ and report $\alpha=0.0132\pm0.0156$ after rescaling, with unscaled standard error 0.0208. This supports little measured growth across $T=1$ to $100$ for this ensemble. Five fitted time points leave three residual degrees of freedom. Report both errors, bootstrap the entire fit and avoid extrapolating to indefinite time. I reproduced the median table, without independently refitting the confidence intervals.

Other reported checks include the Verlet stability edge near 2, a conditioning sweep, long-horizon A2, an N-body study, defective Jordan blocks, float32 accuracy and CUDA parity. The conditioning sweep limits what was detectable at its grid resolution. The Jordan test exercises a solver without an eigenbasis. Neither establishes accuracy on every stiff or non-normal system. These checks and the full GPU results were outside the independent replay.

## Engineering fixes in priority order

The Windows test run produced **28 passes, one failed assertion and two module import errors**. PyTorch was unavailable for the harness and CUDA modules. The failed viewer test and the first three cases below were reproduced directly. The reverse-step case follows from the code and the explicit matrix below.

| Priority and source | Failure and reproduction | Change and acceptance test |
|---|---|---|
| P0 · [Ledger identity](https://github.com/Stratum-Research-Group/Exetasis-Peira/blob/46a0445/exetasis_cli.py#L81-L155) | At $h=0.01$, use a zero 2×2 matrix except for the upper-right entry, first $10^{-9}$ then $2\cdot10^{-8}$. The same invariant key accompanies flipped-step differences of $2\cdot10^{-11}$ and $4\cdot10^{-10}$. One fails and one passes. Deduplication can discard the second result. | Keep the invariant key for grouping. Add a separate digest of a canonical matrix representation including shape, dtype, byte order and values. Include exact run settings, backend and implementation revision in observation identity. Both observations must survive and an exact repeat must remain idempotent. |
| P0 · [Artifact lifetime](https://github.com/Stratum-Research-Group/Exetasis-Peira/blob/46a0445/exetasis_cli.py#L246-L281) | Run J_so12 at 0.01 and 0.02 with one JSON output path and one ledger. The second write invalidated **8 of 16** recorded hashes. | Always archive the exact payload under its full digest. Let the user-facing filename be a replaceable copy. Verify existing blobs, write atomically and serialize concurrent ledger updates. Recheck every historical digest after a rerun. |
| P1 · [Complex geometry](https://github.com/Stratum-Research-Group/Exetasis-Peira/blob/46a0445/generator_probe.py#L128-L204) | For $\Omega=\begin{pmatrix}0&i\\-i&0\end{pmatrix}$ at $h=0.1$, the transpose residual was $2.22\cdot10^{-16}$ and the adjoint residual was 0.2015. The combined gate failed. | Test $C^TC=I$ for transpose-skew inputs and $C^*C=I$ for skew-Hermitian inputs. Give each a separate applicability flag. Cover matrices satisfying one, both or neither condition. |
| P1 · [Windows SVG hashes](https://github.com/Stratum-Research-Group/Exetasis-Peira/blob/46a0445/exetasis_view.py#L687-L698) | The viewer hashes LF bytes and text output can convert them to CRLF. Normalizing the file to LF reproduced the sidecar digest. | Encode once, hash and write those same bytes. Run the [existing sidecar test](https://github.com/Stratum-Research-Group/Exetasis-Peira/blob/46a0445/tests/test_exetasis_view.py#L74-L83) on Windows and Linux. |
| P1 · [Reverse-step singularity](https://github.com/Stratum-Research-Group/Exetasis-Peira/blob/46a0445/generator_probe.py#L126-L136) | At $h=1$ and $\Omega=-2I$, the forward map exists and equals zero. The reverse solve is singular. Both analysis and the negative control request it. | Preserve valid forward diagnostics, record reversal as undefined with the cause, flag the singular map and continue the sweep. Test $+2I$ separately for forward failure. |

Add a NumPy-only CI job, a PyTorch CPU job and a hardware-specific CUDA job. Publish skipped gates and backend details. Keep the existing negative controls and historical failures. They help distinguish a broken test from a broken integrator.

## Research and development paths

### 1. Explain the coefficient and the stability edge

Start with one harmonic mode. Derive its preserved quadratic form from the step matrix, then predict maximum physical energy error as a function of phase. Extend to weighted mode energies and finally restore the quartic term. Compare Gaussian, equal-energy and deliberately stiff-mode initializations. Vary the spectral gap, basis, dimension, $\kappa$ and $\lambda$ independently.

**Decision criterion.** Fit the power of $x$ on a training grid and predict held-out median and 95th-percentile error contours with uncertainty. If $C$ shifts systematically, publish the dependence and a calibrated range of use. This would make a stronger numerical analysis paper than a universal constant claim.

### 2. Put the stiff linear modes inside the solve

Use $\Omega_K=\begin{pmatrix}0&-K\\I&0\end{pmatrix}$ in the middle and keep only the quartic force in the kicks. For fixed positive-definite $K$, the pure linear map preserves the quadratic Hamiltonian in exact arithmetic. With fixed $h$, factor $I+h^2K/4$ once and reuse it. Include setup cost for short runs. Stress-test nonlinear resonances and phase lag at large $h$.

**Decision criterion.** At the same physical duration, compare wall time to reach agreed energy **and** phase tolerances against Verlet, full implicit midpoint, a higher-order symplectic method and an exponential or exact-linear split. Report rejected and divergent runs. A larger stable step only helps if it resolves the observable of interest. [Bou-Rabee's Cayley splitting paper](https://arxiv.org/abs/1707.05603) provides relevant prior work.

### 3. Establish what the learned IMF clutch preserves

For a fixed real skew generator $\Omega=A-A^T$, the exact Cayley step preserves norm. With a learned gate, write $f(z)=C(z)z$. The directional derivative is

$$
Df(z)[v]=C(z)v+\big(DC(z)[v]\big)z.
$$

The second term can stretch gradients even when every individual matrix preserves length. The [shared gate](https://github.com/Stratum-Research-Group/Exetasis-Peira/blob/46a0445/clutch/symplectic_clutch.py#L241-L280) averages across flattened entries. If those entries include future tokens or unrelated examples, changing one can affect another. The fixed-gate physics experiment largely removes this dependence.

Compare fixed, shared, per-token and causal prefix gates. Perturb a suffix and verify earlier outputs are unchanged. Swap batch neighbors and verify independent examples remain independent. Check automatic derivatives against finite differences, full Jacobian singular values, symplectic defect where applicable, inverse reconstruction and gradient growth over repeated steps. Test the truncated polynomial solver separately from the exact solve.

**Decision criterion.** At matched parameter count, training budget and latency, compare delayed recall, associative retrieval, long-context loss and gradient stability against a recurrent baseline and a fixed orthogonal update. Require several training seeds and a longer evaluation context than the training context. A reproducible gain would support applications in long-term memory, reversible layers, latent coupling and continuous-time networks.

### 4. Build a useful GPU benchmark and a simpler fast path

Implement the scalar drift formula for the fixed unit case. Check it against the matrix solve over single steps and long runs in float64 and float32. Keep the general solver for other generators. Benchmark shared versus per-example matrices, factorization reuse, different dimensions and batch sizes, CPU, vendor batched solves and the custom kernel. Separate compilation, transfers, warm-up, synchronization and steady-state timing.

**Decision criterion.** Plot throughput and memory against residual, phase error and end-to-end time at fixed accuracy. Keep a custom kernel where it wins reproducibly. Publish the crossover where the simpler implementation is faster.

### 5. Turn the instrument into a reusable scientific tool

Offer a small public interface for a generator, a step function, expected invariants and a reference solution. Version the schema, keep raw observations immutable, export machine-readable failures and make the 3D/4D/6D viewers link back to the exact observations. Add a replay command that checks every artifact before rendering.

Choose one external demonstration. For molecular dynamics measure vibrational spectra and energy drift. For orbital dynamics measure phase and angular momentum in a rotationally symmetric model. For robotics measure tracking error and latency. For Hamiltonian Monte Carlo verify reversibility and volume preservation, then measure effective samples per second. For physics-informed learning measure held-out rollout error and gradient stability.

**Decision criterion.** A second researcher should be able to supply an integrator, reproduce a deliberate failure and regenerate one published figure from a clean checkout.

## Overall assessment

The underlying mechanics, Cayley transform, midpoint rule and symmetric splitting are established mathematics. The most defensible contributions today are the experimental characterization, the collection of structural tests and the opportunity to connect them to learned state updates. Novelty of a new integrator or a general AI advantage remains open.

These scores preserve the original reviewer's qualitative judgments. They are subjective priorities, not benchmark measurements. The reproducibility score reflects the design and the successful formula replay, with the ledger defects still outstanding.

| Area | Score out of 10 | Reason |
|---|---:|---|
| Mathematical foundation | 9 | Classical methods with clear conditions for their guarantees |
| Experimental methodology | 8 | Useful controls and time sweeps, with room for stronger paired comparisons |
| Reproducibility framework | 7 | Rich provenance design with confirmed archival problems |
| Fundamental novelty demonstrated | 4 | The main configuration reduces to a familiar update |
| Scientific computing potential | 8 | Stiff splitting and solver validation are promising |
| AI architecture potential | 8 | Adaptive coupling raises testable questions about memory and gradients |
| Demonstrated advantage over existing integrators | 3 | Near-identical headline baseline results and no verified cost advantage here |
| Worth continuing | 8 | Clear next experiments can settle the central questions |

## Independent replay

Save the following block as replay.py and run it with Python and NumPy. It reconstructs the published distribution and integrates the Cayley rotation directly, independently of the simplified drift derivation. It checks that derivation on each group's first step. This reproduces the mathematical experiment without exercising PyTorch, CUDA or the repository's ledger. For cross-platform comparisons record the NumPy and BLAS versions and save the actual stiffness matrix, since QR conventions can differ.

~~~python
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
~~~
