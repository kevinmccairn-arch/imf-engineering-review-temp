# Deixis improvement plan

[Engineering review and source evidence](README.md) · [Reviewed revision](https://github.com/Stratum-Research-Group/deixis/tree/a5b04a2e9716dfe198e8b422d2c05212082b26b8)

**First milestone:** A researcher can project a small dataset, save the result, reload it and recover the same coordinates, values, support, uncertainty and suppression decisions. A figure exported elsewhere must show the same observations.

All tasks and version numbers below are proposals. The acceptance tests describe expected behavior and have not been run against a patched build.

## Start with one reproducible failure

Build a fixture with three displayed coordinates and one reduced axis. At each coordinate use consecutive integers starting at 1 as the reduced-axis coordinates. Give every observation an independent standard uncertainty of 1. Compute the mean with a minimum support of 3.

| Displayed x | Measurement values | Support | Mean | Expected state |
|---:|---|---:|---:|---|
| 10 | 1, 3 | 2 | 2 | Suppressed |
| 20 | 1 through 15 | 15 | 8 | Drawn |
| 40 | 1 through 100 | 100 | 50.5 | Drawn |

Assert that support across the three populated groups has minimum 2, median 15 and maximum 100. The state totals must be two drawn, one suppressed and zero empty. The visible means must appear at x = 20 and x = 40. The value at x = 10 must never appear as an ordinary drawn point.

Use a second fixture with an explicitly declared grid and one missing coordinate to test empty cells. [Current grouping](https://github.com/Stratum-Research-Group/deixis/blob/a5b04a2e9716dfe198e8b422d2c05212082b26b8/crates/deixis-core/src/project.rs#L152-L185) creates a group only after finding an eligible row. Iterating those groups cannot discover missing coordinates. Define the grid domain before counting empty cells. For irregular data, leave unobserved space unspecified unless the metadata defines an expected grid.

## Priority 0 — Restore the scientific result

### 1. Preserve coordinates and operation settings

- [ ] Retain coordinate tuples when building [projection cells](https://github.com/Stratum-Research-Group/deixis/blob/a5b04a2e9716dfe198e8b422d2c05212082b26b8/crates/deixis-core/src/project.rs#L152-L195). Keep cell identifiers stable and separate from display coordinates.
- [ ] Pass a validated operation description to [scene export](https://github.com/Stratum-Research-Group/deixis/blob/a5b04a2e9716dfe198e8b422d2c05212082b26b8/crates/deixis-core/src/export.rs#L215-L258). Include displayed axes, held values and tolerances, reduced axis, operator, quantile, duplicate policy, support threshold and uncertainty settings.
- [ ] Serialize each cell's value, support, state and optional interval. Preserve the distinction between missing values and numerical zero.
- [ ] Use the computed support summary and derive state totals from actual cell states. Document which cells enter each statistic.
- [ ] Version the table schema. Older projections missing coordinates should produce an explicit compatibility diagnostic when faithful plotting is impossible.

**Acceptance test.** Compare every field before and after serialization. Run the fixture twice with different thresholds and confirm that the manifest records the change even when all visible values stay the same. Repeat with two quantiles on constant-valued data.

### 2. Give every renderer the same input

Create a shared typed view in the core crate. A possible interface is shown below. The type names are illustrative.

```rust
struct MeasurementCell {
    coordinates: Vec<f64>,
    value: Option<f64>,
    support: u64,
    uncertainty: Option<Interval>,
    state: CellState,
}

struct MeasurementView {
    operation: OperationSpec,
    cells: Vec<MeasurementCell>,
    provenance: Provenance,
    summary: CellCounts,
}
```

- [ ] Parse and validate the scene once. Replace positional CSV assumptions in the [PNG renderer](https://github.com/Stratum-Research-Group/deixis/blob/a5b04a2e9716dfe198e8b422d2c05212082b26b8/crates/deixis-render/src/lib.rs#L225-L295) with named fields and declared axis roles.
- [ ] Pass the source scene independently of the output path. Return a clear error for a missing or incompatible table.
- [ ] Use the same view for desktop, PNG, SVG and PDF. Define how each backend indicates suppressed cells and uncertainty.

**Acceptance test.** Render to the scene directory and to a fresh directory. Confirm the same plotted coordinates, support labels and suppression decisions. Test visible marks at known plot locations, since a border and legend alone can pass a nonblank-image check. Test a legitimate all-suppressed scene separately and explain the absence of points on the figure.

### 3. Validate numerical arguments before computing

- [ ] Enforce finite quantiles in the documented range, positive Monte Carlo draw counts and finite ordered interval endpoints within the supported percentile range.
- [ ] Check axis bounds, conflicting roles, duplicates and empty inputs in the core API.
- [ ] Decide how missing uncertainty values affect propagation and surface that policy in the manifest.

**Acceptance test.** Exercise zero draws, NaN, infinity, out-of-range quantiles, reversed intervals and conflicting axes. Expect structured errors without panics or partial success artifacts. Compare valid linear propagation against the independent standard uncertainty of the mean, $1/\\sqrt{n}$, before applying any interval multiplier. Repeat seeded simulations and compare outputs.

## Priority 1 — Make verification specific and repeatable

### 4. Separate verification claims

| Check | Evidence required for a pass |
|---|---|
| Integrity | Recorded file digests agree with the bytes supplied. |
| Structure | Axis roles, operation settings, table schema and state totals agree. |
| Numerical agreement | Independent calculations reproduce values and intervals within declared tolerances. |
| Replay | Original inputs and recorded operations regenerate the scene. |
| Rendering | Plotted values and labels agree with the scene. Compare bytes only under a controlled renderer and font environment. |
| Authorship | A digital signature validates against an identified trusted key. |

- [ ] Report pass, fail or skipped for each check, including the reason for skips. A requested check with missing inputs must not produce an unqualified success.
- [ ] Replace the [shared verification directory](https://github.com/Stratum-Research-Group/deixis/blob/a5b04a2e9716dfe198e8b422d2c05212082b26b8/crates/deixis-cli/src/main.rs#L528-L549) with a unique temporary directory per run. Propagate copy and read failures. Test concurrent verification.
- [ ] Rename `sign` to `checksum` until signatures are implemented. Make `verify-paper` identify referenced figures and reject missing or mismatched artifacts. Test an empty directory, a paper with no supported references and a valid paper containing one changed figure.
- [ ] Make `watch` respond to a second input change. Expand `report` to list operations, exclusions, uncertainty settings and the checks completed.

**Decisive test.** Change the exported median and regenerate the file digests. Integrity should pass while numerical validation fails. This demonstrates exactly what independent recomputation adds.

### 5. Stabilize checkout and continuous integration

Add scoped rules to the Deixis repository's `.gitattributes` and verify the resulting tracked bytes against each fixture manifest.

```gitattributes
fixtures/**/*.csv text eol=lf
fixtures/**/*.json text eol=lf
fixtures/**/*.npy binary
fixtures/**/*.parquet binary
```

- [ ] Add an explicit `cargo test --workspace --locked` step to [CI](https://github.com/Stratum-Research-Group/deixis/blob/a5b04a2e9716dfe198e8b422d2c05212082b26b8/.github/workflows/ci.yml). Keep the NumPy references and rendering gates.
- [ ] Check fixture digests from clean Windows, Linux and macOS checkouts before regenerating any inputs.
- [ ] Run the projection round trip on all three systems. Record toolchain, fonts and renderer versions with failed artifacts.
- [ ] Keep a negative test in which one input byte changes and the loader rejects it.

## Priority 2 — Make the workflow easier to adopt

1. **Guided import.** Suggest columns, dimensions, channels and units. Record which fields the researcher confirmed. Show a validation preview before saving metadata.
2. **Figure inspector.** Display held coordinates, reductions, uncertainty method, seed, counts, excluded observations and verification status beside the plot.
3. **Distribution.** Publish tested desktop builds, a five-minute worked example, command maturity labels and clear licensing terms.
4. **Python integration.** Expose the same validated Rust operations through Python for Jupyter, NumPy, pandas and xarray. Test equivalence to the CLI.
5. **Scientific extensions.** Prioritize weighted statistics, covariance-aware propagation, bootstrap intervals, unit checking, irregular-grid interpolation and comparison views according to real research datasets. Record assumptions and transformations for each.
6. **Scale.** Benchmark peak memory, throughput and replay consistency before adding streaming, parallel reductions or HDF5, NetCDF and Zarr support.

## Proposed release sequence

| Milestone | Exit criterion |
|---|---|
| 0.1.1 | Statistical summaries, suppression, numerical validation and fixture integrity pass regression tests. |
| 0.2 | Versioned projection data survives a full round trip and all rendering backends agree on the test measurements. |
| 0.3 | Independent numerical checks detect a deliberately incorrect but internally consistent scene. Each transformation records its inputs, parameters, software version and outputs. |
| 0.4 | A new user can install, import a dataset and reproduce the reference figure on each supported desktop platform. |
| 0.5–0.6 | Python and CLI results agree, and documented benchmarks establish large-dataset limits. |
| 0.7 | A reviewer can verify figures referenced by a sample paper and identify a changed artifact. |
| 1.0 | Stable schemas, migration tests, independent reference results and documented reproduction guarantees are available. |

## Target publication package

A portable figure directory could contain the following files.

```text
experiment.deixis/
├── dataset.json
├── scene.json
├── operations.json
├── measurements.parquet
├── uncertainty.parquet
├── figure.svg
├── figure.pdf
├── environment.json
├── verification.json
├── citation.bib
└── checksums.sha256
```

Include the original input when redistribution is permitted, or record a stable reference and expected digest. If a reviewer lacks access to the source data, the verification report should state that full replay remains unverified.
