# IMF | Engineering review and improvement plan

**[Ya-Sp-ace-01](Ya-Sp-ace-01.md)** · JEPA architecture review, caption sampling and BF16 findings, recommended fixes and staged experiments.

**[Dioptra](Dioptra.md)** · Interpretability workbench review, reproduced activation mapping issues, recommended fixes and a real-model intervention plan.

**[Loadstone](Loadstone.md)** · Architecture benchmark review, CPU test results, confirmation failure reproduction and recommended fixes.

**Where Von Neumann Stopped** · [Technical review and construction test](where-von-neumann-stopped/README.md) · [Improvement plan and acceptance criteria](where-von-neumann-stopped/improvements.md)

**Skiagraphia Stoicheion** · [Paper review and action plan for Nick](Skiagraphia-Stoicheion/README.md) · [Post-paper research framework](Skiagraphia-Stoicheion/research-framework.md)

**Separate project · Exetasis-Peira** — [Review through Round 7](Exetasis-Peira.md) · [Independent tests and results](Exetasis-Peira-tests/README.md). All seven research rounds belong to Exetasis-Peira.

**Related review for Nick** · [Lattice Gauge Bench](Lattice-gauge-bench.md) covers Gate 06 validation, Gate 07 budget enforcement, continuum fit uncertainty and independent replay.

Independent review of [Stratum Research Group’s IMF](https://github.com/Stratum-Research-Group/imf/tree/320f39a1d7af2f257fd81417b8b33f2b3ae2050b) · Initial review and branch counts at `98212c3`, follow-up at `320f39a`

**IMF memory validation.** Before changing the IMF architecture, run the [IMF-specific comparison](Model-quality.md#imf-memory-validation-plan) against its current implementation. Record the IMF revision, task, state budget and retrieval quality. The separate Exetasis-Peira experiments provide ideas for controls. They do not establish IMF performance.

**[Five core systems — experiments and decision criteria](Five-core-systems.md)** covers Lie memory, geometric routing, sub-bit compression, recursive evidence and multi-model orchestration. The follow-up includes the new computational consciousness guide and a single integration exercise that tests all five systems together.

**Nick, choose the next change by the work you are about to run.** Before training, check that a rotation update lowers loss and that the clutch cannot see future tokens. Before sharing proof results, distinguish an editor text scan from a Lean result. Before timing storage, fix the missing-file byte counter. Each can be tested independently.

| Review | Start here | Evidence |
|---|---|---|
| [Evidence, cognition and serving](Evidence-and-serving.md) | Lean badges, council verification, memory promotion, Unicode streaming, domain history and MegaGym counts | Nine targeted regression functions passed. Additional probes reproduced issues beyond those tests. |
| [Model quality and training](Model-quality.md) | Optimizer direction, clutch causality, geometry, quantization, WEFT, validation splits, restart and replay | Numerical examples, a replay probe and source-based tests to add |
| [GPU and NVMe](GPU-NVMe.md) | Cached decoding, GPU dispatch, storage accounting and weight residency | Recalculated published measurements and performance bounds |
| [Branch decisions](#branch-decisions) | Reconcile the two Volume IV sets and preserve divergent research | Git ancestry, file paths and tree comparisons |

**One change at a time.** For the next release, pick one failing case from the relevant report, turn it into a regression test and attach a before/after result to the fix. The queue below is specifically for performance work.

## Three performance changes worth doing first

| Order | Small pull request | What to prove before moving on |
|---|---|---|
| 1 | **Report actual I/O.** In the [weight streamer](https://github.com/Stratum-Research-Group/imf/blob/98212c3/csrc/fused_iouring_weight_streamer.cpp#L85-L130), separate real reads, explicit simulation and failed opens. | A missing file reports an error and zero bytes. A short file reports only the completed bytes and an incomplete result. A valid file matches the reference payload. |
| 2 | **Add a decode parity test.** Compare the [full forward](https://github.com/Stratum-Research-Group/imf/blob/98212c3/imf/joint_recon_predictor.py#L125-L149) and [cached forward](https://github.com/Stratum-Research-Group/imf/blob/98212c3/imf/joint_recon_predictor.py#L194-L241) on identical token IDs. | Save the first mismatching position, logit error and layer. Account for the [eight-position convolution](https://github.com/Stratum-Research-Group/imf/blob/98212c3/higher_arity_simplex.py#L118-L140) as well as the recurrent matrix. Establish the intended behavior at 512 tokens. |
| 3 | **Cache frozen operators.** Prepare [rotation matrices](https://github.com/Stratum-Research-Group/imf/blob/98212c3/imf/continuous_lie_ssm.py#L55-L87) and [triangle coefficients](https://github.com/Stratum-Research-Group/imf/blob/98212c3/imf/gauge_polytope_complex.py#L60-L89) once per loaded model. | Match the original outputs, verify refresh after changing weights, and show a trace with no repeated matrix exponentials in steady-state inference. |

Then give streaming and non-streaming a shared incremental generator. Keep this behind a switch until parity passes. For a 256-token prompt and 128 generated tokens, the [foundation stream](https://github.com/Stratum-Research-Group/imf/blob/98212c3/scripts/serve_openai_compatible_api.py#L724-L762) evaluates **40,896 token positions**. Prefill plus 127 incremental steps would evaluate **383**. That is a reduction in repeated work. Only an end-to-end run can establish the latency improvement.

## Branch decisions

Seven side branches were present alongside `main`. Two tips are already ancestors of main. Three branches concern illustrations, one concerns wording, and one contains divergent model research. **Only the holographic branch has outstanding model code among these seven.** A branch count alone overstates the workload.

| Branch and frozen tip | Ahead / behind main | Recommended disposition |
|---|---:|---|
| [feat/symplectic-clutch](https://github.com/Stratum-Research-Group/imf/tree/bea8418ffb5c42468000576c86a67cef7c5ffef6) | 0 / 65 | Already included by ancestry. Mark complete after checking for any unfinished local work. |
| [perf/savg-chunked-scan](https://github.com/Stratum-Research-Group/imf/tree/edef91e61caf66ff320fa1bfbcf719cb0a047f60) | 0 / 155 | Already included by ancestry. Reuse the implementation as a comparison for the stateful scan. |
| [feat/holographic-llm](https://github.com/Stratum-Research-Group/imf/tree/e11c58e98573d763c06532cb93cba751a35dbb16) | 31 / 218 | Preserve the tip as a research baseline. Test the layer and state format separately from training scripts and generated results. |
| [plates/vol1-3-rerender](https://github.com/Stratum-Research-Group/imf/tree/20abdef767e7e31e38119fe4f31315d901d87ccb) | 1 / 5 | Review independently. The 306 changed paths have no overlap with main’s changes since the fork. |
| [plates/vol4](https://github.com/Stratum-Research-Group/imf/tree/edad153b1e875cbdd5b6bdfa95a71d4e44c74422) | 9 / 75 | Candidate source for Volume IV. Compare its manifest with the second version below before selecting. |
| [plates/vol5-9](https://github.com/Stratum-Research-Group/imf/tree/5692003b1b2467dbb9f39a38a242990307914fb3) | 30 / 75 | Contains a second Volume IV set. Isolate the 526 paths for Volumes V–IX if the dedicated Volume IV branch wins. |
| [thesis/lake-claim-wording](https://github.com/Stratum-Research-Group/imf/tree/a89da770429e9ecc5d9a39df751342b63fd8cb76) | 1 / 5 | Review separately. Of 35 changed paths, only README.md also changed on main. Retain the recent state-store documentation when combining the wording edits. |

Counts use commit ancestry, not a count of unique features. The path review compares both sides with their merge base, with rename detection disabled. Path overlap identifies places to inspect. It does not establish a Git conflict or prove a clean integration.

### The publication overlap Git can miss

The two plate branches each have **119 Volume IV PNGs covering IDs 154–272**. Only four changed paths have identical names across both sets, and all four differ in content. They are the manifest, checksum file, plate 164 and its JSON sidecar. The other 118 pairs of PNGs use different filenames for the same numbers. Resolving just the four exact-path differences could leave two illustrations per ID.

1. Compare the [dedicated Volume IV manifest](https://github.com/Stratum-Research-Group/imf/blob/edad153b1e875cbdd5b6bdfa95a71d4e44c74422/docs/thesis/volume_4_memory_in_silicon/plates/MANIFEST.json) with the [Volume IV manifest carried by V–IX](https://github.com/Stratum-Research-Group/imf/blob/5692003b1b2467dbb9f39a38a242990307914fb3/docs/thesis/volume_4_memory_in_silicon/plates/MANIFEST.json). Pick the set that matches the intended chapter text and visual treatment. The directory name alone cannot decide this.
2. On a fresh integration branch from main, bring in exactly one complete Volume IV directory and only the V–IX directories from the later branch. Keep both original tips until the output is accepted.
3. Check one PNG and one matching sidecar per expected ID, no orphan files, matching checksums and valid chapter references. Build the publication before retiring any source branch.

### Holographic work worth preserving

The [earlier merged PR](https://github.com/Stratum-Research-Group/imf/pull/1) does not determine the status of today’s tip. The current branch changed 56 paths relative to its fork. Seven also changed on main, five of which now match byte for byte. Reconcile **lakefile.lean** and **docs/manuals/MEMORY_DIMENSION_ATLAS.md** manually. Preserve the new HolographicNormInvariant target alongside main’s current roots. Validate the Lean build and the holographic tests independently.

One concrete experiment is worth separating from the rest. The [matrix-state INT8 option](https://github.com/Stratum-Research-Group/imf/blob/e11c58e98573d763c06532cb93cba751a35dbb16/imf/holographic_hrr_layer.py#L107-L134) rounds, clamps and immediately rescales the state. This simulates quantization error while retaining floating-point storage. If the goal is memory savings, store signed bytes plus scales across steps and measure persistent bytes, temporary allocations, tokens/s and long-rollout error against both the float and simulated variants. Keep the simulation as a quality reference.

## A manageable single-maintainer workflow

Keep **one active performance change** and one queue of parked experiments. A publication build can run separately when it touches disjoint paths. Each parked experiment needs only a pinned commit, one question, its baseline result and the next test that would change the decision. Retire a branch only after its output has been verified or deliberately preserved.

| Now | Next | Park until measured |
|---|---|---|
| I/O accounting and a reproducible baseline | Decode parity, frozen operators, shared incremental generator | New kernels, low-bit state, expert prefetch and speculative decoding |

For every performance change, record the workload, commit, model digest, hardware, baseline, candidate, quality difference and keep/revert decision in the same PR. If the model fits on the GPU and warm decoding reads zero disk bytes, close the NVMe investigation for that workload. Reopen it for cold starts, model switching or oversized models.

## Test plan

- [ ] **Storage** — Missing and truncated files, registration fallback, failed completion, known-good payload. Verify destination content after transfer, accumulate errors across all repetitions and distinguish cold SSD reads from warm page cache.
- [ ] **Decode** — Evaluation mode, identical weights and teacher-forced token IDs. Test lengths 1, 7, 8, 9, 511, 512, 513 and 4,096. Compare full, chunked and incremental outputs. Include cancellation and two interleaved requests.
- [ ] **Serving** — Start with one warm client, 256 prompt tokens and 128 output tokens. Record time to first token, p50 and p95 inter-token latency, accepted tokens/s, peak VRAM and physical disk bytes per token. Repeat at concurrency 4 and 16 if memory permits.
- [ ] **Kernels** — Confirm which function actually executed. Compare the current WMMA launcher with legacy and dense baselines at the same shapes and numerical precision. Check batch one and head width 72 before relying on large-batch results.

### Recheck the branch counts locally

Run in an IMF checkout with all remote branches fetched. Replace the two references to inspect another pair. The first command prints main-only commits followed by branch-only commits. The table above lists ahead first.

```sh
git rev-list --left-right --count origin/main...origin/feat/holographic-llm
git diff --no-renames --name-only origin/main...origin/feat/holographic-llm
git ls-tree -r --name-only origin/plates/vol4 -- docs/thesis/volume_4_memory_in_silicon/plates
git ls-tree -r --name-only origin/plates/vol5-9 -- docs/thesis/volume_4_memory_in_silicon/plates
```

**Scope.** This review used public Git history, source and saved benchmark artifacts. The calculations were checked against the published JSON. No new hardware runs, checkpoint comparisons, full Lean build or trial branch merges were performed. The [engineering notes](GPU-NVMe.md) distinguish measured results from illustrative bounds.
