# Skiagraphia Stoicheion | Review and action plan for Nick

[Reviewed source](https://github.com/Stratum-Research-Group/Skiagraphia-Stoicheion/tree/12e66b1b4fc729324e4fe89d4df128034ed5e209) · [Paper](https://github.com/Stratum-Research-Group/Skiagraphia-Stoicheion/blob/12e66b1b4fc729324e4fe89d4df128034ed5e209/paper.md) · [Claims register](https://github.com/Stratum-Research-Group/Skiagraphia-Stoicheion/blob/12e66b1b4fc729324e4fe89d4df128034ed5e209/claims.md) · [Post-paper research framework](research-framework.md)

**Recommendation — major revision.** Keep the negative calibration result as the paper’s main contribution. The cover-fraction result is an exploratory association. Before spending compute on new metrics, establish exactly which observations were held out and which scoring implementation produced each table.

This is a source and manuscript review of revision `12e66b1`. The numerical results below come from the authors. The arithmetic checks are independent. The production runs and their cited output files were unavailable for replay, so differences in the public scripts are questions to resolve, not proof of errors in the published runs.

## What to keep

- **A falsifiable question.** Can one 3D object produce recognisable glyphs across orientations? The combination of a parameterised object, rasterised projections, symmetric outline Chamfer distance, differential evolution and one-to-one Hungarian assignment makes the search procedure inspectable.
- **The collapse demonstration.** Independent nearest matches reportedly scored 77.3% while using only 11 of 27 positions. Keep this as a regression fixture. One-to-one assignment addresses reuse, though it still permits selection effects.
- **The negative evidence.** The paper discloses the failed random-curve control, the weak corner-count proxy and a withdrawn curvature experiment with unpaired seeds. Preserve the correction history.
- **The corpus and claims register.** The reported 3,783 glyphs across 145 scripts provide a valuable starting point. Link each number to an executable analysis and a versioned result.

## First pass before submission

| Priority | Change | Completion check |
|---|---|---|
| P0 | Reconcile the effect size, permutation count and distance signs | A script regenerates the abstract, README and table values from the same counts |
| P0 | Reconstruct the split and scoring rules for every experiment | A run manifest identifies fitting data, assignment data, test data, tie rule and seed |
| P0 | Release the evidence behind the headline results | A second person can regenerate Table 6.5.1 and the calibration table from archived rows |
| P1 | Separate assignment effects from object fitting | Compare frozen, reassigned and fully refitted controls on identical splits |
| P1 | Estimate uncertainty across scripts and repeated fits | Report script-level effects, clustered intervals and seed sensitivity |
| P1 | Narrow the abstract and conclusions | Label the selected threshold exploratory and state which claims the controls cannot support |

### 1. Correct the numerical reporting

The [README](https://github.com/Stratum-Research-Group/Skiagraphia-Stoicheion/blob/12e66b1b4fc729324e4fe89d4df128034ed5e209/README.md) and paper report the following split.

| Cover group | Glyphs | Match rate | Reported distance advantage |
|---|---:|---:|---:|
| Upper band | 1,309 | 26.1% | 0.069 |
| Remaining glyphs | 2,474 | 18.2% | 0.050 |

- **Absolute and relative effects.** The difference is 7.9 percentage points. Using displayed rates, `(0.261 / 0.182) − 1 = 43.4%`, versus the stated 39%. Recompute from unrounded match credits and denominators. If 39% uses another estimator, name it and give the formula. Explain how ties at the upper-tercile cutoff were handled.
- **Permutation precision.** With 20,000 random relabellings, the usual corrected estimate is `(b + 1) / 20,001`, where b counts results at least as extreme as observed. Even b = 0 gives approximately 0.000050. Recover b, the tail, exchangeability assumptions and seed before replacing the reported p < 0.00001. A different estimator needs documentation. If greater precision matters, predefine a larger run, for example one million draws. More draws cannot correct post-selection.
- **Direction of improvement.** Real distance 0.183 and scrambled distance 0.240 imply **scrambled minus real = +0.057**. The claims register labels positive band gaps in the opposite direction. Verify the row-level subtraction. Label distance and top-1 credit separately. The reported 70.9% of glyphs beating a shuffle is a paired comparison, not identification accuracy.
- **Scope of inference.** The reported correlation is +0.129 and the effect appears in 88 of 145 scripts. Squaring the correlation gives about 0.017 in a simple linear summary. This does not measure the share of recognition explained by geometry. Report the distribution across scripts, including reversals and ties.

Suggested wording for the abstract, pending replay:

> In this exploratory sweep, glyphs in the upper cover-fraction band matched 7.9 percentage points more often than the remaining glyphs. Random objects also scored well above a uniform assignment baseline on random curves. Under these conditions the score cannot reliably distinguish a specific alphabet–object relationship from similarities produced by the fitting and matching procedure.

### 2. Resolve the evaluation contract

The README describes fitting on part of an alphabet. Section 3 describes a second typeface or a deterministic variant as a held-out instance. Section 9 discusses one fold. These test different kinds of generalisation. Publish a split diagram per table.

| Held out | Question answered | What must stay fixed |
|---|---|---|
| Different rendering of a known glyph | Does a known correspondence survive a rendering change? | Object, orientation mapping and preprocessing choices |
| Unseen letter | Can the system predict a new identity? | Object and an independently specified rule for assigning the new orientation |
| Entire script | Does the cover association transfer? | Metric, threshold, model and evaluation protocol |

If new orientations are assigned using test distances, describe the result as set matching. Report it separately from prediction with a frozen mapping. Separate real second fonts from synthetic hand variants. Record missing glyphs, duplicates, fallback fonts, font hashes and code points.

### 3. Reconcile the public scoring code

[Projection and distance](https://github.com/Stratum-Research-Group/Skiagraphia-Stoicheion/blob/12e66b1b4fc729324e4fe89d4df128034ed5e209/temp/bench/bench.py) · [Fitting](https://github.com/Stratum-Research-Group/Skiagraphia-Stoicheion/blob/12e66b1b4fc729324e4fe89d4df128034ed5e209/temp/bench/fit.py) · [Controls](https://github.com/Stratum-Research-Group/Skiagraphia-Stoicheion/blob/12e66b1b4fc729324e4fe89d4df128034ed5e209/temp/bench/pipeline.py#L27-L85) · [Stroke audit](https://github.com/Stratum-Research-Group/Skiagraphia-Stoicheion/blob/12e66b1b4fc729324e4fe89d4df128034ed5e209/temp/bench/audit.py)

Section 3 specifies fractional tie credit. The public pipeline uses equality to the column minimum in controls and an argsort-derived rank in its output rows. A two-way tie can therefore receive full credit in one path and either zero or full credit in another. Identify the production version, quantify tie frequency and replay affected results with one shared implementation.

```python
import numpy as np

def fractional_top1(distances, assigned_index, atol=1e-9):
    d = np.asarray(distances, dtype=float)
    if d.ndim != 1 or not d.size or not np.isfinite(d).all():
        raise ValueError("Expected a finite, nonempty distance vector")
    if not 0 <= assigned_index < d.size:
        raise IndexError(assigned_index)
    tied = np.isclose(d, d.min(), rtol=0, atol=atol)
    return float(tied[assigned_index]) / tied.sum()
```

This is a proposed reference rule. Choose the tolerance from the numerical precision of the distance calculation and record it. Test unique wins, losses, two-way ties, all-equal vectors, near ties and row permutations. For each vector, credit summed over all possible assigned positions must equal one. Test assignment ties separately.

### 4. Diagnose the failed calibration

The paper reports 29.2% for random objects on random curves versus 3.7% uniform chance, about 7.9 times baseline, and 34.7% against Phoenician at the 900-evaluation budget. The 1/27 baseline describes a uniformly selected position with fractional ties. It need not describe the result after assignment and optimisation. The gap alone cannot identify its cause.

Run the following comparisons with the same bank size, orientation count, renderer, splits and seed schedule. Record actual objective evaluations. Pair comparisons by replicate.

| Control | Change one factor | Interpretation |
|---|---|---|
| Uniform mapping | Draw a mapping independently of distances | Verify the scoring baseline |
| Random object, frozen mapping | Learn mapping on training renderings only | Measure transfer without object optimisation |
| Same object, reassigned | Recompute mapping on evaluation distances | Estimate how much test-time selection adds |
| Fully fitted null | Repeat the complete search on matched synthetic banks | Estimate success attributable to the full search procedure |
| Identity shuffle | Break training-to-test correspondence within compatible groups | Test identity information while preserving geometry |
| Alternative object families | Match complexity and search budget | Test sensitivity to the chosen family |
| Known generator | Render a synthetic alphabet with known views and reserve unseen projections | Measure recovery, including equivalent solutions, under controlled noise |

Repeat at common N, including the paper’s N = 22 comparison. Report unused orientations separately. Compare the candidate against the distribution of matched null runs, with uncertainty. Define acceptable false-positive rates and required positive-control recovery before confirmation. If calibration still fails, publish that failure and limit conclusions to the diagnostic result.

### 5. Estimate uncertainty at the right level

- Reproduce the original pooled estimate first. Then report an equal-script estimate and a forest plot of within-script differences. Identify scripts without both cover bands.
- Resample whole scripts for the main cluster bootstrap. Preserve shared assignments within each script. Where fonts or related families are shared, add sensitivity analyses that hold those groups out together.
- Use restricted permutations only where observations are exchangeable. If the null changes inputs used for fitting, rerun fitting and assignment inside each replicate.
- Model continuous cover before thresholding. For binary wins, a starting model is `logit P(win) = intercept + cover + complexity + ink density + script random intercept`. Check script-specific slopes. For fractional credits, use a suitable fractional-response model or clustered mean differences.
- Repeat fits with paired seeds and disjoint folds. Report between-seed variability separately from between-script variability. The threshold was chosen after viewing the panels. Reserve genuinely unseen data for confirmation.

## Reproducibility release

The README and paper describe a paper-only release, yet the reviewed tree contains Python under [temp/bench](https://github.com/Stratum-Research-Group/Skiagraphia-Stoicheion/tree/12e66b1b4fc729324e4fe89d4df128034ed5e209/temp/bench) and [data](https://github.com/Stratum-Research-Group/Skiagraphia-Stoicheion/tree/12e66b1b4fc729324e4fe89d4df128034ed5e209/data). Mark each script as archival, illustrative or used in production. The claims register points to missing outputs including `runs/metric_boundary/summary.json`, `runs/paper_tests/state.json` and `runs/val01/state.json`. Publish those artifacts with checksums, subject to redistribution rights.

Suggested layout for the upstream project:

```text
src/skiagraphia/
  geometry/       objects, projection and rasterisation
  metrics/        distances and shared scoring
  assignment/     mappings and tie policy
  optimisation/   search budgets and seeds
  validation/     controls and data splits
  statistics/     intervals and table generation
experiments/      baseline, calibration, ablation and replication configs
data/             provenance, checksums and a small redistributable sample
results/          manifests and compact summaries
tests/            unit, integration and regression fixtures
paper/            manuscript, figures and generated claims register
.github/workflows/tests.yml
pyproject.toml
uv.lock
```

Replace hardcoded 27-position assumptions with validated dimensions and working-directory-relative paths with configured paths. Pin dependencies and record the renderer version. Keep large banks and run archives in versioned releases. Include a citation file, licence inventory, change log and contribution guide. A container is useful if font rendering varies across machines.

Each result row should identify run, script, glyph, font, split, seed, object, orientation, assignment source, cover, distance, shuffled distance, tie count and credit. Each run should identify the commit, data hashes, parameters, budget, environment and output checksums.

Proposed command interface, currently unimplemented:

```sh
uv sync --frozen
uv run skiagraphia validate-data
uv run skiagraphia reproduce --experiment baseline
uv run skiagraphia calibrate --seeds 100
uv run skiagraphia generate-report
```

Run a small known-answer fixture in CI. Require a clean checkout to reproduce its expected scores and fail if a generated claim differs from its source table. Archive the expensive full run separately.

## Planning estimate and review scorecard

The original qualitative assessment was **7/10 overall**. Originality, transparency, corpus breadth and research potential scored 9/10 each, documentation 8, methodology 7, statistical robustness and software architecture 5 each, reproducibility 4. These are reviewer judgements, not measured benchmarks.

| Work | Indicative effort for one researcher-developer |
|---|---:|
| Correct reporting and document the protocol | 2–4 days |
| Package evidence, code and replay tests | 1–2 weeks |
| Establish calibration and positive controls | 2–3 weeks |
| Validate uncertainty and repeat fits | 1–2 weeks |
| Prepare a versioned paper release | 1–2 weeks |
| Post-paper metric expansion | 3–5 weeks |
| Independent evaluation | 2–4 weeks |

Allow roughly 10–18 weeks for the combined programme, conditional on access to the production pipeline, data and compute. Human studies require separate planning. The paper can report a failed calibration. New metrics should proceed in the [post-paper research framework](research-framework.md) after the original baseline is archived.
