# Lattice Gauge Bench | Engineering review for Nick

[Stratum Research Group · reviewed revision 7f56e4b](https://github.com/Stratum-Research-Group/lattice-gauge-bench/tree/7f56e4b8bc97cd80f5040985c8556a82ba434d45)

**Nick, I’d start by making Gate 07 verify the evidence behind Gate 06 before it requests either lattice.** Two small tests exposed gaps in that handoff. Both can be fixed and tested without spending any simulation time.

The strongest feature here is that you kept the original STOP visible while investigating it. Keep the [exploratory 2.700 run](https://github.com/Stratum-Research-Group/lattice-gauge-bench/blob/7f56e4b8bc97cd80f5040985c8556a82ba434d45/docs/beta2700-exploratory-quarantine.md) separate and give each follow-up its own result file, input manifest and link back to the original decision.

**[Implementation plan and regression tests](#implementation-plan-and-regression-tests)** · Start with the verdict checks. Before scheduling a fresh run, recalculate the cost for the actual chunk plan.

## What the record says

Gates 03–05 report PASS. The [committed Gate 06 result](https://github.com/Stratum-Research-Group/lattice-gauge-bench/blob/7f56e4b8bc97cd80f5040985c8556a82ba434d45/runs/su2_gate06.json) records STOP on two criteria. Its separate CPU budget decision permits proceeding. The scientific STOP currently blocks Gate 07.

| Gate 06 check | Recorded result | Follow-up and decision needed |
|---|---|---|
| Scalar mass precision at β = 2.509, 20 × 26³ | 2.523% relative standard error, above 2.0% | The [extended run](https://github.com/Stratum-Research-Group/lattice-gauge-bench/blob/7f56e4b8bc97cd80f5040985c8556a82ba434d45/RESULTS.md) reports 0.85%. Record the combined inputs and rerun all checks together. The reported mass agreement at 2.97σ is close to the 3σ cutoff. |
| String tension scale at β = 2.600, 30⁴ | 3.509σ from reference, above 3σ | The [correlated analysis](https://github.com/Stratum-Research-Group/lattice-gauge-bench/blob/7f56e4b8bc97cd80f5040985c8556a82ba434d45/RESULTS.md) reports 1.0σ for the combined volumes. Show the original single-volume comparison alongside the combined estimate. The latter answers a different question. |

If the estimator, fit window or target volume changes, version the analysis and explain the change before using it to decide whether to proceed. Keep the original rules and results available for comparison.

### Why 3.51σ and 7.88σ can both be correct

These are different comparisons of the string tension scale a√σ. **Keep the Gate 06 STOP attached to its original inputs.** The exploratory result warrants investigation on its own.

| Source | β and volumes | Estimate and reference | Interpretation |
|---|---|---|---|
| [Gate 06](https://github.com/Stratum-Research-Group/lattice-gauge-bench/blob/7f56e4b8bc97cd80f5040985c8556a82ba434d45/runs/su2_gate06.json) | 2.600, 30⁴ | 0.135786 ± 0.000787 vs 0.13283 ± 0.00030 | 3.51σ with both errors in quadrature |
| [Correlated GEVP follow-up](https://github.com/Stratum-Research-Group/lattice-gauge-bench/blob/7f56e4b8bc97cd80f5040985c8556a82ba434d45/RESULTS.md) | 2.600, 30⁴ and 30 × 36³ | 0.13394 ± 0.00114 vs 0.13283 | About 1σ combined. The updated 30⁴ estimate alone is 0.13454 ± 0.00138, about 1.21σ including reference uncertainty. |
| [Exploratory level 1 slope](https://github.com/Stratum-Research-Group/lattice-gauge-bench/blob/7f56e4b8bc97cd80f5040985c8556a82ba434d45/docs/beta2700-exploratory-quarantine.md#L159-L181) | 2.700, L = 28, 36, 40, 48 | 0.10603 ± 0.00110 vs 0.09737 | Reported 7.88σ for a linear fit with a free constant. Using rounded values and the [reference error](https://github.com/Stratum-Research-Group/lattice-gauge-bench/blob/7f56e4b8bc97cd80f5040985c8556a82ba434d45/configs/su2.json#L117-L123) of 0.00023 gives about 7.71σ. |

At β = 2.700, the level 1 analysis reduced the linear slope excess from 12.8% to 8.90%. Including the Lüscher term and a free constant gives 6.85%. Both fits need a sizable negative constant. Publish the uncertainty convention beside each significance and resolve the constant before interpreting the slope. The 2.700 diagnostic cannot clear or strengthen a 2.600 gate criterion.

At β = 2.509, the 64,000-sweep follow-up clears the **precision** target by 1.15 percentage points. The **agreement** test is the close one, at 2.97σ against 3σ. Regenerate Gate 06 from a clean revision with the follow-up inputs and compare every row before deciding whether to proceed.

### Provenance to preserve before rerunning

The [Gate 06 header](https://github.com/Stratum-Research-Group/lattice-gauge-bench/blob/7f56e4b8bc97cd80f5040985c8556a82ba434d45/runs/su2_gate06.json#L1-L12) records base commit `6de58c8`, `git_dirty: true`, three paths and a binary SHA-256 beginning `f78afa4d`. It lists `src/su2/su2_measure.c`, `src/su2/su2_measure.h` and literally `nalysis/su2_spectroscopy.py`. Verify that truncated-looking path against the original working tree. The executable digest cannot reconstruct the local C edits or identify the Python analysis bytes. Archive the patch and script hashes if available. Preserve this result as historical evidence even if the patch is unavailable.

## 1. Derive the verdict from the evidence

**Reproduced.** In a temporary copy, changing only `status` to `PASS` and clearing `failed_criteria` left two failed checks in place. The [validator](https://github.com/Stratum-Research-Group/lattice-gauge-bench/blob/7f56e4b8bc97cd80f5040985c8556a82ba434d45/tests/test_su2_prereg_lock.py#L61-L118) accepted the file. It checks field presence and the config digest, but a valid digest alone cannot establish that a verdict follows from the measurements. The published artifact accurately records its failures.

Four independent edits also passed validation, each starting from the unmodified artifact. The [existing negative controls](https://github.com/Stratum-Research-Group/lattice-gauge-bench/blob/7f56e4b8bc97cd80f5040985c8556a82ba434d45/tests/test_su2_prereg_lock.py#L145-L170) exercise a changed hash, an omitted multiple and a waiver key. Add each row below as a separate regression.

| Single edit accepted at this revision | Invariant to enforce |
|---|---|
| Change only STOP to PASS | Status follows all checks |
| Replace the failed list with one invented name | Failed names exactly match failed checks |
| Mark the 3.509σ upper-limit check true | Pass follows the registered comparison and 3σ limit |
| Change 3.785 to 0.1 without changing value or sigma | Multiple agrees with value divided by sigma within numerical tolerance |

Move the decision logic into a shared function used by the producer, CI and the [Gate 07 reader](https://github.com/Stratum-Research-Group/lattice-gauge-bench/blob/7f56e4b8bc97cd80f5040985c8556a82ba434d45/analysis/su2_gate07_runner.py#L133-L152).

1. Build the expected check names, thresholds and comparison directions from the pinned protocol. Precision checks use upper bounds and clearance checks use lower bounds. Reject missing, duplicate, unexpected or nonfinite inputs.
2. Recompute each check from the stored measurements and uncertainties. Compare the result with the reported multiple and pass flag. Preserve explicit rules for invalid or VOID runs.
3. Derive the failed names and verdict, then require exact agreement with the artifact. Verify the expected gate ID and config digest before accepting it.

**Acceptance test.** The original Gate 06 file validates as a coherent STOP. Changing its verdict, deleting a failed row, flipping a pass flag or altering a threshold must each fail validation independently. A valid STOP must still block launch.

## 2. Enforce the budget separately

**Reproduced with a mock.** [Gate 06](https://github.com/Stratum-Research-Group/lattice-gauge-bench/blob/7f56e4b8bc97cd80f5040985c8556a82ba434d45/analysis/su2_gate06_runner.py#L384-L433) stores the budget decision separately from its scientific status. [Gate 07](https://github.com/Stratum-Research-Group/lattice-gauge-bench/blob/7f56e4b8bc97cd80f5040985c8556a82ba434d45/analysis/su2_gate07_runner.py#L133-L152) reads only the status at startup. With a synthetic PASS and the configured budget stop, execution reached the first 40⁴ run request. The mock intercepted it before any simulation began.

Require a verified scientific PASS and an explicit `PROCEED_TO_GATE07` at `measurements.gate07_beta_2700_budget_projection.decision`. Reject missing or unknown decisions. Keep the reason for stopping visible in the runner output.

| Scientific verdict | Budget | Expected requests |
|---|---|---|
| STOP or VOID | Any | Zero |
| Valid PASS | Declined, missing or unknown | Zero |
| Valid PASS | Proceed | Both volumes, with mocked inputs |

Use a **consistent passing fixture** for the budget regression so the verdict fix cannot mask a missing budget check.

<details>
<summary>Reproduce both observations at 7f56e4b with Python and NumPy</summary>

Run this snippet from the upstream repository root. It writes only temporary copies of the result files. The second probe reuses the synthetic status to exercise the current reader. Run the two regression tests independently after refactoring.

```python
import json, runpy, sys, tempfile
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path("analysis").resolve()))
import su2_gate07_runner as runner

lock = runpy.run_path("tests/test_su2_prereg_lock.py")
digest = Path("configs/su2.json.sha256").read_text().split()[0]
with tempfile.TemporaryDirectory() as tmp:
    runs = Path(tmp) / "runs"
    runs.mkdir()
    for src in Path("runs").glob("su2_gate0[3-6].json"):
        (runs / src.name).write_bytes(src.read_bytes())
    f = runs / "su2_gate06.json"
    doc = json.loads(f.read_text())
    assert doc["status"] == "STOP"
    assert sum(not c["pass"] for c in doc["checks"]) == 2
    doc.update(status="PASS", failed_criteria=[])
    f.write_text(json.dumps(doc))
    lock["validate_su2_gate_artifact"](f, digest)
    print("Validator accepted inconsistent PASS")

    # Separate test of the budget decision at the runner boundary.
    budget = doc["measurements"]["gate07_beta_2700_budget_projection"]
    cfg = json.loads(Path("configs/su2.json").read_text())
    budget["decision"] = cfg["gate06"]["budget_fallback_if_2700_declined"]
    f.write_text(json.dumps(doc))
    with patch.object(runner, "ROOT", runs.parent), patch.object(
        runner, "ensure_run_chunked", side_effect=InterruptedError("mock")
    ) as launch, patch.object(sys, "argv", ["probe"]):
        try:
            runner.main()
        except InterruptedError:
            print("Reached run request", launch.call_args.args[0])
```

Observed output at the reviewed revision

```text
Validator accepted inconsistent PASS
Reached run request 2700_40x40
```

</details>

### Check the output as well as the launch

A second mock run supplied existing Gate 06 box summaries as stand-ins to exercise the Gate 07 writer. The synthetic PASS reached the writer. The validator **rejected** the generated file for missing `git_dirty`. The [writer](https://github.com/Stratum-Research-Group/lattice-gauge-bench/blob/7f56e4b8bc97cd80f5040985c8556a82ba434d45/analysis/su2_gate07_runner.py#L272-L318) also omits `binary_sha256`, which the [validator requires](https://github.com/Stratum-Research-Group/lattice-gauge-bench/blob/7f56e4b8bc97cd80f5040985c8556a82ba434d45/tests/test_su2_prereg_lock.py#L70-L81). No Gate 07 artifact is tracked at this revision. The mock establishes a schema mismatch and carries no physics result.

Use the same provenance helpers as Gate 06 and validate the emitted JSON in CI. A well-formed scientific STOP should pass schema validation while remaining ineligible for further processing.

## Implementation plan and regression tests

Nick, split this into three small changes. Keep the historical Gate 06 JSON intact. You can verify all three changes with committed inputs, synthetic fixtures and mocked launches.

### Change 1. Share one verdict calculation between the runners and CI

Create `analysis/su2_gate_validation.py`. Move the reusable checks out of `tests/test_su2_prereg_lock.py` so a production runner can call them directly. Keep the negative controls in the test file. Use explicit exceptions for malformed data so Python’s optimization flags cannot disable the checks.

1. Extract the [Gate 06 check construction](https://github.com/Stratum-Research-Group/lattice-gauge-bench/blob/7f56e4b8bc97cd80f5040985c8556a82ba434d45/analysis/su2_gate06_runner.py#L249-L359) into a pure function of the verified configuration and ensemble summaries. Carry the comparison direction in each rule. For example, precision uses `<=`, minimum sample count uses `>=`, and plateau flatness has its own limit. Never infer direction from a reported pass flag.
2. Rebuild each row from its inputs. For the 30⁴ scale check, compute `abs(measured - published) / hypot(measured_se, published_se)`. For mass precision, compare the relative error with its configured maximum. Reject nonfinite inputs, nonpositive denominators and duplicate names before indexing rows. Verify the expected set of names and both the copied and effective limits.
3. Compare reported numbers to recomputed values with a documented serialization tolerance, for example `math.isclose(rel_tol=1e-12, abs_tol=1e-15)`. Apply the actual cutoff to the unrounded result with no tolerance added. Require a real boolean for each pass flag. Derive the failed names and status from the recomputed rows. Treat invalid input as a validation error and preserve any separately defined VOID rules.
4. In Gate 07, load each prerequisite once, check its identity and pinned config hash, run the corresponding validator and retain the validated documents for the fit. Remove the later [second read of Gates 05 and 06](https://github.com/Stratum-Research-Group/lattice-gauge-bench/blob/7f56e4b8bc97cd80f5040985c8556a82ba434d45/analysis/su2_gate07_runner.py#L157-L163). Require every prerequisite to pass before evaluating the budget.

**Regression fixture.** At this revision the original Gate 06 file should validate with 68 checks, two failures and STOP. Make a fresh deep copy for each mutation in section 1. Also delete a row, duplicate a row and change a measurement while leaving its check untouched. Each case should raise a validation error. A coherent STOP should return normally from validation and produce zero run requests.

### Change 2. Price the exact work before requesting either box

The stored decision is already `PROCEED_TO_GATE07` at 42.77 hours against a 48-hour cap. Ignoring a declined decision is a latent defect in that record. **The stored estimate also describes a different workload from the runner defaults.** [Gate 06](https://github.com/Stratum-Research-Group/lattice-gauge-bench/blob/7f56e4b8bc97cd80f5040985c8556a82ba434d45/analysis/su2_gate06_runner.py#L360-L388) budgets one burn-in per box. [Gate 07](https://github.com/Stratum-Research-Group/lattice-gauge-bench/blob/7f56e4b8bc97cd80f5040985c8556a82ba434d45/analysis/su2_gate07_runner.py#L55-L94) starts a separate process for each fresh chunk, and [the C executable](https://github.com/Stratum-Research-Group/lattice-gauge-bench/blob/7f56e4b8bc97cd80f5040985c8556a82ba434d45/src/su2/su2_run.c#L110-L124) performs burn-in at each start.

| Fresh run across both boxes | Measurements per box | Stride | Burn-ins per box | Sweeps per box | Projected hours |
|---|---:|---:|---:|---:|---:|
| Stored Gate 06 model | 3,500 | 5 | 1 | 18,300 | 42.77 |
| Same measurements in chunks of 500 | 3,500 | 5 | 7 | 23,100 | 51.29 |
| [Gate 07 defaults](https://github.com/Stratum-Research-Group/lattice-gauge-bench/blob/7f56e4b8bc97cd80f5040985c8556a82ba434d45/analysis/su2_gate07_runner.py#L123-L130) | 5,000 | 4 | 10 | 28,000 | 64.40 |

These estimates use the recorded six-core timings, linear scaling by lattice volume and no cache hits. They exclude process startup and other overhead. Actual elapsed time may differ. Run this from the benchmark root to reproduce the table.

```python
import json
from pathlib import Path

g6 = json.loads(Path("runs/su2_gate06.json").read_text())
box = g6["measurements"]["ensembles"]["2.600_30x36^3"]["a1_0pp"]
volume_ratio = (40**4 + 40 * 48**3) / (30 * 36**3)

def hours(n, stride, chunk, burn=800):
    starts = (n + chunk - 1) // chunk
    sweeps = n * stride + starts * burn
    ms = sweeps * box["median_sweep_ms"] + n * box["median_meas_ms"]
    return volume_ratio * ms / 3_600_000

for plan in [(3500, 5, 3500), (3500, 5, 500), (5000, 4, 500)]:
    print(plan, round(hours(*plan), 2))
```

Build one list of planned chunks and pass that same list to the estimator and launcher. Include box dimensions, seed, stride, burn-in, chunk size and final partial chunk. Credit a cached chunk only after checking its provenance, parameters and content digest. Sum the remaining work per box. If a cached input changes, replan before starting more work.

Require both the stored proceed decision and a fresh estimate within the approved cap. Reject missing, negative or nonfinite estimates and invalid caps. If the requested plan differs from the one approved, record a revised projection and decision before launch. Keep the scientific verdict unchanged when the budget stops a run. Preserve independent-chain burn-in while resolving the cost overrun.

**Regression fixture.** Use a coherent scientific PASS and mock `ensure_run_chunked`. Assert zero requests for a declined decision even at 42.77 hours, zero for a stored proceed with a new 64.40-hour estimate, and two box requests for a matching approved plan at exactly 48 hours. Check that 48.01 hours blocks both boxes. Test a partial last chunk and a cache hit independently.

### Change 3. Validate the writer before publishing a result

1. In `analysis/su2_gate07_runner.py`, follow the [Gate 06 writer](https://github.com/Stratum-Research-Group/lattice-gauge-bench/blob/7f56e4b8bc97cd80f5040985c8556a82ba434d45/analysis/su2_gate06_runner.py#L412-L418). Capture `git_provenance(ROOT)` and `sha256_file(BIN_RUN)` before launching fresh work. Add the provenance fields and `binary_sha256` to the result. For reused chunks, retain the original producer hashes from their manifests. Never attribute cached measurements to a binary merely because it is on disk today.
2. Write a temporary JSON beside the destination, close it, reload it through the same validator with the expected gate ID, then use `os.replace` only on success. Publish coherent PASS and STOP results. Leave the previous file untouched on a validation error. Keep the legacy exceptions limited to the historical artifacts.
3. For future dirty runs, capture a patch or source snapshot alongside the base commit and digest. Use NUL-delimited Git status records and preserve leading status columns, including rename records. Test an unstaged change to `analysis/su2_spectroscopy.py` as the first entry. The missing initial letter in the historical record affects path resolution. It does not change the computed verdict.

**Regression fixture.** Round-trip one passing and one stopped synthetic Gate 07 result. Remove each provenance field in turn and confirm rejection. Prepopulate the destination with a known valid result and verify its bytes survive a failed write. Add these tests to the Python CI job alongside the existing lock tests.

**Ready to rerun when** the original STOP is preserved, every inconsistent edit is rejected, no blocked case reaches the runner, and both valid output states pass the same validator used by CI. Then regenerate Gate 06 from the documented follow-up inputs and publish the row-by-row comparison before scheduling Gate 07.

## 3. Quantify how much the continuum fit depends on its assumptions

The [fit](https://github.com/Stratum-Research-Group/lattice-gauge-bench/blob/7f56e4b8bc97cd80f5040985c8556a82ba434d45/analysis/su2_gate07_runner.py#L160-L198) uses three points and two parameters, leaving one residual degree of freedom. The scale enters both axes, through x = (a√σ)² and y = (am₀)/(a√σ). The ratio already uses a shared jackknife. The final regression holds x fixed and weights only y. It also adds the two-volume spread at 2.509 and 2.600 while using only the larger box’s statistical error at 2.700.

- Preserve the registered fit. At fixed mass, a larger scale raises x and lowers y. Resample paired mass and scale measurements within each ensemble using the same blocks. Recompute both coordinates and both fit windows on every replicate. Separate x error bars would lose that dependence.
- Report the intercept, its uncertainty and the distribution of the difference between the two nested intercepts. Compare that spread with the [current Hausman denominator](https://github.com/Stratum-Research-Group/lattice-gauge-bench/blob/7f56e4b8bc97cd80f5040985c8556a82ba434d45/analysis/su2_gate07_runner.py#L252-L267).
- Explain the different volume treatment at 2.700 and show results under a common rule across all three couplings. Treat the two-point fit as a sensitivity check because it has zero residual degrees of freedom.

**Useful output.** A single table with the registered estimate, paired-resampling estimate and common-volume-rule estimate, including shifts and uncertainties. If a decision changes, identify which assumption drives it before collecting more data.

## 4. Make independent replay inexpensive

- **Pin line endings.** A Windows checkout produced a different config digest. Restoring LF reproduced the pinned SHA-256. Add `configs/su2.json text eol=lf` to `.gitattributes` and check the exact bytes on Windows and Linux. Keep the digest check strict.
- **Publish one replayable ensemble first.** No tracked `.bin` ensembles were present in the reviewed tree. Start with the 2.600, 30⁴ case. Publish chunk hashes, generator revision, build settings, seed, stride, block boundaries, fit window and one command that regenerates the failing comparison. Include a small fixture for CI.
- **Show the theorem assumptions beside the headline.** The [Lean theorem](https://github.com/Stratum-Research-Group/lattice-gauge-bench/blob/7f56e4b8bc97cd80f5040985c8556a82ba434d45/lean/LatticeGauge/InfiniteVolumeLimit.lean#L187-L210) takes uniform cluster control, correlator domination, a distance bound and convergence as hypotheses. Identify where each is discharged for the Wilson model or mark it open. The [effective-mass bounds](https://github.com/Stratum-Research-Group/lattice-gauge-bench/blob/7f56e4b8bc97cd80f5040985c8556a82ba434d45/docs/certificate-and-chain-framing.md) are conditional upper bounds in the torelon channel. A positive lower bound on a continuum mass gap remains a separate question.

The [run guide](https://github.com/Stratum-Research-Group/lattice-gauge-bench/blob/7f56e4b8bc97cd80f5040985c8556a82ba434d45/runs/README.md) and [ignore rules](https://github.com/Stratum-Research-Group/lattice-gauge-bench/blob/7f56e4b8bc97cd80f5040985c8556a82ba434d45/.gitignore) document the choice to keep bulk data outside Git. A versioned external archive can preserve that workflow. For the 2.700 campaign, inventory the `meas_v2_2700_*` files as they finish, including `meas_v2_2700_40x20_c0_n13000_s3.bin` if available. Label which files actually entered each fit. L = 20 is outside the quoted L = 28–48 fit. Verify one download against its checksum and replay it before calling the archive complete.

The [strong-coupling threshold](https://github.com/Stratum-Research-Group/lattice-gauge-bench/blob/7f56e4b8bc97cd80f5040985c8556a82ba434d45/docs/strong-coupling-mass-gap-chain.md#L9-L36) is β < 1/(20 exp(a)) for a > 0. Every such threshold is strictly below 0.05, which is the limit as a approaches zero from above. The theorem assumes uniform KP control. It supplies no proof of the β = 2.700 measurement.

## Review scope

The Gate 02 negative controls, effective-mass column tests and SU(2) preregistration checks passed on the committed source bytes. The two probes above exercised the validator and runner entry point. The fit and theorem observations come from source inspection. This review did not rebuild Lean, run the C/CUDA production simulations or independently reproduce the spectroscopy measurements.
