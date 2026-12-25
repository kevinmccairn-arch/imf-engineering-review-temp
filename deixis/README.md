# Deixis engineering review

[Source at a5b04a2](https://github.com/Stratum-Research-Group/deixis/tree/a5b04a2e9716dfe198e8b422d2c05212082b26b8) · [Improvement plan and acceptance tests](improvements.md)

**Overall assessment — 7/10.** Deixis has a strong scientific premise and a sound separation of responsibilities. Continue development, but hold off on publication-ready claims until a projected figure can survive export, reload and independent recomputation with its scientific meaning intact.

The most consequential finding is a mismatch between the projection writer and the PNG reader. The writer saves three columns. The reader requires at least twelve. A figure can therefore retain its axes and legend while losing every projected measurement.

**Scope and limits.** This review covers the Rust source, CLI, rendering pipeline, fixtures, documentation, numerical reference scripts and CI configuration at the linked revision. The Windows fixture checksum discrepancy was reproduced locally. The other findings follow from source inspection. Cargo was unavailable, so the Rust suite, desktop application and rendered output were not independently exercised.

## What makes Deixis worth developing

Consider a measurement $f(x,y,z,t,\\beta)$. A useful figure might show $x$ and $y$, hold $z=2.5$ and $t=10$, and average over $\\beta$. A reader also needs to know how many samples contributed to each value and which values fell below the support threshold. Two heatmaps can look identical while answering different scientific questions.

Deixis makes those distinctions part of the [figure's stated purpose](https://github.com/Stratum-Research-Group/deixis/blob/a5b04a2e9716dfe198e8b422d2c05212082b26b8/README.md#1-overview--motivation). Its best opportunity is to give a reviewer enough information to explain and regenerate an individual figure.

| Strength | Why it matters |
|---|---|
| Explicit axis roles and measurement channels | Researchers can distinguish a fixed coordinate, a displayed dimension and a reduction. |
| [Rust workspace](https://github.com/Stratum-Research-Group/deixis/blob/a5b04a2e9716dfe198e8b422d2c05212082b26b8/Cargo.toml) | Separate core, rendering, desktop, CLI and validation crates make it practical to reuse the mathematics in other workflows. |
| [Python and NumPy references](https://github.com/Stratum-Research-Group/deixis/blob/a5b04a2e9716dfe198e8b422d2c05212082b26b8/tools/oracle/run_all.py) | Independent implementations can catch errors that tests using the same Rust routines would repeat. |
| [Projection model](https://github.com/Stratum-Research-Group/deixis/blob/a5b04a2e9716dfe198e8b422d2c05212082b26b8/crates/deixis-core/src/project.rs#L31-L86) | Support, sample states, intervals and seeded sampling are already represented in the computation. |
| [Scene manifest](https://github.com/Stratum-Research-Group/deixis/blob/a5b04a2e9716dfe198e8b422d2c05212082b26b8/crates/deixis-core/src/scene.rs) | A machine-readable record gives downstream tools a basis for checking integrity and replaying operations. |

## Findings in priority order

### 1. The PNG path discards projection rows

[Projection export](https://github.com/Stratum-Research-Group/deixis/blob/a5b04a2e9716dfe198e8b422d2c05212082b26b8/crates/deixis-core/src/export.rs#L224-L258) writes `cell,value,count`. The [PNG reader](https://github.com/Stratum-Research-Group/deixis/blob/a5b04a2e9716dfe198e8b422d2c05212082b26b8/crates/deixis-render/src/lib.rs#L225-L306) keeps only rows with at least 12 fields. It then infers the horizontal coordinate from the first varying axis and reads the value by position. The projection table also replaces physical coordinates with an ordinal cell index.

There is a second path issue. The [CLI](https://github.com/Stratum-Research-Group/deixis/blob/a5b04a2e9716dfe198e8b422d2c05212082b26b8/crates/deixis-cli/src/main.rs#L436-L465) passes the PNG destination to [export_png](https://github.com/Stratum-Research-Group/deixis/blob/a5b04a2e9716dfe198e8b422d2c05212082b26b8/crates/deixis-render/src/lib.rs#L315-L319), which looks for scene inputs beside that destination. A separate output directory can change which inputs the renderer sees. Test both same-directory and separate-directory exports.

### 2. A valid scene hash can accompany incorrect statistics

The [scene writer](https://github.com/Stratum-Research-Group/deixis/blob/a5b04a2e9716dfe198e8b422d2c05212082b26b8/crates/deixis-core/src/export.rs#L224-L249) assigns `min_c` to both minimum and median. With support counts of 2, 15 and 100, the exported median would be 2. The correct median is 15. The writer then hashes the resulting scene. A successful integrity check cannot detect that statistical error.

The [projection engine](https://github.com/Stratum-Research-Group/deixis/blob/a5b04a2e9716dfe198e8b422d2c05212082b26b8/crates/deixis-core/src/project.rs#L185-L240) also distinguishes suppressed cells and calculates uncertainty intervals. The writer counts every cell as drawn, sets empty and suppressed totals to zero, and omits the intervals. The [CLI supplies](https://github.com/Stratum-Research-Group/deixis/blob/a5b04a2e9716dfe198e8b422d2c05212082b26b8/crates/deixis-cli/src/main.rs#L388-L422) a quantile, uncertainty method, seed, draw count, interval and support threshold that the exported reduction description does not fully preserve. Two analyses with different assumptions can become difficult to distinguish.

### 3. Several command names imply more than the code establishes

| [Command implementation](https://github.com/Stratum-Research-Group/deixis/blob/a5b04a2e9716dfe198e8b422d2c05212082b26b8/crates/deixis-cli/src/main.rs#L917-L990) | Observed behavior | Recommended change |
|---|---|---|
| `verify-paper` | Counts entries ending in `.tex`. An empty readable directory returns success. | Check referenced figures and manifests, and report when nothing was verified. |
| `sign` | Prints the SHA-256 digest of file bytes. | Call it `checksum` until authenticated signatures are supported. |
| `watch` | Ingests once and exits. | Implement monitoring or document the one-shot behavior. |
| `report` | Writes a heading and BibTeX to HTML. | Include operations, uncertainty, support and the checks actually performed. |

### 4. Invalid numerical settings can reach indexing operations

[Quantile evaluation](https://github.com/Stratum-Research-Group/deixis/blob/a5b04a2e9716dfe198e8b422d2c05212082b26b8/crates/deixis-core/src/project.rs#L90-L120) checks that a parameter exists but does not enforce the stated open interval before indexing. [Monte Carlo evaluation](https://github.com/Stratum-Research-Group/deixis/blob/a5b04a2e9716dfe198e8b422d2c05212082b26b8/crates/deixis-core/src/project.rs#L219-L232) can pass an empty vector to the percentile routine when draws are zero. Validate these inputs at the core API boundary so desktop and CLI callers receive the same diagnostic.

### 5. The reference fixture fails its checksum on a Windows checkout

The [loader](https://github.com/Stratum-Research-Group/deixis/blob/a5b04a2e9716dfe198e8b422d2c05212082b26b8/crates/deixis-core/src/dataset/load.rs#L135-L160) checks raw bytes against [dataset.json](https://github.com/Stratum-Research-Group/deixis/blob/a5b04a2e9716dfe198e8b422d2c05212082b26b8/fixtures/a/dataset.json). Git reported LF in the index and CRLF in the working copy. Restoring LF in memory reproduced the expected digest.

| Representation | SHA-256 prefix |
|---|---|
| Declared in metadata | `e2605cd58684` |
| Windows working copy | `5901ecf0f051` |
| Working copy converted back to LF in memory | `e2605cd58684` |

Pin line endings for tracked fixtures. Preserve exact-byte verification for researchers' own datasets.

## Engineering scorecard

These are qualitative judgments about this revision. They are independent ratings, with no weighted formula for the overall score.

| Area | Out of 10 | Assessment |
|---|---:|---|
| Scientific concept | 9.5 | Clear research need |
| Architecture | 8.5 | Reusable separation of responsibilities |
| Mathematical design | 8 | Useful operators and uncertainty model, with edge cases remaining |
| Provenance implementation | 6 | Projection details lost on export |
| Rendering | 5.5 | Incompatible table formats |
| Testing strategy | 8 | Strong reference approach, missing end-to-end coverage |
| Documentation | 8 | Comprehensive, with command maturity unclear |
| Accessibility and adoption | 5.5 | Installation and metadata setup impose friction |
| Production readiness | 5 | Scientific correctness needs further validation |
| Long-term potential | 9 | A reproducible figure package would serve authors and reviewers |

## Adoption and research direction

Keep the metadata requirement and help users meet it. A guided importer could suggest axes, units and channels, distinguish inferred fields from researcher-confirmed ones, then generate and validate the metadata. A persistent figure panel should expose fixed coordinates, reductions, support, uncertainty and verification status.

Lead the README with a real figure, a short reproduction command and the resulting manifest. Label experimental commands clearly. The [workspace](https://github.com/Stratum-Research-Group/deixis/blob/a5b04a2e9716dfe198e8b422d2c05212082b26b8/Cargo.toml#L11-L14) declares `UNLICENSED` and the reviewed tree has no project-level licence file. Stratum Research Group should clarify reuse and distribution terms before encouraging external integration.

The strongest long-term deliverable is a portable figure package that lets a reviewer trace a plotted value back to its samples. The [improvement plan](improvements.md) translates that goal into implementation steps and testable release criteria.
