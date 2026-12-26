# Exetasis-Peira | Round 40 recommendations for Nick

**Status: proposed experiments.** No new downloads are required. Use the [Round 39 implementation](https://github.com/Stratum-Research-Group/Exetasis-Peira/blob/6b5cd73/research_round39.py) and [independent review](Exetasis-Peira.md) as the baseline. Run each question independently. A missing corpus should only skip the test that reads it.

## Q1. Can entity alignment improve without introducing false matches?

**First lead — identify where evidence disappears.** The [extractor](https://github.com/Stratum-Research-Group/Exetasis-Peira/blob/6b5cd73/relation_extractor.py) selects one sentence. The [alignment step](https://github.com/Stratum-Research-Group/Exetasis-Peira/blob/6b5cd73/research_round39.py#L329-L355) rebuilds evidence from the two claim entities and the evidence relation. That can drop conditions such as temperature or time.

1. Construct cases with a high-overlap distractor and one known evidence sentence. Compare top one, top three and manually supplied evidence. Measure whether the evidence was retrieved before measuring alignment.
2. With correct evidence supplied, change only the entity spans. Preserve the evidence relation, negation, units and conditions. Test “A increases B at 20 °C” against the same claim at 80 °C. Flag any false support.
3. If the supplied sentence fixes most misses, work on selection first. If the right sentence still fails, separate entity-boundary errors from alias errors. Reject any change that improves apparent coverage by discarding conditions.

Round 39 aligned both entities in only 2 of 100 pairs. Start by saving the extracted subject, relation, object, evidence span and reason for each rejection. Compare exact matching, the Round 39 token-overlap rule and a conservative resolver that links explicitly defined abbreviations and unambiguous local references.

Build paired regression cases with a known expected result. Change one feature at a time, including entity order, negation, a competing antecedent, a unit or a condition. For example, after “A inhibits B”, the claim “B inhibits A” should remain unsupported unless separate evidence establishes the reverse direction. An ambiguous pronoun should trigger abstention.

Deduplicate the cases and split by template family. Report correct links, false links, abstentions and direction errors by category. If the Round 39 SciFact cache exists, replay the same 100 pairs and list every changed verdict with its evidence. Score those pairs for coverage only. Prefer a resolver that increases correct links without adding false links on held-out cases.

## Q2. Does online checkpointing reduce peak memory in a streaming implementation?

**First lead — find hidden storage that grows with sequence length.** [Round 39](https://github.com/Stratum-Research-Group/Exetasis-Peira/blob/6b5cd73/research_round39.py#L184-L203) allocates both a state history and a per-step burst mask. At 65,536 steps those arrays occupy 4,194,368 and 524,288 bytes respectively. Sixteen eight-dimensional float64 states occupy 1,024 bytes before metadata.

1. Fix K at 16 and vary the horizon across 4,096, 16,384 and 65,536. Store the actual state at insertion, evict it with its metadata and regenerate burst membership from the three intervals. Never fetch a retained state from the reference history during reversal.
2. Compare full history, fixed streaming and online streaming in separate processes. Count model state, replay inputs and temporary solver buffers separately. If live storage still grows with the horizon, identify the growing allocation before tuning placement.
3. At equal peak bytes, compare reconstruction error and elapsed time. If both streaming methods save similar memory, attribute that saving to streaming. Assess the adaptive policy by its additional accuracy or time benefit.

Keep the Round 39 placement result closed. Its evaluator retained the trajectory for scoring. Test a separate streaming run that stores only the current state, retained checkpoints, scheduling metadata and any inputs needed for reversal. Generate reference states in a separate process or run so their storage cannot affect the streaming measurement.

Use the same models and inputs for fixed and online placement at 16, 32 and 64 slots over 65,536 steps. Include uniform, early-burst and late-burst runs. Record peak resident memory, live tensor bytes, checkpoint indices, wall time, maximum reconstruction error and solver failures. Check that two streams sharing a prefix make identical decisions through that prefix. Report paired errors and costs at each budget, including losses.

## Q3. Does the eigengap itself predict when geometric memory helps?

**First lead — test whether the apparent win came from erasing the target.** The [Round 38 target](https://github.com/Stratum-Research-Group/Exetasis-Peira/blob/1718bd3/research_round38.py#L355-L380) is y′ = y − s(yP), where P is a projector. Since P² = P, the changed component is y′P = (1 − s)yP. At the winning scale s = 1 that component is exactly zero. At s = 2 it reverses sign and retains its magnitude.

1. Compare erasure, sign reversal and a 90° rotation within the changed subspace using the same seeds. Add a diagnostic baseline that zeros the known changed subspace, clearly labelled as an oracle. Measure changed and unchanged error separately.
2. Cross each transformation with the covariance sweep below. For each cell compute geometric MSE minus Hedge MSE. Reserve seeds for confirmation.
3. If the advantage appears only under erasure, investigate selective forgetting. If it also appears under norm-preserving changes and varies with the controlled gap, investigate gap-based routing. Do not select a deployment threshold from the original five points.

Round 38 changed shift size and seed groups together. Hold the target change, noise, rotation, total variance and random draws fixed. In an eight-dimensional synthetic residual stream, set the top four covariance eigenvalues to 1 + δ and the other four to 1 − δ. Sweep δ over 0, 0.025, 0.05, 0.10, 0.20 and 0.40 using the same 30 seeds at every level. The trace stays at eight and the fourth-to-fifth eigenvalue gap is 2δ.

Compare Hedge, geometric memory and the blend on identical examples. Save the realised gap, changed and static MSE, and per-seed differences versus Hedge. At δ = 0 the principal subspace is not identifiable. Treat it as a negative control. If only the tracker receives synthetic residuals, limit conclusions to tracking. A memory claim requires the corresponding end-to-end prediction errors.

## Q4. Which retention policy performs best when the regime changes midstream?

**First lead — distinguish a real change in direction from a noisy batch.** Round 39 found the largest gain on abrupt changes and small losses on gradual and reversing motion. The controller uses the distance between fast and slow subspaces. Both motion and transient noise can increase that distance.

1. Pair a stationary stream containing a short noise spike with a genuine rotation producing a similar initial fast–slow distance. Record retention, overlap loss and time to recover. Include a reversal immediately after a shift.
2. Compare the current rule, a rule requiring persistent disagreement and a rule that also checks whether successive projector changes point in a consistent direction. Tune on separate seeds. Count unnecessary switches during stationary periods and delayed responses to true changes.
3. Prefer a modification only if it reduces false switches without sacrificing abrupt recovery or worsening the weakest regime. Compare mean performance with fixed 0.85 and worst-regime performance with fixed 0.70. Keep the simpler policy if the trade-off remains unresolved.

Compare `unified_v2` with fixed 0.70 and 0.85 on the same 80 fresh seeds. Concatenate stationary noise, abrupt shifts, gradual motion, periodic motion and reversals in varied orders. Keep controller state across boundaries and withhold regime labels. Freeze all parameters before evaluation.

Report mean overlap, worst-regime overlap, recovery time after each transition and compute cost. Define recovery before running and count unrecovered transitions explicitly. Bootstrap paired differences by complete seed trajectory. Keep the mean and worst-regime conclusions separate.

## Deliverables and deferred validation

Save the script, per-seed measurements, configuration, source commit, SHA-256 manifest and a short report with failures and skipped cases. Mark each experiment as measured, skipped or inconclusive. Keep synthetic tests separate from external validation.

The three external checks remain open until suitable data are available.

1. Score entity alignment and direction on independently labelled scientific prose.
2. Evaluate support, contradiction and insufficient evidence on deduplicated, independently labelled claims.
3. Measure end-to-end retrieval, reranking and verification on 10 million distinct documents with relevance judgments.
