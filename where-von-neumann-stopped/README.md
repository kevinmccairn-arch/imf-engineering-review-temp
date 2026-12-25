# Where Von Neumann Stopped — engineering and research review

[Reviewed source at f456c42](https://github.com/Stratum-Research-Group/where-von-neumann-stopped/tree/f456c428f229c00f4e993c365936d70a950e2fd3/) · [Improvement plan](improvements.md) · [Reproduction script](review_full_child.py)

**Fix the construction test before increasing the size of the constructor.** At the reviewed revision, `FULL-CHILD` reports 6,329 cells and six verified organs even when the simulation cannot advance. A smaller programmable structure that passes an independent replay would give stronger evidence of autonomous construction.

The project has three substantial research contributions worth developing separately. The ant experiments examine how reading affects stored information. The VN29 work reconstructs signalling and construction mechanisms at cell level. The highway experiments provide a large dataset for studying when ordered motion emerges. The construction finding concerns a specific verification path. It leaves the separately tested local rules and ant results intact.

## 1. Assessment

These scores express engineering judgement about the reviewed snapshot. They are neither peer-review scores nor estimates of completion.

| Area | Score | Basis |
|---|---:|---|
| Research originality | 9/10 | Connects memory, computation and physical construction |
| Mathematical reasoning | 8/10 | Strong local invariants and finite checks, with some broader claims needing tighter hypotheses |
| Experimental depth | 9/10 | Large censuses, timing studies and documented failures |
| Verification methodology | 7/10 | Excellent checker design with uneven adoption |
| Software architecture | 5/10 | Cross-directory imports make changes difficult to contain |
| Reproducibility | 6/10 | Useful evidence and scripts alongside broken integration paths |
| Documentation | 7/10 | Detailed accounts with inconsistent revision and configuration information |
| Autonomous self-reproduction | 3/10 | Components demonstrated, full causal chain still open |
| Publication readiness | 6/10 | Strong individual results need clearer boundaries and reproducible bundles |

## 2. A passing construction test with no simulation

[The constructor](https://github.com/Stratum-Research-Group/where-von-neumann-stopped/blob/f456c428f229c00f4e993c365936d70a950e2fd3/tests/vn29-constructor/153-crossover/tiled_constructor.py#L41-L80) advances the grid for 900 ticks. Python then iterates through a prescribed region, assigns the same oriented transmission state to each location and increments counters under six labels.

```python
for _ in range(count):
    r, c = coords[idx]
    ag.set(r, c, vn29.T(0, vn29.DIR_RIGHT, 0))
    organ_written[organ] += 1
    idx += 1
```

[The child test](https://github.com/Stratum-Research-Group/where-von-neumann-stopped/blob/f456c428f229c00f4e993c365936d70a950e2fd3/tests/vn29-constructor/153-crossover/full_child_gate.py) compares the changed-cell total with 6,329 and the counters with the same inventory used to generate them. The inventory allocates 1,528 positions to five named components and 4,801 to repeated tiles. A counter can agree perfectly while the grid lacks the corresponding circuit.

| Observation from local execution | Result |
|---|---:|
| Occupied cells in the designated child region at tick zero | 60 |
| Occupied cells there after 900 ordinary steps, before host writes | 60 |
| New or changed occupied positions at that endpoint | 0 |
| Occupied positions after host writes | 6,329 |
| Distinct resulting states in that region | 1 (`T000`) |
| `FULL-CHILD` with `step()` replaced in memory by a no-op | **PASS** |
| Inventory categories reported as verified in that control | **6/6** |

The endpoint comparison does not rule out transient activity. The decisive observation is that the same success verdict survives removal of all simulated evolution. Also, “newly written” includes replacements of existing states. It cannot be interpreted as 6,329 previously blank positions.

The [tiling control](https://github.com/Stratum-Research-Group/where-von-neumann-stopped/blob/f456c428f229c00f4e993c365936d70a950e2fd3/tests/vn29-constructor/153-crossover/tiling_6329_gate.py) has a related problem. Setting `sever_tile_wire` makes the Python loop skip the repeated tiles. A physical cut should change the initial geometry and let the same transition engine determine the outcome. The project's [scope notes](https://github.com/Stratum-Research-Group/where-von-neumann-stopped/blob/f456c428f229c00f4e993c365936d70a950e2fd3/docs/scope-gaps.md) acknowledge gaps in self-reproduction. The test names, output and paper should state the same limitations.

### Reproduce the finding

From this directory, use a fresh checkout and Python 3 with assertions enabled. The script executes code from the specified source checkout. Its patch lasts only for the control inside that process.

```sh
git clone https://github.com/Stratum-Research-Group/where-von-neumann-stopped.git wvn-source
git -C wvn-source checkout --detach f456c428f229c00f4e993c365936d70a950e2fd3
python -B review_full_child.py wvn-source
```

The last line on this revision is `FALSE POSITIVE: gate accepted disabled simulation`. This diagnostic prints its verdict. Its process exit status alone is unsuitable for CI. A repaired gate must also succeed in an intact, independently validated positive run. A crash or unconditional rejection would be insufficient.

## 3. All 13 branches

Counts refer to the original review snapshot. “Ancestor” means the branch tip was reachable from `main`. Later edits or reversions may have changed its contents.

| Branch | Tip | Relationship and recommendation |
|---|---|---|
| `main` | `f456c42` | Canonical revision reviewed |
| `exp/body-five-organ` | `1b395de` | Ancestor. Preserve the experimental milestone |
| `exp/body-two-organ` | `09dacc0` | Ancestor. Preserve the smaller baseline |
| `frame-growth-gate` | `d4fb1d1` | One divergent commit with an equivalent patch on main according to `git cherry` |
| `paper/fig47-corrections` | `9961925` | Ancestor. Archive after checking generated figures |
| `paper/figs-constructor-event-traces` | `c0c74f3` | Ancestor. Retain trace provenance |
| `paper/figs-controller-parts` | `005e513` | Ancestor. Retain figure sources |
| `step3-slot-from-band` | `3809263` | Ancestor. Preserve the band-to-slot interface |
| `step3-stagger` | `67d4c48` | Ancestor. Preserve timing results |
| `step3-three-east` | `8c349e3` | Ancestor. Preserve equal-delay routing results |
| `step3-three-slots` | `aa3e64c` | Ancestor. Preserve measured skew |
| `vn29-lean-guarded` | `e28c374` | Ancestor. Expand formal verification |
| `vn29-step3-opcode` | `c3cc374` | Six unique commits. Port selected standalone checks |

### Opcode work worth retaining

All four standalone scripts passed locally on the [opcode branch snapshot](https://github.com/Stratum-Research-Group/where-von-neumann-stopped/tree/c3cc374084b82b0e1ebbec0295a4ce37f508a0a9/tests/vn29-constructor/153-crossover). Its handover records the following timing results for the tested geometry.

| Experiment | Result and engineering significance |
|---|---|
| Coincidence | PASS. Three asserted inputs produce an output at tick 6 |
| Inhibition | PASS. Kill launches at ticks 0–3 inhibit, while tick 4 is too late |
| Train merge | PASS. Simultaneous pulses collapse at the merge. A one-tick offset preserves the tested trains |
| Slot | PASS. Only A=1, B=0 and strobe=1 select the output, at tick 10 |

Keep these as component regressions. Compare their ports and timing with [the newer slot fed from a band](https://github.com/Stratum-Research-Group/where-von-neumann-stopped/blob/f456c428f229c00f4e993c365936d70a950e2fd3/tests/vn29-constructor/153-crossover/step3_slot_from_band_gate.py) before porting. Its inputs differ from the standalone fixture. A timing result for one layout needs remeasurement after rerouting.

The [Lean work](https://github.com/Stratum-Research-Group/where-von-neumann-stopped/tree/f456c428f229c00f4e993c365936d70a950e2fd3/tests/vn29-constructor/154-lean-guarded-sim) is the most promising foundation for long-term verification. The project reports cross-checking Python and Lean across all 20,511,149 neighbourhoods. Agreement is valuable for detecting implementation drift. Historical fidelity to the printed rule and correctness of a composite machine remain separate questions.

## 4. Strengths worth protecting

### The central question

“Does reading a cell have to change it?” connects information storage, destructive reads, restoration, reversible computation and self-reference. The comparison works best when the paper distinguishes the physical cell being visited from the logical information represented by an entire region.

### The claim checker

I ran [the checker](https://github.com/Stratum-Research-Group/where-von-neumann-stopped/tree/f456c428f229c00f4e993c365936d70a950e2fd3/checker) with `python checker/chk.py selftest` and `python checker/chk.py gate` from the complete checkout. The self-test rejected a false assertion, an ineffective control and an incomplete sweep.

| Claim | Declared | Earned by checker | Checks passed |
|---|---|---|---:|
| E₀ closure | Proved | Proved | 4/4 |
| Chapter 9 chaining rule | Proved | Proved | 12/12 |
| Offset provenance | Measured | Measured | 2/2 |
| Counter period law | Measured | Measured | 10/10 |
| VN29 table | Measured | Proved | 5/5 |
| **Total** | | | **33/33** |

The table result covers [domain completeness and nine printed growth rows](https://github.com/Stratum-Research-Group/where-von-neumann-stopped/blob/f456c428f229c00f4e993c365936d70a950e2fd3/checker/claims/c4_table.py). The offset check derives one gate's geometry directly and distinguishes that evidence from supplied offsets. This precision about what a check establishes should become standard across the project.

### Negative results and the latest reader

[The routed reader](https://github.com/Stratum-Research-Group/where-von-neumann-stopped/blob/f456c428f229c00f4e993c365936d70a950e2fd3/tests/vn29-constructor/153-crossover/slot_bit_lines.py) documents why the searched free-cell paths cannot carry a second bit out of the existing layout. A second reader with permuted rails supplies another line. [BIT-LINES](https://github.com/Stratum-Research-Group/where-von-neumann-stopped/blob/f456c428f229c00f4e993c365936d70a950e2fd3/tests/vn29-constructor/153-crossover/bit_lines_gate.py) passed all five checks locally, including the severed route and identity-rail controls. Preserving the failed layout explains why the extra reader exists.

### Dataset

The project reports 100 million sampled binary 6×6 boards, all 33,554,432 binary 5×5 boards, and 43,046,721 three-colour 4×4 boards per specified rule. It also reports multi-colour censuses, corridor measurements and infinite-cloud experiments. The [packed dataset](https://github.com/Stratum-Research-Group/where-von-neumann-stopped/tree/f456c428f229c00f4e993c365936d70a950e2fd3/data/k6_100M_compressed) merits a standalone release with a sampling protocol and an analysis example. I did not regenerate those data.

## 5. Scientific and engineering risks

**Read-once claims.** A single two-colour visit flips the visited cell. A failure to restore a particular tape is a stronger statement. Excluding every possible logical encoding would additionally require hypotheses about auxiliary cells, repeat visits, redundant encodings, output and reset. State the resource model explicitly. Likewise, distinguish the cost of the investigated exponential tree from a lower bound over every permitted architecture.

**Evidence categories.** A truth table establishes component behaviour for tested inputs. A timing sweep covers a defined window. Host-assisted execution demonstrates a prescribed sequence. Autonomous execution requires causal evolution under the rule. Structural identity requires coordinate and state comparison. Functional identity requires independent operation, and recursive reproduction requires the offspring to complete the cycle again.

**Integration failures.** I reproduced `AttributeError` in [tiling](https://github.com/Stratum-Research-Group/where-von-neumann-stopped/blob/f456c428f229c00f4e993c365936d70a950e2fd3/tests/vn29-constructor/36-tiling-gate/tiling_gate.py#L73), [assembly](https://github.com/Stratum-Research-Group/where-von-neumann-stopped/blob/f456c428f229c00f4e993c365936d70a950e2fd3/tests/vn29-constructor/72-assembly/assembly.py#L38) and [tape-to-body](https://github.com/Stratum-Research-Group/where-von-neumann-stopped/blob/f456c428f229c00f4e993c365936d70a950e2fd3/tests/vn29-constructor/75-e2e-tape-to-body/e2e_tape_to_body.py#L40). Each calls the removed `build_initial_grid()`. The [workflow](https://github.com/Stratum-Research-Group/where-von-neumann-stopped/blob/f456c428f229c00f4e993c365936d70a950e2fd3/.github/workflows/fast-gates.yml) allows all three to fail and excludes full reproduction. Confirm what each caller expected before adopting `build_single_grid()`.

**Documentation drift.** The README lists 119 pages while a later PDF rebuild message reports 137. The workflow still calls itself an uncommitted draft. At least one historical handover hash did not resolve in the clone. Several constructor sizes refer to different configurations. Give each configuration an inventory and generate the publication summary from a pinned build.

**Maintenance.** Over 150 numbered constructor directories preserve the experimental sequence, but custom import paths make dependencies fragile. Keep the historical record while extracting a stable simulation interface.

## 6. Review boundaries

I compared all branch histories, read selected source files and the canonical paper text, and ran the checker, its self-test, four opcode experiments, BIT-LINES, three integration paths and the construction control. I did not rebuild Lean, repeat the 100-million-draw experiment, inspect every script or verify the complete manuscript independently. Results above apply to the pinned revisions.

[Continue to the improvement plan, acceptance tests and publication roadmap](improvements.md).
