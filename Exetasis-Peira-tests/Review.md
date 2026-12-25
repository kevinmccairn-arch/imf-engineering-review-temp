# Exetasis-Peira | Five follow-up experiments for Nick

**The decoder learned a delay of 64 steps. It did not generalize to 65,536.** At 256 steps the median signal sensitivity condition number was only 1.04 while reconstruction was already worse than predicting zero. Improving gradient conditioning alone will not solve retrieval. Train across randomized delays, compare time-aware and time-blind decoders, and test a separate linear probe at each horizon to distinguish inaccessible information from erased information.

[Source revision](https://github.com/Stratum-Research-Group/Exetasis-Peira/tree/1ecfdd621529098c25ce0f0d1ea1b13aa433e02e) · [Nick's section 6](https://github.com/Stratum-Research-Group/Exetasis-Peira/blob/1ecfdd6/docs/research-followups.md) · [Per-seed retrieval data](all.csv) · [Training diagnostics](ham.csv)

The supplied §6 results digest matches the committed bytes. The directional, full-Jacobian and readout tests correct the earlier radial-loss issue. The reported 256-step condition numbers of 7.90 and 1.30 describe one initialized state and seed. Both temperature and step size changed. This per-token test differs from the trained shared-gate experiment below.

## 1. Exact local singular values

Let $C^TC=I$, $r=\|w\|\|v\|$, $s=w^Tv$ and $A=I+wv^T$ in dimension at least two. Then

$$A^TA=I+vw^T+wv^T+\|w\|^2vv^T.$$

The orthogonal complement of the span of $w,v$ is fixed. Removing $D-2$ unit eigenvalues leaves sum $2+2s+r^2$ by trace and product $(1+s)^2$ by the determinant lemma. Thus

$$\sigma_+=\frac{\sqrt{r^2+4(1+s)}+r}{2},\qquad \sigma_-=\frac{|1+s|}{\sigma_+}.$$

This also covers parallel and zero vectors. The denominator is at least one. The absolute value handles orientation reversal and $s=-1$ signals singularity. Cost is linear once the two vectors are available. For the gate use $v=\nabla k$ and $w=C^Tu$ from the implicit derivative. For a shared gate the vectors span the flattened batch. The formula is local and cannot predict the product spectrum from one step alone.

For training use the smooth penalty $\|A^TA-I\|_F^2=r^4+4sr^2+2r^2+2s^2$ with $r^2=(w^Tw)(v^Tv)$ to avoid differentiating through a singular-value collision. Clamp small negative roundoff in the square root for monitoring. The random check against 10,000 dense float64 SVDs had maximum absolute error $1.78\times10^{-14}$.

## 2. Training two adaptive Hamiltonians

CPU pilot with three matched seeds, 40 Adam updates, 32 examples per update, four positions and four momenta, initial momentum zero, unit stiffness, step 0.05, length 16. Each model learned a coupling matrix and linear decoder. The separable gate also learned a direction. Every ten updates I measured one-step Jacobian defects at one held-out state, conditioning over 16 steps and MSE over 128 held-out examples. Medians below except maximum defect across all recorded checks.

| Model | Initial MSE | Final MSE 16 | MSE 64 | Condition 16 | Training seconds | Max symplectic defect |
|---|---:|---:|---:|---:|---:|---:|
| Separable Verlet | 1.244 | 0.00385 | 3.048 | 1.51 | 0.67 | 2.22e-16 |
| Nonseparable midpoint | 1.242 | 0.01041 | 3.633 | 1.41 | 4.06 | 1.13e-9 |

Both trained. The midpoint pilot used eight differentiable iterations. Its residual is logged. The original norm product gave nonfinite second derivatives at zero momentum, so I used $\sqrt{(\|p\|^2+0.01)(\|q\|^2+0.01)}$ in the gate. This changes the model. Timing excludes validation and includes concurrent CPU workload. There is no decoder-only ablation here.

## 3. Broadband phase correction

For $X=h\Omega$, set $P(X)=I+X/2+aX^2-bX^3$ and apply $P(-X)^{-1}P(X)$ by solving a system. For a Hamiltonian linear generator the adjoint relative to the symplectic form sends $X$ to $-X$, so this reciprocal rational map is symplectic where defined. The same identity preserves a quadratic energy with respect to which the generator is skew. The phase on $ix$ is $2\operatorname{atan2}(x/2+bx^3,1-ax^2)$.

I optimized sampled maximum absolute phase error on $0\le x\le2$ and checked 200,001 points. These are per-step radians, without proof of global optimality.

| Update | Worst sampled error |
|---|---:|
| Cayley | 0.429204 |
| Symmetric three-stage Cayley, weights $c,1-2c,c$ with $c=1.86327854175$ | 0.125611 |
| Padé 2/2 | 0.034413 |
| Padé 3/3 | 0.0010823 |
| Tuned cubic $a=0.1006378486537627$, $b=-0.008695105220393634$ | 0.0000327062 |

The tuned cubic trades high asymptotic order for band accuracy. Its phase error begins at cubic order. Keep Padé 3/3 for comparison at small steps. The composition includes a negative stage. Results cover linear oscillators only.

## 4. Equal-tolerance timing

No local CUDA measurement. The included timing.py supports --cuda with the compiled project library and refuses silent CPU fallback in that mode. Its custom backward uses $d_z=C^Tg$ and $d_\Omega=h(g+d_z)^T(z+y)/4$ for row batches. The CPU run used the project's LU fallback, 20 changing skew matrices, $h=0.05$, float64, a fixed linear probe and five timed repetitions including backward. Reference was the matrix exponential. Require relative endpoint and both gradient errors at most 1e-4 and maximum relative squared-norm error at most 1e-10. Energy here is squared norm.

| Dimension / batch | Matrix exponential | First passing Cayley substeps among powers of two | Passing Cayley time |
|---|---:|---:|---:|
| 12 / 64 | 6.38 ms | 8 | 16.19 ms |
| 24 / 1024 | 10.22 ms | 16 | 170.46 ms |

These measurements establish no GPU speed advantage. See timing.txt for dimension, batch, substeps (0 for exponential), median milliseconds, relative endpoint, energy and gradient errors, and pass flag.

## 5. Direct trained retrieval

No published training checkpoint was available. I retrained the repository cell from its unchanged source, using CPU PyTorch 2.8.0 float64, three seeds, 200 Adam steps at 0.02, batch 64, 4D Gaussian signal, 8D initial zeros and a linear decoder. At evaluation the actual PyTorch cell recomputed the batch-mean gate at every step on the same 128 held-out signals. No matrix powers or decoder refits. The orthogonal baseline trained a state-independent skew generator with constant gate 0.5. Noise adds independent Gaussian distractors to eight high coordinates before each update. This tests weak continuous interference, not competing memory items.

Each table entry is a median of three seed-level statistics. Zero prediction gives MSE 1.033. Condition is the singular-value ratio of the derivative of all 128 final states with respect to the first example's four signal coordinates, including shared-gate effects. It is a restricted sensitivity measure, distinct from the full state Jacobian in §6. The first clean 64-step spectrum matched PyTorch forward directional derivatives to 1e-10. Very large condition numbers are indicative only. Long trajectories can change under rounding. The independent NumPy recurrence in retention.csv illustrates this sensitivity. The adaptive results below use direct.csv.

With no distractors each update rotates every batch member by the same orthogonal matrix, so even the batch Gram matrix survives. A fixed decoder can still fail because the orientation changes with delay. The orthogonal control demonstrates this directly.


### adaptive with noise SD 0

| Steps | MSE | Cosine | Condition |
|---:|---:|---:|---:|
| 64 | 0.0007399 | 0.9997 | 1.007 |
| 256 | 1.245 | 0.1634 | 1.04 |
| 1024 | 1.56 | 0.09443 | 1.217 |
| 4096 | 1.057 | 0.2696 | 8.94 |
| 16384 | 1.573 | 0.05563 | 9154 |
| 65536 | 1.474 | -0.04498 | 6.229e+12 |

### adaptive with noise SD 0.001

| Steps | MSE | Cosine | Condition |
|---:|---:|---:|---:|
| 64 | 0.000814 | 0.9996 | 1.007 |
| 256 | 1.244 | 0.1641 | 1.04 |
| 1024 | 1.55 | 0.1029 | 1.239 |
| 4096 | 1.125 | 0.2272 | 8.382 |
| 16384 | 1.286 | 0.01737 | 545.3 |
| 65536 | 1.466 | -0.01768 | 8.825e+04 |

### orth with noise SD 0

| Steps | MSE | Cosine | Condition |
|---:|---:|---:|---:|
| 64 | 1.04e-08 | 1 | 1 |
| 256 | 1.058 | 0.3341 | 1 |
| 1024 | 1.221 | 0.2926 | 1 |
| 4096 | 1.458 | -0.1045 | 1 |
| 16384 | 2.555 | -0.4049 | 1 |
| 65536 | 1.495 | 0.05023 | 1 |

### orth with noise SD 0.001

| Steps | MSE | Cosine | Condition |
|---:|---:|---:|---:|
| 64 | 3.901e-05 | 1 | 1 |
| 256 | 1.059 | 0.3335 | 1 |
| 1024 | 1.223 | 0.2916 | 1 |
| 4096 | 1.463 | -0.08537 | 1 |
| 16384 | 2.589 | -0.4089 | 1 |
| 65536 | 1.523 | 0.08194 | 1 |


## Reproduction

Use Python 3.12, NumPy 2.3.5 and PyTorch 2.8.0 with the reviewed Exetasis-Peira root on PYTHONPATH and OPENBLAS_NUM_THREADS=1. In a separate working copy run train.py, roll.py, direct.py, verify.py and summary.py in order. The six NPZ archives contain the trained weights, test inputs and 64-step cell checks. The orthogonal baseline uses the constant gate in roll.py. Run ham.py, math_checks.py and timing.py independently. Scripts overwrite their local results when rerun.
