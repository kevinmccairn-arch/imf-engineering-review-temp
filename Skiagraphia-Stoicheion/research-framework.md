# Beyond the paper | A research framework for shape, perception and inverse projection

[Paper review and immediate actions](README.md) · [Original study](https://github.com/Stratum-Research-Group/Skiagraphia-Stoicheion/tree/12e66b1b4fc729324e4fe89d4df128034ed5e209)

**Start after the paper is archived.** Preserve its code, figures, data manifests and scoring rule as a frozen reference. Develop the next phase separately so that tuning a new metric cannot change the historical result. Everything below is a proposed research programme.

## Central question

When two silhouettes look alike to an algorithm, what can we infer about their construction, human recognition or the 3D objects that generated them?

Consider a loop with a narrow gap. Closing the gap may barely change its outline distance, yet create a hole, change a reader’s judgement and alter which objects can project it. Use such controlled differences to separate four questions. Report four outcomes even if a single composite score is eventually useful.

| Research area | Question | Primary outcome | What would challenge the hypothesis? |
|---|---|---|---|
| Computational geometry | Does a metric detect structural changes while tolerating harmless rendering changes? | Paired ranking accuracy on controlled edits | Pixel shifts dominate connectivity changes |
| Comparative typography | Which features persist across fonts and scripts? | Cross-font retrieval on unseen font families, averaged by script | Performance vanishes when font families are held out |
| Visual perception | Which scores predict human similarity choices? | Held-out choice prediction and calibration | A simple ink-density baseline performs equally well |
| Inverse projection | Can observations constrain a generating object or its possible views? | Error on withheld views and ambiguity among valid solutions | Different objects fit observed views yet predict different unseen views |

## Shared experimental design

1. **Build three banks.** Use known 3D generators with labelled cameras, documented glyph renderings and synthetic controls matched on simple features. Keep raw outlines, camera parameters, masks and provenance.
2. **Freeze partitions.** Group related fonts, synthetic variants and objects derived from the same parent. Keep each group within one partition. Reserve unseen scripts for transfer and unseen object families for reconstruction tests.
3. **Create controlled pairs.** Vary stroke width, curvature, junctions, holes, orientation, noise and occlusion separately. Record what was changed and what the task should preserve. A rotated letter may change identity, so rotation invariance must be task-specific.
4. **Fit on development data.** Freeze preprocessing, assignment rules, metric weights, search budgets and success thresholds before opening the confirmation set.
5. **Run positive and negative controls.** Replay the entire selection procedure on null data. Measure recovery when the latent relation is known. Keep an unsuccessful control in the published results.
6. **Report uncertainty and failure cases.** Pair runs by seed. Bootstrap the independent sampling unit for each study. Publish the worst disagreements alongside typical examples.

A prospective 145-script corpus might use 90 development, 25 validation and 30 final scripts, stratified by coverage and structure. The original 145 already informed exploration. A retrospective split can measure sensitivity but cannot restore an untouched confirmation set.

## Workstream 1 — Computational geometry

### Experiment A · What changes the ranking?

Create triplets consisting of a reference, a harmless rendering variant and a structural edit. For example, compare a one-pixel translation with opening a loop at approximately equal changed area. Count how often the variant ranks closer to the reference. Handle exact ties explicitly. Repeat across stroke widths, orientations and resolutions of 64, 128, 256, 512 and 1024 pixels per side.

| Descriptor | Contribution | Failure mode to test |
|---|---|---|
| Symmetric outline Chamfer | Historical baseline for local proximity | Nearby strokes with different connectivity |
| Hausdorff and percentile Hausdorff | Large local departures | A single noisy pixel |
| Intersection over union | Occupied-area overlap | Thin strokes displaced by one pixel |
| Skeleton graph distance | Endpoints, branches, junctions and cycles | Spurious branches caused by rasterisation |
| Persistent homology | Survival of components and loops across scales | Features disappearing under threshold changes |
| Shape Context | Relative placement of contour points | Uneven contour sampling |
| Fourier descriptors | Global boundary shape | Local features lost through truncation |
| Curvature distributions | Bends and straight runs | Different arrangements with similar histograms |
| Zernike moments | Global spatial structure | Loss of identity under excessive invariance |
| Optimal transport | Redistribution of spatial mass | Cost and dependence on mass normalisation |

For planar masks, record connected components β₀, holes β₁ and Euler characteristic χ = β₀ − β₁. Preserve both counts because distinct structures can share χ. Specify foreground and background connectivity. Sweep thresholds and log skeleton pruning parameters.

Start with single descriptors. Then evaluate a candidate composite distance:

```text
D = w₁·Chamfer + w₂·Skeleton + w₃·Topology + w₄·ShapeContext + w₅·Transport
wᵢ ≥ 0,  sum(wᵢ) = 1
```

Estimate scale factors on training data only. Compare equal weights, fitted weights and the strongest individual metric. Remove one component at a time and record the accuracy change, time and memory cost. Retain a composite only when its improvement generalises to held-out groups and justifies its cost.

**Deliverable:** a benchmark of controlled shape changes with paired examples, rank stability by resolution, descriptor ablations and an error gallery.

## Workstream 2 — Comparative typography

### Experiment B · Separate glyph identity from typeface

Render the same glyphs in multiple independently designed typefaces. Use one font as the query and another as the gallery. Include visually similar distractors, match candidate-set sizes and reverse the query direction. Compare within-script identity retrieval with cross-script visual similarity. Maintain separate results for synthetic variants.

- Record script, language where relevant, code point sequence, shaping context, direction, variation axes, font version, licence, renderer and fallback behaviour.
- Distinguish isolated code points, grapheme clusters and contextually shaped forms. Audit missing-glyph boxes and duplicated outlines before fitting.
- Report top-1, top-k, mean reciprocal rank, candidate count and coverage per script. Publish pooled and equal-script averages. Test whether performance survives holding out entire font families.
- Compare against ink area, bounding-box aspect ratio, stroke density and a simple outline baseline. Check whether script classification is driven by font choice.

**Interpretive limit.** Visual similarity can nominate examples for specialist examination. Historical descent requires independent linguistic, chronological and material evidence.

**Deliverable:** a searchable glyph atlas with provenance, nearest neighbours, alternative fonts and examples where geometric and typographic classifications disagree.

## Workstream 3 — Visual perception

### Experiment C · Do people agree with the algorithm?

Present a reference and two candidates. Ask which candidate looks more similar. In a separate task, ask readers who know the script to identify the character. A pair may be visually similar while remaining easy to distinguish.

1. Sample a representative set of trials plus a separately analysed set where algorithms disagree. Randomise left/right order, balance scripts and hide model scores.
2. Record script familiarity and standardise display size, contrast and viewing conditions. Include repeated trials to estimate within-person consistency.
3. Pilot the task, estimate participant and item variability, then plan sample size for a prespecified minimum useful effect. Complete applicable ethics review, consent and data handling arrangements before recruitment.
4. Fit a paired-choice model with participant and item effects. Compare held-out log loss, choice accuracy, agreement and rank correlation against simple baselines. Evaluate new participants and new glyphs separately.
5. Report uncertainty, reader-familiarity interactions and disagreement. Release only appropriately consented, de-identified data or aggregate summaries.

**Deliverable:** a human similarity benchmark and a comparison of metrics for perceptual similarity versus identity recognition.

## Workstream 4 — Inverse projection

### Experiment D · Can a known generator be recovered?

Generate simple cylinders, bent tubes, parametric curves, branched forms, knots and meshes. Render each from known viewpoints. Start with labelled views and a known camera model, then remove view labels, introduce camera uncertainty and add noise or missing silhouettes. Change one source of difficulty at a time.

Fit an object on observed views. Predict reserved views at independently specified cameras before any reassignment. In a separate condition allow set matching to measure how much correspondence search improves apparent performance.

| Measurement | Interpretation |
|---|---|
| Training silhouette residual | Ability to fit observations |
| Unseen-view error | Ability to predict new projections |
| Surface error after alignment | Recovery of known geometry up to declared symmetries |
| Orientation error modulo symmetries | Recovery of view correspondence |
| Diversity of near-optimal solutions | Remaining ambiguity within searched families |
| Runtime and actual evaluations | Cost of achieving the result |

### Experiment E · Does additional complexity buy genuine prediction?

Sweep parameter count, branch count and surface complexity. Compare object families at matched evaluation budgets and report wall time separately. Contrast training residuals with unseen-view errors and matched-null performance. If only training fit improves, document the flexibility advantage.

### Experiment F · Which extra view resolves ambiguity?

Retain distinct solutions within a noise-derived tolerance of the best observed fit. Align them under allowed transformations. Find the camera angle at which their predicted silhouettes disagree most. Acquire that view from the known generator and compare uncertainty reduction with a randomly chosen view. Reserve a separate test set for final evaluation.

Two different shapes can cast the same observed silhouettes. Report equivalent solutions or ambiguity where appropriate. Agreement among a finite set of optimiser runs cannot prove mathematical uniqueness.

**Deliverable:** a synthetic reconstruction benchmark and an interactive viewer showing competing objects, observed shadows and divergent predictions.

## Programme decisions

| Milestone | Evidence needed to advance | If the evidence falls short |
|---|---|---|
| Frozen paper release | Independent replay of headline tables or documented missing artifacts | Label the baseline reconstruction provisional |
| Calibrated benchmark | Prespecified false-positive and recovery targets met on independent synthetic runs | Diagnose scoring, assignment and optimisation separately |
| Geometry and typography | Stable gains over simple baselines on unseen groups | Publish boundary conditions and retain the simpler descriptor |
| Perception | Improved prediction on held-out participants and items | Keep geometric and human similarity claims separate |
| Inverse projection | Useful unseen-view accuracy with ambiguity quantified | Publish families of compatible solutions and views needed to distinguish them |

Agree on practical effect sizes, uncertainty targets and compute limits before each study. Each workstream can yield a useful negative result independently. A failed reconstruction test does not invalidate a typography benchmark.

## First post-paper build

Start with one reproducible demonstration. Create an open loop, a closed loop and a shifted copy. Render them at five resolutions. Compare Chamfer, skeleton connectivity and hole counts. Next, generate two 3D objects whose silhouettes overlap in one view and diverge in another. Show the raw masks, metric scores and withheld views together.

This gives Nick a small integration test spanning geometry and inverse projection, a candidate stimulus for the perception pilot and a template for real glyph comparisons. Expand the corpus only after the demonstration runs from a clean checkout and all expected outcomes are recorded.
