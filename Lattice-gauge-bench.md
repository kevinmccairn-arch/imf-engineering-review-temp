# Lattice Gauge Bench | Engineering review for Nick

[Stratum Research Group · reviewed revision 7f56e4b](https://github.com/Stratum-Research-Group/lattice-gauge-bench/tree/7f56e4b8bc97cd80f5040985c8556a82ba434d45)

**Nick, I’d start by making Gate 07 verify the evidence behind Gate 06 before it requests either lattice.** Two small tests exposed gaps in that handoff. Both can be fixed and tested without spending any simulation time.

The strongest feature here is that you kept the original STOP visible while investigating it. Keep the [exploratory 2.700 run](https://github.com/Stratum-Research-Group/lattice-gauge-bench/blob/7f56e4b8bc97cd80f5040985c8556a82ba434d45/docs/beta2700-exploratory-quarantine.md) separate and give each follow-up its own result file, input manifest and link back to the original decision.

## What the record says

Gates 03–05 report PASS. The [committed Gate 06 result](https://github.com/Stratum-Research-Group/lattice-gauge-bench/blob/7f56e4b8bc97cd80f5040985c8556a82ba434d45/runs/su2_gate06.json) records STOP on two criteria. Its separate CPU budget decision permits proceeding. The scientific STOP currently blocks Gate 07.

| Gate 06 check | Recorded result | Follow-up and decision needed |
|---|---|---|
| Scalar mass precision at β = 2.509, 20 × 26³ | 2.523% relative standard error, above 2.0% | The [extended run](https://github.com/Stratum-Research-Group/lattice-gauge-bench/blob/7f56e4b8bc97cd80f5040985c8556a82ba434d45/RESULTS.md) reports 0.85%. Record the combined inputs and rerun all checks together. The reported mass agreement at 2.97σ is close to the 3σ cutoff. |
| String tension scale at β = 2.600, 30⁴ | 3.509σ from reference, above 3σ | The [correlated analysis](https://github.com/Stratum-Research-Group/lattice-gauge-bench/blob/7f56e4b8bc97cd80f5040985c8556a82ba434d45/RESULTS.md) reports 1.0σ for the combined volumes. Show the original single-volume comparison alongside the combined estimate. The latter answers a different question. |

If the estimator, fit window or target volume changes, version the analysis and explain the change before using it to decide whether to proceed. Keep the original rules and results available for comparison.

## 1. Derive the verdict from the evidence

**Reproduced.** In a temporary copy, changing only `status` to `PASS` and clearing `failed_criteria` left two failed checks in place. The [validator](https://github.com/Stratum-Research-Group/lattice-gauge-bench/blob/7f56e4b8bc97cd80f5040985c8556a82ba434d45/tests/test_su2_prereg_lock.py#L61-L118) accepted the file. It checks field presence and the config digest, but a valid digest alone cannot establish that a verdict follows from the measurements. The published artifact accurately records its failures.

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

## 3. Quantify how much the continuum fit depends on its assumptions

The [fit](https://github.com/Stratum-Research-Group/lattice-gauge-bench/blob/7f56e4b8bc97cd80f5040985c8556a82ba434d45/analysis/su2_gate07_runner.py#L160-L198) uses three points and two parameters, leaving one residual degree of freedom. The scale enters both axes, through x = (a√σ)² and y = (am₀)/(a√σ). The ratio already uses a shared jackknife. The final regression holds x fixed and weights only y. It also adds the two-volume spread at 2.509 and 2.600 while using only the larger box’s statistical error at 2.700.

- Preserve the registered fit. Add a sensitivity analysis that resamples paired mass and scale measurements within each ensemble using the same blocks. Recompute both coordinates and both fit windows on every replicate.
- Report the intercept, its uncertainty and the distribution of the difference between the two nested intercepts. Compare that spread with the [current Hausman denominator](https://github.com/Stratum-Research-Group/lattice-gauge-bench/blob/7f56e4b8bc97cd80f5040985c8556a82ba434d45/analysis/su2_gate07_runner.py#L252-L267).
- Explain the different volume treatment at 2.700 and show results under a common rule across all three couplings. Treat the two-point fit as a sensitivity check because it has zero residual degrees of freedom.

**Useful output.** A single table with the registered estimate, paired-resampling estimate and common-volume-rule estimate, including shifts and uncertainties. If a decision changes, identify which assumption drives it before collecting more data.

## 4. Make independent replay inexpensive

- **Pin line endings.** A Windows checkout produced a different config digest. Restoring LF reproduced the pinned SHA-256. Add `configs/su2.json text eol=lf` to `.gitattributes` and check the exact bytes on Windows and Linux. Keep the digest check strict.
- **Publish one replayable ensemble first.** No tracked `.bin` ensembles were present in the reviewed tree. Start with the 2.600, 30⁴ case. Publish chunk hashes, generator revision, build settings, seed, stride, block boundaries, fit window and one command that regenerates the failing comparison. Include a small fixture for CI.
- **Show the theorem assumptions beside the headline.** The [Lean theorem](https://github.com/Stratum-Research-Group/lattice-gauge-bench/blob/7f56e4b8bc97cd80f5040985c8556a82ba434d45/lean/LatticeGauge/InfiniteVolumeLimit.lean#L187-L210) takes uniform cluster control, correlator domination, a distance bound and convergence as hypotheses. Identify where each is discharged for the Wilson model or mark it open. The [effective-mass bounds](https://github.com/Stratum-Research-Group/lattice-gauge-bench/blob/7f56e4b8bc97cd80f5040985c8556a82ba434d45/docs/certificate-and-chain-framing.md) are conditional upper bounds in the torelon channel. A positive lower bound on a continuum mass gap remains a separate question.

## Review scope

The Gate 02 negative controls, effective-mass column tests and SU(2) preregistration checks passed on the committed source bytes. The two probes above exercised the validator and runner entry point. The fit and theorem observations come from source inspection. This review did not rebuild Lean, run the C/CUDA production simulations or independently reproduce the spectroscopy measurements.
