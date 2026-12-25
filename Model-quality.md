# Model quality, training and scientific claims

[Review index](README.md) · [Evidence and serving](Evidence-and-serving.md) · [GPU and NVMe](GPU-NVMe.md)

## IMF memory validation plan

These are proposed checks for IMF. The [Exetasis-Peira review](Exetasis-Peira.md) covers a separate project with its own models, datasets and results. This update adds no new IMF measurements.

| IMF decision | Test on the IMF implementation | Evidence to retain |
|---|---|---|
| Is the enabled memory path causal? | Change future tokens and swap neighboring examples independently. Repeat with the gate engaged in training and cached inference. | Prefix logits, gate mode, precision and maximum difference for each intervention |
| Does the memory path help retrieval? | Compare the current IMF baseline, memory disabled and one candidate change on the same held-out queries. Sample keys and distractors identically, randomize write positions and reveal the query last. | Per-seed recall, stale-value errors after updates, false retrievals and accuracy at unseen delays |
| Does a stability penalty help the task? | Check finite gradients at initialization and near normalization thresholds. Compare signal and full-state sensitivities with decoded recall. | First-step gradient diagnostics, training curves and held-out metrics with and without the penalty |
| Is the gain worth its cost? | Match persistent bytes and report temporary memory, write cost and retrieval latency. Count any history required for replay. | IMF commit, data split, hardware, concurrency, latency distribution and peak memory |

Keep the existing IMF path as the reference. Adopt a candidate only if it improves the agreed task metric across seeds within the same deployment budget. Record results in an IMF-specific run directory.

## Scope of the original IMF review

Independent review of [IMF 98212c3](https://github.com/Stratum-Research-Group/imf/blob/98212c3e74721ef71eede6bd7df7615f55dafb52/README.md). **Before the next expensive training run, verify the direction of one optimizer step and test causality with the clutch actually engaged.** Both tests can use tiny tensors. They protect the meaning of later training curves.

## 1. A rotation can preserve its norm while moving the wrong way

**Numerical check of the published equations.** The [optimizer](https://github.com/Stratum-Research-Group/imf/blob/98212c3e74721ef71eede6bd7df7615f55dafb52/imf/lie_riemannian_adamw.py#L22-L110) builds the tangent from G Uᵀ − U Gᵀ, rescales it with Adam moments and calls `cayley_transform(-omega_skew)`. The helper already implements a negative first-order displacement. The [existing rotation test](https://github.com/Stratum-Research-Group/imf/blob/98212c3e74721ef71eede6bd7df7615f55dafb52/tests/test_lie_riemannian_adamw.py#L25-L66) uses the squared norm of U. For an orthogonal U that objective is constant and its tangent vanishes. The test can pass without a useful update.

For U = identity and T a 90° rotation, minimize ½‖U − T‖². At the first bias-corrected step with learning rate 0.01 and epsilon 1e−8, the following standalone NumPy calculation gives:

| Case | Loss | Determinant |
|---|---:|---:|
| Before update | 2.000000 | 1 |
| Sign used in the reviewed call | 2.0199995 | 1 |
| Opposite sign, same helper | 1.9800005 | 1 |

```python
import numpy as np
U = np.eye(2)
T = np.array([[0., -1.], [1., 0.]])
G = U - T
H = G @ U.T - U @ G.T
O = 0.01 * H / (abs(H) + 1e-8)
for sign in (0, -1, 1):
    V = np.linalg.solve(U + sign * O / 2, U - sign * O / 2) @ U
    print(sign, np.sum((V - T)**2) / 2, np.linalg.det(V))
```

This reproduces the algebra in float64. It does not execute the PyTorch class or establish the effect on a trained checkpoint. Add this case to the actual optimizer tests. Assert a nonzero step, a negative directional derivative, decreasing loss at small learning rates, orthogonality and positive determinant. Check first-step behavior before changing the sign in exactly one place.

**Parameter routing.** The optimizer currently chooses a rotator by square shape and size ≤64 even though the [test](https://github.com/Stratum-Research-Group/imf/blob/98212c3e74721ef71eede6bd7df7615f55dafb52/tests/test_lie_riemannian_adamw.py#L36-L47) supplies `is_rotator`. Honor explicit parameter groups. Test an ordinary square projection, an explicitly marked rotation and an unsupported shape. Fail clearly on inconsistent configuration. Record the resolved groups in the [235M training script](https://github.com/Stratum-Research-Group/imf/blob/98212c3e74721ef71eede6bd7df7615f55dafb52/scripts/training/train_235m_lie_riemannian.py#L79-L108). This issue is scoped to this optimizer.

## 2. Test whether a later token or a different request can affect a prefix

**Source review · high priority.** The [standard clutch](https://github.com/Stratum-Research-Group/imf/blob/98212c3e74721ef71eede6bd7df7615f55dafb52/imf/symplectic_clutch.py#L240-L283) flattens leading dimensions. When per-token gating is disabled it averages the gates to form one coupling matrix. The [NextGen constructor](https://github.com/Stratum-Research-Group/imf/blob/98212c3e74721ef71eede6bd7df7615f55dafb52/imf/nextgen_polytope_lm.py#L701-L724) creates this variant without overriding the default shared gate. The [full forward](https://github.com/Stratum-Research-Group/imf/blob/98212c3e74721ef71eede6bd7df7615f55dafb52/imf/nextgen_polytope_lm.py#L857-L869) can pass an entire sequence through it. Later tokens or unrelated batch rows can consequently influence the shared coefficient. This is a conditional dependency in the code. Trained-model leakage magnitude was not measured.

The existing [prefix test](https://github.com/Stratum-Research-Group/imf/blob/98212c3e74721ef71eede6bd7df7615f55dafb52/tests/test_benchmark_forensic_regressions.py#L103-L126) is valuable for the Omni block. Exercise the full NextGen route too. Use nonzero coupling, actually open the residual gates and log their values. Zero-initialized gates can conceal the effect.

- Hold a prefix fixed, vary only its suffix, and compare all prefix logits.
- Evaluate request A alone and then next to unrelated B and C. Compare A across runs.
- Compare full forward, chunked prefill and incremental decode with the same weights, mask and absolute positions.
- Run a disabled-clutch control, the shared gate and a per-token gate. Include a nonzero synthetic fixture and a trained checkpoint when available. If isolation fails, use per-token or causal per-request gating for autoregressive execution. Measure its memory cost.

**Numerical stability.** The exact Cayley solve provides a useful reference. The [batched fast branch](https://github.com/Stratum-Research-Group/imf/blob/98212c3e74721ef71eede6bd7df7615f55dafb52/imf/symplectic_clutch.py#L218-L236) evaluates I + 2(A + A² + A³). On a two-dimensional rotation with eigenvalue 0.1i for A, its single-step magnitude is 0.99980198. Repeating that same linear map 1,000 times gives 0.82034. This is an illustrative operator calculation, not a forecast of model state. Record worst-case and median drift, phase error, gradients and held-out loss across step sizes and precisions. Report the approximation separately from the exact solver.

## 3. Measure what the memory and geometry contribute

The [continuous state](https://github.com/Stratum-Research-Group/imf/blob/98212c3e74721ef71eede6bd7df7615f55dafb52/imf/continuous_lie_ssm.py#L55-L87) and [chunked recurrence](https://github.com/Stratum-Research-Group/imf/blob/98212c3e74721ef71eede6bd7df7615f55dafb52/imf/savg_wy_chunked.py) offer a compact way to carry information across context. Fixed recurrent storage does not guarantee that an arbitrary old detail remains retrievable. Preserving the norm of the rotation also says little about interference from new writes.

| Experiment | Controlled comparison | Report |
|---|---|---|
| Recall and overwrite | Identical keys with old and corrected values at increasing distances, plus unrelated distractors | Latest-value accuracy, obsolete-value rate, unrelated-key retention and memory bytes |
| Recurrence equivalence | Sequential reference, chunked scan and cached streaming with the same initial state | Maximum output, final-state and gradient error at chunk boundaries |
| Geometry | Base recurrence, then one change at a time for geometric gating, curvature and clutch | Held-out loss, recall, wall time, active parameters and seed spread |
| Leech routing | [24D cosine router](https://github.com/Stratum-Research-Group/imf/blob/98212c3e74721ef71eede6bd7df7615f55dafb52/imf/scaffold_100b_leech_mope.py#L72-L89) versus a learned linear router at equal top-k and expert budget | Utilization, routing entropy, busiest expert, drop rate and held-out task score |
| Representation collapse | [PCA monitor](https://github.com/Stratum-Research-Group/imf/blob/98212c3e74721ef71eede6bd7df7615f55dafb52/imf/spectral_diagnostics.py#L28-L83) on the same held-out samples across runs | Effective rank alongside actual task score, sample count and layer |

Start with the smallest reproducible configuration. Keep tokenizer, split, token budget and evaluation examples fixed. Use multiple seeds for promising comparisons. If a geometry feature raises cost without improving a predeclared metric, leave it optional.

The [100B scaffold writer](https://github.com/Stratum-Research-Group/imf/blob/98212c3e74721ef71eede6bd7df7615f55dafb52/imf/scaffold_100b_leech_mope.py#L91-L146) emits the router projection, centroids and codebook. Label a manifest with separate fields for designed capacity, stored tensor elements, active parameters measured in a forward pass and training status. A successful scaffold serialization establishes only the artifact that was written.

## 4. Make compression and interchange claims comparable

**What works.** The [E8 quantizer](https://github.com/Stratum-Research-Group/imf/blob/98212c3e74721ef71eede6bd7df7615f55dafb52/imf/polytope_lattice_quantizer.py#L151-L229) chunks the similarity search and explicitly accounts for scale overhead. Its default discrete representation uses one eight-bit index per eight weights plus a 16-bit scale per 64 weights. That is **1.25 payload bits per weight** for this path, before metadata, padding and shared codebooks. Publish separate numbers for other codecs advertised below one bit.

**Boundary case.** The code checks input width divisible by eight and then reshapes the entire matrix into scale blocks. A 3 × 8 matrix passes the width check but cannot form a 64-weight block. Reject incompatible shapes with an actionable message or pad, store the logical length and crop on decode. Test zero weights, outliers, odd block counts and non-default block sizes. Measure serialized bytes divided by original scalar count, peak working memory, reconstruction error by layer and downstream quality. Global cosine can hide a badly damaged small layer.

**Interchange.** The [IMF reader](https://github.com/Stratum-Research-Group/imf/blob/98212c3e74721ef71eede6bd7df7615f55dafb52/imf/imf_container.py#L357-L427) supplies useful checksums. Its dtype lookup defaults to float32 for unknown metadata and the tensor end check uses total file size. For functional interoperability, reject unknown types, check each declared span against the tensor payload, reject duplicate tensor names, and confirm the shape matches byte length before materializing. Include a known-good v1/v2 fixture and a clearly incompatible fixture.

The [WEFT exporter](https://github.com/Stratum-Research-Group/imf/blob/98212c3e74721ef71eede6bd7df7615f55dafb52/imf/imf_to_weft_converter.py#L178-L202) can factorize eligible dense tensors. The [importer](https://github.com/Stratum-Research-Group/imf/blob/98212c3e74721ef71eede6bd7df7615f55dafb52/imf/weft_to_imf_converter.py#L121-L195) supports different modes. Separate lossless metadata and factor transport from lossy dense conversion. Check exact preserved tensors, reconstructed layer errors, tokenizer identity and fixed-prompt logits in both directions. Record factorization rank, path count and excluded tensors.

## 5. Make a validation result and a resumed run reproducible

**Source review.** [Corpus preparation](https://github.com/Stratum-Research-Group/imf/blob/98212c3e74721ef71eede6bd7df7615f55dafb52/scripts/training/train_imf_corpus.py#L508-L554) can fit BPE on all text before the 90/10 token split. The tokenizer cache key is path- and option-based. The encoded tensor additionally uses file size and modification time. A changed corpus at the same path can reuse the former vocabulary. These are evaluation risks. Their effect on any published score has not been measured.

1. Group raw documents by source and near-duplicate family before tokenization. Assign stable train, validation and untouched test partitions. Keep proof variants and translations of a source together.
2. Fit only on training documents or identify a frozen external tokenizer. Include the input digest, split manifest, normalization version, tokenizer configuration and merge digest in cache identities.
3. Precompute validation windows. Compare all variants on the same windows. When tokenizers differ include bits per byte on identical raw input.
4. Separate a resumable training state from a deployable model. The [intermediate save](https://github.com/Stratum-Research-Group/imf/blob/98212c3e74721ef71eede6bd7df7615f55dafb52/scripts/training/train_imf_corpus.py#L781-L815) includes optimizer and completed step, while the [final save](https://github.com/Stratum-Research-Group/imf/blob/98212c3e74721ef71eede6bd7df7615f55dafb52/scripts/training/train_imf_corpus.py#L887-L934) writes a different schema to the requested checkpoint path. The [resume path](https://github.com/Stratum-Research-Group/imf/blob/98212c3e74721ef71eede6bd7df7615f55dafb52/scripts/training/train_imf_corpus.py#L706-L712) defaults a missing step to zero. Reject an accidental weights-only resume or require an explicit warm start.
5. Save sampler position, random generator states, optimizer, schedule, precision settings and source identities. Compare an uninterrupted 20-step CPU run against 10 steps, reload, then 10 more. Check sample IDs, optimizer step, loss trace and parameter deltas. Explain unavoidable numeric tolerance separately.

## 6. Make replay eligibility independent of priority

**Reproduced at the loader boundary.** The [replay buffer](https://github.com/Stratum-Research-Group/imf/blob/98212c3e74721ef71eede6bd7df7615f55dafb52/imf/rsi_priority_replay.py#L32-L100) supports prioritized sampling and importance weights. Its JSONL loader uses code length and family number as initial priority. With three input lines consisting of an empty object, an object marked failed with dummy code, and malformed text, it loaded both objects and skipped the malformed line. No evidence here establishes that either reached a production trainer.

Separate eligibility from selection. Require a schema version, statement ID, source group, partition, checker identity and a matching successful receipt for positive demonstrations. Keep failures in a separately labeled diagnostic or negative set. Count malformed, duplicate, excluded and held-out records by reason. Assign priority only within the eligible set. Check whether the importance weights match the chosen replacement policy and record the sampling seed.

**Acceptance test.** The three-line example yields zero positive demonstrations. Add one verified training record, a duplicate and a held-out sibling. Only one eligible record remains. Reimport the file and assert that the count stays one.

## 7. A release checklist for one maintainer

| When | Smallest useful check | Evidence to keep |
|---|---|---|
| Every relevant change | Tokenizer boundaries, memory type transition, replay filters, checkpoint schema, one optimizer step | Failing input before the fix and passing assertion afterward |
| Model changes | Causality with nonzero gates, cross-request isolation, sequential vs chunked state, resume equivalence | Config, seeds, input IDs, numerical deltas and reference commit |
| Before a large run | Fixed split and matched baseline, routing and rank diagnostics, one short restart | Manifest and a decision to proceed or revise |
| Before a release | Checkpoint round-trip, real workload timing, Lean ledger refresh, publication count reconciliation | Immutable results linked from the exact claim |

Build on [existing CI](https://github.com/Stratum-Research-Group/imf/blob/98212c3e74721ef71eede6bd7df7615f55dafb52/.github/workflows/ci.yml) and [lake checks](https://github.com/Stratum-Research-Group/imf/blob/98212c3e74721ef71eede6bd7df7615f55dafb52/.github/workflows/parquet-lake-integrity.yml). Keep hardware-only results separate from CPU passes and make skips visible. One short experiment record should identify the question, changed variable, baseline, result, uncertainty and decision.

**Limits.** This review used source inspection, small numerical calculations and isolated Python probes. It did not run a PyTorch training job, measure live model accuracy, rebuild all containers or verify a full proof corpus. No predicted speedup or accuracy improvement is presented as a result.
