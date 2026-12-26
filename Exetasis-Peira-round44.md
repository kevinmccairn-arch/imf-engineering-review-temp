# Exetasis-Peira | Round 44 research leads for Nick

**Proposed experiments, pending execution.** The starting points are the [Round 43 implementation](https://github.com/Stratum-Research-Group/Exetasis-Peira/blob/6b510d37ee06eeca0172cf4dfe5a84160b18b012/research_round43.py), [recorded results](https://github.com/Stratum-Research-Group/Exetasis-Peira/blob/6b510d37ee06eeca0172cf4dfe5a84160b18b012/runs_v3/research_round43/results.json) and [independent duration sweep](Exetasis-Peira-tests/round43_check.txt). The sample sizes and schedules below are suggested starting points.

## 1. Can the old mapping be recovered without relearning it?

**Priority: critical.** Geometric routing reduced the obsolete component of the effective operator to 54.8% of its earlier norm. Hedge retained 64.6%. Both read the same expert matrices. The first question is whether changing the reader alone can bring the old answer back.

**1A. Swap the router.** Repeat the 30-seed erasure task. Save expert matrices, mixing weights and subspace projectors immediately before erasure at step 960 and after 8, 64, 256 and 640 further updates. At each snapshot freeze learning and evaluate the same held-out queries.

| Expert matrices | Router | What the comparison tells us |
|---|---|---|
| Before | Before | Original recall ceiling |
| After | After | Ordinary behaviour after erasure |
| After | Before | Recovery by restoring routing alone |
| Before | After | Suppression caused by the new router alone |

**1B. Probe the experts.** Fit a small linear reader on frozen expert outputs. Split document IDs between stream updates, reader fitting and final evaluation. Give an identical reader the outputs of a control trained without the old mapping. Include an input-only reader to detect relearning from the probe labels.

**1C. Decide what survived.** Report old-target MSE, current-target MSE and unchanged-subspace MSE separately at every delay. Recovery with the old router supports reversible suppression. Recovery only with the fitted reader suggests residual information if it beats both controls. Failure of both tests establishes the limits of those readers and leaves irreversible erasure unproven.

## 2. Did the retrieved evidence justify the verdict?

**Priority: critical.** Round 43 produced 134 correct binary labels but retrieved the paired document first only 118 times. At least 16 correct labels therefore came from other documents. Some may contain valid alternative evidence.

**2A. Preserve the evidence trail.** Rerun the 209 SciFact pairs and save claim ID, reference and retrieved document IDs, selected sentence indices, cited rationale sets, logits, verdict and abstention. Report both pair-level and unique-claim results. A claim can have several valid documents.

**2B. Audit the disagreements.** Start with correct verdicts from alternate documents. Check all annotated documents for the claim. For unannotated alternatives, have reviewers judge the selected text without seeing the model verdict. Keep unresolved cases separate. Missing annotation alone cannot establish irrelevance.

**2C. Test dependence on evidence.** Replace the cited rationale with an unrelated passage matched for topic and length. Measure how often the original verdict survives and how often the model abstains. Report label accuracy, complete-rationale recall, and the fraction of all claims with both a correct verdict and verified evidence. Count a complete annotated rationale only when all sentences in at least one valid evidence set are present.

## 3. Is V4 winning because of hysteresis or because it waits longer?

**Priority: high.** V4 performed best on three-, four- and six-step disturbances in the first sweep. V3 won with two-step disturbances and without spikes. V4 changes two settings simultaneously.

**3A. Separate the settings.** Cross entry thresholds of three and four counter units with two exit rules. Either leave fast mode when the counter falls below its entry threshold or remain there until the fast–slow projector distance falls below 0.18. Keep the counter update and retention formula identical. Include fixed 0.85.

**3B. Stress the crossover.** Use 60 fresh paired seeds. Randomise spike lengths from one to twelve steps, amplitudes and spacing. Include clean streams, sustained changes and rapid reversals. Change only the controller within each paired run. Keep the true change schedule hidden from it.

**3C. Choose a policy.** Count mode transitions separately from steps with retention below 0.80. Report mean and worst-regime overlap, compute time, and steps to five consecutive overlaps of at least 0.98 after a real change. Include failure counts. If threshold four alone matches V4, prefer the simpler rule. If a separate exit threshold helps at both entry settings, retain hysteresis for the next trial.

## 4. When does adaptive checkpointing justify its cost?

**Priority: high.** At 262,144 steps, fixed placement took 179.30 seconds versus 189.01 for adaptive placement and had lower initial-state error. Identify where the extra computation buys useful accuracy.

**4A. Compare at matched accuracy.** At horizons 16,384, 65,536 and 262,144, sweep 8, 16, 32 and 64 slots. Pair fixed and adaptive runs on identical models and initial states under uniform dynamics, isolated bursts and clustered bursts. Use a separate reference run to score maximum trajectory error as well as endpoint error.

**4B. Account for the full cost.** Time forward placement and reverse reconstruction separately in fresh processes. Record peak resident memory, checkpoint bytes, solver iterations and failures. Compare the fastest configuration meeting each preselected error tolerance under the same memory limit. Mark a missed tolerance explicitly. Keep forward-only history timing separate.

**4C. Decide the default.** Retain fixed placement unless adaptive placement reliably reduces time or storage at matched accuracy. If gains occur only under clustered bursts, test a causal trigger for that regime on fresh streams.

## 5. Can reranking turn document recall into evidence-backed answers?

**Priority: high.** The paired document appeared in the first ten candidates for 188 of 209 pairs. That leaves 70 additional opportunities beyond top one. Use the evidence records from lead 2 to measure how many become correct, supported decisions.

**5A. Freeze retrieval.** Cache the same top 32 documents per claim. Compare the original top one, a lexical reranker over ten documents and a semantic reranker over the same ten if available locally. Keep the three-sentence selector and NLI model fixed. Exclude gold labels and rationale indices from ranking.

**5B. Locate the bottleneck.** Compare each run with the supplied-document and supplied-rationale controls. Count failures at document retrieval, document selection, sentence selection and verdict classification. Record candidates rescued and previously correct cases lost. Expand to 32 candidates only if missed documents remain a material source of error.

**5C. Decide whether to integrate.** Rank methods by correct evidence-backed decisions at matched coverage. Report false contradictions, abstentions, median and p95 latency, and throughput. A gain in document recall alone is insufficient for deployment.

## Execution and reporting

Run leads 1, 3 and 4 independently. Lead 2 creates the records for lead 5. Use cached assets where available. The external insufficient-evidence benchmark and 10-million-distinct-document evaluation remain separate.

Save per-seed or per-claim records, configuration, source revision, script and result hashes, and a short report. Use paired 95% intervals resampled by seed for simulations and by claim for SciFact. Keep tuning and evaluation claims separate. Label repeated development-set findings as exploratory.
