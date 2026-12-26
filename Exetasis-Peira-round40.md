# Exetasis-Peira | Round 40 recommendations for Nick

**Status: proposed experiments.** No new downloads are required. Use the [Round 39 implementation](https://github.com/Stratum-Research-Group/Exetasis-Peira/blob/6b5cd73/research_round39.py) and [independent review](Exetasis-Peira.md) as the baseline. Run each question independently. A missing corpus should only skip the test that reads it.

## Q1. Can entity alignment improve without introducing false matches?

Round 39 aligned both entities in only 2 of 100 pairs. Start by saving the extracted subject, relation, object, evidence span and reason for each rejection. Compare exact matching, the Round 39 token-overlap rule and a conservative resolver that links explicitly defined abbreviations and unambiguous local references.

Build paired regression cases with a known expected result. Change one feature at a time, including entity order, negation, a competing antecedent, a unit or a condition. For example, after “A inhibits B”, the claim “B inhibits A” should remain unsupported unless separate evidence establishes the reverse direction. An ambiguous pronoun should trigger abstention.

Deduplicate the cases and split by template family. Report correct links, false links, abstentions and direction errors by category. If the Round 39 SciFact cache exists, replay the same 100 pairs and list every changed verdict with its evidence. Score those pairs for coverage only. Prefer a resolver that increases correct links without adding false links on held-out cases.

## Q2. Does online checkpointing reduce peak memory in a streaming implementation?

Keep the Round 39 placement result closed. Its evaluator retained the trajectory for scoring. Test a separate streaming run that stores only the current state, retained checkpoints, scheduling metadata and any inputs needed for reversal. Generate reference states in a separate process or run so their storage cannot affect the streaming measurement.

Use the same models and inputs for fixed and online placement at 16, 32 and 64 slots over 65,536 steps. Include uniform, early-burst and late-burst runs. Record peak resident memory, live tensor bytes, checkpoint indices, wall time, maximum reconstruction error and solver failures. Check that two streams sharing a prefix make identical decisions through that prefix. Report paired errors and costs at each budget, including losses.

## Q3. Does the eigengap itself predict when geometric memory helps?

Round 38 changed shift size and seed groups together. Hold the target change, noise, rotation, total variance and random draws fixed. In an eight-dimensional synthetic residual stream, set the top four covariance eigenvalues to 1 + δ and the other four to 1 − δ. Sweep δ over 0, 0.025, 0.05, 0.10, 0.20 and 0.40 using the same 30 seeds at every level. The trace stays at eight and the fourth-to-fifth eigenvalue gap is 2δ.

Compare Hedge, geometric memory and the blend on identical examples. Save the realised gap, changed and static MSE, and per-seed differences versus Hedge. At δ = 0 the principal subspace is not identifiable. Treat it as a negative control. If only the tracker receives synthetic residuals, limit conclusions to tracking. A memory claim requires the corresponding end-to-end prediction errors.

## Q4. Which retention policy performs best when the regime changes midstream?

Compare `unified_v2` with fixed 0.70 and 0.85 on the same 80 fresh seeds. Concatenate stationary noise, abrupt shifts, gradual motion, periodic motion and reversals in varied orders. Keep controller state across boundaries and withhold regime labels. Freeze all parameters before evaluation.

Report mean overlap, worst-regime overlap, recovery time after each transition and compute cost. Define recovery before running and count unrecovered transitions explicitly. Bootstrap paired differences by complete seed trajectory. Keep the mean and worst-regime conclusions separate.

## Deliverables and deferred validation

Save the script, per-seed measurements, configuration, source commit, SHA-256 manifest and a short report with failures and skipped cases. Mark each experiment as measured, skipped or inconclusive. Keep synthetic tests separate from external validation.

The three external checks remain open until suitable data are available.

1. Score entity alignment and direction on independently labelled scientific prose.
2. Evaluate support, contradiction and insufficient evidence on deduplicated, independently labelled claims.
3. Measure end-to-end retrieval, reranking and verification on 10 million distinct documents with relevance judgments.
