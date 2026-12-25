# Dioptra engineering review and recommendations

[Stratum Research Group / Dioptra](https://github.com/Stratum-Research-Group/dioptra) · [Reviewed revision `9f0cc43`](https://github.com/Stratum-Research-Group/dioptra/tree/9f0cc434f5afd23c867d5ad152ee5fadcf2a8e4a) · [Related Loadstone review](Loadstone.md)

**The next milestone should be one reproducible causal intervention on a real model.** Dioptra has useful infrastructure for naming activations, describing interventions and recording results. Its native `run` path still generates synthetic activations. The comparison and logit-lens commands can also report success with incomplete evidence. Fix those reporting paths before using their output to support research claims.

## Evidence and scope

I inspected the Rust core, CLI, CUDA allocation and backend code, Python oracle, experiment records, documentation and CI configuration. I ran targeted Python checks against the canonical mapper. The native execution, comparison, projection and memory findings below come from source inspection. I could not compile Rust or run CUDA in the review environment. The [README](https://github.com/Stratum-Research-Group/dioptra/blob/9f0cc434f5afd23c867d5ad152ee5fadcf2a8e4a/README.md) reports 27 passing tests on CUDA hosts. I did not independently verify that count, GPU throughput or cross-runtime numerical agreement.

| Check | Result at the reviewed revision |
|---|---|
| Python mapping used by CI | Passed for the indexed TransformerLens example |
| LLaMA and GPT-2 residual round trips | Both lost the distinction between pre, mid and post |
| Invalid grammar combinations | Python accepted both invalid examples below |
| Native intervention | Source shows synthetic activations and fixed output predictions |
| Full model parity | Remains unverified |

## Strengths to preserve

| Component | What it contributes |
|---|---|
| [Rust core](https://github.com/Stratum-Research-Group/dioptra/blob/9f0cc434f5afd23c867d5ad152ee5fadcf2a8e4a/crates/dioptra-core/src/site_id.rs) | A shared vocabulary for layers, modules, activation sites and indices across frameworks |
| [Intervention recipes](https://github.com/Stratum-Research-Group/dioptra/blob/9f0cc434f5afd23c867d5ad152ee5fadcf2a8e4a/crates/dioptra-core/src/intervention.rs) | An explicit description of a change that can travel separately from an immutable base model |
| [Experiment records](https://github.com/Stratum-Research-Group/dioptra/blob/9f0cc434f5afd23c867d5ad152ee5fadcf2a8e4a/crates/dioptra-core/src/record.rs) | Readable JSONL metadata and dense SafeTensors sidecars that can be inspected independently |
| [CUDA backend](https://github.com/Stratum-Research-Group/dioptra/blob/9f0cc434f5afd23c867d5ad152ee5fadcf2a8e4a/crates/dioptra-cuda/src/backend.rs) | Dedicated operations and KV-cache support with explicit attention to 16 GiB devices |
| [CLI and daemon](https://github.com/Stratum-Research-Group/dioptra/blob/9f0cc434f5afd23c867d5ad152ee5fadcf2a8e4a/crates/dioptra-cli/src/daemon.rs) | A place to coordinate experiments and manage exclusive GPU access |
| [Python oracle](https://github.com/Stratum-Research-Group/dioptra/blob/9f0cc434f5afd23c867d5ad152ee5fadcf2a8e4a/python/dioptra_oracle/harness.py) | A separate Hugging Face forward pass that captures real residual activations for reference comparisons |

The architecture makes it possible to validate the research workflow in Python while the native runtime develops. Keep reference and candidate execution separate. Preserve the model, recipe, exact inputs and output artifacts for each comparison.

## Findings and acceptance tests

### P0 · Separate simulation from real inference

The [README discloses the simulation](https://github.com/Stratum-Research-Group/dioptra/blob/9f0cc434f5afd23c867d5ad152ee5fadcf2a8e4a/README.md#L136). The [native run path](https://github.com/Stratum-Research-Group/dioptra/blob/9f0cc434f5afd23c867d5ad152ee5fadcf2a8e4a/crates/dioptra-cli/src/main.rs#L755-L905) reads and fingerprints an existing VINDEX file, initializes CUDA and then creates 12 vectors of width 768. Each entry at layer $l$ starts at $0.01(l+1)$. Each layer starts independently, so changing one vector cannot propagate through downstream model computations. The receipt uses token ID 50256 and fixed candidate logits. The record includes `execution_mode=simulated_virtual_context`.

**Recommendation.** Make `simulate`, `oracle` and `native` explicit execution modes. Keep synthetic data for fixture tests. Reject it from scientific parity checks. If real execution is requested and the runtime or model is unavailable, stop with an actionable error. Report the requested site, actual site, action applied and reason for any skipped intervention.

**Acceptance test.** On a small pinned model, capture a baseline, apply a zero-strength control, change a known influential activation and rerun the downstream computation. Restore the original activation and verify recovery. Record the first changed tensor and the final logit differences. A simulation must remain ineligible for certification even when its two records are identical.

### P0 · Require complete evidence for numerical parity

The [record comparator](https://github.com/Stratum-Research-Group/dioptra/blob/9f0cc434f5afd23c867d5ad152ee5fadcf2a8e4a/crates/dioptra-cli/src/main.rs#L306-L458) can announce that all R3 obligations passed after evaluating a subset of the evidence. Missing binary sidecars already receive an unverified verdict. Extend that principle to missing steps, sites, inputs and distributions.

| Current behavior | Recommended change |
|---|---|
| Compares the shorter receipt count | Require identical expected step IDs. A one-step candidate against 100 expected steps is incomplete. |
| Iterates through matching candidate sites | Validate the expected set of sites, indices, positions, shapes and dtypes. Reject duplicate or absent observations. |
| Compares decoded text, defaulting missing text to an empty string | Check token IDs against the same tokenizer revision and input token sequence. |
| Compares F32 sidecars using a fixed cosine threshold | Dispatch by precision and record which tolerances were used. Unsupported formats need an explicit verdict. |
| Prints maximum absolute error without using it for acceptance | Add calibrated absolute and relative error limits, shape checks and nonfinite-value checks. |
| Declares R3 success without full-distribution KL | Retain full logits for a fixed validation bank or compute the metric before discarding them. The [oracle's five candidates](https://github.com/Stratum-Research-Group/dioptra/blob/9f0cc434f5afd23c867d5ad152ee5fadcf2a8e4a/python/dioptra_oracle/harness.py#L104-L165) cannot recover exact full-vocabulary KL. |
| Prints failed or unverified verdicts | Return a structured report and a nonzero exit status whenever certification fails or remains incomplete. |

The declared targets are at least 99.9% top-1 agreement, KL divergence below $10^{-4}$, cosine similarity of at least 0.9999 for FP32/FP16 and 0.998 for the specified quantized activations. Report sample counts, denominators and aggregation rules. One matching next token cannot establish a population agreement rate.

Cosine similarity alone misses changes in scale. The vectors $[1,2,3]$ and $[100,200,300]$ have cosine similarity 1. Include relative L2 error $\lVert x-y\rVert_2/(\lVert x\rVert_2+\epsilon)$, maximum and mean absolute error, top-k overlap, rank correlation and NaN/Inf counts. Calibrate tolerances by operation and precision before examining candidate outcomes.

**Acceptance test.** Start with a complete matching pair. Independently remove a step, remove a site, change a token ID while retaining its text, scale a tensor by 100 and alter the logit tail while preserving top-1. Check the verdict and process exit status for every case.

| Proposed verdict | Meaning |
|---|---|
| PASS | All required evidence is present and meets the declared criteria |
| FAIL | A measured disagreement exceeds tolerance |
| INCOMPLETE | Required evidence is missing or cannot be evaluated |
| SIMULATED | The record was produced by a fixture or virtual context |

### P0 · Correct multi-token logit-lens projection

The [oracle](https://github.com/Stratum-Research-Group/dioptra/blob/9f0cc434f5afd23c867d5ad152ee5fadcf2a8e4a/python/dioptra_oracle/harness.py#L82-L105) saves complete residual tensors. The [CLI projection](https://github.com/Stratum-Research-Group/dioptra/blob/9f0cc434f5afd23c867d5ad152ee5fadcf2a8e4a/crates/dioptra-cli/src/main.rs#L650-L694) flattens a tensor and only projects when its total length equals the hidden width. A tensor with shape `[1, 10, 768]` contains 7,680 values. The fallback computes softmax over those features. When an unembedding matrix was loaded, the output can still label the result as a verified projection.

Select the batch and token position first. For a conventional logit lens, use the model's final normalization and output head, including tied embeddings and any bias where applicable.

$$
z_{l,t}=W_U\,\mathrm{Norm}(h_{l,t})+b_U, \qquad P_{l,t}=\mathrm{softmax}(z_{l,t})
$$

Label raw feature summaries separately. Count successful projections and reject incompatible dimensions. Intermediate-layer predictions are exploratory. The final layer provides a direct correctness check.

**Acceptance test.** Compare the final residual projection with the model's own logits at multiple positions in a multi-token prompt. Require vocabulary-sized outputs and numerical agreement within a preset tolerance. A wrong-width matrix must produce an explicit error.

### P1 · Preserve activation identity across frameworks

The [Python mapper](https://github.com/Stratum-Research-Group/dioptra/blob/9f0cc434f5afd23c867d5ad152ee5fadcf2a8e4a/python/dioptra_oracle/canonical.py) reduces all three residual phases to the same module path. I reproduced the following results on both architectures.

| Original phase | LLaMA path | GPT-2 path | Reconstructed phase |
|---|---|---|---|
| `resid_pre` | `model.layers[5]` | `transformer.h[5]` | `resid_post` |
| `resid_mid` | `model.layers[5]` | `transformer.h[5]` | `resid_post` |
| `resid_post` | `model.layers[5]` | `transformer.h[5]` | `resid_post` |

Run this probe from the Dioptra checkout root to exercise the standalone mapper without loading model dependencies.

```python
import sys
sys.path.insert(0, "python/dioptra_oracle")
from canonical import CanonicalSiteId as Site

assert Site.from_str("block.5.attn.hook_z[2]").to_transformer_lens() == "blocks.5.attn.hook_z[2]"
for arch in ("llama", "gpt2"):
    for phase in ("pre", "mid", "post"):
        original = Site.from_str(f"block.5.resid.resid_{phase}")
        path = original.to_nnsight_path(arch)
        print(original, path, Site.from_nnsight(path))

for value in ("block.5.mlp.hook_q", "block.5.unknown.anything"):
    try:
        print("Accepted", Site.from_str(value))
    except ValueError:
        print("Rejected", value)
```

**Recommendation.** Carry the module path, input/output hook, phase, index and token position together. Locate a genuine intermediate hook for the mid-block residual or return unsupported. Share a table of valid site combinations and fixtures between Rust and Python. Require every supported round trip to preserve the original site and verify the actual tensor against a real model.

### P1 · Record provenance accurately

The [Python harness](https://github.com/Stratum-Research-Group/dioptra/blob/9f0cc434f5afd23c867d5ad152ee5fadcf2a8e4a/python/dioptra_oracle/harness.py) uses `unverified` for the model digest and returns a fixed historical commit when Git lookup fails. The [native path](https://github.com/Stratum-Research-Group/dioptra/blob/9f0cc434f5afd23c867d5ad152ee5fadcf2a8e4a/crates/dioptra-cli/src/main.rs#L755-L769) computes a file digest without comparing it to the recipe's expected base-model identity in that block.

Record unknown revisions explicitly. Bind each experiment to its model and tokenizer revisions, input IDs, framework versions, hardware, driver, precision, applied seed, execution mode, intervention status and sidecar identities. Confirm the loaded model matches the recipe before applying it. Stream large model files incrementally to limit host-memory pressure.

**Acceptance test.** Run outside a Git checkout and confirm that the revision is unknown. Supply a mismatched model and recipe and require a clear refusal. Move an experiment directory and verify that its sidecars remain resolvable.

### P1 · Make the GPU memory ceiling measurable

The [buffer allocator](https://github.com/Stratum-Research-Group/dioptra/blob/9f0cc434f5afd23c867d5ad152ee5fadcf2a8e4a/crates/dioptra-cuda/src/buffer.rs#L41-L68) reads the counter, checks the 14 GiB ceiling, allocates and then increments the counter. Two concurrent requests could both pass before either is counted. The counter only covers allocations routed through that implementation.

Reserve bytes atomically per device before allocation and release the reservation on failure. Track CUDA workspaces, KV caches, peak usage and runtime free memory separately. Stress-test overlapping requests at the boundary and confirm that a failed allocation releases its reservation. Report allocator totals alongside observed device memory on both the RTX 5060 Ti and V100.

## First real experiment

Use a small frozen transformer, a fixed prompt bank and a predefined target-token score. Save clean and corrupted token sequences and record the exact intervention position. Begin with Python hooks, then replay the experiment on the native runtime when available.

| Run | Research question |
|---|---|
| Clean and corrupted baselines | Is the target score sensitive to the intended change? |
| Zero-strength intervention | Does installing the hook alter the result? |
| Matched-norm random direction | How large is nonspecific disruption? |
| Targeted and reversed steering | Does the response depend on direction? |
| Patch a clean activation into the corrupted run | How much target behavior returns? |
| Restore the original activation | Does the original output return within tolerance? |

Report the change in target logit and probability relative to baseline. For patching, define recovery using the same scoring function throughout.

$$
R=\frac{S_{\mathrm{patched}}-S_{\mathrm{corrupt}}}{S_{\mathrm{clean}}-S_{\mathrm{corrupt}}}
$$

Publish all three raw scores. Flag near-zero denominators and retain negative recovery or overshoot. Use held-out prompts and paired uncertainty estimates. A strong effect at one site motivates replication across prompts, layers and seeds.

## Testing, performance and architecture

The [CI workflow](https://github.com/Stratum-Research-Group/dioptra/blob/9f0cc434f5afd23c867d5ad152ee5fadcf2a8e4a/.github/workflows/ci.yml) checks formatting, runs Rust core tests and exercises one Python mapping assertion. The [parity integration tests](https://github.com/Stratum-Research-Group/dioptra/blob/9f0cc434f5afd23c867d5ad152ee5fadcf2a8e4a/tests/parity/parity_test.rs) check constants, identical-vector cosine similarity and residual ID round trips. Add the negative cases above to CPU CI. Schedule GPU jobs for kernel comparisons, cross-runtime replay, memory stress tests and device-specific tolerances. Publish the environment and machine-readable results for each run.

Keep the experiment coordinator above three runtimes. Route their captures through a common activation interface, then separate observation from intervention. An independent validator should check numerical agreement, provenance, coverage and experimental controls before a database or dashboard displays a certified result.

### Profile capture before optimizing kernels

For one sequence, 32 layers × 4,096 tokens × 4,096 features × 4 bytes equals **2 GiB** for FP32 residuals alone. Offer layer and site selection, token positions, capture precision, storage ceilings and incremental export. Record omissions so planned sampling remains distinguishable from missing data.

Measure persistent buffers, batched capture, asynchronous transfers, pinned memory, CUDA Graphs, fused operations and mixed precision independently. Compare throughput, peak host and device memory, bytes written, numerical drift and capture overhead on each hardware target. These are candidates for profiling. No speedup was measured in this review.

### Extend representation analysis

Start with PCA, singular values and effective rank. Compare layers with centered kernel alignment, principal angles, anisotropy and representation drift. For manifold-based models, measure neighborhood preservation, local intrinsic dimensionality, trajectory changes and Jacobian sensitivity on matched examples. Use these measurements to select hypotheses for controlled interventions.

## Connect Dioptra with Loadstone

[Loadstone](Loadstone.md) can measure a performance difference. Dioptra can test a proposed explanation for that difference. The two systems should exchange checkpoint identity, model configuration, task version, example IDs, activation sites, interventions and per-example results.

1. Train B0 through B3 under the same declared Loadstone comparison regime. Confirm a repeatable gain on held-out examples.
2. Use Dioptra to identify where task-relevant information appears and whether memory and iterative reasoning change the representation.
3. Disable the suspected component, compare against a matched control and restore the activation.
4. Re-evaluate the same examples in Loadstone. Report paired effects and repeat on unseen tasks.

For Synaptek AI and Stratum Research Group, this would connect architectural improvements to testable hypotheses about memory, recurrence and representation geometry.

## Recommended delivery sequence

These are proposed milestones, independent of upstream release plans.

| Milestone | Deliverable | Evidence required |
|---|---|---|
| v0.1.1 | Explicit execution modes | Synthetic records cannot receive a scientific pass |
| v0.1.2 | Parity, mapping and logit-lens corrections | Negative fixtures reject incomplete evidence and multi-token projections match the output head |
| v0.2 | Python interventions and patching | Reproducible baseline, change and restoration on one real model |
| v0.3 | Native VINDEX inference | Loaded weights and inputs determine downstream activations and predictions |
| v0.4 | Cross-runtime validation | Complete fixed-bank comparisons with published tolerances |
| v0.5 | Controlled causal experiments | Directional, random and restoration controls across held-out prompts |
| v0.6 | Representation geometry | Matched-example analyses and intervention follow-up |
| v0.7 | Loadstone integration | Paired task results before and after intervention |
| v0.8 | GPU optimization | Measured performance, memory and numerical tradeoffs |
| v0.9 | Interactive workbench | Every displayed result links to its evidence and execution mode |
| v1.0 | Reproducible research release | An independent operator reproduces a complete experiment |

## Engineering scorecard

The overall assessment is **8/10 for design, 5/10 for implementation maturity and 4/10 for scientific validation readiness**. The individual ratings below reflect qualitative review judgments. CUDA performance remains unmeasured.

| Area | Rating out of 10 | Basis |
|---|---:|---|
| Architectural separation | 9 | Clear responsibilities and reusable components |
| Research potential | 9.5 | Mechanistic analysis and controlled intervention in one workflow |
| Rust organization | 8 | Distinct core, CLI and backend crates |
| CUDA design | 7 | Dedicated operations and hardware-aware design |
| Python integration | 6 | Real reference capture with lossy site mapping |
| Mathematical implementation | 6 | Useful metrics with projection and validation gaps |
| Reproducibility | 6 | Structured records and incomplete provenance |
| Causal intervention | 4 | Simulated native execution |
| Numerical parity | 5 | Partial metrics and incomplete coverage checks |
| Testing and CI | 5 | Component checks with limited end-to-end evidence |
| Documentation | 8 | Detailed principles and disclosure of simulation |
| Production readiness | 4 | Native inference and certification remain unfinished |

**The first release worth independently replicating** should include a pinned model and tokenizer, exact inputs, one real intervention, controls, downstream activations, output logits, a machine-readable verdict and a replay command. That package would give reviewers a direct way to test the central claim.
