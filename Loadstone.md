# Loadstone engineering review

[Stratum Research Group / Loadstone](https://github.com/Stratum-Research-Group/Loadstone) · [Reviewed revision `3513494`](https://github.com/Stratum-Research-Group/Loadstone/tree/35134949fddd94032813b748e635a42a4a69536d) · [Benchmark specification](https://github.com/Stratum-Research-Group/Loadstone/blob/35134949fddd94032813b748e635a42a4a69536d/docs/spec-v0.1.txt)

**Continue development, but hold the full GPU study until the screening-to-confirmation handoff works.** The default plan schedules 45 screening jobs before the first of 15 confirmation jobs. I reproduced a crash at that transition by passing the first planned confirmation job directly to the runner. The full test suite passed after dataset setup, so a green suite alone would miss this failure.

## What I verified

I inspected the source and ran the tests on CPU with Python 3.12 and PyTorch 2.8.0. I used a small generated dataset and did not run the full GPU study, measure throughput or rank trained architectures. The confirmation exception is a runtime observation. The remaining lifecycle findings come from tracing the code.

| Check | Observed result |
|---|---|
| Fresh checkout, before generating data | 59 passed, 4 setup errors from a missing dataset manifest |
| Generate 16 validation and 16 test examples per cell | Manifest verification passed |
| Repeat the full test suite | 63 passed in 38.81 seconds |
| Resolve the default protocol with a 30-hour ceiling | 60 jobs, no structural validation errors |
| Start `confirm-B0-s17` directly | `ValueError: could not convert string to float: 'selected_from_screen'` |

### Reproduce the failure without running screening

Use a disposable checkout of the reviewed revision with the [project dependencies](https://github.com/Stratum-Research-Group/Loadstone/blob/35134949fddd94032813b748e635a42a4a69536d/pyproject.toml) installed in editable mode. The small dataset below is for testing only. The published protocol calls for 512 examples per cell.

```sh
python -m loadstone.cli data build --out data/mqar-v1 --per-cell 16
python -m pytest -ra --tb=short
```

Run this Python snippet from the repository root. The 30-hour value supplies the protocol ceiling. The probe runs on CPU and fails before the first training update at this revision.

```python
from tempfile import TemporaryDirectory
from loadstone.protocol import load_protocol, resolve, validate_structure
from loadstone.runner import StudyRunner

protocol = load_protocol("protocols/mqar-v1.json")
protocol["total_accelerator_hours_limit"] = 30
resolved = resolve(protocol, base_dir=".", device="cpu")
assert not validate_structure(resolved)
assert len(resolved["job_matrix"]) == 60
job = next(j for j in resolved["job_matrix"] if j["stage"] == "confirmation")
with TemporaryDirectory() as study:
    StudyRunner(study, resolved, device="cpu").run_job(job)
```

## Strengths worth preserving

- **The harness owns the experiment.** Centralizing tasks, splits, budgets and scoring makes it easier to compare new [model adapters](https://github.com/Stratum-Research-Group/Loadstone/blob/35134949fddd94032813b748e635a42a4a69536d/src/loadstone/models/__init__.py#L410-L425) under consistent conditions. Unsupported cells remain distinguishable from zero accuracy.
- **The data pipeline is auditable.** The [MQAR generator and oracle](https://github.com/Stratum-Research-Group/Loadstone/blob/35134949fddd94032813b748e635a42a4a69536d/src/loadstone/datasets/mqar.py), [split manifests](https://github.com/Stratum-Research-Group/Loadstone/blob/35134949fddd94032813b748e635a42a4a69536d/src/loadstone/datasets/manifest.py) and pure [scorers](https://github.com/Stratum-Research-Group/Loadstone/blob/35134949fddd94032813b748e635a42a4a69536d/src/loadstone/scoring.py) make errors easier to isolate. MQAR tests whether a model can recall values associated with multiple keys in a sequence.
- **The ablation design asks useful questions.** B0 through B3 isolate memory, iterative reasoning and their interaction. Parameter matching gives the comparison a clear starting point.
- **The project records evidence.** Model configurations, checkpoints, resource samples, predictions, SQLite indexing and exports support independent inspection.
- **The authors distinguish plumbing from capability.** The [project review](https://github.com/Stratum-Research-Group/Loadstone/blob/35134949fddd94032813b748e635a42a4a69536d/docs/REVIEW.md) explains the limits of smoke runs, memorizing 16 examples and parameter matching. Keep those distinctions visible in every published report.

## Fixes in priority order

### P0 · Resolve learning rates before confirmation

The [planner](https://github.com/Stratum-Research-Group/Loadstone/blob/35134949fddd94032813b748e635a42a4a69536d/src/loadstone/protocol.py#L193-L226) assigns the string `selected_from_screen`. The [CLI](https://github.com/Stratum-Research-Group/Loadstone/blob/35134949fddd94032813b748e635a42a4a69536d/src/loadstone/cli.py#L255-L285) passes each job directly to the [runner](https://github.com/Stratum-Research-Group/Loadstone/blob/35134949fddd94032813b748e635a42a4a69536d/src/loadstone/runner.py#L376-L382), which converts the string to a float. With 45 screens capped at 900 seconds each, up to **11.25 hours of planned screening time** precede this failure.

Implement the [specified selection rule](https://github.com/Stratum-Research-Group/Loadstone/blob/35134949fddd94032813b748e635a42a4a69536d/docs/spec-v0.1.txt#L265-L269). For each architecture, average the primary validation metric across the three seeds for each rate. Break ties by lower measured cost. Record the trial IDs, scores, costs and selected numeric rate in a study artifact tied to the frozen protocol. Start confirmation from fresh initialization using the prescribed seeds. Keep test scores out of selection.

**Acceptance test.** Run a miniature study through screening, selection, confirmation and reporting. Include a tie, a missing seed and a direct confirmation request with no selection record. Incomplete evidence should produce a clear explanation before model construction.

### P0 · Preserve cumulative budgets across restarts

A [new runner](https://github.com/Stratum-Research-Group/Loadstone/blob/35134949fddd94032813b748e635a42a4a69536d/src/loadstone/runner.py#L165-L222) starts at zero consumed seconds and takes a new storage baseline. [Resume](https://github.com/Stratum-Research-Group/Loadstone/blob/35134949fddd94032813b748e635a42a4a69536d/src/loadstone/cli.py#L297-L313) creates another runner. The [job timer](https://github.com/Stratum-Research-Group/Loadstone/blob/35134949fddd94032813b748e635a42a4a69536d/src/loadstone/runner.py#L434-L455) also starts again. Repeated invocations can therefore exceed the intended allocation.

Persist study and job elapsed time, storage baseline, reservations, completed work and interruptions in a resource ledger. Restore it before admitting work. Include screening, evaluation and checkpoint costs. Reconcile interrupted reservations after a crash.

**Acceptance test.** Spend most of a small budget, restart in another process and verify that a job exceeding the remainder is refused. Repeat with a nearly exhausted storage allowance.

### P0 · Preserve the winning checkpoint and validation history

[Checkpoint loading](https://github.com/Stratum-Research-Group/Loadstone/blob/35134949fddd94032813b748e635a42a4a69536d/src/loadstone/runner.py#L398-L439) restores the model, optimizer, stream and step. The validation history starts empty and the best score resets to −1. A strong checkpoint from before a pause can lose eligibility for [final testing](https://github.com/Stratum-Research-Group/Loadstone/blob/35134949fddd94032813b748e635a42a4a69536d/src/loadstone/runner.py#L510-L557).

Save the best score, step and checkpoint reference, validation curve, evaluation schedule, random generator states and cumulative counters. Verify that the checkpoint belongs to the same job and protocol before restoring it.

**Acceptance test.** Pause after the best validation result, resume in a new process and compare against uninterrupted deterministic CPU training. Check the selected step, predictions, stream position, validation history and counters. The [current pause test](https://github.com/Stratum-Research-Group/Loadstone/blob/35134949fddd94032813b748e635a42a4a69536d/tests/test_gate2_lifecycle.py#L38-L59) requests a pause before training begins.

### P1 · Make the documented CLI sequence work from a clean checkout

The [controlled run](https://github.com/Stratum-Research-Group/Loadstone/blob/35134949fddd94032813b748e635a42a4a69536d/src/loadstone/cli.py#L255-L276) expects a study-specific `gates.json`. The [documented sequence](https://github.com/Stratum-Research-Group/Loadstone/blob/35134949fddd94032813b748e635a42a4a69536d/README.md) omits its creation. The standalone validation command writes individual records, while the smoke path already collects both gates.

Provide one study-level validation command or reuse the smoke gate collector during preparation. Route full runs through the same study preflight. Return a failing exit code when execution fails so automation can detect it.

**Acceptance test.** Follow the README in an empty study directory and verify that both gate records are present, associated with the correct revision and checked before the first job.

### P1 · Verify the approved inputs at execution time

The [run path](https://github.com/Stratum-Research-Group/Loadstone/blob/35134949fddd94032813b748e635a42a4a69536d/src/loadstone/cli.py#L255-L265) compares two stored protocol hashes. Recompute the digest from the actual resolved document using the freeze convention, then compare it with the approval record. Recheck the manifest, split files and adapter provenance on both run and resume.

**Acceptance test.** Change one approved field or split file in a test fixture. The runner should identify the mismatch before allocating training resources.

## Scientific improvements

### Measure memory and reasoning separately

| Model | Memory | Iterative reasoning | Role |
|---|---|---|---|
| T0 | Off | Off | Transformer reference |
| B0 | Off | Off | Candidate backbone control |
| B1 | On | Off | Memory contribution |
| B2 | Off | On | Reasoning contribution |
| B3 | On | On | Combined contribution |

For matched seed and evaluation conditions, let $A_i$ denote the accuracy of B$i$. Report the following differences in percentage points when accuracy is expressed as a percentage.

| Contrast | Calculation |
|---|---|
| Memory contribution | $A_1-A_0$ |
| Reasoning contribution | $A_2-A_0$ |
| Interaction | $A_3-A_1-A_2+A_0$ |

A positive interaction means the combined gain exceeds the sum of the two individual gains on this accuracy scale. Report this across paired seeds and check for changes in width, depth, parameter count and compute before attributing the effect to the mechanisms. If T0 and B0 instantiate the same network, treat their agreement as a control. Verify that identity from configuration and weights. The [report](https://github.com/Stratum-Research-Group/Loadstone/blob/35134949fddd94032813b748e635a42a4a69536d/src/loadstone/report.py#L215-L226) currently infers identical losses from equal accuracy and parameter count, which cannot establish that claim.

### Separate four resource questions

| Regime | Hold constant | Question |
|---|---|---|
| Parameter matched | Trainable parameter count | Which model uses capacity best? |
| Compute matched | Training FLOPs | Which model learns most per unit of computation? |
| Time matched | Wall time on fixed hardware | Which reaches useful accuracy soonest? |
| Memory matched | Peak accelerator memory | Which works best within a device limit? |

Keep parameter matching as the first supported comparison. Reject unsupported regimes until their limits can be enforced and measured. Record actual resource use and overshoot for each job.

### Report uncertainty and cost together

Extend the [job and cell reports](https://github.com/Stratum-Research-Group/Loadstone/blob/35134949fddd94032813b748e635a42a4a69536d/src/loadstone/report.py) with selected rates, sensitivity across rates, per-seed scores, means, standard deviations, paired differences and confidence intervals with a stated method. Show failures, censored runs and missing cells alongside the denominator. Treat training seeds as the replication unit. Queries from one sequence share context.

For a future protocol revision, start with five confirmation seeds and retain all individual results. Predeclare the seed policy and recalculate the budget before launch. Plot accuracy against compute and time to a predefined threshold. Mark the models that offer the best accuracy at a given cost.

### Expand generalization tests in stages

| Priority | Proposed experiment | What it tests |
|---|---|---|
| High | Longer MQAR sequences and more distractors | Length extrapolation and interference resistance |
| High | Multi-hop associative recall | Whether retrievals can be composed |
| High | Decimal addition with longer carries | Algorithmic generalization |
| High | Rule 110 over additional steps | Iterative state updates |
| Medium | Variable-depth graph traversal | Reasoning across increasing path lengths |
| Medium | enwik8 byte prediction | Real-world sequence modelling |
| Medium | Continual memory tasks | Retention and interference over time |

Add a positional-encoding control before interpreting length extrapolation. Keep new task families separately versioned so that changing the suite cannot silently change the original MQAR comparison.

## Engineering and performance plan

1. **Make tests self-contained.** Generate a small manifest in a temporary fixture for [lifecycle tests](https://github.com/Stratum-Research-Group/Loadstone/blob/35134949fddd94032813b748e635a42a4a69536d/tests/test_gate2_lifecycle.py#L18-L36). Run the complete suite and a tiny controlled experiment in GitHub Actions. Add CPU/GPU numerical checks with explicit tolerances when GPU runners are available.
2. **Reduce repeated data reads.** Profile [held-out loading](https://github.com/Stratum-Research-Group/Loadstone/blob/35134949fddd94032813b748e635a42a4a69536d/src/loadstone/runner.py#L232-L250) and [per-job exclusion setup](https://github.com/Stratum-Research-Group/Loadstone/blob/35134949fddd94032813b748e635a42a4a69536d/src/loadstone/runner.py#L383-L397). Cache exclusion hashes and validation batches by verified manifest identity. Load test batches only when needed. Compare memory mapping with in-memory caching.
3. **Benchmark optimizations individually.** Measure compilation overhead and steady-state performance for `torch.compile`, BF16, fused optimizers, batched evaluation, pinned transfers and vectorized memory operations. Record numerical differences, peak memory and throughput against the unchanged baseline.
4. **Use the existing SQLite index to support scheduling.** Track dependencies from screening through selection, confirmation and reporting. Keep the artifact files sufficient to reconstruct study history. Build a dashboard once restart and accounting tests pass.

## Suggested roadmap

These are proposed milestones, independent of the upstream release schedule.

| Version | Deliverable | Exit criterion |
|---|---|---|
| v0.1.1 | Confirmation, gates, resume and budgets | A tiny study completes and survives a restart with the same winner and remaining budget |
| v0.2 | CI, statistics and reproducibility | Clean checkout passes and paired results can be regenerated |
| v0.3 | Compute matching and profiling | Reports show observed costs, limits and overshoot |
| v0.4 | Multi-hop recall, addition and Rule 110 | Each task has an oracle and held-out generalization tests |
| v0.5 | Additional architectures and independent baselines | New adapters pass the same checks and disclose unsupported cells |
| v0.6 | Research dashboard | Displayed results reconcile with exported artifacts |
| v1.0 | Reproducible benchmark release | An independent operator reproduces the published study within declared tolerances |

## Review scorecard

These ratings reflect engineering judgment about the reviewed revision. They are separate from measured model performance.

| Area | Score out of 10 | Main consideration |
|---|---:|---|
| Architecture and modularity | 9 | Clear ownership and adapter boundaries |
| Scientific methodology | 8 | Strong controls, incomplete selection workflow |
| Reproducibility | 7 | Good manifests, restart gaps |
| Code quality | 8 | Readable modules and explicit responsibilities |
| Testing | 7 | Strong component checks, missing full study coverage |
| Statistical analysis | 5 | Limited paired and aggregate results |
| Compute efficiency | 6 | Repeated reads and profiling opportunities, no GPU timing measured |
| Documentation | 8 | Detailed specification, incomplete CLI sequence |
| Production readiness | 5 | Execution and accounting issues |
| Research potential | 9 | Useful framework for independent architecture comparisons |

**Overall assessment: 7.5/10 for research engineering and 5/10 for benchmark readiness.** Loadstone could give Stratum Research Group and projects such as Synaptek AI a common way to assess external memory, recurrence, adaptive reasoning, state-space models, Transformer hybrids and manifold-based architectures. The first convincing demonstration would be a small, independently repeatable study that preserves its chosen checkpoint and resource accounting across interruption.
