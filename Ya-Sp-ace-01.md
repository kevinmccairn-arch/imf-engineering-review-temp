# Ya-Sp-ace-01 — Engineering review and improvement plan

Reviewed [Stratum Research Group’s Ya-Sp-ace-01 at d36df1b](https://github.com/Stratum-Research-Group/Ya-Sp-ace-01/tree/d36df1bb4e9fc752fef6920bc31810d4599e3b3f).

**Recommendation** — Continue the research. Before committing GPU time, fix the caption sampling and numerical issues, then run a controlled comparison on Flickr30k. The first useful result would show whether training on multiple descriptions of the same image improves held-out retrieval when crop lengths and training budgets are matched.

**Evidence and limits** — The review covered source, tests and project documentation. An isolated Python probe exercised the dataset’s selection logic using the Python view generator and a stub tensor interface. A separate numerical simulation checked BF16 rounding. PyTorch and Cargo were unavailable in the review environment. The full suites, training, GPU memory use and planning speed remain unverified. The cited papers were not independently audited.

## What to keep

- **Shared embedding space.** A 768-dimensional interface makes it straightforward to compare text and vision representations. The interesting question is how well a simple mapping transfers to unseen pairs.
- **Separate semantic and physical state.** A rolling ball keeps its identity and material while position and velocity change. Test whether the proposed split preserves both kinds of information.
- **Symplectic integration.** The [Rust leapfrog implementation](https://github.com/Stratum-Research-Group/Ya-Sp-ace-01/blob/d36df1bb4e9fc752fef6920bc31810d4599e3b3f/crates/jepa-core/src/symplectic.rs) and oscillator test give the dynamics work a concrete starting point. Extend the test to measure maximum energy drift throughout a trajectory and error after reversing time.
- **Experimental controls.** Keep the good-view, bad-view and next-token comparisons, chance checks, caption self-exclusion, backbone diagnostics and explicit distinction between pilots and reproductions.
- **Modular implementation.** Keep PyTorch for model experiments and the Python fallback for portability. Profile the pipeline before moving more operations to Rust.

## What the reviewed revision delivers

| Area | Status at the reviewed commit |
|---|---|
| Text representation | BERT-S backbone, 384-to-768 projector, invariance loss and sliced Gaussian regularization are present. |
| Data and evaluation | Flickr30k sample wrapper, crop generation, retrieval, mutual nearest-neighbour overlap and Procrustes fitting are present. Split enforcement and alignment need work. |
| Collapse detection | Stable and effective rank diagnostics exist. A differentiable SACReg penalty is absent from the training loss. |
| Dynamics | A standalone Rust integrator exists. Learned Hamiltonian dynamics and training integration are pending. |
| Execution | A synthetic Stage 0 microcheck and unit tests exist. A complete dataset-to-checkpoint training and evaluation workflow is missing. |
| Proposed world model | Vision pipeline, dual streams, stochastic futures, inverse dynamics, learned planning and detached RGB rollout visualization remain roadmap items. |

The [README](https://github.com/Stratum-Research-Group/Ya-Sp-ace-01/blob/d36df1bb4e9fc752fef6920bc31810d4599e3b3f/README.md) should distinguish **implemented**, **experimentally validated** and **planned** features. Attribute the 10–18× planning speedup to its cited source and label it as a reproduction target until a local comparison reports hardware, latency and task success. Treat the 16 GB GPU budget as a target pending measurement.

## P0 — Correctness before training

### 1. Match the crop distributions

The [dataset selector](https://github.com/Stratum-Research-Group/Ya-Sp-ace-01/blob/d36df1bb4e9fc752fef6920bc31810d4599e3b3f/python/yasp_ace/data/flickr30k.py#L68-L69) takes index 0 for the first two crops and index 1 for the remaining six. The [generator](https://github.com/Stratum-Research-Group/Ya-Sp-ace-01/blob/d36df1bb4e9fc752fef6920bc31810d4599e3b3f/python/yasp_ace/data/views.py#L55-L58) puts both global crops first. The isolated probe observed the following counts.

| Arm | Intended global / local | Observed global / local |
|---|---:|---:|
| Multiple captions, good views | 2 / 6 | **8 / 0** |
| One caption, bad views | 2 / 6 | 2 / 6 |

This confounds caption diversity with the amount of context available to the model. A good-view advantage could come from longer crops.

With the current generator order, the minimal change is `target_view = views[v_idx]`. Prefer an explicit global or local sampler that draws only the crop needed. Rotate or shuffle caption assignments deterministically so the first two captions do not always receive the longest crops.

**Acceptance test** — Exercise the dataset wrapper for both arms and both backends. Verify two global and six local selections per image using tagged views. Verify caption provenance separately. The existing generator-only test cannot catch this selection bug.

### 2. Keep Gaussian quantiles in FP32

The [microcheck](https://github.com/Stratum-Research-Group/Ya-Sp-ace-01/blob/d36df1bb4e9fc752fef6920bc31810d4599e3b3f/python/yasp_ace/stage0_check.py#L35) uses BF16. The [regularizer](https://github.com/Stratum-Research-Group/Ya-Sp-ace-01/blob/d36df1bb4e9fc752fef6920bc31810d4599e3b3f/python/yasp_ace/models/jepa.py#L63-L68) creates quantiles in the embedding dtype before converting them to FP32. At 256 images × 8 views, the simulation rounded five of 2,048 quantiles to exactly 1. The inverse error function at 1 is infinite. Casting after rounding cannot recover the lost precision.

Suggested replacement for quantile construction and reduction:

```python
quantiles = (torch.arange(n, device=device, dtype=torch.float32) + 0.5) / n
normal_quantiles = math.sqrt(2.0) * torch.erfinv(2.0 * quantiles - 1.0)
wasserstein_dist = (
    sorted_projs.float() - normal_quantiles.unsqueeze(0)
).square().mean()
```

**Acceptance test** — Run forward and backward passes at 2,048 embeddings in FP32 and BF16 on supported hardware. Require finite quantiles, losses and gradients. Stop before the optimizer step if any value is nonfinite. Include a smaller batch and a partial final batch.

### 3. Preserve alignment preprocessing

[Procrustes fitting](https://github.com/Stratum-Research-Group/Ya-Sp-ace-01/blob/d36df1bb4e9fc752fef6920bc31810d4599e3b3f/python/yasp_ace/eval/procrustes.py) centres and normalizes both spaces, then returns only the rotation. Application multiplies raw embeddings by that rotation. The [exact rotation test](https://github.com/Stratum-Research-Group/Ya-Sp-ace-01/blob/d36df1bb4e9fc752fef6920bc31810d4599e3b3f/tests/test_procrustes.py) uses the fitting examples again, so it misses independent offsets at evaluation.

Store the validation means, normalization convention, rotation, singular values, numerical rank and condition number. Centre each held-out modality with its own frozen validation mean, normalize, then rotate the source. Never fit preprocessing on test data. Having 1,014 pairs for 768 dimensions allows full rank but does not guarantee it.

**Acceptance test** — Generate independent validation and test pairs with known rotations and different modality offsets. Check retrieval with noise, reflections and deliberately rank-deficient inputs. Report unstable fits explicitly. Describe the protocol as paired calibration followed by held-out evaluation.

### 4. Audit loss balance and collapse monitoring

The [training objective](https://github.com/Stratum-Research-Group/Ya-Sp-ace-01/blob/d36df1bb4e9fc752fef6920bc31810d4599e3b3f/python/yasp_ace/models/jepa.py#L147-L159) sums invariance error over 768 dimensions while the Gaussian distance is averaged and weighted by a default 0.02. This raises a scale question. Measure each term’s gradient contribution before changing the weights. Pass the actual image batch size into regularization instead of inferring it by dividing by eight.

The [spectral diagnostics](https://github.com/Stratum-Research-Group/Ya-Sp-ace-01/blob/d36df1bb4e9fc752fef6920bc31810d4599e3b3f/python/yasp_ace/models/sacreg.py) return rank 1 on an SVD runtime error. A failed measurement can therefore look like dimensional collapse. Compute diagnostics in FP32 at a configurable interval, record failures separately and test collapsed, constant and well-conditioned inputs. Track raw and weighted losses, gradient norms, embedding variance and rank for both backbone and projector. Evaluate a differentiable spectral penalty as a separate experimental arm.

## P1 — Make the experiment reproducible

| Improvement | Acceptance criterion |
|---|---|
| Deterministic sampling | Derive seeds from the run, epoch, image and view. Repeating a run reproduces its samples. |
| Rust and Python configuration | Pass mask ID and maximum length through [the wrapper](https://github.com/Stratum-Research-Group/Ya-Sp-ace-01/blob/d36df1bb4e9fc752fef6920bc31810d4599e3b3f/python/yasp_ace/data/views.py) to [PyViewConfig](https://github.com/Stratum-Research-Group/Ya-Sp-ace-01/blob/d36df1bb4e9fc752fef6920bc31810d4599e3b3f/crates/jepa-pyo3/src/lib.rs). Test nondefault values and matching sampling rules on both paths. |
| Dataset integrity | Verify hashes and disjoint image IDs before training. Reject overlapping splits and malformed caption groups. |
| Training and recovery | Provide one documented command, versioned configuration, checkpoints and resume support for model, optimizer, scheduler, sampler and random state. Compare resumed and uninterrupted runs. |
| CI and benchmarks | Run Python tests with and without the extension, Rust tests and a small end-to-end training check. Separate warm-up from timing. Record peak memory, throughput and latency on the target GPU. |
| Documentation | Publish setup instructions, dependencies, hardware, seeds, split hashes, raw metrics and limitations. Correct the GitLab links in [Cargo.toml](https://github.com/Stratum-Research-Group/Ya-Sp-ace-01/blob/d36df1bb4e9fc752fef6920bc31810d4599e3b3f/Cargo.toml), add license files consistent with the declared terms and convert the research notes to Markdown. |

Suggested layout — Keep the Rust crates. Add `configs/`, `experiments/`, `benchmarks/`, `results/` and `docs/`. Split Python modules into encoders, objectives, alignment, dynamics, planning, training and evaluation as those components mature. Add contribution and citation guidance.

## Research roadmap and decision criteria

### Phase 1 — Establish correctness

Complete P0 and the reproducibility work above. From a clean checkout, run a small training job, save and reload a checkpoint, then reproduce its evaluation. Record the largest stable batch that fits the target device.

### Phase 2 — Test representation alignment

Compare TF-IDF, random initialization, next-token prediction, single-caption JEPA, multiple-caption JEPA and multiple-caption JEPA with a spectral penalty. Match optimization budgets across trained models and crop distributions across JEPA arms. Run at least three seeds. Report per-seed scores, means, spread, runtime and peak memory.

Measure caption-to-caption Recall@1 with self-exclusion, image-to-text Recall@1 and Recall@5, mutual 10-neighbour overlap and representation rank. Specify whether image retrieval uses a single paired caption or accepts all five correct captions. The [current retrieval scorer](https://github.com/Stratum-Research-Group/Ya-Sp-ace-01/blob/d36df1bb4e9fc752fef6920bc31810d4599e3b3f/python/yasp_ace/eval/metrics.py) assumes one candidate per query at the same row index.

| Alignment comparison | Question |
|---|---|
| No learned alignment | How much agreement already exists? |
| Orthogonal Procrustes | Does a distance-preserving map generalize? |
| Ridge regression | Does a more flexible linear map help? |
| Canonical correlation analysis | Which directions carry shared information? |
| Small multilayer perceptron | Is there evidence of useful nonlinear structure? |
| Paired contrastive training | What does direct paired supervision add? |

**Decision** — Preserve the roadmap’s predefined gates. Advance the shared-geometry claim only if gains persist on unseen pairs across seeds and against the relevant controls. If only flexible maps succeed, narrow the claim to what those results support.

### Phase 3 — Test predictive dynamics

Compare ordinary neural, residual and symplectic predictors at 1, 10, 50, 100 and 500 steps. Start with a harmonic oscillator and pendulum, then add damping, CartPole actions, bouncing-ball collisions and multiple interacting objects. Measure rollout error, physical constraint violations and energy behaviour appropriate to each system.

For systems with friction or control, test a hybrid model with learned energy H, dissipation D, action map B, action a and uncertainty ε.

$$
\dot q = \frac{\partial H}{\partial p}, \qquad
\dot p = -\frac{\partial H}{\partial q} - D(q,p)p + B(q,p)a + \epsilon
$$

Constrain D to be positive semidefinite when modelling dissipation. Evaluate the conservative case separately. Check whether each added term improves the corresponding environment.

### Phase 4 — Add vision, actions and uncertainty

Start with frozen vision features. Compare one global vector against object-centric slots for tracking multiple objects. Test a semantic and physical split against an equally sized unsplit model. Add temporal memory for occlusion, inverse dynamics for action sensitivity, multi-horizon prediction, stochastic futures and uncertainty calibration one at a time. Include unfamiliar environments and counterfactual action pairs. Keep the RGB probe detached and verify that its gradients cannot update the world model.

### Phase 5 — Benchmark planning

Compare random shooting, cross-entropy search and learned trajectory proposals under the same model-predictive control protocol. Report success, return, model calls and median and tail latency on identical hardware. Compare speed at matched task quality before making a speedup claim.

## Overall assessment

These scores express engineering judgment at the reviewed revision. They are independent ratings, with no aggregate benchmark implied.

| Dimension | Score out of 10 |
|---|---:|
| Research ambition | 9 |
| Architectural design | 8 |
| Originality | 7 |
| Mathematical implementation | 6 |
| Code quality | 7 |
| Experimental methodology | 8 |
| Reproducibility | 4 |
| Implementation completeness | 3 |
| Consumer hardware feasibility | 6 |
| Research potential | 8 |

**Highest-value next result** — Publish the corrected caption comparison with matched crops, frozen validation preprocessing, three seeds and full costs. That result will show whether the shared representation deserves the next round of investment and provide a baseline for every later architectural change.
