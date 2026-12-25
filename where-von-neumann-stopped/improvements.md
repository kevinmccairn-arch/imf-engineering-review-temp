# WVN improvement plan

[Review and supporting evidence](README.md) · [Reproduce the construction finding](README.md#reproduce-the-finding)

The next milestone should be a small, programmable construction that an independent simulator can reproduce from the initial grid alone. Keep large-scale experiments available while establishing that baseline. These are proposed changes to WVN, not completed fixes.

## 1. Work queue

| Priority | Change | Acceptance criterion |
|---|---|---|
| P0 | Reclassify FULL-CHILD and TILING-6329 | Host population tests are labelled as fixtures. Disabling evolution fails every autonomous construction claim |
| P0 | Close external mutation paths | After initialisation, public setters, mutable aliases, callbacks and injected stimuli cannot alter an autonomous run |
| P0 | Restore the three broken integration tests | Each reaches its intended assertion, passes its positive case and rejects a relevant mutant. Remove per-step failure exemptions |
| P0 | Audit every construction PASS | Each has a named target, evidence class, declared host actions, trace and negative control |
| P1 | Expand the claim checker | Every headline result has a versioned claim, domain, evidence and reproducible command. An overclaim fails the publication job |
| P1 | Preserve four opcode tests | Port fixtures individually, compare timing before and after porting and retain the original branch reference |
| P1 | Construct a small asymmetric pattern | Two distinct tapes produce their predicted patterns from otherwise identical initial conditions |
| P1 | Replay independently | A second implementation regenerates the same trajectory from the initial state and rule |
| P2 | Stabilise the simulator library | New experiments import versioned modules without editing `sys.path` |
| P2 | Extend Lean coverage | CI builds the pinned toolchain and identifies exactly which properties were proved or exhaustively compared |
| P2 | Reconcile documentation, branches and licensing | A release manifest identifies each configuration, source revision, artefact, licence and reproduction command |
| P3 | Prepare focused papers and dataset release | Each contribution has its own evidence bundle and limitations |
| P3 | Investigate automated synthesis | Compare generated designs with a hand-routed baseline under identical timing and correctness tests |

## 2. First experiment to build

Start with a reader, controller, construction arm and short physical tape. Choose an asymmetric target of roughly 20 cells containing several orientations and state types. Publish two expected coordinate-to-state maps before executing the experiment. Specify the target origin, permitted translation, completion event, settling interval and maximum ticks. Use a blank target region so new cells and overwritten cells cannot be confused.

| Run | Intervention | Required observation |
|---|---|---|
| A | Valid tape A | Exact target A at the declared observation time |
| B | Change one instruction on the physical tape | Exact target B, including the predicted local difference |
| C | Disable evolution | No successful construction verdict |
| D | Cut a specified route in the initial grid | Predicted signal disappears and the dependent target fails |
| E | Preserve the count but rotate one target cell in a test fixture | Comparator reports the coordinate and expected and observed states |
| F | Replay A and B with a separate engine | Matching states at each tick for this small case |

Use the same simulation path for intact and cut runs. Verify the cut actually blocks the signal. The routed reader already documents a case where one missing cell can relay a signal through growth. Measure the downstream probe before interpreting the control.

Compare missing, extra, changed, removed and unchanged positions separately. Include an explicit guard region for debris. For a dynamic target, define the accepted phase or orbit in advance. Derive organ identity from topology, state and port behaviour independently of the builder's inventory.

## 3. Autonomous execution and replay

1. Serialise the initial grid, physical tape, clock state, boundary conditions and rule version. Record every external input permitted by the experiment.
2. Give the transition engine sole ownership of the evolving state. Expose read-only snapshots. A public setter lock by itself leaves mutable dictionaries and retained aliases as possible write paths.
3. In autonomous mode, reject all post-initialisation host inputs. Keep externally clocked demonstrations in a separately labelled class.
4. Record sorted state changes, tick numbers and checkpoint digests. Define ordering and the treatment of quiescent cells so two implementations can compare results.
5. Have a second implementation compute successors directly from the initial state. Loading the first engine's deltas would only replay its assertions.
6. On mismatch, report the first divergent tick, coordinate, previous neighbourhood and both successor states.

A useful run certificate includes the source commit, rule version, engine version, initial state digest, tape digest, boundary policy, tick limit, completion predicate, external mutation count, expected and observed target digests, mismatch counts, control outcomes, functional checks and independent replay result. Archive the actual initial state and target with the certificate so a reviewer can rerun it.

### Two additional regressions

**Reader timing.** [The current level function](https://github.com/Stratum-Research-Group/where-von-neumann-stopped/blob/f456c428f229c00f4e993c365936d70a950e2fd3/tests/vn29-constructor/153-crossover/slot_bit_lines.py#L106-L108) counts excited samples. A sequence of 101 isolated excursions can pass a threshold of more than 100 samples. If the consumer requires a sustained level, test consecutive run length, onset, dropouts and the exact strobe window. Add a fragmented pulse train with the same population as the positive fixture and require rejection. If integrated occupancy is the intended quantity, rename the metric and document the receiver's tolerance.

**Checker policy.** [The checker](https://github.com/Stratum-Research-Group/where-von-neumann-stopped/blob/f456c428f229c00f4e993c365936d70a950e2fd3/checker/chk.py) reports claim comparisons separately from execution failures. Preserve this exploratory behaviour. Add a strict release mode that rejects overclaims, incomplete required sweeps, missing evidence and controls that fail to detect their intended defect. Include an intentionally overstated fixture in CI.

## 4. Milestones for self-reproduction

| Level | Reviewed status | Evidence needed to advance |
|---|---|---|
| 0. Transition rule | Strong local evidence | Reproducible exhaustive comparison and documented source interpretation |
| 1. Functional organs | Strong component evidence | Input tables, timing windows and reset behaviour |
| 2. Integrated control and routing | Substantial progress | Composed traces including skew and collision controls |
| 3. Autonomous multi-opcode execution | Partial | Physical tape selects multiple actions without a host sequencer |
| 4. Specified small body | Stronger verification needed | Pass the six-run experiment above |
| 5. Functional constructor | Open | Child builds a separate specified target using its own machinery |
| 6. Complete description copy | Open | Every physical tape cell matches the expected encoding, with orientation and phase accounted for |
| 7. Independent start | Open at full scale | Child starts using the inherited state with no host restart or rewiring |
| 8. Recursive reproduction | Open at full scale | Child constructs a functioning grandchild with its own complete description |

Body construction and description copying require separate evidence. Reading back a built pattern does not by itself establish that the offspring possesses a usable physical description. Keep the 6,329-cell reference, the 1,528-cell component inventory and other assembled layouts in separate manifests with state alphabet, live-cell definition, tape footprint, clock source and observation tick.

## 5. Architecture and CI

Preserve numbered experiments at their historical revisions. Extract one stable interface at a time and compare old and new results on small fixtures before migrating larger runs.

```text
src/
  vn29/          states, transition, grid, simulator, trace
  ant/           rules, simulator, highway detection
  constructor/   organs, routing, controller, tape, assembly
verification/
  claims/
  independent_simulator/
  negative_controls/
  certificates/
formal/lean/
experiments/     historical, ant, constructor
tests/           unit, integration, reproduction
datasets/
results/
paper/
docs/
```

Keep the independent engine separate from production transition code. Sharing a documented state encoding is useful. Sharing successor logic would allow the same error to survive both runs.

- **Every pull request** should exercise checker self-tests, short component checks, repaired integrations, the no-op control and the small replay.
- **Scheduled runs** should cover full finite sweeps, Lean comparisons, longer routing tests and a deterministic sample of dataset regeneration.
- **Release runs** should rebuild published figures, verify dataset manifests, enforce claim status and attach the exact environment and commands. Label expensive runs that were skipped or reused with their source revision.

Require explicit failures for release checks. Several scripts use Python `assert`, which can be disabled with `-O`. Reject optimised execution or replace load-bearing assertions with explicit validation.

## 6. Research opportunities

### Formalise logical reading and restoration

Let $M$ be the memory region, $E(b)$ its encoding of bit $b$, $I(b,a)$ the complete initial state with admissible auxiliary state $a$, $F$ one transition and $R$ an external output decoder. A candidate read finishing at time $T$ must satisfy

$$
R(F^T(I(b,a))) = b, \qquad \pi_M(F^T(I(b,a))) = E(b).
$$

Specify how the output is observed without directly inspecting the memory. Define the admissible auxiliary state, whether the head and scratch region must reset, whether $T$ depends on the input, and which repeat visits or redundant encodings are allowed. For repeated reads, require the final auxiliary state to be admissible again. State separately any lower bound specific to tree addressing.

### Automated circuit synthesis

Try constraint solving and bounded model checking on a small routing problem. Fix the alphabet, port locations, timing tolerance and allowed footprint. Compare cell count, delay, collisions and restoration cost against the hand-built layout. Independently replay every candidate. A failed bounded search excludes only the searched domain.

### Publication strategy

| Proposed output | Central result | Evidence bundle |
|---|---|---|
| *A Visit Flips the Cell* | Ant logic, memory and restoration | Gate maps, encoding definitions, proofs and bounded counterexamples |
| *Where Von Neumann Stopped* | VN29 reconstruction and construction milestones | Rule interpretation, Lean artefacts, organ traces and autonomous controls |
| *The Statistics of Highway Formation* | Onset distributions and finite-board effects | Sampling method, seeds, duplicate policy, censoring rule, chunk manifests and figure scripts |

For the highway study, cite the [existing census release and companion audit](onset-reference-dataset.md) and link each published figure to a versioned family or sample. The [example checker](check_onset.py) rebuilds four distributions from raw census records. Distinguish draws from unique boards and report uncertainty under the actual sampling design. Zero censored draws alone cannot settle behaviour for all possible boards.

The checker could also stand alone as a reusable research tool. Its most useful feature is the distinction between proof, measurement, bounded search and unresolved claims. A small example showing how each status changes under a failed control would make that distinction easy to adopt elsewhere.
