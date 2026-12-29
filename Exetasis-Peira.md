# Exetasis-Peira | Mathematical and engineering review for Nick

## Round 186 | Where triplets stop being worst, and what ArguAna rules out

**Keep permanent writes and shared serving in shadow mode. Do not adopt p=8 universally.** Strict counts and selector sensitivity improved. I reproduced all four reported multiplicity minima at one million competitors. Changing population reverses the top-three comparison. The three new phases cover part of the twelve requests in be11d25.

Verified [ArguAna 76d921e](https://github.com/Stratum-Research-Group/Exetasis-Peira/commit/76d921e311303ce25ac67b7323fd657ff9434212) and [Round 186 e846b73](https://github.com/Stratum-Research-Group/Exetasis-Peira/commit/e846b7399d650ca219dc85acceb10f680cff745c), both parents, all four manifests and scripts, and both worker digests. Windows passed 60/60 unit tests and reran Phase 1. I independently recomputed probabilities and reconstructed the dispatch trace. The embedding run, GPU samples and Linux timings are Nick's measurements. [Windows checks](Exetasis-Peira-tests/round186_check.py) · [Trace](Exetasis-Peira-tests/round186_check.txt) · [Probability and routing calculations](Exetasis-Peira-tests/round186_math.py) · [Results](Exetasis-Peira-tests/round186_math.txt)

### A population-dependent reversal

Hold d=384, s=0.65, ρ=0.85 and k=3 fixed. Each independent group beats the target with probability u ≈ 6.82494236 × 10⁻⁷. With N=mg+r, let B follow Binomial(m,u) and let J be an independent Bernoulli(u). Exact survival is P(gB+rJ < k). This includes the remainder that the original floor division drops. For g ≥ k, survival is (1−u)^floor(N/g) multiplied by (1−u) if r ≥ k. Equivalently, count how many groups can individually fill k slots. That count cannot exceed floor(N/k), so g=k minimizes survival among g ≥ k. Smaller groups can still win.

| Competitors | Expected exceedances Nu | Independent survival | Pair survival | Triplet survival |
|---:|---:|---:|---:|---:|
| 999,999 | 0.68249 | 96.7954% | 95.3470% | **79.6524%** |
| 9,999,999 | 6.82494 | **3.3801%** | 14.5433% | 10.2799% |

For complete triplets the sign of independent minus triplet survival changes between **5,304,624 and 5,304,627** competitors. In the rare-event limit the two curves are exp(−λ)(1+λ+λ²/2) and exp(−λ/3), with λ=Nu. Their nonzero crossing near 3.62038 is a testable prediction. This is a model calculation, not a document capacity measurement.

### Decisions against the original twelve items

1. **Scheduled concurrency still open.** Aggregate counts cannot detect a lost request replaced by a duplicate. No 64,000-read join against frozen expectations appears in Phase 1.
2. **Count validation fixed.** Negative and fractional controls now fail. One success plus 199 declared expected refusals still passes. Its validity depends on independently established expectations.
3. **Selector sensitivity confirmed.** Windows reproduced 584 detections and 1,500 clean comparisons. An additional exhaustive subset reference passed 1,800 cases. Short and NaN masks are still accepted. The live authorized global-ID path needs testing.
4. **Concurrent changes remain open.** My interrupted generation merge refused cleanly and retry ranked the new winner first. The Phase 1 function named for refusals exercises normal and one-byte reads. It does not change authority, generation and membership together.
5. **Array accounting improved.** Deep and inspected totals agreed at 1,024 and zero. After rotation they agreed at 1,792 while total_cached_bytes still returned 1,536. Six Y loads minus four evictions left two entries. Object identity counts logical array bytes. Two views of one 1,024-byte buffer counted 2,048 and a one-byte view counted one despite retaining its parent. These are synthetic controls. Capture both totals under one lock and distinguish retained allocation from process peak.
6. **Multiplicity replicated within scope.** The [GPU calculation](https://github.com/Stratum-Research-Group/Exetasis-Peira/blob/e846b7399d650ca219dc85acceb10f680cff745c/research_round186_phase2.py#L46-L103) combines a spherical shared projection with Gaussian noise. Eta is a loading. Score correlation is approximately eta squared. At eta zero, the Gaussian exceedance probability is 3.1690 × 10⁻⁶ versus 2.3943 × 10⁻⁶ for the sphere. This changes marginal pressure as well as dependence. Phase 2 sets all_ok unconditionally.
7. **Multiple centroids outstanding.** No distinct centroid-angle validation appears in these phases.
8. **Dimension transitions outstanding.** The d=768 and 1,536 crossings and empirical transition checks remain open.
9. **ArguAna provides a negative decision.** The p=8 upper limit exceeded 5% in every mask, with maximum 7.302%. This fails certification. It does not establish that the true loss exceeds 5%. Exploratory p=9 passed each individual limit but dropped dormant Hit@10 from 54.42% to 27.95% and nDCG from 0.3553 to 0.3202. Five masks reuse the same topics. The artifact omits individual denominators and outcomes. The [candidate reduction](https://github.com/Stratum-Research-Group/Exetasis-Peira/blob/76d921e311303ce25ac67b7323fd657ff9434212/research_round185_arguana_gate.py#L78-L104) also needs tie handling. On synthetic seed 16 it returned ID 38 where the full ordering selected 36. Impact on real queries is unknown.
10. **Allocation interaction outstanding.** No new paired presentation and quota shuffle study was supplied.
11. **Build and hit counts confirmed.** Replaying seed 18610 gives 21 fallbacks in each cell and build/hit counts 71/108, 44/135 and 37/142. M6 saved 6.26, 56.23 and 80.03 ms against fixed AVX. At 256 MiB its advantage over persistent FP32 was only 18.99 ms. All three budgets admit every repeated mask under M6. M4 would make the same decisions. The sweep measures cache capacity and reuse. One trace does not select the multiplier. The 1,200 checks use AVX as reference.
12. **Live serving economics outstanding.** The kernel benchmark does not include the full authenticated serving comparison.

### Round 187 | Priorities for Nick

Preserve the original open tasks. Save failing seeds, raw rows and separate execution and adoption decisions. Keep timing jobs isolated.

1. **Critical.** Join 100 × 8 × 80 live calls to an immutable two-store schedule by unique request ID. Inject omitted plus duplicate completions, reclassified refusals, wrong store and wrong reason. Require failing child exits observed by the parent.
2. **Critical.** Pause selection and merge across all seven nonempty combinations of authority, membership and generation changes. Validate empty refusals, exact reasons, retries and revision order.
3. **Critical.** Validate finite scores, equal-length binary masks, integer quotas and global IDs. Apply eligibility before selection. Preserve all boundary ties or use a lexicographic cutoff. Replay seed 16, 17-way ties and revoked winners through the live API.
4. **Critical.** Unify byte counters, check owning buffers and views separately, rotate 10,000 generations, and require valid service under the one-byte bypass. Record peak RSS and transient allocations separately.
5. **ArguAna audit.** Replay all five masks against full authorized sorting. Save per-seed integer baselines, losses, upper limits, tie counts and per-query differences. Retain the failed p=8 decision. Freeze p=9 and a dormant utility floor before any independent confirmation.
6. **Multiplicity boundary.** Sweep k=1,3,5,10 and Nu from 0.1 to 10. Compare every g through k plus remainder controls. Reproduce both sides of the triplet crossing and check collapse across dimensions. Make numerical checks determine pass status.
7. **Imperfect copies.** For each group sample a uniform unit C perpendicular to the target axis. Draw independent unit U perpendicular to both. Use eta C + sqrt(1−eta²) U as the residual direction. Verify norms, target cosine, marginal exceedances and measured score correlations. Compare against the scalar approximation with intervals.
8. **Geometry.** Validate isolated, aligned and overlapping centroids by truncated convolution. Verify the two large integer crossings and sample 20%, 40% and 80% survival at tractable dimensions.
9. **Retrieval.** Complete 20 masks × 100 matched quota shuffles on each of SciFact and NFCorpus. Preserve topic pairing and separate active-first and score-merged effects.
10. **Routing.** Include 80 and 96 MiB at 25% density where M4 and M6 should diverge. Add a 10% sweep. Freeze traces, run balanced identical arms, compare both fixed baselines and verify every query by full sorting outside timing. Use at least 20 independent traces per reuse pattern with total and p99 intervals.
11. **Live cost.** Compare reopening, memoized Y and carrying verified scores at 57,638 and 100,000 rows. Charge cold loads, invalidations and generation changes. Require exact authorized output and report I/O, latency and peak memory.

## Round 185 | Triplet result confirmed. The selector passes a stronger test. Routing remains undecided.

**Keep shared serving and autonomous permanent writes in shadow mode.** The strongest new evidence is the replicated change in survival under clustering. Randomizing the benchmark addressed the large execution-order effect. The tested budgets gave M4 and M6 identical dispatch decisions, so choosing between them remains open.

I verified [57b54c8](https://github.com/Stratum-Research-Group/Exetasis-Peira/commit/57b54c835f40a452ee3cad687f2b657edc90fb9b), its parent, all three manifests and script hashes, and the Phase 1 worker digest. Windows passed 60/60 tests and reran Phase 1. I independently computed the survival probabilities and reconstructed dispatch from seed 18510. GPU draws and Linux timings are Nick's measurements. [Windows check](Exetasis-Peira-tests/round185_check.py) · [Trace](Exetasis-Peira-tests/round185_check.txt) · [Math and cache replay](Exetasis-Peira-tests/round185_math.py) · [Results](Exetasis-Peira-tests/round185_math.txt)

### Findings against the original twelve requests in 1473bf9

The phase headings regroup the work. The numbers below follow the original review so the outstanding experiments stay visible.

1. **Exact schedule remains open.** The new aggregate gate correctly rejects 198 successes plus two unexpected refusals. It accepted 201 successes and −1 expected refusal in 200 scheduled calls, and accepted fractional counts. One success plus 199 expected refusals passes, which is valid only if the original schedule actually prescribed those refusals. Four count fixtures cannot detect duplicated IDs replacing missing reads. No 64,000-read schedule was run in these scripts.
2. **Selector logic passes independent small cases.** My 1,800 checks enumerate feasible subsets on short, tied and negative-score arrays, including quotas larger than the available active pool. All passed. But replacing the selector with unconditional global top-k still passed Nick's 1,200 checks. [The fixture](https://github.com/Stratum-Research-Group/Exetasis-Peira/blob/57b54c835f40a452ee3cad687f2b657edc90fb9b/research_round185_phase1.py#L119-L146) compares exact IDs only at p=0. The helper also accepted a short mask and a floating mask containing NaN. It assumes every input row is eligible. Verify authorized filtering and global ID mapping in the live path.
3. **Refusals improved.** Four paths returned empty results with normalized metadata. The fixture checks presence of a reason. Assert its exact value too. On Windows a forced generation change during merge refused cleanly and retry ranked the new winner first. Concurrent authority and membership changes still need coverage.
4. **Eviction counts pass, byte discrepancy persists.** The published snapshot has zero Y evictions. I forced six loads and four evictions, leaving two entries as expected. Earlier in that same run total_cached_bytes gave 1,536 and inspect_actual_cached_bytes gave 1,792. The missing 256 bytes are Y. This shows inconsistent reporting. I observed no cap violation.
5. **Fresh p=8 relevance confirmation outstanding.** No new judged topic cohort appears in the three phases.
6. **Allocation replication outstanding.** The quota-shuffle and presentation study remains separate from the multiplicity experiment.
7. **High-dimensional crossings outstanding.** The new simulation uses d=384. The two larger dimensions and uncertainty near the transitions remain open.
8. **Multiple centroid directions outstanding.** The simulation shares one target axis. Independent groups at distinct centroid angles require a separate test.
9. **Exact-copy counterexample confirmed.** With g copies per independent group and N divisible by g, survival equals the probability that a Binomial(N/g, p) count is at most floor((k−1)/g). At k=3 the first winning triplet fills all slots. Above g=3 there are fewer independent chances for that event. For N=999,999 the three predictions are 0.967954, 0.796524 and 0.999999. For the GPU settings they are 0.998086, 0.923291 and 0.999998. The measured 0.9300 for triplets is consistent with 400 trials. The code draws one direction per group and multiplies the win count by g. Near-duplicates with distinct directions remain an open extension.
10. **Randomization materially improves the comparison.** The large previous same-kernel advantage disappeared. Residual differences include measurement noise and dispatch costs. Separate them with identical randomized arms and repeated traces.
11. **The policy comparison remains unresolved.** The [timing loop](https://github.com/Stratum-Research-Group/Exetasis-Peira/blob/57b54c835f40a452ee3cad687f2b657edc90fb9b/research_round185_phase3.py#L112-L180) sets the compact-path flag before get_or_build. It checks agreement against AVX. The 1,200 comparisons are useful but lack a full independent sort. See the replay below.
12. **Live serving cost outstanding.** The three phases contain no paired 57,638- or 100,000-row serving benchmark.

### What the 128 MiB result establishes

| Budget | AVX calls per policy | Compact builds | Compact hits | M4 total ms | M6 total ms | Fixed AVX total ms |
|---|---:|---:|---:|---:|---:|---:|
| 32 MiB | 200 | 0 | 0 | 414.88 | 379.53 | 376.18 |
| 64 MiB | 200 | 0 | 0 | 374.36 | 369.01 | 363.49 |
| 128 MiB | 24 | 66 | 110 | 499.47 | 506.48 | 515.34 |

At 128 MiB, 110/176 compact calls hit (62.5%). The −13.75 ms compact-path difference includes 66 builds. The 24 AVX calls added 4.89 ms, leaving an observed M6 saving of 8.86 ms (1.72%). M4 and M6 followed the same trace yet finished 7.01 ms apart. One trace cannot establish a reliable winner. At 25% eligibility each slice occupies about 18.3 MiB. **80 and 96 MiB** should separate the two rules.

### Round 186 | Overnight programme for Nick

Use separate status fields for execution, controls and adoption. Preserve raw per-query and per-session logs. Run timing experiments alone.

1. **Critical — scheduled read oracle.** Freeze the 100 × 8 × 80 two-store schedule and expected decisions before running. Match unique request IDs, authority, generation, membership, fact revisions and ordered IDs. Replace one completion with a duplicate. Inject 1%, 99% and 100% unexpected refusals. Require parent-observed failing exits for each control.
2. **Critical — strict counts and reasons.** Reject negative, Boolean and fractional counts. Derive expected refusals from the schedule. Inject a wrong reason and a misclassified unexpected refusal. Enforce exact attempt and retry accounting.
3. **Critical — protected selector integration.** Validate finite one-dimensional scores and equal-length binary masks. Filter revoked rows before quota selection. Check global IDs, tie order and revisions against exhaustive small cases and a separate large reference. Force global-only selection, one dropped winner and a swapped tie. Each must fail.
4. **Critical — simultaneous changes.** Pause each live merge. Advance authority, generation and membership individually and together. Verify all fields on refusal and retry. Exercise both stores with equal local IDs.
5. **Cache accounting.** Give both byte APIs one implementation and take counters under the same lock. Rotate 10,000 versions under capacity two and a one-byte cap. Record retained arrays, transient peak and RSS. Force actual Y evictions and assert the balance after each transition.
6. **Multiplicity beyond exact copies.** At k in {1, 3, 5, 10}, sweep g around k and expected exceedances from 0.1 to 10. Handle a remainder group explicitly. Perturb copies independently while preserving target cosine. Compare the measured within-group count distribution with the exact-copy and independent limits.
7. **Centroid geometry.** Freeze target pressure and add unrelated, aligned and overlapping centroid groups. Use each query-centroid angle in its exceedance probability. Compare truncated convolution with materialized scores and binomial intervals.
8. **Transition checks.** Verify both integer neighbors for d=768 and 1,536 using arbitrary precision. Simulate near 20%, 40% and 80% survival at tractable dimensions.
9. **Fresh relevance gate.** Freeze p=8 against global before evaluating a new collection. Aim for 500 independent baseline-hit topics. Report exact one-sided limits and separate 1% and 5% decisions. If no untouched cohort is available, mark blocked.
10. **Allocation interaction.** Run 20 masks and 100 matched quota shuffles per mask on SciFact and NFCorpus. Pair by query and retain both topic and mask uncertainty for active-first and merged rankings.
11. **Routing discrimination.** Include 80 and 96 MiB at 25% density plus a 10% sweep. Log actual builds, hits, evictions and dispatch per arm. Use at least 20 independent paired traces for each reuse pattern, identical AVX controls, balanced order and independent full sorting outside timing. Report total and p99 intervals. Require distinct dispatch before attributing any policy effect.
12. **Live cost.** At 57,638 and 100,000 rows compare reopening, memoized Y and carrying verified scores. Include cold starts, invalidations and generation changes. Report I/O and latency with exact ordered parity.

## Round 184 | The independent model holds. The routing gain needs a controlled rerun.

**Keep shared serving and autonomous permanent writes in shadow mode.** The refusal contract and cache cleanup improved. The scheduled concurrency gate remains open. Continue using global score order as the ranking reference and p=8 as a candidate for confirmation.

I verified the four parent links from [ab0cdb3](https://github.com/Stratum-Research-Group/Exetasis-Peira/commit/ab0cdb3188fdac99c4baef80ac202048141697a9) through [e7d857e](https://github.com/Stratum-Research-Group/Exetasis-Peira/commit/e7d857e83611926b62a17daf8293b75707978dda), six manifests, six script hashes and the Phase 1 worker hash. Windows passed 60/60 tests and the four Phase 1 controls. The Linux timings, GPU simulations and corpus measurements below come from Nick's artifacts. [Windows checks](Exetasis-Peira-tests/round184_check.py) · [Windows trace](Exetasis-Peira-tests/round184_check.txt) · [Independent calculations and mask replay](Exetasis-Peira-tests/round184_math.py) · [Numerical results](Exetasis-Peira-tests/round184_math.txt)

### Feedback on all twelve items

1. **Refusal contract improved.** On Windows I advanced generation 1 to 2 between selection and scoring. The merged call refused with empty IDs and revisions and all three metadata fields at −1. Retry ranked the new winner first. The stale membership response passed the paired validator. Add the remaining authority and field mutation controls.
2. **Availability remains open.** The standalone helper accepts 198 successes and two unexpected refusals. It also accepts one success with no way to see 199 missing attempts. Rejecting the all-refused case is useful. A 95% service threshold cannot establish the required exact schedule. The new helper has yet to demonstrate that gate on concurrent reads.
3. **The auxiliary map now tracks eviction.** I retained two mappings for two slices after rotation. The inherited total_cached_bytes reported 1,536 bytes while inspect_actual_cached_bytes reported 1,792 including 256 bytes of Y. This is a reporting discrepancy. I saw no one-byte cap violation. Neither number measures process peak memory.
4. **Selector validation remains open.** [Phase 2 lines 100–111](https://github.com/Stratum-Research-Group/Exetasis-Peira/blob/e7d857e83611926b62a17daf8293b75707978dda/research_round184_phase2.py#L100-L111) compare Python sorted with NumPy mergesort on 200 random arrays. Both can pass if the serving selector drops a winner. The test never calls that selector.
5. **TREC-COVID supports exploration only.** Across 50 topics, p=8 gives mean dormant Hit@10 of 0.696 and nDCG of 0.4516 versus 0.4538 at p=0. Even zero losses in 50 independent trials gives an upper limit of 5.82%. The five masks reuse topics. The reported 9.11% mean of upper limits is descriptive. Neither the 5% nor the 1% gate is established.
6. **Keep score merging.** The active-first adaptive gain held across 30/30 masks. After merging, adaptive minus fixed was +0.000263 on SciFact, −0.000262 on NFCorpus and −0.001043 on FiQA. The display rule matters. The evidence does not support switching to adaptive quotas.
7. **Three integer crossings confirmed.** Independent high-precision evaluation gives 118, 1,109 and 4,550,044 at dimensions 64, 128 and 384. The script stops beyond its search ceiling. The two larger dimensions and empirical transition intervals remain outstanding.
8. **Independent mixtures confirmed.** I obtained 0.766149, 0.733061, 0.385093 and 0.686098 by convolving the first three binomial coefficients. All match the published precision. The 1.24 percentage point mean absolute GPU discrepancy uses 400 draws per cell. Sampling error alone has standard deviation up to 2.5 points per cell. These mixtures vary cosine about one axis. Separate centroid directions remain untested.
9. **Clustering can move survival either way.** The observed rise to 0.95 under the shared direction is meaningful in that experiment. A general conservative lower bound fails by the example below.
10. **M6 is provisional.** The 25% density sweep used four multipliers and four budgets. My replay of seed 18410 gives a minimum M6 admission threshold of 108.29 MiB. At 16, 32 and 64 MiB it selected compact FP32 zero times. At 128 MiB it selected it in 137/160 sessions.
11. **The headline time difference cannot be attributed to routing.** [The timed loop](https://github.com/Stratum-Research-Group/Exetasis-Peira/blob/e7d857e83611926b62a17daf8293b75707978dda/research_round184_phase3.py#L101-L145) runs reference AVX first and M6 last. The three AVX-only budgets account for 316.85 of 351.47 ms saved, or 90.15%. At 128 MiB the measured difference is 34.62 ms and order remains confounded. The 5,120 paired comparisons establish agreement with the chosen reference on this trace.
12. **Memoization works on the fixture.** Windows reproduced one load and 19 hits. Count every retained Y buffer and measure large-store latency and I/O before concluding that live scoring is faster.

### Why dependence changes the answer

Take top three with d=384, target score 0.65, competitor cosine 0.85 and N=999,999. The marginal chance p of beating the target is 6.82494236 × 10⁻⁷. Independent competitors give P(count ≤ 2) = 0.967954. Now draw 333,333 independent competitors and give each three identical copies in total. Every competitor retains the same marginal law. One winning group fills all three slots, so survival is (1−p)^333333 = **0.796524**. With a single shared draw repeated N times survival is **0.9999993**. Positive dependence admits both signs at the same N and p. For a common factor C with conditionally independent draws, average the conditional binomial CDF over C. For independent equal-copy groups, use a generating function with powers equal to the copy counts.

### Round 185 | Overnight programme for Nick

Run integrity tests first in disposable stores. Preserve failed seeds and separate execution success from the decision to adopt. Run timed jobs alone.

1. **Critical — exact schedule.** Record a unique ID for each of 100 × 8 × 80 reads across two stores. Join actual responses to scheduled expectations. Fail on any missing, duplicate, unexpected refusal, wrong store or invalid revision. Inject 1%, 99% and 100% unexpected refusals and dropped completions. Verify nonzero child exits from the parent.
2. **Critical — live selector.** Exercise the real protected p=0 path against an independent full authorized sort. Include 17 boundary ties, negative scores, short channels and revoked winners. Compare IDs, order and fact revisions. Force one omitted winner and require failure.
3. **Critical — refusal and retry.** Pause between selection and merge. Advance authority, membership and generation separately and together. Verify the declared snapshot contract, refusal reason and every sentinel. Corrupt one field at a time and require detection.
4. **Critical — memory ownership.** Unify both byte counters. Rotate 10,000 revisions with capacity two and a one-byte bypass. Reconcile unique live buffers, auxiliary entries, transient peak and RSS. Require zero orphaned entries and unchanged recency after rejected reads.
5. **Fresh relevance evidence.** Freeze p=8 and a primary corpus before inspecting labels. Aim for 500 independent baseline-hit topics. Report raw losses, one-sided exact limits and paired dormant and ranking changes. If unavailable, mark blocked. Keep repeated masks grouped by topic.
6. **Allocation replication.** Use 20 masks per collection and 100 quota-preserving shuffles per mask. Save query-level results and paired intervals accounting for topics and masks. Include global and merged fixed controls.
7. **Dimension transition.** Use arbitrary-size integer search for d=768 and 1,536. Verify both neighbors of each crossing. At tractable dimensions sample predicted 20%, 40% and 80% survival with binomial intervals.
8. **Multiple centroids.** Fix target density while adding unrelated, overlapping and aligned groups. Compute each exceedance probability from its own query-centroid cosine and the common target threshold. Compare predictions to materialized scores.
9. **Dependence test.** Reproduce the three-copy counterexample, then perturb copies to avoid ties. Sweep cluster size and expected exceedance count across k. Compare shared-factor, grouped and independent predictions with intervals.
10. **Timing control first.** Run two identical AVX arms in balanced randomized order on the same query pairs. Log position, dispatch and elapsed time. Withhold routing claims if the identical-arm gap is comparable to the proposed gain.
11. **Held-out routing.** Freeze admission on separate traces. Compare 10% and 25% density across 16–128 MiB including 80, 96 and 112 MiB. Use at least 20 paired traces per workload across Zipf, shuffled and bursty reuse. Report paired total and p99 intervals, build counts and evictions. Check every result against a full FP32 sort outside timing.
12. **Serving cost.** At 57,638 and 100,000 rows compare reopening, memoized Y and carrying selected scores within the same verified snapshot. Report cold and warm latency, bytes read, invalidations and peak memory. Require exact order and revision parity through generation changes.

## Round 183 | Correct ranking restored. The spherical model predicts local competition.

**Keep shared serving and autonomous permanent writes in shadow mode.** The live ranking and retained-array regressions are fixed on Windows. The concurrent test can still pass with no service. Use p=8 as a candidate for fresh confirmation. The budget-aware router deserves a held-out timing trial.

Verified all five commits from [2827f13](https://github.com/Stratum-Research-Group/Exetasis-Peira/commit/2827f13ed01c0b82220f290dde18fb311a33e8d8) through [33b2d6b](https://github.com/Stratum-Research-Group/Exetasis-Peira/commit/33b2d6b710a02112c6c74bd19f0e52c7a38aeecc), their parents, eight manifests and scripts. Phase 1 records the correct committed worker cb861966. Windows passed 60/60 tests and reproduced the four Phase 1 controls. Linux, GPU and corpus results below are from the committed artifacts. [Windows replay with source checkout argument](Exetasis-Peira-tests/round183_check.py) · [Trace](Exetasis-Peira-tests/round183_check.txt) · [Independent standard-library calculation](Exetasis-Peira-tests/round183_capacity.py) · [Thresholds](Exetasis-Peira-tests/round183_capacity.txt).

### Decisions on the twelve investigations

1. **Provenance passes.** The worker digest now agrees with the bytes tested. Record inherited worker dependencies too.
2. **Array accounting passes, metadata remains open.** I inspected the retained primary arrays directly under the one-byte cap and found none. After membership churn with capacity two, two slices remained alongside 32 store mapping entries. Track the mapping and membership sets separately from NumPy bytes.
3. **Committed ranking passes.** ID 2 now wins. I committed a second update after selection and before merging. The call returned no IDs with score_merge_gen_mismatch. Retrying generation 2 returned [10, 2, 0] with revisions [1, 1, 0]. The merge still reopens the checkpoint, so benchmark its cost at scale.
4. **Refusal contract inconsistent.** The revision-99 control is fixed. A real membership mismatch returned generation −1, authority −1, membership 1 and empty payload. The new validator requires membership −1 and rejected this otherwise correct refusal. Align all refusal paths.
5. **Availability test fails a negative control.** The [20-schedule test](https://github.com/Stratum-Research-Group/Exetasis-Peira/blob/33b2d6b710a02112c6c74bd19f0e52c7a38aeecc/research_round183_phase1.py) served 2,000 calls on Windows without a reported error. I then forced 200/200 refusals and it still returned ok=True. It uses one store at generation 1 and a start barrier. The counter treats any refusal as stale. No actual disclosure was observed.
6. **Zero-protection equivalence remains open.** [Phase 2](https://github.com/Stratum-Research-Group/Exetasis-Peira/blob/33b2d6b710a02112c6c74bd19f0e52c7a38aeecc/research_round183_phase2.py) copies g_ord into p0 and sorts that same list. It cannot detect candidate omissions in the protected implementation.
7. **Joint bounds reproduced on existing data.** For NFCorpus and SciFact the p=7 upper bounds are 5.1229% and 4.2225%. At p=8 they are 3.3471% and 3.5800%. The latter clears an exploratory 5% screen on both. Selection across policies and reuse of the samples leave confirmation open. Measure dormant opportunity cost alongside active protection.
8. **Presentation remains the stronger effect.** SciFact adaptive minus fixed averages +0.007236 active-first and +0.000263 after merging. The difference is −0.006973. Twenty masks with one shuffle each do not establish equivalence or fresh-query generalization.
9. **Local spherical prediction is useful.** Aggregate survival MAE is 1.006 percentage points on SciFact, 0.938 on NFCorpus and 0.778 on FiQA. SciFact narrowly exceeds a strict one-point claim. Synthetic neighbors follow the assumed distribution. Real queries provide the target scores.
10. **Shared competition is a different experiment.** At N=120,000 the shared pool has about 1,000 neighbors per target instead of 120,000. Shared survival improved in the twelve tested cells. This cannot guarantee a lower bound for arbitrary corpora. Another centroid aligned with the query can generate stronger competitors.
11. **Independent routing arms accepted.** The private caches address the Round 182 timing problem. Extension 3 reports 7,680 matching outputs. Regret fell from 170.08 to 123.47 ms against AVX-512, a 46.61 ms difference or 27.4% of regret. The experiment does not establish a 27.4% reduction in elapsed time.
12. **Admission threshold provisional.** At 50k × 384, four average 10% slices require 29.3 MiB, four 25% slices require 73.2 MiB. Only 10% at 32 MiB normally enables caching among the six cells. In that cell regret was 28.60 versus 71.17 ms, accounting for 42.57 of the 46.61 ms aggregate difference. The other cells mostly compare repeated AVX executions. Report absolute times, tail distributions and paired uncertainty on new workloads.

### Independent mathematical result

For fixed target score s=0.65, cosine ρ=0.85 and k=3, I inverted the binomial survival law using 85-digit decimal arithmetic and the integer Beta tail identity. The search checks P(N−1) ≥ 0.40 and P(N) < 0.40 for every row. [Extension 4](https://github.com/Stratum-Research-Group/Exetasis-Peira/blob/33b2d6b710a02112c6c74bd19f0e52c7a38aeecc/research_round183_ext4.py) instead reports the first tested grid point below the threshold.

| Dimension | First sampled failure | First integer crossing under the model |
|---:|---:|---:|
| 64 | 1,000 | 118 |
| 128 | 10,000 | 1,109 |
| 384 | 10,000,000 | 4,550,044 |
| 768 | Above 10M | 794,669,718,581 |
| 1,536 | Above 10M | 17,574,391,457,428,155,209,407 |

The 128-to-384 ratio is about 4,103× for independent spherical competitors at these fixed parameters. These are mathematical predictions, not measured document capacities. The three 50k GPU checks are in near-zero or near-one regimes. At d=384 the prediction is 0.99999354, so 200/200 successes are unsurprising.

### Round 184 | Overnight priorities for Nick

**First run the four correctness checks.** Keep temporary stores isolated. Save failures by seed. Continue the offline research independently if a live check fails.

1. Normalize refused responses at the public boundary. Pass actual stale membership, stale authority, invalid generation and interrupted merge outputs into the validator. Require correct reasons, empty IDs and revisions, and consistent sentinel metadata. Mutate each field and require rejection.
2. Replace the barrier success rule with exact required successes, expected refusals and required retries. Inject 1%, 99% and 100% unexpected refusals and a wrong-store response. Require failing process exits. Run 100 schedules × 8 readers × 80 calls across two stores, with deterministic pauses inside reads and independently replayed ordering and revisions.
3. Couple auxiliary-map lifetime to slice eviction. Check 10,000 revisions, capacity two and a one-byte bypass, with current and historical reads. Require no orphaned entries. Report retained and transient bytes, RSS and true LRU order after rejected reads.
4. Run the real protected selector at p=0 against a separate full global sort. Use 17 equal-score boundary candidates, negative scores, revocations and short lists. Inject an omitted winner and require detection. Compare IDs, order and revisions per query.

**Then test the scientific claims.**

5. Freeze p=8 against global on unused data. Keep p=7 exploratory. Report paired ranking differences, dormant losses and joint active-loss bounds. Preserve separate 1% and 5% decisions. Mark fresh evidence blocked if no unused collection is available.
6. Repeat the allocation interaction on both datasets with 20 masks and 100 matched quota shuffles per mask. Save paired topic and mask intervals. Separate quota selection from display order.
7. Verify the five integer crossings independently. Test d=64 and 128 around their transitions, then d=384 with streamed draws or a smaller target score that brings the transition within budget. Measure near 20%, 40% and 80% survival. Report binomial intervals and unrounded predictions.
8. Replace the universal floor claim with a heterogeneous model. For fixed centroid counts and independent draws, compute each group’s chance of beating the target using its query-centroid cosine. Convolve group binomial probabilities through degree k−1 and sum them. Compare with Monte Carlo for isolated, overlapping and query-aligned centroids. Hold the target-neighborhood count fixed while adding other groups.
9. Test where the model breaks. Compare uniform directions, anisotropy, correlated duplicates and judged real distractors. Report target-level calibration by score band, query-weighted error and uncertainty across topics.

**Run timing jobs alone.**

10. Sweep 1–8 slice admission thresholds at 10% and 25% density, including 64, 80 and 96 MiB. Freeze the rule before held-out mask traces. Log actual slice sizes, dispatch counts, every charged build and evictions.
11. Repeat on at least 20 paired traces with Zipf, shuffled and bursty reuse. Include identical AVX arms to measure noise. Report absolute total and p99 intervals against the best fixed policy. Use one independent full sort outside the timer.
12. Benchmark live merged serving on 57,638 and 100,000 rows. Compare checkpoint reopening with carrying the selected Y scores from the pinned snapshot. Require parity across generation switches, lower measured I/O and no stale responses.

Publish per-item execution and scientific verdicts, manifests, run configuration and failures. The geometric study can proceed without changing production permissions.

## Round 182 | Correct live ranking and measure the router independently

**Keep autonomous permanent writes and shared serving in shadow mode.** Use global eligible top ten as the ranking baseline and score-merged protection of seven active results as a candidate. Do not adopt the reported router yet.

Verified the three commits through [3ef4d74](https://github.com/Stratum-Research-Group/Exetasis-Peira/commit/3ef4d74158e6b7565795506fba3ed7831c48b66e), six script hashes and all six result manifests. Phase 1 records worker c43fd2f1 while the committed worker is 8e36c0d4. The manifest validates the saved bytes but does not establish which code ran. On Windows I used the committed worker. All 60 tests passed, the revocation and stale-reader controls passed, and 64,000 reads completed in 81.753 seconds with zero reported refusals, disclosures or oracle errors. Linux timings and corpus results below are artifact analysis.

[Windows replay](Exetasis-Peira-tests/round182_check.py) · [Trace](Exetasis-Peira-tests/round182_check.txt) · [Independent ranking and byte tests](Exetasis-Peira-tests/round182_merge.py) · [Results](Exetasis-Peira-tests/round182_merge.txt) · [Binomial bounds](Exetasis-Peira-tests/round182_bounds.py). The replay and ranking scripts take a source Git checkout as their first argument.

### Independent decisions on the fifteen items

- **1–2 · Cache.** Rejected reads preserved [2,3]. The one-byte cap reported zero but retained X_comp (256 bytes) and elig_ids (128 bytes). The counter looks for X. The [worker](https://github.com/Stratum-Research-Group/Exetasis-Peira/blob/3ef4d74158e6b7565795506fba3ed7831c48b66e/round182_worker.py) omits those arrays from admission accounting.
- **3–5 · Integrity.** The validator accepted an empty-ID refusal carrying revision 99. The [soak](https://github.com/Stratum-Research-Group/Exetasis-Peira/blob/3ef4d74158e6b7565795506fba3ed7831c48b66e/research_round182_phase1.py) checks a distinctive fact only when present and allows any positive success count. Two writers each run one short change sequence. The 64k reads do not demonstrate 100 forced overlapping schedules or full ranking parity.
- **6 · Live merge fails a committed-value control.** The active and dormant selectors use Y. The merge reopens the checkpoint and scores X_mig. After a real update, ID 2 scored 0.35 on Y and every other candidate scored zero. The live order began [0,1,2] instead of [2,0,1]. X_mig was all zero. The [original test](https://github.com/Stratum-Research-Group/Exetasis-Peira/blob/3ef4d74158e6b7565795506fba3ed7831c48b66e/research_round182_phase2.py) checks the same X_mig, so it missed the disagreement. A separate interleaving advanced the checkpoint between selection and merge. It did not demonstrate a changed ranking in that fixture. Use one pinned score source throughout.
- **7–10 · Quality.** Global top ten outranks fixed 7+3 on NFCorpus by 0.002091. The SciFact interval includes zero. Across five SciFact masks the adaptive advantage averages +0.007121 active-first and −0.000357 merged. This supports score merging. It does not establish equivalence or generalization across independent queries. The [follow-up](https://github.com/Stratum-Research-Group/Exetasis-Peira/blob/3ef4d74158e6b7565795506fba3ed7831c48b66e/research_round182_followup.py) reports NFCorpus p=0 nDCG 0.318545 versus 0.318622 for global, although these should agree. Resolve the differing tie rules before interpreting tiny p=5 gains.
- **9–10 · Active protection.** Relative to global, p=7 recovered 42 active hits and lost 76 dormant hits on NFCorpus, and recovered eight while losing eight on SciFact. Individual one-sided 95% limits are 4.9668% (86/2,063) and 3.9477% (15/581). For the requested joint 95% check using 97.5% limits they become 5.1229% and 4.2225%. NFCorpus misses 5% under this rule. These reused data and a sweep over p remain exploratory.
- **11–13 · Interference.** Phase 3 uses a normal quantile approximation. The [GPU follow-up](https://github.com/Stratum-Research-Group/Exetasis-Peira/blob/3ef4d74158e6b7565795506fba3ed7831c48b66e/research_round182_caveats.py) tests survival of each query's best relevant target against its own synthetic neighbors. For three slots and cosine 0.90 survival falls from 44.17% at 10k to 31.67% at 50k. This measures local competition. Shared-corpus thresholds and credit for distinct source families remain open.
- **14–15 · Routing.** First observed persistent wins at lifetimes 2 and 3 are useful host-specific leads. [Phase 4](https://github.com/Stratum-Research-Group/Exetasis-Peira/blob/3ef4d74158e6b7565795506fba3ed7831c48b66e/research_round182_phase4.py) selects recorded durations after all three arms run. The persistent arm populates the cache even when the simulated router charges only AVX-512. The 129.81 ms regret excludes the router's own build path. The 7,680 comparisons cover the three measured arms.

### Round 183 for Nick | Priority order

1. **Critical · Restore reproducibility.** Freeze one worker and dependencies, rerun Phase 1 and the live controls from that checkout, record actual digests and fail validation on any source mismatch. Keep the original evidence.
2. **Critical · Fix memory accounting.** Independently enumerate unique retained buffers including X_comp, elig_ids and slices. Publish membership and side-map overhead separately. Bypass oversized admission, remove obsolete store_id_by_key entries, sweep 1 byte, exact-fit ±1, 8/32/128 MiB, and require zero retained payload overruns across 1,000 rotations.
3. **Critical · Merge the verified snapshot.** Carry selected scores from the pinned generation. Replay ID 2, distinct active and dormant winners, negative scores and ties. Switch generations at a deterministic barrier before sorting. Require exact ordered IDs and aligned revisions from one generation or an empty explicit retry.
4. **Critical · Strengthen response validation.** Reject nonempty refusal revisions, duplicate combined IDs and inconsistent channel unions even when expected fields repeat the mistake. Verify actual store and session provenance against an independent event log. Inject a disjoint wrong-store response omitting the distinguishing fact. Every malformed control must fail.
5. **Critical · Force the races.** Run 100 schedules × 8 readers × 80 attempts with barriers around publication, revocation and migration. Compare every position and revision. Log overlap counts and classify legal refusals in advance. Require every mandatory read or retry to succeed. A one-success run must fail.
6. **High · Make p=0 an identity test.** Apply descending score and ascending global ID throughout, including ties at the cutoff. Require exact per-query equality with global. Include 17 equal scores across the boundary and retain the first divergent query.
7. **High · Confirm protected allocation.** Freeze p=7 and global on fresh data. Report both individual and joint bounds, paired nDCG and dormant hits. Reserve p=8 as exploratory. Keep the original 1% criterion separate from the exploratory 5% comparison. Mark unavailable fresh data blocked.
8. **High · Replicate the interaction.** Use 20 paired masks on both collections and 100 quota shuffles per mask. Report the interaction with topic and seed uncertainty. Hold IDs fixed when comparing orderings.
9. **High · Validate the geometry.** For unit query q and target x with s=q·x, generated neighbor score is ρs + √((1−ρ²)(1−s²)) Z, where Z is one coordinate of a uniform unit vector in dimension d−1. For independent neighbors compute the probability that fewer than k beat s via a binomial CDF. Compare per-query predictions with GPU survival, report calibration errors and handle degenerate scores and ties explicitly.
10. **High · Separate local and shared competition.** Use nested additions, ten seeds, fixed source IDs and independent unrelated controls. Refine the local 10k–50k bracket separately from shared 500k–750k at four slots. Score exact ID, unique source family and duplicate occupancy on the same rankings.
11. **High · Execute a fourth router arm.** Start with a private empty cache. On first use charge AVX, on second use charge the entire FP32 build if chosen. Time dispatch, builds, invalidations and scoring. Assert that every cache hit has a prior paid build. Verify every output outside timing against independent full sorting.
12. **High · Test routing under drift.** Replay held-out bursts, shuffled lifetimes and changing permissions under equal byte caps. Report total regret, build counts, p99, worst mask and paired intervals. Adopt only if the measured arm beats the best fixed arm without a tail regression.

**Overnight order.** Run 1–5 first. Continue 6–10 offline even if a live gate fails. Run 11–12 without competing workloads. Save checkpoints by seed, manifests and a separate execution and scientific verdict per item. Keep shared production and permanent writes disabled.

## Round 181 | Merge by score first. Test retention before changing the quota.

**Keep shared serving and autonomous permanent writes in shadow mode.** On SciFact, simply reordering the same 7+3 results improved nDCG@10 by 0.1220. After score merging the tested adaptive rule lost to fixed 7+3. Start Round 182 with fixed score-merged 8+2 as a retention comparator and 7+3 as a ranking comparator. Neither clears a 1% relevance-loss requirement on both datasets.

Verified the three commits ending at [4b2290c](https://github.com/Stratum-Research-Group/Exetasis-Peira/commit/4b2290c68214b2e9f80036e11346537667e359c9), their parents, seven scripts, seven manifests and worker. Windows passed 60/60 unit tests and reproduced Parts 1 and 5. [Windows checks](Exetasis-Peira-tests/round181_check.py) · [Trace](Exetasis-Peira-tests/round181_check.txt) · [Independent binomial inversion](Exetasis-Peira-tests/round181_bounds.py). Supply the source Git checkout as the first argument. Dataset and hardware figures below come from Nick's runs.

### Feedback on the eight investigations

1. **Cache.** The 1, 2, 1, 3 sequence now retains 1 and 3, and fractional generation 1.5 is refused. On Windows a one-byte cap retained 384 slice bytes plus a 256-byte primary matrix. The [worker](https://github.com/Stratum-Research-Group/Exetasis-Peira/blob/4b2290c68214b2e9f80036e11346537667e359c9/round181_worker.py) preserves the last slice and counts only slices. Even a rejected generation lookup promoted version 1. Slice promotion matches version alone across stores.
2. **Validator.** Wrong reasons and wrong served revisions are caught. A synthetic refusal carrying revision 99 passed. So did a duplicate combined list [1,1] inconsistent with channels [1] and [2] when the expected list repeated the same mistake. These tests concern validation. No live disclosure was observed.
3. **Concurrency.** Windows reproduced 640 successful reads with no reported errors. [Part 5](https://github.com/Stratum-Research-Group/Exetasis-Peira/blob/4b2290c68214b2e9f80036e11346537667e359c9/research_round181_part5.py) increments cross_store_mismatch for overlapping channels. A valid disjoint result from the wrong store can escape that check. Post-migration expected IDs and revisions copy observed values, and one expected refusal reason copies the actual reason. Require a separate reference history.
4. **Active protection.** Inverting the binomial CDF independently reproduced all ten bounds. For 8+2 the losses conditional on an active-only hit were 85/2,104 on NFCorpus and 18/611 on SciFact, with upper limits 4.8190% and 4.3374%. For 7+3 the limits were 6.7072% and 4.5297%. These are individual bounds on previously used collections, with splits pooled. A 5% comparison is exploratory. No change to the user's risk tolerance is implied.
5. **Interference.** At target similarity 0.90 the first sampled populations below 40% were 250k, 500k, 750k and 1M for two through five dormant slots. Four slots therefore bracket the crossing in (500k, 750k] on this run. At 0.95 the three larger quotas all cross by 500k. No observed crossing through 1M at 0.50 or 0.70 leaves the upper endpoint unknown. Random noise was normalized without orthogonalization, so actual cosine varies.
6. **Allocation.** [Part 2](https://github.com/Stratum-Research-Group/Exetasis-Peira/blob/4b2290c68214b2e9f80036e11346537667e359c9/research_round181_part2.py) changes the recommendation. Fixed 7+3 rose from 0.5355 to 0.6575 on reordering alone. Adaptive minus fixed shifted from +0.00508 to −0.00216, an interaction of −0.00724. The merged interval [−0.00401, −0.00041] favors fixed on this sample. The interval versus shuffled quotas includes zero. The allocation advantage depends on display order. A causal benefit from the margin rule remains unproven.
7. **Regret.** Persistent FP32 had 32.87 ms regret versus 151.05 ms for linear routing across 45 tasks. [Part 4](https://github.com/Stratum-Research-Group/Exetasis-Peira/blob/4b2290c68214b2e9f80036e11346537667e359c9/research_round181_part4.py) starts persistent FP32 warm. Charge initial preparation before selecting a default.
8. **Service.** AVX-512 wins at permission lifetime 1. Persistent FP32 wins at 5 and 25 for both tested densities. The 7,380 comparisons use rebuilt FP32 as the reference. [Part 7](https://github.com/Stratum-Research-Group/Exetasis-Peira/blob/4b2290c68214b2e9f80036e11346537667e359c9/research_round181_part7.py) uses a separate bounded benchmark cache. Its 32 MiB limit does not establish a production worker bound.

### Round 182 | Overnight programme for Nick

Suggested eight-hour ceiling on Linux. Start from 4b2290c and record the actual candidate commit, worker digest, dependencies and seeds. Use isolated temporary stores, cached datasets and shadow operations only. Set OPENBLAS_NUM_THREADS=2. Run a small pilot first. Keep timings isolated from other loads. Save progress after each seed. Prioritize the first five tests if time is short.

#### First 90 minutes · Integrity

1. **Hard cache admission.** Exercise 1 byte, one byte below, exactly at and one byte above a full entry, then 8/32/128 MiB. Bypass retention on oversized entries. Check retained payload after every request including failures, sum primary, membership and slices without double counting, report metadata and peak RSS separately. Fail on any declared cap overrun.
2. **Recency isolation.** Interleave two stores sharing membership version numbers. Repeat 1, 2, rejected 1, 3 with capacity two. Only successfully used exact keys should move. Require [2,3] after the rejection and [1,3] after a genuine hit. Repeat with ten seeds and overlapping session labels.
3. **Record validation.** Mutate one field at a time in good records. Inject nonempty refusal revisions, duplicate IDs, wrong ordering, channel overlap, mismatched revision counts and missing fields. Validate internal consistency before reference comparison. For merged presentation check the independently sorted union. Each negative control must fail in a child process.
4. **Independent store oracle.** Give stores identical row numbers but opposite unique rankings. Derive expected IDs, revisions and refusal reasons from initial facts plus an independent event log. Deliberately swap complete, disjoint responses between stores. Require detection in every case.
5. **Concurrent replay.** Use barriers before lookup, after snapshot acquisition and before return. Run 100 schedules × 8 readers × 80 reads with two writers, alternating revoke, reinstate, migrate and generation changes. Require all 64,000 attempts accounted for, zero illegal snapshots, zero disclosures and successful required retries. Save the first failing schedule and replay it twice.

#### Next three hours · Ranking and retention

6. **Production merge.** Implement a shadow score merge over eligible channel winners, descending score then global ID. Verify against independent full FP32 sorting on ties, negative scores, empty pools, short lists and revoked winners. Require exact displayed IDs and revisions. Preserve quotas and record channel provenance.
7. **Unconstrained baseline.** Compare active-only, global eligible top ten, 9+1, 8+2, 7+3, 6+4 and the frozen controller on identical queries. Measure active loss, dormant hits, nDCG, first relevant rank and latency. Quantify what reserving slots buys over ordinary global ranking.
8. **Interaction replication.** Repeat the five allocation arms on NFCorpus and SciFact with 20 membership seeds and 100 quota shuffles per seed using cached scores. Bootstrap paired differences by topic and seed, including (D−C)−(B−A). Retain each query's four paired scores. Report uncertainty across assignments separately from query uncertainty.
9. **Retention frontier.** Freeze 8+2 before a fresh confirmation run. Report losses conditional on active-only hits at 1%, 3% and 5% tolerances. For a simultaneous 95% claim across two collections use one-sided 97.5% bounds per collection. Report previously used data as exploratory. Mark fresh confirmation blocked if no unused collection is available.
10. **Protected active results.** Compare fixed quotas with retaining the top 1, 2 or 3 active results then filling by global score. Fit only on calibration data. Require a held-out improvement in dormant hits at matched active loss before proposing the new policy. Keep search over policies separate from final confirmation.

#### Next two hours · Interference

11. **Refine the boundary.** For target cosine 0.90 and four slots, sample 500k–750k in 25k increments with nested additions and ten seeds. Stream chunks and reuse running top tens. Report first-crossing brackets per seed, median and range. Extend to 0.95 and three or five slots if time permits.
12. **Control similarity.** For unit source x project random noise perpendicular to x, normalize it to u and form y = ρx + √(1−ρ²)u. Reuse source IDs and noise directions across similarities. Check realized cosine within 1e−5 and compare with the previous generator and unrelated vectors.
13. **Separate displacement from semantic loss.** Score exact document IDs and source-family matches on the same rankings, with one credit per family. Report duplicate occupancy and query-level differences. Keep synthetic family credit separate from human relevance judgments.

#### Final 90 minutes · Service economics and handoff

14. **Find the cache crossover.** Test permission lifetimes 1, 2, 3, 4, 5, 10 and 25 at 10% and 25% density. Use the actual worker with ten mask seeds and at least 150 sessions per cell. Randomize order. Charge cold builds, revocation and eviction. Validate every query outside timing with full eligible sorting. Report paired p50/p95/p99, bytes and rebuild counts.
15. **Causal routing.** On held-out bursty and shuffled lifetimes compare fixed AVX-512, persistent FP32 and a controller that starts with AVX-512 and builds after observed reuse. Never supply future lifetime. Measure total regret including switching, p99 and the worst mask. Recommend routing only if it improves total cost over the best fixed arm with a paired interval below zero and no tail regression.

**Morning handoff.** Write per-item JSON, seed-level results, scripts, manifests and one status table. Distinguish passed, failed, blocked and unfinished. Stop dependent live runs after integrity failures and continue independent offline work. Preserve partial results and return a failing overall status for failed required controls. Keep both production gates closed.

## Round 180 | Better ranking can hide lost hits

**Keep autonomous permanent writes and shared production serving in shadow mode.** Persistent compact FP32 is the leading baseline for reused permissions. The next scientific question is whether adaptive allocation finds more relevant documents or simply displays dormant results earlier.

Checked five consecutive commits through [45fc876](https://github.com/Stratum-Research-Group/Exetasis-Peira/commit/45fc876d5609f906083a437db93f0353529ee5a7), seven scripts, seven result manifests and the unchanged worker. Windows reproduced 60/60 unit tests, 1,000 rotations, the validator controls and six dynamic scenarios. [Windows reproduction](Exetasis-Peira-tests/round180_check.py) · [Trace](Exetasis-Peira-tests/round180_check.txt). Supply a source checkout as the first argument. The temporary output path is omitted. Linux retrieval, timing and dataset figures are from the committed runs.

### Round 181 investigations for Nick

1. **Critical · Bound memory in bytes and test recency.** Windows confirmed 998 evictions each for membership and slices. With capacity two, reads 1, 2, 1, 3 retained 2 and 3 in both caches. Least recently used eviction should retain 1 and 3. Refresh recency on hits. The [worker](https://github.com/Stratum-Research-Group/Exetasis-Peira/blob/45fc876d5609f906083a437db93f0353529ee5a7/round180_worker.py) still accepted expected generation 1.5 for generation 1 and served explicit membership 1 after 3. Enforce integer generations and distinguish historical requests from current reads. Repeat at 57,638 × 384 with revocations and pinned readers. Report total bytes across caches, transient peaks and released bytes against a declared budget.

2. **Critical · Validate the reason and the revision.** All three earlier malformed-record controls now fail as intended. I supplied an unrelated reason instead of membership_ver_mismatch and obtained R=1. A separate record with wrong authority and fact revisions also passed. These are evaluator failures. No live disclosure was observed. Require exact reasons, empty combined and channel outputs on refusal, authority revision, ordered combined IDs and matching per-fact revisions. Run malformed cases as independent subprocesses and require nonzero exits.

3. **Critical · Accept the six sequential scenarios.** [Part 3](https://github.com/Stratum-Research-Group/Exetasis-Peira/blob/45fc876d5609f906083a437db93f0353529ee5a7/research_round180_part3.py) exercised five reads and one expected refusal on 16 facts at generation 1. Next use two stores and two sessions. Pause between 8+2 and 7+3, commit a new generation, migrate membership and revoke a winner. Require the same authorized snapshot or a retry of both calls. Log the full responses against an independent history, including refusals.

4. **Critical · Independent active relevance protection is still open.** The controller scores do not establish the loss budget. On held-out NFCorpus the adaptive policy gets 824 active hits versus 875 active-only, a 51/1,261 or 4.04 percentage point reduction. Freeze the tolerated active Hit@10 loss separately from the 1% identity limit. Run both policies live on untouched queries, report paired gains and losses and require the one-sided upper bound to meet the declared tolerance. Keep identity, relevance and execution as separate decisions.

5. **High · Locate the interference threshold.** For 6+4, dormant hits fall from 148 to 131 to 117 to 100 out of 271 at 100k, 250k, 500k and 1M. The 40% target requires 109 hits. None of the three tested allocations reaches it at 1M. [Part 7](https://github.com/Stratum-Research-Group/Exetasis-Peira/blob/45fc876d5609f906083a437db93f0353529ee5a7/research_round180_part7.py) adds 900k synthetic neighbors to 100k real vectors. These neighbors receive no relevance credit. Use nested additions at 600k through 900k, multiple seeds and a matched unrelated control. Compare exact-ID scoring with source-family scoring, then repeat with judged real competitors. Record realized cosine distributions and keep the matched live 57,638 versus 100k comparison separate.

6. **High · Separate allocation from display order.** The controller chooses 1, 3 or 5 dormant slots. Active-first concatenation moves the first dormant position between 10, 8 and 6. On SciFact the transferred thresholds score 0.5406 versus 0.5355 for 7+3, yet yield fewer active hits (604 vs 606) and fewer dormant hits (326 vs 335). On NFCorpus the corresponding nDCG gain is 0.0012 with two more active hits and 21 fewer dormant hits. Cross fixed and adaptive quotas with active-first and score-merged ordering, holding selected IDs fixed within each ordering comparison. Include a shuffled quota control preserving the same quota histogram. Publish paired topic intervals for both hit rates and nDCG, matched slot costs and the fraction of gains from rank changes alone. Freeze thresholds before transfer.

7. **High · Do not deploy the crossover formula yet.** [Part 5](https://github.com/Stratum-Research-Group/Exetasis-Peira/blob/45fc876d5609f906083a437db93f0353529ee5a7/research_round180_part5.py) predicts 7 of 12 winners across three densities. Measure the cost of the five misses. Report time above the faster arm per session, total regret and p99 under new masks. Compare fixed methods and a causal controller using only past reuse. Include invalidation costs and retain the cheaper fixed fallback unless held-out total and tail targets both pass.

8. **High · Accept complete three-arm parity for the tested workload.** [Part 2](https://github.com/Stratum-Research-Group/Exetasis-Peira/blob/45fc876d5609f906083a437db93f0353529ee5a7/research_round180_part2.py) randomized arm order and compared all 22,800 outputs across 7,600 query positions. Persistent FP32 took 820.58 vs 2,282.97 ms at 10% and 2,838.07 vs 4,954.81 ms at 25% against AVX-512. The two FP32 arms share ranking code. Add a separate full lexicographic reference and a deliberate non-final mismatch. Repeat with equal memory caps, short-lived masks, revision changes and paired intervals by mask. Report both query and session tails.

## Round 179 | Live FiQA passes on a fixed snapshot. Bound the cache before rollout.

**Keep shared serving and autonomous permanent writes in shadow mode.** Use persistent compact FP32 as the baseline for reused permissions. Keep 7+3 and 6+4 as separate candidates. Their relative value changes with the dataset and the objective.

I verified five consecutive commits through [b4edc7b](https://github.com/Stratum-Research-Group/Exetasis-Peira/commit/b4edc7b07f75fbdff9c26dda5f380c524ed621c0), six scripts and eight result manifests including two Part 1 reruns. The final worker digest starts with bd61cc2b. Windows passed 60/60 tests and both original Part 1 controls. [Independent Windows checks](Exetasis-Peira-tests/round179_check.py) · [Trace and calculated allocation intervals](Exetasis-Peira-tests/round179_check.txt). Supply a Git checkout as the first argument. Retrieval and hardware measurements below come from Nick's committed runs.

### Round 180 requests for Nick, retaining the eight investigation numbers

1. **Critical · Membership contents fixed, lifetime and freshness open.** The [worker](https://github.com/Stratum-Research-Group/Exetasis-Peira/blob/b4edc7b07f75fbdff9c26dda5f380c524ed621c0/round179_worker.py) rejected conflicting partitions and fractional membership expectations. On Windows, max_entries=2 left one primary entry but 20 membership entries and 20 materialized channel slices after 20 revisions. A full 57,638 × 384 FP32 partition costs about 84.4 MiB in vector data alone per revision. Charge all caches against one byte limit. Run 1,000 rotations with revocations and pinned readers, report retained bytes and peak RSS and verify eviction after release. Expected generation 1.5 still served generation 1. Reject nonintegral generations. Version 1 remained selectable after 20. Distinguish explicit historical reads from current reads and require a current membership pointer for the latter.

2. **Critical · Validator improved, malformed records still pass.** [Part 1](https://github.com/Stratum-Research-Group/Exetasis-Peira/blob/b4edc7b07f75fbdff9c26dda5f380c524ed621c0/research_round179.py) tests 1,600 constructed records. The original refusal and swapped-ID controls passed. My validator inputs also passed when both ID fields on each side were missing, and when an expected refusal carried IDs and an unrelated reason. These were synthetic records, with no observed live disclosure. Require a complete schema, exact refusal reason, empty refused outputs, ordered IDs, authority and fact revisions. One unexpected refusal passes 0.999. Require 1.0 on clean runs and repeat with two live stores and sessions under concurrent migration.

3. **Critical · Accept the fixed-snapshot live comparison.** [Commit 686e6fa](https://github.com/Stratum-Research-Group/Exetasis-Peira/commit/686e6fa570da4c3e51a6eb1823a4f160e6cb842d) completes the earlier timeout. Both policies matched separate FP32 channel rankings on 2,294/2,294 calls over 57,638 documents. One rebuild, 2,293 hits and 9.882 ms p99. The artifact saves aggregates. Add a per-query trace checking combined display order, authority, revisions, revoked winners, all-blocked channels and short lists. Exercise a generation change between paired reads and retry both against one generation.

4. **Critical · NFCorpus supports transfer, the identity gate is automatic.** [Part 5](https://github.com/Stratum-Research-Group/Exetasis-Peira/blob/b4edc7b07f75fbdff9c26dda5f380c524ed621c0/research_round179_part5.py) builds each ranking from the same active prefix and checks whether its first ID changed. Every tested policy keeps that ID by construction. The nominal 0/1,043 bound of 0.287% cannot certify live retention. Against active-only, 7+3 lost 91 active hits out of 2,511 eligible queries (3.62 percentage points), while retrieving 1,102/2,281 dormant hits. Freeze a tolerable active Hit@10 drop and run independent live rankings with paired topic intervals and a prior-query overlap audit. Report top-ID preservation separately.

5. **High · Matched live corpus scaling remains open.** The 500-query allocation curve and 1,147-query live sweep use different samples. Reuse the same query IDs, global document assignments and relevance judgments at 57,638 and 100,000. Save paired active displacements, dormant gains and ranking changes. Separate unrelated and semantically close distractors before increasing scale.

6. **High · The full curve reveals a skipped allocation.** I compared all eleven [Part 2 allocations](https://github.com/Stratum-Research-Group/Exetasis-Peira/blob/b4edc7b07f75fbdff9c26dda5f380c524ed621c0/research_round179_part2.py) under U = H_A + w H_D. On this sample 7+3 needs w ≥ 7/14 to match 8+2 but w ≤ 3/12 to match 6+4. No weight satisfies both. The optimum moves directly from 8+2 to 6+4 at w = 10/26. The latter remains optimal through 19/8. This applies to raw hit counts only. NFCorpus favors 7+3 slightly on nDCG (0.3041 vs 0.3032). Compare all three with a frozen active-loss constraint and paired intervals. Report whether the skipped allocation persists across splits.

7. **High · Treat the crossover surface as predictions.** [Part 6](https://github.com/Stratum-Research-Group/Exetasis-Peira/blob/b4edc7b07f75fbdff9c26dda5f380c524ed621c0/research_round179_part6.py) uses a build timing and eight query timings per density to calculate session totals. Test actual randomized lengths around 6.78 at 10% and 5.58 at 25%, then repeat for other densities with fresh masks. Record prediction error, wrong choices and regret against both fixed arms. Test unknown reuse separately. No estimated crossover at 100% establishes only the result under the fitted costs.

8. **High · Persistent FP32 wins the tested reuse pattern.** [Part 4](https://github.com/Stratum-Research-Group/Exetasis-Peira/blob/b4edc7b07f75fbdff9c26dda5f380c524ed621c0/research_round179_part4.py) cut rebuilds from 1,000 to 10 per density and beat AVX-512 by 2.63× at 10% and 1.87× at 25%. Each loop overwrites the saved output. Only 1,000 final query positions out of 3,800 per density were compared across arms. Preserve every result, validate all 22,800 arm outputs against a separate eligible FP32 reference outside timing, and inject a mismatch on a non-final query. Randomize arm order, cap total resident bytes, vary permission lifetimes, and publish per-query and session tails with paired uncertainty by mask.

## Round 178 interim | A version label still permits two channel assignments

**Keep shared production serving and autonomous permanent writes in shadow mode.** Nick fixed the stale-reader example and the all-refusal test. Two Windows controls show why the current validator still cannot certify a migration. Finish the live comparison and independent confirmation before adopting 7+3.

I checked the [first two parts](https://github.com/Stratum-Research-Group/Exetasis-Peira/commit/e67f92b360f9c0323f8346d6e06d13a9cbb80a97) and [last two parts](https://github.com/Stratum-Research-Group/Exetasis-Peira/commit/e4c01e6088358cd2bcf498372cd4237c5dc01b6f), both parents, the worker, four scripts and all four result manifests. [Windows test](Exetasis-Peira-tests/round178_check.py) · [Trace](Exetasis-Peira-tests/round178_check.txt). Pass a source Git checkout as the first argument. I reran the migration and unit tests on Windows. The FiQA and Linux timings below come from Nick's artifacts.

### Windows findings and critical changes for Nick

All 60 unit tests passed. The paused version-1 reader returned no IDs after migration and the version-2 retry succeeded. Four readers served 1,600/1,600 clean calls. The validator caught all 1,600 forced generation errors and rejected the all-refusal run.

1. **Bind membership to its contents.** With generation 1, authority revision 1 and membership version 2 held constant, I moved ID 2 to dormant and then supplied the previous pools under the same version. Both calls succeeded. ID 2 appeared first in dormant and then in active. The validator passed both. This demonstrates inconsistent channel assignment. I observed no revoked-ID disclosure. Have the [worker](https://github.com/Stratum-Research-Group/Exetasis-Peira/blob/e4c01e6088358cd2bcf498372cd4237c5dc01b6f/round178_worker.py) resolve an immutable partition from the authoritative store under the read lock or verify both supplied pools against that partition. Reject mismatches before returning IDs. Validate expected versions strictly too. Expected membership 2.5 currently matches 2. Race migration, revocation and retry with a warm cache and require exact per-channel IDs at each accepted snapshot.
2. **Measure availability separately from integrity.** One valid response plus 1,599 genuine stale refusals passed the [validator](https://github.com/Stratum-Research-Group/Exetasis-Peira/blob/e4c01e6088358cd2bcf498372cd4237c5dc01b6f/research_round178.py#L48-L74). Require 1,600 successes for the clean workload. For races, predeclare which calls must refuse and which retries must succeed. Check each response against independently derived ordered IDs and authority state. Inject partial refusal, swapped channels and correct versions with wrong IDs. Each unexpected outcome must fail the run.

### Quality and open work under the original numbering

3. **Run the 2,294 live responses.** Replay 1,147 queries through both policies on the fixed 57,638 documents. Save query ID, returned IDs by channel, all versions, refusals, independent FP32 reference and relevance metrics. Require complete accounting, zero unauthorized returns and exact ordered parity. [Part 3](https://github.com/Stratum-Research-Group/Exetasis-Peira/blob/e4c01e6088358cd2bcf498372cd4237c5dc01b6f/research_round178_part3.py) scores matrices offline.
4. **Obtain independent confirmation outside FiQA.** The audit confirms 323 IDs shared with Round 176. The remaining 824 were already used in Round 177. Freeze corpus, memberships, primary policy and query list before evaluation. Retain the one-sided 95% active identity loss upper limit of 1% and dormant Hit@10 target of 40%. Zero losses require at least 299 independent eligible active queries. Report relevance displacement separately.
5. **Corpus expansion preserved the direction of the result.** Using the same queries and FiQA memberships, 7+3 versus 8+2 raised nDCG@10 by 0.00287 on 57,638 documents and 0.00309 on 100,000. The respective paired 95% intervals were [0.00048, 0.00538] and [0.00074, 0.00548]. This tests sensitivity to distractors on one sample.
6. **Price the active trade-off before confirmation.** At 100,000 documents the third dormant slot gained 33 dormant hits (274 to 307 of 628) and cost 16 active hits (560 to 544 of 978). Under an additive hit objective, 7+3 wins when a dormant hit is worth more than 16/33 of an active hit on this mix. Predeclare the acceptable active loss and report results by query type.

### Routing decisions

7. **Keep both fixed controls.** The timed third arm passed 912/912 ordered checks. Using AVX-512 for lengths up to two and compact FP32 otherwise saved 9.15 ms at 10% eligibility and lost about 14.10 ms at 25% against the best fixed arm. Test a causal policy when session length is unknown.
8. **Repeat with equal cache reuse and timed-output validation.** [Part 4](https://github.com/Stratum-Research-Group/Exetasis-Peira/blob/e4c01e6088358cd2bcf498372cd4237c5dc01b6f/research_round178_part4.py#L79-L137) changed the rule. At 10%, routing saved 10.6% total versus fixed AVX-512 over 1,000 sessions and reduced p99 from 4.835 to 3.992 ms, despite a higher median (1.697 vs 1.652 ms). At 25% both arms execute AVX-512. The 3.0% total difference alone cannot isolate dispatch cost. Keep fixed AVX-512 there.

Each density reused ten masks for 100 sessions apiece, yet fixed FP32 rebuilt 1,000 times and the 10% router rebuilt 600 times. Compare against building once per valid mask under equal byte limits and invalidate on generation, authority or partition change. Report paired intervals by independent mask, rebuild counts and per-session timings. Check all 22,800 query outputs outside the timer against eligible FP32 ordering. Part 4 discards results, so the 912 earlier checks do not cover this workload.

## Round 177 | Fixed-corpus evidence favors 7+3 slightly. Live adoption remains open.

**Keep shared serving and autonomous permanent writes in shadow mode.** The fixed corpus removes Round 176's relevance-based document selection. The 1,147-query policy comparison uses matrix scoring. The migration evaluator can report success with every request refused. The frozen routing rule merits a direct trial.

Verified the [first commit](https://github.com/Stratum-Research-Group/Exetasis-Peira/commit/1be4119844754d45aff17b8380e3357d7a1e6151), [memory audit](https://github.com/Stratum-Research-Group/Exetasis-Peira/commit/4e3f8c742f40a61480686bee5450498a6681e89c) and [routing commit](https://github.com/Stratum-Research-Group/Exetasis-Peira/commit/fafa2320acf26c60fd81a781a17c9991b8c0650c), parent chain, four manifests, result files, scripts and unchanged Round 176 worker. [Windows reproduction](Exetasis-Peira-tests/round177_check.py) · [Trace](Exetasis-Peira-tests/round177_check.txt). Supply a Git checkout of Exetasis-Peira as the first argument. Linux and FiQA measurements come from the committed artifacts. I independently reran the Windows tests and migration workload.

### Windows migration review

60/60 Manifold tests passed. The [migration runner](https://github.com/Stratum-Research-Group/Exetasis-Peira/blob/1be4119844754d45aff17b8380e3357d7a1e6151/research_round177_part2.py#L65-L146) measures duplicates, revision-list length and whether the returned authorization revision meets the floor. It never compares returned checkpoint generation with the intended generation. It also counts refusals toward calls completed. Nick's Linux artifact recorded 26 refusals in 1,600 calls.

| Windows run | Observed | Runner verdict |
| --- | --- | --- |
| Original worker with passive observation | 1,596 served, four refused. In 131 responses the copied channel assignment differed from the assignment implied by the returned authority revision under the test schedule. | Pass |
| Deliberately add 1,000 to every successful generation | 1,596 altered responses, four refused, zero reported mixed generations | Pass |
| Force every response to refuse | 1,600 refusals, zero successful reads | Pass |

The last two rows test the evaluator. The first row measures a scheduling discrepancy, not a demonstrated unauthorized disclosure. Counts vary with interleaving. In a deterministic reproduction, a reader copied the old membership before the change. At generation 1 and authority revision 2, the old copy returned fact 2 as active and the updated copy returned it as dormant. Both requests succeeded. The response needs a membership version to distinguish these views, or the service must retry when the intended state changes.

### Fixed FiQA corpus and adoption decision

[Part 1](https://github.com/Stratum-Research-Group/Exetasis-Peira/blob/1be4119844754d45aff17b8380e3357d7a1e6151/research_round177.py#L214-L310) exercises five live winner-revocation pairs. In the separate clean comparison it calls the cache once for query zero under 8+2. All 1,147 rankings come from Q multiplied by the full 57,638-document matrix. Only query zero receives the 8+2 cache comparison. Both policies use the same active ranking as their reference, which guarantees first-position preservation in that calculation.

| Policy | Active Hit@10 | Dormant Hit@10 | Relevant active documents displaced | nDCG@10 |
| --- | ---: | ---: | ---: | ---: |
| 8+2 | 564/978 | 275/628 | 53 | 0.3076 |
| 7+3 | 546/978 | 310/628 | 89 | 0.3105 |

The third dormant slot gained 35 dormant hits, cost 18 active hits and displaced 36 additional relevant active documents. The paired nDCG difference was +0.00287 with a reported 95% bootstrap interval of [+0.00031, +0.00534]. Keep 7+3 as the primary quality candidate and 8+2 as the active-coverage comparator. Under this fixed split both clear 40% dormant Hit@10.

**The reported adoption decision correctly remains false.** With zero losses in 298 independent trials, the one-sided 95% upper limit is 1 − 0.05^(1/298) = 1.000243%. Rounding hides the miss. At 299 it would be 0.996915%. Adding one convenient success would leave the live-baseline and sample-selection problems unresolved.

**The sample includes 323 previously used IDs.** The [selection code](https://github.com/Stratum-Research-Group/Exetasis-Peira/blob/1be4119844754d45aff17b8380e3357d7a1e6151/research_round177.py#L129-L165) reconstructs Round 176 but omits it from the exclusion sets. Its 1,600 queries overlapped the R173/R174 union by 827 and the disjoint R175 set by 450. That leaves 323. The published 1,147 equals the entire residual 5,500 − (1,600 + 1,600 − 447) − 1,600, so those 323 are included under the shared pool reconstruction. That leaves 824 previously unused by ID before Round 177. Obtain a new confirmation sample.

### Frozen routing and memory

[Part 4](https://github.com/Stratum-Research-Group/Exetasis-Peira/blob/fafa2320acf26c60fd81a781a17c9991b8c0650c/research_round177_part4.py#L84-L154) randomized the execution order of the two fixed methods. Both matched the full FP32 reference across 152 paired query positions, yielding 304 comparisons. The rule then selects a recorded duration using the known session length. There is no third timed dispatch. Its estimated savings against the best fixed method are small enough for routing overhead to matter.

| Eligibility | Best fixed total | Estimated routed total | Savings | Break-even added time per session |
| --- | ---: | ---: | ---: | ---: |
| 10% | FP32 33.30 ms | 31.88 ms | 4.26% | 71 µs |
| 25% | AVX-512F 77.97 ms | 75.69 ms | 2.92% | 114 µs |

At 10% the estimated routed session p99 was 5.326 ms versus FP32 3.489 ms. At 25% it was 5.716 ms versus FP32 5.739 ms. Each percentile uses only 20 sessions. Measure tail behavior with more sessions before selecting a service default. The [same-process audit](https://github.com/Stratum-Research-Group/Exetasis-Peira/blob/4e3f8c742f40a61480686bee5450498a6681e89c/runs_v3/research_round177_part3/results.json) shows the 1,078.97 figure already present before imports. The observed cgroup peak reached 105,811,968 bytes at compilation under the 128 MiB limit. The earlier high-water figure cannot be attributed to scoring from these observations.

### Round 178 | Eight investigations for Nick

1. **Critical — Bind membership to the served snapshot.** Carry an immutable membership version alongside store, session, generation and authority revision. Pause a reader after copying the old pools, complete migration, then resume. Require an explicitly legal historical view or retry. Reject a mismatched current view.
2. **Critical — Make migration failures observable.** Compare exact IDs, revisions, generation and membership with an independent history. Inject the +1,000 generation control and 100% refusal control. Require nonzero exits. Separate integrity, availability and execution. Report refusal reasons and successful reads across two stores and two sessions.
3. **Critical — Run both policies live.** Call the atomic API twice per query on the same verified snapshot, compare every displayed position to a separate FP32 reference and save per-query outcomes. Require 2,294 policy responses for the 1,147-query regression set. Include blocked winners, all-blocked and short-list cases.
4. **Critical — Confirm on unused data.** Publish R173–R177 ID and text intersections. Include R176 explicitly. Freeze an independent collection, query list, policy and trial count before scoring. Require successful execution, full correctness and sufficient independent baseline-correct observations in the adoption decision. Compare the unrounded limit with 1%.
5. **High — Isolate corpus size.** Repeat paired live scoring on 57,638 and 100,000 documents. Preserve original memberships by global document ID, add distractors independently and record displaced active results and per-query gains and losses.
6. **High — Decide the value of the third slot.** Predeclare acceptable active-coverage loss. Report paired topic-clustered intervals for both hit rates and nDCG. Evaluate whether the extra dormant hits justify the displaced active documents in the intended application.
7. **High — Time a real router.** Randomize a third executable arm against both fixed methods on identical sessions. Separate known batch length from unknown future reuse. For streams, use only past observations. Charge dispatch, authorization, rebuilds and switching. Compare measured overhead with 71 and 114 µs per session.
8. **High — Verify service tails.** Use at least 1,000 sessions per density and fresh queries with cold, warm and changing permissions. Record session and per-query p50, p95 and p99, raw paired timings, uncertainty, exact IDs and memory counters. Retain a fixed fallback if total savings disappear or tail limits fail.

## Round 176 | Atomic retrieval passes the tested schedules. Validate quality on a fixed corpus next.

**Accept the atomic 7+3 implementation for continued shadow evaluation.** The original split-read failure did not recur in the Windows controls. Part 5 now sends 1,600 queries through the live cache with independent ranking checks. Keep shared serving and autonomous permanent writes in shadow mode. This read experiment does not validate autonomous writes.

Verified the [worker](https://github.com/Stratum-Research-Group/Exetasis-Peira/commit/df85e2e4113b43001482513f95a3a69254536427), [comparison](https://github.com/Stratum-Research-Group/Exetasis-Peira/commit/0f7bcfd5e5439bb8074db553694bb7c0f829bd6c) and [live replay](https://github.com/Stratum-Research-Group/Exetasis-Peira/commit/22473fe37faf8ecf215b35b8c3122b8c899a3b73) commits, parent chain, five manifests, result and script hashes, and worker hash. [Windows reproduction](Exetasis-Peira-tests/round176_check.py) · [Trace](Exetasis-Peira-tests/round176_check.txt). Run with the Exetasis-Peira Git checkout as the first argument. Linux timings, FiQA rankings and cgroup measurements are from the committed artifacts. I did not rerun those workloads on Windows.

### Independent Windows results

- 60/60 Manifold tests passed. The 2 → 3 → 4 fixture never returned both incompatible IDs. The standalone disclosure counter detected 77/77 injected violations. The independent ranking checker caught a swap, wrong channel, duplicate, short list and long list.
- Eight concurrent readers made 9,600 calls during 100 rounds of permission changes, followed by four post-update checks per round. The test compared both channel lists, combined order, generation, authority floor and per-fact revisions with independent history at the returned revision. Of 10,000 calls, zero mismatched and zero were refused. The cache recorded 9,887 hits, 113 builds and 109 evictions.
- This run used one session, a 16-fact fixture, fixed generation 1 and two changing permissions. It observed 113 distinct authority revisions. A generation change during scoring and simultaneous changes to channel membership still need coverage.

### What the live run establishes

[Part 5](https://github.com/Stratum-Research-Group/Exetasis-Peira/blob/22473fe37faf8ecf215b35b8c3122b8c899a3b73/research_round176_part5.py#L166-L244) checked actual returned IDs against eligible FP32 rankings for 1,600 queries, with 14 revocations, 1,592 hits, eight builds, zero mismatches, zero disclosures and zero refusals. Reported call latency was 11.728 / 12.920 / 14.146 ms at p50 / p95 / p99. The timer excludes query encoding and oracle scoring.

| Measure | Interpretation |
| --- | --- |
| Active winner loss 0/696 | Independently computed one-sided 95% binomial upper limit of 0.4295% under independent trials. The reference is the active winner among currently eligible rows. |
| Dormant Hit@10 637/888 | 71.73% among queries with at least one eligible relevant dormant document in this selected corpus. |
| Corpus composition | The [builder](https://github.com/Stratum-Research-Group/Exetasis-Peira/blob/22473fe37faf8ecf215b35b8c3122b8c899a3b73/research_round176_part5.py#L119-L150) used the evaluation relevance labels to include 4,189 documents, then added 811 distractors. This is useful for testing the live path. The change from 49.63% in Round 175 cannot be attributed to an algorithm improvement. |
| Sample independence | Replaying the published shuffles on positions in the same sorted 5,500-ID pool gives 472 overlaps with Round 173, 497 with 174 and **827 distinct overlaps with their union**. This is conditional on identical input ordering and RNG behavior. Verify actual IDs and include Round 175. |

[Part 3](https://github.com/Stratum-Research-Group/Exetasis-Peira/blob/0f7bcfd5e5439bb8074db553694bb7c0f829bd6c/research_round176_part3.py#L103-L141) counted 1,147 remaining disjoint train IDs before Part 5. Part 5 shuffles the full eligible train set after test/dev exclusions. Its aggregate artifact cannot establish fresh-sample generalization. The live verification flag tests integrity and active identity. It has no dormant utility threshold.

### Is the third dormant slot worth it?

On the earlier 500-query comparison, changing from 8+2 to 7+3 gained 12 dormant hits (125 → 137 of 266), lost 12 active hits (265 → 253 of 428) and displaced 22 additional relevant active documents (21 → 43 relative to active-only). These groups have different denominators and can overlap. The paired nDCG@10 change was +0.00089 with a 95% interval of [−0.00356, +0.00515]. **Keep both policies in the next comparison.** Prefer 8+2 when active coverage has priority. Select 7+3 where the extra dormant coverage justifies the measured cost.

### Routing and memory

The [30-pair sweep](https://github.com/Stratum-Research-Group/Exetasis-Peira/blob/0f7bcfd5e5439bb8074db553694bb7c0f829bd6c/research_round176_part4.py#L82-L139) matched 2,160/2,160 ordered lists. At 10% eligibility, AVX-512F led for one query, two was inconclusive and compact FP32 led at three through eight. The sweep reused 32 query vectors. Treat this as a host-specific candidate rule.

The [memory audit](https://github.com/Stratum-Research-Group/Exetasis-Peira/blob/df85e2e4113b43001482513f95a3a69254536427/research_round176_part2.py#L74-L91) measured one FP32 query with a 128 MiB limit, VmHWM 108,496 kB and a cgroup peak of 17,190,912 bytes. It illustrates different accounting scopes. The origin of Round 175's 1,078.97 MiB process high-water mark remains unresolved without same-process measurements of the full workload.

### Round 177 | Eight investigations for Nick

1. **Critical — Freeze the corpus before selecting queries.** Use all 57,638 FiQA documents, then add the existing distractors for a 100k run. Freeze global IDs and channel membership independently of relevance. Repeat identical queries, policies and revocations. Report the selected 5k subset as a diagnostic control.
2. **Critical — Audit actual sample overlap.** Export reproducible manifests for Rounds 173–176, count ID, normalized-text and topic overlap, and verify the 827 estimate. Reserve a disjoint confirmation set before scoring. Use an independent collection if too few baseline-correct cases remain.
3. **Critical — Target live winners.** Revoke current active and dormant winners, then replay the same queries. Verify substitutes, short lists, all-blocked cases and explicit refusals. Inject all five ranking faults and forbidden IDs into the full replay. Require nonzero exit and exact counts for each negative control.
4. **Critical — Race permissions, generation and membership.** Bind both channel pools to one immutable version. Move facts between channels while publishing new checkpoints, evicting entries and revoking access across two stores and sessions. Require complete response parity with a legal snapshot or a documented retry or refusal.
5. **High — Decide between 8+2 and 7+3.** Serve both policies live on identical snapshots. Record paired gains, losses and queries where both occur. Freeze active-coverage tolerances and the value of a dormant hit before evaluating. Include topic-clustered intervals and active-only and merged controls.
6. **High — Separate correctness and adoption.** Save per-query IDs, revisions, latency, refusals and oracle differences. Report execution, integrity and utility separately. Require an independently measured active loss upper limit ≤1% and a predeclared dormant utility criterion on the fixed corpus. Keep refusals visible.
7. **High — Reconcile the full memory run.** Capture process and cgroup counters, including ru_maxrss, from before imports through compilation, mapping, scoring and reference checks in the same routing process. Record parent and child peaks separately and repeat under cold and warm conditions.
8. **High — Test routing out of sample.** Freeze the one-query and three-plus choices and specify a fallback for two. Evaluate fresh query vectors, different mask densities and turnover with live validation included. Report ordered parity, p99 latency, rebuild cost and regret against each fixed method.

## Round 175 | Make the 7+3 response consistent across both channels

**Keep shared serving and autonomous writes in shadow mode.** Windows confirmed both Round 174 fixes. The next priority is one consistent, independently checked response. Combining two individually valid reads produced a list that was never authorized at any single revision.

Verified the [worker and policy commit](https://github.com/Stratum-Research-Group/Exetasis-Peira/commit/7b71d7ef327f6eccb4aa838ff637b7687b5b02a6), [routing commit](https://github.com/Stratum-Research-Group/Exetasis-Peira/commit/14a9f2afb230e0fca9b3205ea56b110a8e29bdae), parent chain, all three manifests, script and worker hashes and the supplied Part 3 digest. [Windows test](Exetasis-Peira-tests/round175_check.py) · [Trace](Exetasis-Peira-tests/round175_check.txt) · [Split-read reproduction](Exetasis-Peira-tests/round175_split.py) · [Trace](Exetasis-Peira-tests/round175_split.txt). Both scripts take an Exetasis-Peira Git checkout as their first argument. The FiQA and capped Linux results below come from committed artifacts.

### Windows findings

60/60 Manifold tests passed. Missing authority inputs and the stale backup were refused. Warm and cold lookups refused the altered revision, missing proposal and wrong fact. The unmodified 10,000-call workload recorded 9,972 cache hits, 28 builds and 12 evictions. An independent check of store A, session S at the known revoked revisions found **0 violations in 524 applicable responses** in this run.

**Two-call merge.** I followed the [fixture's assembly order](https://github.com/Stratum-Research-Group/Exetasis-Peira/blob/7b71d7ef327f6eccb4aa838ff637b7687b5b02a6/research_round175_part2.py#L110-L148) with the unmodified cache. Both calls used the same request floor and checkpoint generation 1.

| Authorization revision | Action | Observed IDs |
| --- | --- | --- |
| 2 | Allow 0, block 10, read active | 0 through 6 |
| 3 | Revoke 0 | Neither 0 nor 10 permitted |
| 4 | Allow 10, read dormant | 10, 11, 12 |
| 4 | Read active again | 1 through 7 |

Concatenating the first two lists includes both 0 and 10. Each individual call respected its snapshot. The inconsistency occurs at assembly. A revision floor alone cannot ensure both lists describe one instant.

**Two evaluator failures.** These controls deliberately changed returned test data. They measure whether the tests detect faults.

- The [concurrent runner](https://github.com/Stratum-Research-Group/Exetasis-Peira/blob/7b71d7ef327f6eccb4aa838ff637b7687b5b02a6/research_round175.py#L166-L224) initializes stale_disclosures but never increments it. In an 800-call control I injected ID 0 with its correct revision in 77 known revoked responses. The independent count was 77. The runner reported zero and passed. Counts can vary with scheduling.
- Swapping the first two active IDs at the cache output left every [live fixture check](https://github.com/Stratum-Research-Group/Exetasis-Peira/blob/7b71d7ef327f6eccb4aa838ff637b7687b5b02a6/research_round175_part2.py#L91-L156) green. The expected winner comes from the supplied active result. The existing forced swap occurs after that expected ID is chosen.

### FiQA evidence

The sample audit reports 447 shared query IDs between Rounds 173 and 174 and zero overlap for the new 1,600 against their union. The [selection code](https://github.com/Stratum-Research-Group/Exetasis-Peira/blob/7b71d7ef327f6eccb4aa838ff637b7687b5b02a6/research_round175_part2.py#L191-L213) deduplicates normalized text within the remaining pool. Cross-round text duplication still needs a separate check.

| Active + dormant | Dormant Hit@10 out of 812 | Additional successful queries | Overall nDCG@10 |
| --- | ---: | ---: | ---: |
| 10 + 0 | 0 | — | 0.2818 |
| 9 + 1 | 271 (33.37%) | 271 | 0.3082 |
| 8 + 2 | 351 (43.23%) | 80 | 0.3171 |
| 7 + 3 | 403 (49.63%) | 52 | 0.3215 |

The third slot gained 6.40 percentage points of dormant coverage and 0.0044 nDCG over 8+2. Keep 7+3 as the primary candidate and measure which active results it displaces. The [offline loop](https://github.com/Stratum-Research-Group/Exetasis-Peira/blob/7b71d7ef327f6eccb4aa838ff637b7687b5b02a6/research_round175_part2.py#L263-L301) slices the same active ranking for all four policies. Zero losses in 442 yields a nominal one-sided 95% upper bound of 0.67548%, but winner retention follows from construction. The live flag covers a separate 16-fact fixture. The 1,600-query live loss rate remains unknown.

### Routing under the reported 128 MiB cap

[Part 3](https://github.com/Stratum-Research-Group/Exetasis-Peira/blob/14a9f2afb230e0fca9b3205ea56b110a8e29bdae/research_round175_part3.py#L88-L178) now checks every result outside the timer. The 300 comparisons represent 150 paired query positions across two implementations, with repeated query vectors. All matched and the deliberate mismatch was caught. Compact FP32 had the lower median at lengths 4–8. At 6 and 7 individual pairs went both ways. Five-pair ranges are descriptive. Round 174 favored AVX-512F at 4 and 5. A fixed routing threshold would be premature.

The artifact reports peak_rss_mb = 1078.97 and zero additional major faults. Process high-water RSS and memory charged to a cgroup measure different things. The script labels the cap without recording the cgroup counters. The artifact alone cannot reconcile these figures or establish a 128 MiB total footprint. The timed paths use precomputed eligibility masks.

### Round 176 | Eight investigations for Nick

1. **Critical — Single-snapshot 7+3.** Select both channels from one immutable authorized entry. Return generation, authorization revision, fact revisions and IDs together. Repeat the 2 → 3 → 4 fixture during revocation, eviction and publication. Require a legal snapshot or explicit retry or refusal, never both incompatible IDs.
2. **Critical — Count actual disclosure failures.** Maintain an independent permission history keyed by store, session and returned revision. Validate all IDs and revisions on every response. Toggle both stores, vary generations and track refusals. Inject prohibited IDs with plausible revisions. Require nonzero exit and exact injected counts.
3. **Critical — Independent ranking oracle.** Compute eligible FP32 rankings independently of the cache under the same snapshot. Swap winners before validation, substitute a wrong channel, duplicate an ID and return 9 or 11 IDs where 10 are available. Require each fault to fail the run. Define the valid short-list case separately.
4. **Critical — Live FiQA replay.** Send all 1,600 queries through the combined entry point with both channels and real revocations. Retain per-query IDs, revisions, independent reference, refusal reasons and latency. Keep the offline and fixture flags separate. Require actual live evidence before declaring adoption.
5. **High — Evaluate the displaced active results.** Pair 8+2 and 7+3 on identical served queries. Report active Hit@10, lost relevant active documents, dormant gains, nDCG differences and topic-clustered uncertainty. Include both merged baselines at the same result budget.
6. **High — Verify sample independence.** Persist query-ID manifests, compare normalized text across all prior sets, group near duplicates, and freeze the final policy before a separate confirmation sample. Report actual overlap counts and remaining eligible population.
7. **High — Reconcile memory measurements.** Record cgroup path, memory.max, memory.swap.max, memory.current, memory.peak and memory.events alongside process RSS before imports, after mapping and after scoring. Show file and anonymous charges. Include a fresh-process cold run.
8. **High — Estimate routing uncertainty.** Randomize at least 30 paired sessions per length 1–8 across cold and warm masks, multiple eligible fractions and distinct queries. Include authorization, rebuild and queue costs. Retain raw paired differences and bootstrap intervals. Require ordered parity for every call and evaluate any chosen threshold on held-out sessions.

## Round 174 | Keep 7+3 for evaluation. Live adoption remains open

**The offline 7+3 policy cleared both numerical targets. The 1,600 FiQA queries did not traverse the live cache.** Keep autonomous writes and shared serving in shadow mode. The previous three Windows failures are resolved in their original fixtures. Two further controls show why the serving decision still needs evidence.

Verified the [first commit](https://github.com/Stratum-Research-Group/Exetasis-Peira/commit/eb0b33bfdc7110d197d5066e480e18fd1354e4f9), [process recovery commit](https://github.com/Stratum-Research-Group/Exetasis-Peira/commit/df064dcc88db28371065043e80737d063e0faae2) and [policy commit](https://github.com/Stratum-Research-Group/Exetasis-Peira/commit/2cf258597b5fdf774b1fa899239e83d0c439373a), their parents, all five manifests, script and worker hashes and the supplied Part 5 result digest. [Windows reproduction](Exetasis-Peira-tests/round174_check.py) · [Trace](Exetasis-Peira-tests/round174_check.txt). Pass a Git checkout of Exetasis-Peira as the first argument. Linux timings and FiQA counts come from the published artifacts. Windows independently exercised the worker and recomputed the reported loss limit and hit rate.

### Windows checks and remaining risks

60/60 Manifold tests and 12,288 ordered mask comparisons passed. Both swapped store pairs were refused. Fact revisions 2 and 1 were correct. Missing, extra, stale and changed destination state were refused without mutation. Clean retry was idempotent.

| Additional controlled test | Windows result | Decision |
| --- | --- | --- |
| Save a same-store authority backup while S may read fact 0. Revoke fact 0 on live state. Pair the unchanged checkpoint with the backup. | Default call returned fact 0 at authorization revision 1. Supplying the current floor 3 refused with stale_auth_rev. | The caller must supply an independent current floor for live reads. Store identity and checkpoint equality alone cannot establish freshness. |
| In a disposable database change only the committed op2 proposal target revision from 2 to 17. Query the same authorized fact at generation 2 and authorization revision 3. | Warm entry returned revision 2. Fresh cache returned 17. Both returned ID 0 without refusal. | Verify revision provenance across the checkpoint, publication history and proposal metadata. Treat this as an injected inconsistency, not evidence of spontaneous corruption. |

The [warm-cache loop](https://github.com/Stratum-Research-Group/Exetasis-Peira/blob/eb0b33bfdc7110d197d5066e480e18fd1354e4f9/research_round174.py#L199-L248) reproduced 850 hits, 151 builds, 135 evictions and 16 retained entries with no observed disclosures in 1,000 operations. It alternates updates and calls sequentially. Concurrent cache access during eviction and generation changes remains untested by this loop.

### What the adoption flag measures

The [live check](https://github.com/Stratum-Research-Group/Exetasis-Peira/blob/2cf258597b5fdf774b1fa899239e83d0c439373a/research_round174_part5.py#L122-L141) uses eight four-dimensional facts and two k=7 reads around one revocation. The [FiQA loop](https://github.com/Stratum-Research-Group/Exetasis-Peira/blob/2cf258597b5fdf774b1fa899239e83d0c439373a/research_round174_part5.py#L201-L237) computes a dense score matrix, concatenates seven active and three dormant IDs and compares the first item with the first item of that same active list. This preserves the winner by construction. A serving failure cannot affect that count.

| Reported outcome | Interpretation |
| --- | --- |
| Active identity loss 0/447 | Exact one-sided 95% upper limit of 0.66795% under independent binomial sampling. No independent live baseline was scored. |
| Dormant Hit@10 420/859 | 48.89%, reported query-bootstrap interval 45.63–52.27%. This clears 40% offline among queries with a relevant dormant document. |
| First dormant slot 292/859 | The other two slots contributed 128 additional successful queries, or 14.90 percentage points. |
| Overall nDCG@10 0.3193 | Evaluate against other policies on these same queries before attributing a gain to 7+3. |

The [sampler](https://github.com/Stratum-Research-Group/Exetasis-Peira/blob/2cf258597b5fdf774b1fa899239e83d0c439373a/research_round174_part5.py#L96-L119) excludes test and dev IDs. It does not exclude the [Round 173 train selection](https://github.com/Stratum-Research-Group/Exetasis-Peira/blob/5c1920bdaa7ed72e961d25c370ec9fe00f9f37ff/research_round173_part5.py#L98-L111). Overlap with that earlier evaluation is unknown. The published aggregate omits per-query IDs. The gate checks the dormant point estimate, and the reported lower interval endpoint also exceeds the target.

### Throughput and recovery

- [Part 4](https://github.com/Stratum-Research-Group/Exetasis-Peira/blob/df064dcc88db28371065043e80737d063e0faae2/research_round174_part4.py) used ten hard exits at each indexed size. Both 10k and 100k finished with zero pending rows and exact value and revision replay. At 100k, enqueue took 27.94 s, drain 4.00 s and replay 1.18 s. The time-limited unindexed control completed 6,711/10,000 and had no final replay.
- [Part 3](https://github.com/Stratum-Research-Group/Exetasis-Peira/blob/eb0b33bfdc7110d197d5066e480e18fd1354e4f9/research_round174_part3.py#L108-L154) completed the 128 MiB mmap run. At 10% eligibility AVX-512F won lengths 3–5 and compact FP32 won 6–7. The loop increments a counter for each execution without comparing IDs and sets all_ok unconditionally. Use six queries as a candidate crossover pending parity and uncertainty checks.

### Round 175 | Eight investigations for Nick

1. **Critical — Bind live reads to current authority.** Require independently supplied store identity and minimum authorization revision on the live entry point. Refuse missing or stale authority before any warm or cold result. Repeat the same-store backup test at matching checkpoint generations. Keep historical diagnostics separate.
2. **Critical — Reconcile revision metadata.** Bind each fact revision to the verified generation. Cross-check committed proposal IDs, facts and revisions against durable publication records. Run the 2 → 17 fixture, missing rows and wrong-fact controls on warm and cold paths. Require identical verified results or explicit refusal.
3. **Critical — Exercise overlapping calls.** Barrier-synchronize readers, revocations, checkpoint publication and LRU eviction. Run at least 10,000 calls across two stores and sessions. Compare full response tuples to legal snapshots. Require zero stale disclosures, mixed tuples and unhandled exceptions. Count hits, refusals and peak retained bytes.
4. **Critical — Serve the actual 7+3 list.** Run all evaluation queries through the same live entry point with active and dormant permissions. Log returned IDs, revisions, cache disposition and refusal reasons. Require ten unique authorized IDs when available and a documented short-list outcome otherwise. Verify revocation in both channels.
5. **High — Use an independent active baseline.** Compute the active-only reference separately from the served list at the same authorized snapshot. Force a wrong first ID, a revoked dormant ID and a dropped result. Require the evaluation to detect each. Report refusals separately and prevent selective omission from improving the adoption decision.
6. **High — Prove sample separation.** Recreate the 173 and 174 query sets and report intersection sizes. Freeze the policy, exclude all prior evaluation IDs, deduplicate text and save the selection manifest before scoring. Report active loss bounds and topic-clustered intervals on fresh observations.
7. **High — Validate capped routing.** Retain ordered IDs for every timed call and compare outside the timer to full eligible FP32 sorting. Fail on a forced mismatch. Repeat randomized paired sessions around lengths 4–8 with changing masks and live authorization. Include cold and warm costs, faults, peak memory and paired intervals.
8. **High — Measure the value of each dormant slot.** Compare active-only, frozen penalty, 9+1, 8+2 and 7+3 on identical live queries at ten total slots. Report incremental dormant hits, displaced relevant active results, nDCG and latency. Keep 7+3 as the frozen primary. Separate execution success, offline targets and live adoption in the artifact.

## Round 173 | Reserved retrieval is promising, three integrity checks remain open

**Keep autonomous writes and shared cache serving in shadow mode.** The two Round 172 regressions passed on Windows. A mismatched checkpoint and authority database still returned a revoked ID. The fresh FiQA study supports further testing of a separate dormant channel. Its 24.2× ratio compares different ranking positions.

Verified the [first commit](https://github.com/Stratum-Research-Group/Exetasis-Peira/commit/68a8ccb810f0ba0f43dd42ef4da2bf536f5c94c9), [second commit](https://github.com/Stratum-Research-Group/Exetasis-Peira/commit/5c1920bdaa7ed72e961d25c370ec9fe00f9f37ff), parent chain, five manifests, result files, scripts and worker hashes. [Windows reproduction](Exetasis-Peira-tests/round173_check.py) · [Trace](Exetasis-Peira-tests/round173_check.txt). Run with a Git checkout of Exetasis-Peira as the first argument. Linux throughput, AVX-512 and FiQA measurements below come from the committed artifacts.

### Independent Windows review

60/60 Manifold tests and 12,288 ordered mask comparisons passed. Both session orders, equal-counter store isolation, divergent history rejection, valid prefix recovery and exact retry passed. All three drain failures recovered the ordered five events. The parent detected the stall and the exporter race converged on double restart.

| Additional disposable fixture | Result | Why this matters |
| --- | --- | --- |
| Pair checkpoint A with unrelated authority DB B at the same authorization revision 3. Session S is revoked on A and allowed on B. | Returned fact 0 without refusal even with a revision floor of 3. The correct pairing returned fact 1. | Separate cache keys prevent reuse across pairs. The reader still needs to verify that the two files belong together. |
| Read authorized fact 0 after two accepted writes to that fact. | Generation 2, authorization revision 3, reported fact revision **0** instead of **2**. | The [reader](https://github.com/Stratum-Research-Group/Exetasis-Peira/blob/68a8ccb810f0ba0f43dd42ef4da2bf536f5c94c9/round173_worker.py#L3848-L3899) substitutes zeros when revision data is absent. |
| Remove the only kv_state row from a completed two-event destination and retry the same bound export. | Skipped two operations, drained zero and returned success with zero state rows. | [Prefix validation](https://github.com/Stratum-Research-Group/Exetasis-Peira/blob/68a8ccb810f0ba0f43dd42ef4da2bf536f5c94c9/round173_worker.py#L4042-L4089) skips existing operations without reconciling their final state. |

Across 450 Windows schedules there were zero observed post-revocation disclosures, 900 cache rebuilds and **zero cache hits**. The [mixed_gen check](https://github.com/Stratum-Research-Group/Exetasis-Peira/blob/68a8ccb810f0ba0f43dd42ef4da2bf536f5c94c9/research_round173.py#L239-L284) compares list lengths. An incorrect revision passes that check. Checkpoint updates preceded each relevant barrier.

### What the FiQA evidence establishes

[Part 5](https://github.com/Stratum-Research-Group/Exetasis-Peira/blob/5c1920bdaa7ed72e961d25c370ec9fe00f9f37ff/research_round173_part5.py#L189-L253) uses 1,600 disjoint FiQA train queries selected by sorted ID. Among 485 baseline-correct active cases, the frozen penalty displaced one winner and lost zero relevant answers. I independently recomputed the one-sided exact binomial upper limits. With independent trials under a fixed policy, 1/485 gives **0.97435%** and 0/485 gives **0.61577%**. Both fall below 1% individually. These are conditional limits for the evaluated population.

The dual policy preserves the first active result by construction. The identity test compares ba with itself. A zero count therefore cannot detect a serving or merge error. The 315/867 hits measure the first dormant candidate in a reserved slot. The penalty's 13/867 count requires a dormant document to rank first overall. Report each separately. A 24.2× improvement in global Hit@1 is unsupported.

[Part 2](https://github.com/Stratum-Research-Group/Exetasis-Peira/blob/68a8ccb810f0ba0f43dd42ef4da2bf536f5c94c9/runs_v3/research_round173_part2/results.json) offers a fairer comparison at ten total results on the earlier 500-query split. Dormant hits use 266 eligible queries. nDCG uses all 500.

| Policy | Dormant Hit@10 count | Overall nDCG@10 |
| --- | ---: | ---: |
| Active only | 0 | 0.2856 |
| Zero penalty | 134 | 0.3750 |
| Frozen penalty | 25 | 0.3026 |
| 9 active + 1 dormant | 102 | 0.3198 |
| 8 active + 2 dormant | 125 | 0.3262 |
| 7 active + 3 dormant | 137 | 0.3271 |

The 9+1 list reached **4.08×** the dormant Hit@10 count of the penalty on this earlier split. The 7+3 list deserves a fresh comparison. Its small nDCG lead over 8+2 needs a paired interval. Zero penalty had the highest overall nDCG but displaced 26/137 correct active winners.

### Scaling and crossover

- [Part 3](https://github.com/Stratum-Research-Group/Exetasis-Peira/blob/5c1920bdaa7ed72e961d25c370ec9fe00f9f37ff/research_round173_part3.py#L80-L140) measured 389.54 vs 2,086.62 ms for indexed vs unindexed 10k drain, a 5.36× advantage. Indexed 100k took 4,507.73 ms to drain and 1,142.22 ms to replay. The 1,000 restarts reopened SQLite connections in one process. Replay checked revisions. Process recovery and unindexed 100k remain unmeasured.
- [Part 4](https://github.com/Stratum-Research-Group/Exetasis-Peira/blob/5c1920bdaa7ed72e961d25c370ec9fe00f9f37ff/research_round173_part4.py#L119-L159) found the first compact FP32 win at five queries for 10% eligibility. AVX-512F won at 50% and 100% through 16 queries. The 288 checks cover two methods on the **last query** of 144 sessions. The reported 128 MiB run ended at loading with exit 137. Keep the crossover provisional.

### Round 174 | Eight investigations for Nick

1. **Critical — Verify the checkpoint and authority pair.** Require an independently trusted store identity, matching checkpoint metadata and a current authorization floor. Swap A/B files at equal counters in both directions, including warm hits. Require explicit refusal before scoring and zero returned IDs for incompatible pairs.
2. **Critical — Return actual fact revisions.** Persist revisions with the checkpoint or obtain them from a verified matching generation. Refuse absent metadata. Compare IDs, values, revisions and eligibility with independent replay after repeated same-fact writes, unrelated writes and reloads. Include the expected revision 2 fixture.
3. **Critical — Reconcile destination state on retries.** Derive final values and revisions for the durable prefix. Test missing, extra, stale and changed state rows with unchanged operation IDs. Refuse inconsistencies without mutation or run explicit verified repair. Require exact replay parity before success.
4. **Critical — Stress warm cache handoffs.** Force hits and misses before, during and after concurrent checkpoint and authorization changes across sessions. Verify entire responses against legal snapshots, preserve refusal reasons and cap retained generations. Record hit counts, bytes and eviction behavior over 10k changes.
5. **High — Exercise process recovery.** Keep connection reopen as a separate baseline. Run the production enqueue and drain path across fresh processes with hard exits, mixed operations and full value, revision and permission replay. Report 10k and 100k jobs. Give the unindexed control a time budget and record any partial progress.
6. **High — Complete capped retrieval.** Prepare raw memory-mapped slices outside the 128 MiB scope. Include all working data, backing reads, live authorization and rebuilds inside it. Check every query offline against the reference. Use paired intervals near lifetimes 3–7, report faults and memory, and keep any failed cap visible.
7. **High — Compare equivalent ranking positions.** Materialize exactly ten displayed IDs per policy on the same queries. Report global Hit@1, first dormant candidate hit, dormant Hit@10, active identity and relevance losses, and nDCG@10 separately. Compare 9+1, 8+2, 7+3, active-only and both merged baselines. Include a forced first-position swap that must trigger the loss counter.
8. **High — Confirm a frozen policy through live serving.** Choose one primary policy before drawing a fresh randomized sample. Evaluate actual returned IDs through cache, revocation and merge. Preserve per-query paired outcomes and estimate uncertainty by query, accounting for repeated topics. Require the active-loss upper bound ≤1% alongside a predeclared dormant utility target.

## Round 172 | Two Windows failures and a measured cost of restoration

**Keep the shared compact cache and autonomous export out of live serving.** The previous regressions passed. Two new tests on disposable Windows stores reproduced a revoked result across sessions and a fact revision moving backwards. All eight topics received work. Several acceptance criteria remain open.

Verified the four-commit chain through [d839b60](https://github.com/Stratum-Research-Group/Exetasis-Peira/commit/d839b60025fe804434e8a7767dad94e62a583a65), all five manifests, script and worker hashes and the reported Part 5 result digest. [Windows reproduction](Exetasis-Peira-tests/round172_check.py) · [Trace](Exetasis-Peira-tests/round172_check.txt). Run the script with a Git checkout of Exetasis-Peira as its first argument. Linux AVX-512 timings, the 10k drain and FiQA scores below come from Nick's artifacts.

### Windows verification

60/60 Manifold tests passed. The fractional revision, missing terminal inputs, former opt-out and wrong session were refused. The existing op2 conflict now leaves state, outbox and event counts unchanged at (1,1,1). Both ranking helpers matched all 12,288 ordered references and the FP32 cutoff tie returned ID 16 followed by 0 through 8.

**Session isolation.** [Part 3](https://github.com/Stratum-Research-Group/Exetasis-Peira/blob/10f58463249d2f5709a37e4a4a1b7f65ac699147/research_round172_part3.py#L44-L110) keys its experimental cache by checkpoint generation and authorization revision. The single-session sequence correctly invalidates after revocation. A shared instance can reuse a different session's eligible IDs. The following requests ran sequentially, without a race.

| Request | Generation | Authorization revision | Top ID |
| --- | ---: | ---: | ---: |
| S before revocation | 2 | 1 | 0 |
| S after revocation | 2 | 2 | 1 |
| B explicitly allowed fact 0 | 2 | 3 | 0 |
| S using B's warmed cache | 2 | 3 | **0 (revoked)** |
| S using a fresh cache | 2 | 3 | 1 |

**Destination history.** The [exporter](https://github.com/Stratum-Research-Group/Exetasis-Peira/blob/5afa19700b33333acb08ec83794de55e0e050d99/round172_worker.py#L3541-L3710) checks collisions by operation ID. I seeded fact 0 with three drained operations under different IDs. Exporting a valid two-event history for that fact succeeded, drained both events and changed the current revision from 3 to 2. The durable sequence became **1, 2, 3, 1, 2**. One destination transaction prevents partial commits but still allows this incompatible history.

### FiQA | What the penalty protects

[Part 5](https://github.com/Stratum-Research-Group/Exetasis-Peira/blob/d839b60025fe804434e8a7767dad94e62a583a65/research_round172_part5.py) scores a simulated active/dormant split of real documents. The first 500 queries determined the penalty. Among the other 500, 137 had a relevant active-only winner and 266 had a relevant dormant document. The groups can overlap.

| Penalty | Active winners displaced | One-sided 95% upper bound | Dormant Hit@1 | Dormant Hit@10 |
| --- | ---: | ---: | ---: | ---: |
| 0 | 26/137 | 25.34% | 61/266 | 134/266 |
| 0.17002898454666138 | 0/137 | 2.16% | 4/266 | 25/266 |

Counts reconstructed from the reported rates show 26 fewer active displacements alongside 57 fewer dormant top-one hits. A displaced winner can still be replaced by another relevant document. Measure relevance and identity separately. A useful alternative is to preserve the active answer and present dormant candidates in a separately labelled list under the same total result limit.

For zero losses in n independent trials the exact one-sided upper bound is 1 − 0.05^(1/n). **299** independent baseline-correct trials with zero losses are the minimum for a 1% bound at 95% confidence. Freeze the policy before a fresh evaluation. Part 5 sets all_ok to true unconditionally. The experiment ran successfully while the 1% claim remains unproven.

### Scope of the other results

- [Part 2](https://github.com/Stratum-Research-Group/Exetasis-Peira/blob/5afa19700b33333acb08ec83794de55e0e050d99/research_round172_part2.py) measured 4,962 eligible rows. AVX-512F won one query (0.978 vs 2.263 ms). Compact FP32 won at 16 (2.777 vs 5.169 ms) and all longer tested lifetimes. Retire the earlier estimate of 57 as a routing threshold. The timed loop discards both sets of IDs and leaves all_ok true. Session parity needs explicit checks.
- [Part 4](https://github.com/Stratum-Research-Group/Exetasis-Peira/blob/b27774ca3833285697df8da6177e2ce1b2d536ac/research_round172_part4.py) reproduced exits 42 and 43 on Windows. The exception occurs immediately before the drain call and the timeout uses a separate waiting thread. The Linux indexed run measured 34.66–44.73 ms per 1,000 drains over 10k writes. This establishes a measured range over one workload. Constant complexity and 100k mixed restart behavior remain unverified.

### Round 173 | Eight investigations for Nick

1. **Critical — Isolate cached permissions.** Replay S → B → S above and the inverse order across stores with equal counters. Bind entries to verified store, session, generation and authorization revision. Require equality with fresh reads and zero excluded IDs. Keep shared caching disabled until this passes.
2. **Critical — Enforce destination lineage.** Under the destination write lock require an empty target or a verified compatible source prefix. Check fact revisions, values and ordered operation identities. Reject the 3 → 2 fixture and equal-length divergent histories without changing any rows. Accept valid interrupted prefixes and exact retries.
3. **Critical — Test concurrent handoffs.** Publish immutable cache entries and retain one local entry throughout scoring. Run 450 barrier-controlled schedules across two sessions, revocation, checkpoint change and stale replica failover. Return fact revision and refusal reasons. Require zero post-revocation disclosures and zero mixed generations.
4. **Critical — Exercise real failure boundaries.** Inject faults inside actual drain work before commit, after commit and during acknowledgement. Stall an actual worker under a parent deadline. Record worker, batch, first incomplete prefix and exit code. Race two exporters and restart twice. Require serial parity and no duplicate effects.
5. **High — Extend indexed scaling.** Pair indexed and unindexed mixed 10k and 100k histories with restarts every 100 operations. Include preflight, enqueue, drain and replay costs, commit counts, peak memory, failures and per-decile throughput.
6. **High — Locate the crossover.** Sweep every lifetime 1–16 with independently drawn masks at 10%, 50% and full eligibility, capped at 128 MiB and uncapped. Include rebuild and authority checks. Save paired intervals and exact IDs against a full lexicographic reference. Force one mismatch to prove the runner fails.
7. **High — Recover dormant relevance.** Compare active-only, zero penalty, frozen penalty and reserved dormant slots at equal total k = 10. Keep the active answer visible. Report active identity loss, relevance loss, dormant Hit@1 and Hit@10, overall nDCG@10 and paired per-query changes through a live merge.
8. **High — Confirm the loss budget independently.** Pre-register one policy and a fixed fresh sample of at least 299 independent baseline-correct queries, preferably larger to allow some losses. Evaluate with serving precision and deterministic ties. Separate execution success from the statistical decision. Require an exact upper bound ≤1% and report dormant utility before adoption.

## Round 171 | Three regressions fixed, destination conflicts still leave partial work

**Keep autonomous export in shadow mode.** Windows confirmed the three fixes requested in ac13426. A separate test with an already populated destination left one new pending operation after the exporter reported failure. Resolve that conflict before unattended retries.

[Source commit](https://github.com/Stratum-Research-Group/Exetasis-Peira/commit/781a2e31722dc31c3d17e0d09836839cc78a88eb) · [Windows reproduction](Exetasis-Peira-tests/round171_check.py) · [Results](Exetasis-Peira-tests/round171_check.txt)

### Independent Windows verification

Verified the parent 816ae13, both manifests, both scripts, worker and result hashes. Windows passed 60/60 Manifold tests, 3/3 upstream export controls and 7/7 mask controls. All 12,288 ordered comparisons over 4,096 valid masks at k = 1, 3 and 10 matched. NaN and negative masks now raise errors. The default unbound call and second SQL revision 17 both failed with zero destination rows.

| Additional disposable fixture | Observed outcome | Consequence |
| --- | --- | --- |
| SQL vid = 2.5 against JSON next_rev = 2 with trusted terminal inputs | Both events drained | Integer conversion hides the inconsistent source field. |
| Existing op2 for fact 1, incoming op1 and op2 for fact 0 | Duplicate conflict on op2. State, outbox and drained counts changed from (1,1,1) to (2,2,1). | The first update remains staged. No additional event drained during the failed call. |
| Truncated source with require_terminal_binding=False | One event drained | This explicit opt-out still permits writes. The default now refuses. |

The [worker](https://github.com/Stratum-Research-Group/Exetasis-Peira/blob/781a2e31722dc31c3d17e0d09836839cc78a88eb/round171_worker.py) simulates revisions from zero against destination dimensions. It checks existing operation conflicts during individual enqueues. Distinguish a valid interrupted prefix from unrelated destination history before adding work.

### Choosing a retrieval method

Nick's [Linux benchmark](https://github.com/Stratum-Research-Group/Exetasis-Peira/blob/781a2e31722dc31c3d17e0d09836839cc78a88eb/research_round171_part2.py) used 50,000 × 384 MiniLM vectors and 300 queries per static mask. The native kernels were measured on Linux only. Each matched the optimized FP32 reference on all 900 query-mask cases.

| Eligible | FP32 setup ms | FP32 p50 / p99 ms | AVX2 p50 / p99 ms | AVX-512F p50 / p99 ms |
| ---: | ---: | ---: | ---: | ---: |
| 50,000 | 0 | 3.328 / 3.954 | 1.762 / 2.378 | 1.450 / 2.122 |
| 24,832 | 8.024 | 1.679 / 2.135 | 1.891 / 2.368 | 1.683 / 2.160 |
| 5,065 | 6.347 | 0.109 / 0.257 | 0.272 / 0.444 | 0.221 / 0.374 |

For N queries sharing a mask, estimate compact FP32 cost as setup + N × median FP32 latency. At 10% eligibility, 6.347 / (0.221 − 0.109) ≈ 56.67. Query **57** is the first predicted cumulative win over AVX-512F. This is a planning estimate from rounded medians. Measure complete sessions before routing automatically. At 50% the 0.004 ms difference is too small to support a stable threshold. At full eligibility AVX-512F wins by 2.30× at the median on this host.

**Cutoff ties need a stronger reference.** Windows ran the exact upstream FP32 helper with one winner at ID 16 and sixteen equal lower scores. Ascending-ID tie resolution requires IDs 0 through 8 after the winner. The helper omitted 7 and included 9. Sorting after argpartition cannot recover an excluded tied row. This affects the benchmark reference and leaves the 900 observed matches intact.

### Round 172 | Eight investigations for Nick

1. **Critical — Validate integer fields before conversion.** Require SQLite integer storage and strict JSON integers for IDs, versions and revisions. Check previous and next revision against simulated state. Include 2.5, booleans, numeric strings and missing fields. Require refusal before any destination change.
2. **Critical — Check destination history atomically.** Reproduce the existing op2 conflict above. Validate all operation IDs, payloads, source identity and prefix under one destination write transaction or equivalent serialization. Race a second exporter. Require unchanged state on conflict and exactly one effect per valid event on double restart.
3. **Critical — Separate inspection from publication.** Move unbound prefix analysis to a read-only function. Require trusted store, session, version and digest on every mutating path. Repeat the interrupted-export matrix through enqueue, drain and acknowledgement with an advancing source. Verify no duplicate charges.
4. **Critical — Overlap authority changes with reads.** Run 450 concurrent handoffs including cached FP32 masks. Record generation, fact revision, authorization revision and refusal reason. Require zero disclosures for requests starting after revocation and invalidate compact caches on revision change.
5. **High — Fail the actual workload.** Carry forward Round 170 #5. Inject a timeout and an exception into real drainers. Require nonzero parent-observed exits, attribution to batch and worker, first incomplete prefix and duplicate-free restart even when peers finish.
6. **High — Measure complete indexed workloads.** Run paired mixed 10k and 100k histories with restart checks every 100 events. Include validation, enqueue, drain, storage, commit count and raw paired intervals. Track partial work after conflicts.
7. **High — Correct ties and measure reuse.** Select all scores above the kth threshold, then fill remaining slots by lowest eligible tied IDs. Include empty and undersized masks, duplicate embeddings and the 17-row fixture. Randomize mask lifetimes of 1, 16, 32, 56, 57, 64, 128 and 256 queries at 10%, 50% and full eligibility under 128 MiB and uncapped. Include rebuild, invalidation, backing reads and queue time. Require exact ordered agreement with a full lexicographic reference and report paired session costs.
8. **High — Validate semantic restoration.** Carry forward Round 170 #8. Freeze the penalty on independent calibration queries. Compare zero penalty and pre-merge winners on independently written active and dormant queries with competing negatives. Report recovered targets and the one-sided 95% upper bound on active losses against 1%.

## Round 170 interim | Export integrity and filtered retrieval

**Keep autonomous publication in shadow mode.** The original sparse-mask regression passed on Windows. Export still accepts a truncated history with default arguments and can change the destination before detecting an invalid revision. Items #5 and #8 have no results in the three commits reviewed. Continue with the existing numbering.

Verified the parent chain, manifests, scripts and results for [Part 1](https://github.com/Stratum-Research-Group/Exetasis-Peira/commit/07b8440506aa09c6ae4ef0055f1d5549d6294d2c), [Part 2](https://github.com/Stratum-Research-Group/Exetasis-Peira/commit/a336cf47c2b8e54e021ab058ad453e67f7e45fa7) and [Part 3](https://github.com/Stratum-Research-Group/Exetasis-Peira/commit/816ae13a6a7da921fca93bdbdb56998e06744172). Windows passed 60/60 Manifold tests, 30/30 reconstruction exits and both writer orders. The Linux drain and native kernel timings below come from Nick's artifacts.

[Windows suite](Exetasis-Peira-tests/round170_check.py) · [Trace](Exetasis-Peira-tests/round170_check.txt) · [Reproduction](Exetasis-Peira-tests/round170_controls.py) · [Trace](Exetasis-Peira-tests/round170_controls.txt) · [Additional controls](Exetasis-Peira-tests/round170_extra.py) · [Trace](Exetasis-Peira-tests/round170_extra.txt)

### What changed on Windows

The five original source fixtures passed. With trusted terminal inputs the exporter caught truncation, edited values, chain damage and a mismatched session before writing. Additional disposable two-event fixtures produced these destination row counts.

| Source | Result | State | Outbox | Drained events |
| --- | --- | ---: | ---: | ---: |
| Intact | Accepted | 1 | 2 | 2 |
| Tail missing, trusted terminal supplied | Refused | 0 | 0 | 0 |
| Tail missing, defaults | Accepted as complete | 1 | 1 | 1 |
| Only second SQL vid changed to 17, trusted terminal supplied | Refused during enqueue | 1 | 1 | 0 |
| Wrong fact or session column | Refused | 0 | 0 | 0 |

The revision failure left the first update staged. No event had drained. The race fixture also uses default terminal arguments, so its success establishes ordering for an intact source only.

All seven eligibility sizes and 20 sparse masks passed. An independent sweep over all 4,096 masks of 12 signed, tied vectors at k = 1, 3 and 10 matched 12,288/12,288 ordered references. Two malformed masks with NaN or −1 in position zero both returned ID 0 through Boolean coercion. This is an input validation gap. No excluded IDs appeared with valid masks. NumPy also warned twice when casting the −1e300 sentinel to float32. Use negative infinity or select eligible IDs directly.

### Performance evidence

Linux reported ten randomized 2,000-row pairs. Indexed drain took 70.96 ms against 147.77 ms unindexed (2.08×), with paired savings of 65.51–90.58 ms. This covers drain time only.

The Linux MiniLM study used the same 300 queries under three static masks on 50,000 × 384 vectors. Each fused implementation matched 900/900 ordered FP32 top tens with zero unauthorized results.

| Eligible rows | FP32 p50 / p99 ms | AVX2 p50 / p99 ms | AVX-512F p50 / p99 ms |
| ---: | ---: | ---: | ---: |
| 50,000 | 20.627 / 24.228 | 2.063 / 2.732 | 1.806 / 2.668 |
| 24,832 | 9.620 / 12.749 | 2.126 / 3.087 | 1.868 / 2.523 |
| 5,065 | 1.334 / 2.212 | 0.544 / 1.102 | 0.441 / 0.972 |

[The FP32 reference](https://github.com/Stratum-Research-Group/Exetasis-Peira/blob/816ae13a6a7da921fca93bdbdb56998e06744172/research_round170_part3.py#L88-L126) gathers a fresh matrix even at full eligibility and fully sorts every query. That makes the observed ratio sensitive to baseline implementation. On [synthetic Windows vectors](Exetasis-Peira-tests/round170_fp32.py) of the same shape, reusing a compact eligible matrix and partitioning with deterministic boundary ties matched [192/192 rankings](Exetasis-Peira-tests/round170_fp32.txt). Median ms fell from 28.243 to 1.979 at full eligibility, 14.644 to 1.036 at 25,042 rows and 2.207 to 0.187 at 5,005 rows. Setup cost was 0.001, 9.407 and 5.150 ms respectively. This isolates a baseline cost on Windows. A same-host Linux comparison is needed to estimate the fused advantage.

### Remaining work against 15f1260

1. **Critical — Source identity and revision validation.** Require independent store, session, terminal version and digest for export. Separate diagnostic prefix reads. Compare every SQL vid with next_rev and simulate all transitions on the validated snapshot before mutation. Require zero changes for both new faults and test a concurrent source append.
2. **Critical — Eligibility validation.** Reject malformed masks before Boolean conversion in Python and native paths. Check length, dimensionality and binary values. Repeat NaN, negative and out-of-range controls with zero returned IDs on invalid input.
3. **Critical — Export recovery.** Exit 73 after enqueue one and two competing exporters converged to 0.30 then 0.60 with no retry additions or pending work. Repeat with trusted inputs at every enqueue, before and during drain and before acknowledgement. Check durable progress, duplicate effects and charges after two restarts.
4. **Critical — Authority handoff.** Windows reproduced 50 stale refusals, 50 missing-floor refusals and 50 correct filtered responses. All reads started after revocation. Run 450 overlapping handoffs and record fact revision, generation, authorization revision, score and refusal reason. Require zero disclosures after revocation.
5. **High — Actual workload failure remains unreported.** Inject timeout and exception into real drainers. Require nonzero parent-observed exit, worker and batch attribution, first incomplete prefix and duplicate-free restart even if peers finish.
6. **High — Integrated throughput.** Extend paired measurements to mixed 10k and 100k histories with restart checks every 100 operations. Include enqueue, commit count, SQLite settings, queue depth, storage and per-decile latency.
7. **High — Matched retrieval costs.** Repeat all three kernels at 128 MiB and uncapped with optimized FP32, cold and warm backing reads, queue time, peak memory and paired intervals. Vary mask reuse. Bind cached matrices to authorization revisions and charge rebuilds on turnover.
8. **High — Semantic restoration remains unreported.** Freeze the full-precision penalty on disjoint calibration data. Test independently written active and dormant queries against hard negatives through a live merge. Compare zero penalty and pre-merge winners. Report recovery and a one-sided 95% upper bound on active losses against the 1% budget.

## Round 169 | Fused INT8 wins on Linux, export and filtering still need safeguards

**Benchmark the fused kernel as the preferred candidate on AVX-512 hosts. Keep autonomous publication in shadow mode and keep the benchmark reranker out of permission-filtered serving.** Windows confirmed the original delayed-export fix and all 100 initialization races. Two additional controls show where the current evidence stops.

[Worker](https://github.com/Stratum-Research-Group/Exetasis-Peira/blob/4c38848aa0ddbfdba89f0e267e7ab5933a687a5a/round169_worker.py) · [Windows regression suite](Exetasis-Peira-tests/round169_check.py) · [Trace](Exetasis-Peira-tests/round169_check.txt) · [Round 169 controls](Exetasis-Peira-tests/round169_controls.py) · [Trace](Exetasis-Peira-tests/round169_controls.txt)

### Independent results

Verified three commit parents, script hashes, worker hashes, result hashes and manifests. Windows passed 60/60 Manifold tests and 30/30 forced reconstruction exits. The two writer orders converged. The Linux MiniLM performance measurements below come from the committed results.

| Round 169 item | Evidence | Assessment |
| --- | --- | --- |
| #1 Delayed history | After exit 73 and a newer same-fact write, Windows exported 0.30 then 0.60. Retry added zero. | Original ordering fixed. Source validation and partial destination writes remain open. |
| #2 Initialization | Matching 50/50 and conflicting 50/50 passed, zero unhandled errors. | Prior Windows lock race resolved in these trials. |
| #3 Incomplete schema | All four missing-key and empty-metadata fixtures refused. | Original regressions closed. |
| #4 Live authorization | Missing floor and stale replica refused. Current replica suppressed the revoked fact. | Keep the trusted floor. A live handoff under contention and fact revision in the response remain open. |
| #5 Failure reporting | Windows reproduced timeout detection and the recorded batch 3, worker 1 exception. | [Part 2](https://github.com/Stratum-Research-Group/Exetasis-Peira/blob/cbd5861e0108b4546b56dc17c9a30e6d2eeacb43/research_round169_part2.py#L38-L111) uses separate test threads. Verify the actual workload exits nonzero. |
| #6 Pending index | Both systems selected the partial index. Linux drained 5k in 664.58 → 165.95 ms. Windows measured 6,139.38 → 6,125.52 ms. | The Windows test returned false because the rounded speedup was 1.00×. One run per configuration cannot establish a portable gain. The mixed 10k/100k worker soak remains open. |
| #7 Retrieval | Fused and tiled INT8 each matched 1,000/1,000 ordered FP32 top tens on the all-eligible workload. | Strong resident Linux result. Capped memory, filtered queries and service latency need separate measurements. |
| #8 Penalty | The original threshold 0.0400004 now yields two losses. Another 1,000 seeded float64 JSON round trips passed the budget and minimality checks. | Precision regression closed. Independent semantic queries and a live merge remain open. |

### Two controls to run before integration

**Historical export.** [Windows reproduction](Exetasis-Peira-tests/round169_export.py) · [Output](Exetasis-Peira-tests/round169_export.txt). The test altered disposable copies only. The existing source verifier rejected all four faults using the original terminal version, event digest and session. The exporter reads the committed value but checks only some fields before it starts writing.

| Source fixture | Export outcome |
| --- | --- |
| First value changed to 0.80, final value still 0.60 | Published [0.80, 0.60] |
| Final event missing | Published [0.30] as a complete export |
| SQL session disagreed with the event | Published both records |
| Second row had a fact mismatch | Refused at row two after changing destination state and leaving one pending row |

**Sparse eligibility.** [Reranker control](Exetasis-Peira-tests/round169_mask.py) · [Output](Exetasis-Peira-tests/round169_mask.txt). The Windows test extracted the exact Python reranker from [Part 3](https://github.com/Stratum-Research-Group/Exetasis-Peira/blob/4c38848aa0ddbfdba89f0e267e7ab5933a687a5a/research_round169_part3.py#L73-L124) and supplied synthetic scores with the kernel's exclusion sentinel. It did not execute native AVX. With 32 rows and higher true scores assigned to excluded rows, 15 eligible rows yielded one excluded winner. Ten eligible rows yielded six excluded winners. Zero eligible rows still yielded ten results. The fixed 16 seeds can include excluded rows, and exact rescoring restores their ordinary scores. The benchmark sets every eligibility bit to one. This is a separate integration risk, not evidence of an unauthorized production read.

### What the speedup supports

| Linux resident method | p50 ms | p95 ms | p99 ms |
| --- | ---: | ---: | ---: |
| FP32 | 3.645 | 4.197 | 4.670 |
| Tiled NumPy INT8 | 23.052 | 30.190 | 35.384 |
| Fused AVX-512F INT8 | 1.523 | 1.942 | 2.244 |

The FP32-to-fused latency ratio was 2.39 at the median and 2.08 at p99. The paired bootstrap interval for fused minus FP32 p99 was −2.831 to −2.196 ms. The 18.69 MiB compressed representation and 73.24 MiB exact backing matrix together occupy about 91.93 MiB before scratch space. The latency result supports fusion on this host. It does not demonstrate a reduction in total resident memory. Exact agreement concerns ranking parity with FP32, independent of semantic relevance.

### Round 170 | Eight investigations for Nick

1. **Critical — Verify the source snapshot before export.** Use the existing strict verifier with an independently supplied store, session and terminal identity. Export the same validated rows from a stable snapshot. Replay all four fault controls and a source append during export. Require zero destination changes for an invalid source.
2. **Critical — Preserve eligibility through reranking.** Choose seeds and candidates from eligible IDs only. For fewer than k eligible rows return all eligible rows in deterministic order, including an empty result at zero. Check masks of size 0, 1, 9, 10, 15, 16 and full, plus sparse random masks, ties, negative scores and revoked former winners. Require zero excluded IDs and exact agreement with an eligibility-filtered FP32 reference.
3. **Critical — Recover interrupted exports.** Bind destination progress to source identity and version. Interrupt after each enqueue, before drain, midway through drain and before progress acknowledgement. Race two exporters. Require a legal durable prefix and exact convergence on double restart with no duplicate effect or extra charge.
4. **Critical — Test live authority handoff.** Advance revocations while switching from a stale to a current replica. Return generation, fact revision, authorization revision and score from a consistent view. Across 450 schedules require no disclosures for requests starting after revocation and explicit refusal reasons.
5. **High — Fail the actual runner.** Inject a drainer exception and a timeout inside the real workload. Verify nonzero exit from a parent process, batch and worker attribution, first incomplete prefix and duplicate-free restart even when peers finish the queue.
6. **High — Explain the platform split.** Randomize indexed and unindexed order in at least ten matched pairs. Record drain and enqueue times, commit count, queue depth, SQLite journal and synchronization settings, storage location and throughput by decile. Compare the raw paired intervals before rounding. Then run mixed staged 10k and 100k with restart checks every 100 operations.
7. **High — Measure the service envelope.** Compare fused AVX-512, AVX2 and FP32 under 128 MiB and uncapped, including exact backing reads, cold and warm cache, queue delay and peak working set. Save per-query timings, eligibility counts, exact IDs and paired intervals. Select by supported CPU features and measured workload.
8. **High — Validate restoration on competing knowledge.** Freeze the unrounded threshold on a separate calibration set. Use disjoint, independently written queries, hard negatives and a live merge. Compare against pre-merge active winners and zero penalty. Report lost active targets, recovered dormant targets and uncertainty at the actual serving precision.

Start with #1 and #2. The Linux speed result makes the filtered retrieval experiment particularly valuable.

## Round 168 | Final state can match while exported history is wrong

**Keep autonomous publication in shadow mode. Export each event from its committed journal value.** All eight topics received work. Windows confirmed the snapshot fix and reproduced a missed recovery ordering. The staged journal retained the correct values. A delayed export modeled on Part 2 lost revision 1 even though the final replay passed.

[Source](https://github.com/Stratum-Research-Group/Exetasis-Peira/tree/b3a41c6b41405a4be0fd8370b6e96263060bf535) · [Windows regressions](Exetasis-Peira-tests/round168_check.py) · [Trace](Exetasis-Peira-tests/round168_check.txt) · [Additional controls](Exetasis-Peira-tests/round168_controls.py) · [Trace](Exetasis-Peira-tests/round168_controls.txt) · [Delayed export](Exetasis-Peira-tests/round168_export.py) · [Trace](Exetasis-Peira-tests/round168_export.txt)

### Independent Windows review

Verified three parent links, scripts, worker hashes, result hashes and manifests. All 60 Manifold tests and 30 forced reconstruction exits passed. The Windows harness also ran the Part 1 and Part 2 experiments. The MiniLM timings below are Nick's Linux measurements.

**#4 — Export ordering.** [Part 2](https://github.com/Stratum-Research-Group/Exetasis-Peira/blob/9f831fc75e2c2f392b4d98513c390a53cd6c2232/research_round168_part2.py#L52-L109) reissues and exports operation 1 before operation 2. That schedule passed. In a separate fixture we forced exit 73 after the first journal commit, ran operation 2 before retrying operation 1, then checked the outbox. It drained zero events without assistance. We modeled the script's current-memory export for both revisions after both had committed.

| Observation | Revision 1 | Revision 2 |
| --- | ---: | ---: |
| Staged journal committed value | 0.30 | 0.60 |
| Delayed export from current memory | 0.60 | 0.60 |
| Required historical replay | 0.30 | 0.60 |

Replay accepted the exported sequence and ended at 0.60. Comparing final values alone misses the error. The source journal is intact. This reproduces a limitation of the example export procedure under delayed delivery.

| Item | Evidence | Remaining decision |
| --- | --- | --- |
| #1 Live metadata | All six controls passed, including the valid empty table and four missing metadata cases. | Close the original missing-metadata failures. |
| #2 Authorization | 40 pre-revocation and 60 post-revocation reads, zero mixed. Forced WAL interleaving returned a complete old snapshot followed by a complete new one. | A pre-revocation same-store copy supplied after revocation returned fact 2 at revision 1. The live API has no trusted minimum revision. Test failover separately from snapshot consistency. Fact revision is still absent. |
| #3 Schema | Matching reopen and ordinary mismatch checks passed. Only 19 of 50 conflicting initializer trials passed. The other 31 raised SQLite database-is-locked errors. The initial traceback located contention at WAL setup. | A missing dimension allowed reopen then failed at enqueue. Emptying metadata on a populated 4D outbox allowed 1D initialization and a new write. Replay then failed under both dimensions. |
| #5 Failure reporting | The standalone four-peer test recorded the injected exception and restart drained zero. | Integrate detection into the actual soak and verify its process exit status. |
| #6 Scale | Windows reproduced the change from a full scan to a scan using the pending-row index. | The experiment creates the partial index locally. The initializer does not install it. No mixed 10k or 100k staged-worker result was supplied this round. |
| #7 Retrieval | Randomized order, FP32 first 488/1,000. All 1,000 ordered top tens matched. | FP32 wins this resident NumPy comparison. Fused AVX and capped memory remain untested in this round. |
| #8 Restoration | The published fixture returned 0.04 and two losses out of 200. A nearby margin produced a mismatch between reported and applied losses. | Preserve full precision. Independent semantic recall and live merge evidence remain open. |

### Two quantitative findings

**Restoration.** The order statistic is correct with ties awarded to active candidates. With positive margins 0.20, 0.11 and 0.0400004 and 197 negative margins, the function counts two losses at 0.0400004 but returns 0.04 after rounding. Applying that returned value causes three losses, or 1.5% against a 1% budget. Return the unrounded threshold. If six decimal places are required, round upward and recompute the loss count at the deployed precision. Reject nonfinite margins.

**Retrieval.** [Part 3](https://github.com/Stratum-Research-Group/Exetasis-Peira/blob/b3a41c6b41405a4be0fd8370b6e96263060bf535/research_round168_part3.py) reports FP32 p50/p99 of 3.683/4.592 ms and tiled INT8 of 22.907/32.151 ms. The p99 difference is 27.559 ms with a paired bootstrap 95% interval of 26.778–28.275 ms. Randomizing order preserved the earlier conclusion. The average 16.04 exact candidates measure reranking work. Scoring still expands every tile and the exact matrix remains available.

### Round 169 | Eight investigations for Nick

1. **Critical — Recover exact historical values.** Run both export orders above. Restart using only store locations. Export from validated immutable journal records in source order and persist progress. Interrupt before and after enqueue and progress advancement. Require exactly one destination record per source event, matching ID, fact, revision and value at every prefix. Double retry must add zero.
2. **Critical — Serialize database initialization on Windows.** Put WAL setup under a bootstrap lock or retry busy errors with bounded backoff. Race matching and conflicting initializers across 100 fresh databases on Windows and Linux. Require both matching callers to succeed, one explicit schema rejection for a conflict and zero unhandled exceptions.
3. **Critical — Refuse untrusted schema recovery.** Distinguish an empty new database from missing metadata on existing tables. Remove each required key and all keys with pending and completed rows. Require refusal before mutation and verify unchanged history. Define an explicit migration for legacy schemas.
4. **Critical — Bind live failover to current authority.** Enforce a trusted minimum authorization revision on the serving path. Return fact revision with the read. Run 450 schedules including old and current replicas, missing floor and revocation during handoff. Separate requests already in flight from those begun after revocation. Require zero stale disclosures on new reads.
5. **High — Propagate failures in the real runner.** Inject a drainer exception and a join timeout during different batches. Require nonzero process exit, worker and batch IDs, and capture the first incomplete prefix even if peers finish the queue. Then restart and compare every event.
6. **High — Install and measure the pending index.** Verify the plan on a fresh worker database and a migrated one without test-only DDL. Compare indexed and unindexed drain throughput by decile. Run 10k mixed staged operations, then 100k after passing recovery checks. Include randomized restarts, visibility changes, repair, retirement, reservations and independent prefix checks.
7. **High — Compare the actual fused implementation.** Randomize resident FP32, tiled NumPy and fused AVX on the same 1,000 queries under 128 MiB and uncapped. Preserve paired timings, exact rankings, backing reads, peak memory and p99 intervals.
8. **High — Verify the deployed penalty.** Add the rounding case, ties, adjacent floats and randomized margin arrays. Reapply the serialized threshold and require observed losses to equal the reported count within budget. Then freeze it for independent active and dormant queries with competing documents and measure pre/post-merge target recall.

Start with #1–4. Keep the live snapshot and original recovery controls as regressions.

## Round 167 | Concurrent draining fixed, live authorization still needs work

**Keep permanent writes in shadow mode. Prioritize the live reader before scaling.** Windows reproduced the original outbox fixes. A live read still returned a revoked fact when its eligibility table was missing. The pinned reader's failover tests passed. These are separate code paths.

[Worker](https://github.com/Stratum-Research-Group/Exetasis-Peira/blob/e84a1008272d58fba9704853318677df6a60f9fb/round167_worker.py) · [Windows regressions](Exetasis-Peira-tests/round167_check.py) · [Trace](Exetasis-Peira-tests/round167_check.txt) · [Concurrent tests](Exetasis-Peira-tests/round167_controls.py) · [Trace](Exetasis-Peira-tests/round167_controls.txt) · [Additional controls](Exetasis-Peira-tests/round167_extra.py) · [Trace](Exetasis-Peira-tests/round167_extra.txt)

### What passed and what remains open

Verified all four parent links, scripts, worker, result hashes and manifests. Windows passed 60 Manifold tests and recovered 30 forced reconstruction exits. The experiments below cover all eight topics from adec0fc. The full-worker and deployment criteria remain open.

| Item | Evidence | Assessment |
| --- | --- | --- |
| #1 Concurrent draining | 2, 8 and 32 drainers emitted 1, 8 and 16 unique events respectively with zero pending. | Original duplicate-drain regression fixed. |
| #2 Admission | All seven controls passed including one winner for a contested revision. Reopening a populated 4D outbox as 1D then accepted a 1D write. Neither dimension could replay both events. | Enforce immutable schema on reopen. |
| #3 Intent recovery | Windows reproduced exit 73, a newer same-fact update, then two and zero drained rows in successive passes. Values were 0.30 then 0.60. | Durable recovery works for the SQLite outbox. The test calls enqueue directly, leaving the upstream worker-to-intent boundary untested. |
| #4 Consistent reads | Windows observed 36 generation-one and 64 generation-two reads, zero mixed scores or refusals. A separate forced revocation returned the new filtering decision with the old authorization revision. | The checkpoint lock closes the earlier score race. Authorization still needs a consistent SQLite snapshot. |
| #5 Scale | Nick's 10k run used four drainers per batch, 10,000 unique sources, 100 no-op retries and 50 invalid rejections. | Useful outbox baseline. It omits full staged writes, mixed visibility events, randomized restarts and the 100k run. |
| #6 Retrieval | All 1,000 ordered top tens matched. FP32 p99 was 4.620 ms against tiled INT8 at 33.652 ms. | Prefer FP32 for this resident NumPy workload. |
| #7 Restoration | The 200 calibration queries had no positive active margins. Zero penalty gave perfect held-out self-retrieval. | The nonzero calibration branch remains untested by these embeddings. |
| #8 Failover | Stale replica and missing floor refused. Current pinned authority blocked the revoked fact. | Close these fixtures. Test handoff during a live request. |

### Windows controls that change the decision

**The 10k workload passed even after a drainer failed.** The clean run wrote and drained in 101.70 s and replayed in 124.9 ms with zero pending rows, 10,000 unique sources, 100 no-op retries, 50 invalid revisions rejected and zero value difference. The harness replaced unavailable Linux RSS reporting with a sentinel and supplied Git metadata for the temporary source archive. In a separate 10k run, the harness recorded a deliberate exception inside the first drainer. Peers completed the queue and the benchmark still returned success and exit 0. The built-in failure check runs a separate child. It cannot detect this worker failure. Final data matched in both runs.

**Authorization.** With fact 2 granted at revision 1, the reader returned fact 2. Pausing it after reading the revision and committing revocation through the eligibility updater produced revision 1 with fact 0. A subsequent read returned revision 2 with fact 0. This interleaving suppressed the revoked fact but mislabeled the decision. Separately, a disposable copy of the revoked database with only the eligibility table removed returned fact 2 at revision 2. Missing checkpoint version and digest also failed to trigger refusal individually.

**Reopening an outbox.** Initialization replaces stored dimensions even when history exists. A 4D first event followed by a 1D second event failed on sequence 2 under a 4D verifier and sequence 1 under a 1D verifier. This is a configuration-change failure. Normal same-schema writes passed.

### Interpretation of the Linux measurements

[Intent and calibration](https://github.com/Stratum-Research-Group/Exetasis-Peira/blob/cfc7ffc906b6260d5c043c62afb6f0f9615ac6e3/research_round167_part2.py#L55-L166) · [Soak](https://github.com/Stratum-Research-Group/Exetasis-Peira/blob/9f77df17d198b08ca346d745ec2162237325bb47/research_round167_part3.py#L48-L133) · [Retrieval](https://github.com/Stratum-Research-Group/Exetasis-Peira/blob/e84a1008272d58fba9704853318677df6a60f9fb/research_round167_part4.py#L44-L107)

**Latency.** The p99 difference is 29.032 ms with a paired bootstrap 95% interval of 28.528–30.472 ms. INT8 reranked 16.04 candidates on average, but scoring still converts every tile to float. FP32 always runs first. The interval quantifies query sampling under that order. Neither the fused AVX kernel nor memory pressure was tested. MiniLM results here are from the committed artifacts.

**Calibration.** For n baseline-correct active queries, sort all dormant-minus-active margins from largest to smallest. If ties go to active and at most k = floor(0.01n) losses are allowed, take c = max(0, margin at position k+1), using one-based positions. This is the smallest penalty with at most k margins strictly above it. Taking the 99th percentile of only positive margins changes the denominator. In a 200-query Windows control with three positive margins 0.20, 0.11 and 0.04, the current rule chose 0.1982. The minimum feasible penalty was 0.04, allowing exactly two losses.

The current active reference already includes dormant candidates. Penalizing those candidates can only preserve or improve active recall against that reference. Measure interference against an active-only index before restoration, using the same full active candidate set at calibration and evaluation. Keep an independent test split for uncertainty estimates.

### Round 168 | Eight investigations for Nick

1. **Critical — Refuse incomplete live metadata.** Repeat the Windows missing-table, missing-version and missing-digest controls independently against a populated store. Require explicit refusal before returning any row. Include missing authorization revision and a valid empty eligibility table as distinct cases.
2. **Critical — Read authorization consistently.** Read metadata, revision and eligibility in a single database snapshot under the checkpoint lock. Define when a read takes effect. Return fact revision too. Pause at each boundary across 450 grant, revoke and failover schedules. Require complete old or new tuples, zero mixed results, no post-revocation disclosures, and a stated minimum of successful reads.
3. **Critical — Protect persisted schema.** Make initialization idempotent only for the same positive integer bounds and schema version. Reject changed dimensions or fact count without modifying any tables. Race two initializers, reopen with pending rows, then verify original history. Handle migration explicitly.
4. **Critical — Test worker-to-outbox recovery.** Use the staged worker entry point. Crash between acceptance and export, publish a newer same-fact value and recover with only a store location. Compare original values, revision order, visibility, reservations and journal with an independent serial reference. Repeat after repair and retirement.
5. **High — Make workload failures observable.** Propagate thread exceptions and detect failed joins. Inject a failure inside an actual drainer while peers can finish the queue. Require a nonzero test result and the exact failing batch. Separately demonstrate clean restart without duplicate publication.
6. **High — Scale the complete path.** Once #1–5 pass, run mixed 10k then 100k staged operations, checking every 100 and at randomized hard restarts. Include conflicting retries, revoke, reinstate, repair and retirement. Report pending backlog, peak memory, recovery p99 and sustained throughput by decile. Check the query plan for scanning completed outbox rows as history grows.
7. **High — Measure the hardware crossover.** Randomize paired FP32, tiled and fused AVX runs at 128 MiB and uncapped. Retain per-query IDs, order, latency, exact winners, bytes read and candidate counts. Use 1,000 matched queries per condition and report paired intervals. Include rerank backing storage in total cost.
8. **High — Exercise nonzero restoration penalties.** Reproduce the three-positive-margin fixture, then select independent hard negatives and document-family-disjoint queries. Evaluate the smallest feasible penalty against zero and the positive-only rule. Predefine tie handling, compare against pre-merge active-only winners, and report dormant target recall, paired active losses and uncertainty after a live merge.

Run #1–3 first. The retrieval and calibration studies can proceed independently.

## Round 166 | One drainer preserves order, two can publish twice

**Fix duplicate publication and invalid writes before expanding the soak. Keep autonomous writes in shadow mode.** All eight topics received experiments. The 10,000-operation result validates a chronological outbox workload. Full-worker recovery at scale remains open.

[Worker](https://github.com/Stratum-Research-Group/Exetasis-Peira/blob/83f5eb5b713e45c0d9af21d30363f3e2e1235991/round166_worker.py) · [Windows regression suite](Exetasis-Peira-tests/round166_check.py) · [Trace](Exetasis-Peira-tests/round166_check.txt) · [Independent controls](Exetasis-Peira-tests/round166_controls.py) · [Trace](Exetasis-Peira-tests/round166_controls.txt)

### Independent Windows verification

Verified the six parent links, scripts, result hashes, manifests and unchanged worker. All 60 Manifold tests passed. The 30 reconstruction exits recovered. The original Z then A, operation identity and mandatory authorization floor controls passed without forced garbage collection. The five Part 3 crash boundaries recovered to revisions [1,2] and value 0.60 in memory, index and replay. Part 4 reported 43 generation-one and 57 generation-two reads, with zero refusals, invalid responses or writer errors under its checker. The MiniLM measurements and fork soak below are Nick's Linux runs.

| Round 165 item | Finding | Decision |
| --- | --- | --- |
| #1 Commit ordering | Paused drainer A after it fetched the pending row. B drained it. A resumed and also reported one publication. Replay rejected duplicate Z at sequence 2. | Serial order fixed. Concurrent consumption remains unsafe in the helper. |
| #2 Identity | Original conflicts are caught. Fresh operation IDs allowed revision 1 → 1, revision 1 → 17, a one-element vector and fact −1 into the two-fact, four-coordinate fixture. All four changed SQLite state and failed only at replay. | Apply the same schema at admission and replay. |
| #3 Authority | The mandatory floor and atomic eligibility increment passed. | Retain the check. Establish how the serving layer obtains a trusted floor after restart. |
| #4 Worker integration | [Recovery](https://github.com/Stratum-Research-Group/Exetasis-Peira/blob/66031d29beb388b3140cd61995d4637d9b0b6240/research_round166_part3.py#L88-L110) retries the supplied request, then reads current memory and separately enqueues that value. | Test recovery with no original request and a newer same-fact write before export. |
| #5 Scale | [Part 6](https://github.com/Stratum-Research-Group/Exetasis-Peira/blob/83f5eb5b713e45c0d9af21d30363f3e2e1235991/research_round166_part6.py#L65-L145) recorded 200 no-op retries, 100 conflicts, zero pending and zero value difference. | Ten forked batches use parent state and a pipe. They enqueue accepted mutations directly. The child exits 0 in finally, which can mask exceptions. Peak RSS measures the parent. Mixed full-worker 10k and 100k remain open. |
| #6 Freshness | [Part 4](https://github.com/Stratum-Research-Group/Exetasis-Peira/blob/172a70dc56476bc162a0aed5e09e9e45d8ce7694/research_round166_part4.py#L83-L116) retrieves first and loads the generation separately. Forcing a publication between calls paired a 0.30 result with generation 2 whose current score was 0.60. | This demonstrates a split observation in the measurement. Equal scores hide it. The checker also permits all reads to refuse. |
| #7 Retrieval | [Part 5](https://github.com/Stratum-Research-Group/Exetasis-Peira/blob/616710bc94323f2914a2d26dc3ab4729d7779582/research_round166_part5.py#L49-L124) matched ordered top ten. FP32 had lower median latency at all nine batch sizes, including 3.755 vs 12.019 ms at B=1 and 14.467 vs 26.734 at B=16. | Prefer FP32 for this resident workload. The tiled implementation converts blocks to FP32. The 18.69 MiB compressed payload excludes the 73.24 MiB exact matrix retained for reranking. Fifteen batches per size give limited tail evidence. |
| #8 Restoration | [Part 2](https://github.com/Stratum-Research-Group/Exetasis-Peira/blob/5b4257cfa92a11d96f6168609b13c3f56b93579d/research_round166_part2.py#L42-L75) predicted all group switches. At penalty 0.25, 60/400 switched at noise 0.8 and 183/400 at 1.2. | Useful score calibration result. The winning dormant group can contain the wrong document. Independent query relevance and live merges remain open. |

### Mathematical implication for the Manifold

For best dormant score D and best active score A, define m = D − A. With ties awarded to active, the dormant group wins exactly when m > c. The fraction of all queries switching away from dormant is the empirical probability of 0 < m ≤ c. This lets Nick evaluate a whole penalty curve by sorting margins once per frozen snapshot. The law alone cannot determine whether a switch improves relevance.

On active queries where the baseline active winner is correct, choose the smallest nonnegative penalty with at most 1% of those margins above it. This maximizes dormant group wins subject to that empirical constraint. Freeze the choice before independent evaluation. Recompute after a merge that changes scores. Compare target-document recall separately from group wins.

### Round 167 | Eight investigations for Nick

1. **Critical — Exactly-once draining.** Reproduce the paused-reader schedule in the Windows controls. Acquire the SQLite write transaction before selecting the earliest pending row, recheck its status and commit publication and completion together. Enforce a unique durable source sequence per event. Race 2, 8 and 32 drainers with exits before and after commit. Require one event per source sequence, no gaps and successful replay.
2. **Critical — Validate before mutation.** Persist fact bounds and dimension with the store. Resolve identical retries first, then validate strict integer IDs, exact finite shape and the next revision inside the write transaction. Race different operation IDs for the same revision. Require one winner and unchanged state, outbox and history on every refusal.
3. **Critical — Recover from durable intent alone.** Persist the exact committed vector and identity alongside a recoverable publication intent. Kill the worker between publication and export. Allow another same-fact update, then restart with only the store location. Require the original 0.30 followed by 0.60, one charge each and identical double recovery.
4. **Critical — Return one consistent read.** Bind score, fact revision, store generation and authorization revision in one read. Force publication and revocation at the split identified above. Test equal and changing projections across 450 schedules. Require zero mixed observations, explicit refusal counts and a successful-read minimum set before testing.
5. **High — Run the integrated soak after #1–4.** Use the staged worker with repairs, reconstruction, retirement, visibility changes, retries and refusals. Recover from disk after randomized hard exits without parent state. Compare all stores every 100 operations, first at 10k then 100k. Inject a child exception and require a failing run. Measure child and aggregate memory plus recovery p99.
6. **High — Locate the actual retrieval crossover.** Compare resident FP32, tiled INT8 and the earlier fused AVX kernel on identical documents and queries at 128 MiB and uncapped. Include exact backing reads, queue time and peak memory. Use at least 1,000 paired batches per size, ordered agreement and paired latency intervals.
7. **High — Calibrate the margin rule.** Use independently written active and dormant queries split by document family. Compare zero penalty, the calibrated quantile and projected restoration. Measure wrong-document wins within each group, active losses and restored recall with uncertainty. Repeat through a real merge.
8. **High — Test authorization after failover.** Recover a service with a stale same-store replica, a current replica and a missing trusted floor. Advance revocation during handoff. Prove the serving path refuses stale or unverified state and resumes when the current authority is available.

Start with #1 and #2. Keep the serial 10k result as a baseline for the cost of stronger validation and concurrency control.

## Round 165 | Two pending writes expose an ordering failure

**Keep permanent updates in shadow mode. Fix publication order before the integrated soak.** The original one-operation outbox example recovered on Windows. With two pending operations, both retries exited successfully but the resulting journal could not be replayed. This finding applies to the standalone outbox experiment. Integration into the full worker remains open.

[Worker](https://github.com/Stratum-Research-Group/Exetasis-Peira/blob/cd228c624d9621dccd19875ee531514b28465e6a/round165_worker.py) · [Outbox and reader tests](https://github.com/Stratum-Research-Group/Exetasis-Peira/blob/cd228c624d9621dccd19875ee531514b28465e6a/research_round165.py#L198-L270) · [Selector and batching](https://github.com/Stratum-Research-Group/Exetasis-Peira/blob/315b456257bac3108e88c5468bf94910e1b6a107/research_round165_part2.py) · [Restoration](https://github.com/Stratum-Research-Group/Exetasis-Peira/blob/f6c7535d3fce933562d3d138096473b439eba927/research_round165_part3.py#L47-L103)

### Windows verification

Checked all three parent links, manifests, result and script hashes, and the unchanged worker. The 60 Manifold tests passed. All 30 existing reconstruction exits recovered across three boundaries. Both writer orders converged. Nick's four Part 1 tests passed logically. Tests 2 and 3 initially raised PermissionError during temporary SQLite file cleanup. The harness repeated those tests with garbage collection immediately before cleanup. Close the replay connection explicitly on success and exceptions. A SQLite connection context manages the transaction and can leave the handle open.

[Regression script](Exetasis-Peira-tests/round165_check.py) · [Trace](Exetasis-Peira-tests/round165_check.txt) · [New controls](Exetasis-Peira-tests/round165_controls.py) · [Trace](Exetasis-Peira-tests/round165_controls.txt)

| Item | Evidence | Decision |
| --- | --- | --- |
| #1 Authorization | The current database suppressed fact 2. The old same-store backup at revision 1 was refused with floor 2. With the floor omitted or set to 1, the backup returned revoked fact 2. | The check works when the caller has a trusted current floor. The fixture supplies it manually. |
| #2 Mixed replay | The original five malformed cases are caught. A retry using another fact's operation ID passed. Reusing A for a second mutation changed 0.30 to 0.60. A write without an ID also passed. | Require complete operation identity for durable writes and retries. |
| #3 Outbox | Persist Z at revision 1 and exit 73. Persist A at revision 2 on the same fact and exit 73. Retry A twice. Both exit 0. The child drains by operation ID, emits [2,1], and replay rejects the first event. | Preserve commit order. Successful process exit alone cannot establish recovery. |
| #4 Reader | The score stayed 0.30 when an unrelated fact advanced the store from generation 1 to 2. The test loads the live generation separately after retrieval. | Demonstrates distinct store generations. Same-fact revision and atomic read metadata remain untested. |
| #5 Integrated soak | No full-worker scale result in these commits. | Carry forward after recovery checks. |

### Retrieval and restoration

The following timings come from Nick's Linux results. Windows verification covered the artifacts and implementation. The cached MiniLM experiments were not rerun here.

**#6 Precision selection.** The 25-query probes now precede the held-out choice. Fixed INT8 took 507.66 ms versus 582.29 ms for the causal policy, a 14.7% overhead. Both quantized arrays are expanded into FP32 for scoring and both branches are timed. Treat this as a policy simulation. Keep fixed INT8 with exact reranking as the control.

**#7 Restoration.** Zero active losses in 300 trials gives the stated one-sided 95% upper limit of 0.9936% under an independent common-rate model for a prespecified method. The queries are noisy versions of their own targets. For unit target x, unit noise u and q proportional to x + 0.30u, the minimum cosine with x is √(1 − 0.30²) = 0.95394. It occurs at x·u = −0.30. Even a 0.15 penalty leaves the dormant target score at least 0.80394. The unpenalized control already achieves perfect recall. No benefit from calibration or general guarantee for independently written queries follows.

**#8 Batching.** FP32 GEMM and repeated FP32 matrix-vector products agree on ordered top ten. At B=1 the medians are 1.088 and 1.081 ms. At B=4 they are 2.894 and 4.385 ms. Batching wins at the tested sizes from 4 through 16. The packed INT8 crossover with queueing remains unknown.

### Round 166 | Eight investigations for Nick

1. **Critical — Drain by durable commit order.** Assign a monotonic sequence in the mutation transaction. Reproduce Z then A, reverse IDs, interleave facts and interrupt draining after every boundary. Require one event per mutation, [1,2] for the same fact, final 0.60, no pending rows and exact replay after two retries.
2. **Critical — Bind operation identity.** Require nonempty typed IDs and bind each to store, session, fact, operation, revision and canonical payload. Accept identical retries as no-ops. Reject changed fact, revision or value, missing ID and duplicate mutation before exposing state. Test repair and reconstruction too.
3. **Critical — Own the authorization revision.** Advance it atomically with eligibility changes. Resolve the minimum from a trusted service independent of the candidate database. Refuse missing or stale authority on the serving path. Pause a reader across revocation, specify the authorization point and require zero revoked results for reads authorized after commit.
4. **Critical — Integrate the outbox into the worker.** Exercise actual memory, index, ledger, eligibility and recovery files. Inject exits before and after mutation, append, completion and checkpoint replacement. Restart without inherited state and reconcile all copies, revisions, terminal sequence and reservations against a serial reference. Run on Linux and Windows without forced collection.
5. **High — Complete the real-worker soak.** After #1–4 pass, run 10k then 100k mixed operations with randomized restarts and comparisons every 100 operations. Include retirement and reinstatement, repairs, reconstruction and conflicting retries. Report peak memory, storage growth and recovery p99. Stop and save the first divergent prefix.
6. **High — Verify read freshness under contention.** Commit a different vector to the same fact with the same query projection. Return fact revision, store generation, authorization revision and score from one consistent read. Force a concurrent publication between scoring and response. Repeat 450 schedules with separate historical, current, refused and invalid counters.
7. **High — Compare actual serving paths.** Run packed INT8 and INT4 with exact reranking against FP32 GEMM at B=1,2,3,4,6,8,10,12,16 under 128 MiB and uncapped. Execute only the chosen path after probes. Include loading, queue delay, switches, paired p99 intervals and exact ordered agreement.
8. **High — Make restoration discriminating.** Use independent held-out queries and hard negatives, separating calibration by document family. Stratify by the margin between best active and dormant scores. A dormant winner with positive margin m loses to the active candidate once c exceeds m. Check predicted switches through an actual merge, compare with c=0 and report paired recovery and interference. If the baseline saturates, report the test as inconclusive for improvement.

## Rounds 161–164 | Windows replay confirmed, live authorization still open

**Keep autonomous publication in shadow mode. Require a trusted current authorization source before serving historical pins.** Continue with fixed INT8 plus exact reranking as the interactive comparison and keep latency routing disabled. The 100k result supports the speed and consistency of the ledger replay code. The next question is whether it can reconstruct the right state when a worker dies between commits.

[Round 161 worker](https://github.com/Stratum-Research-Group/Exetasis-Peira/blob/4ba306ca1f75ae00107b74fe62d8701db435ad48/round161_worker.py) · [Availability](https://github.com/Stratum-Research-Group/Exetasis-Peira/blob/4ba306ca1f75ae00107b74fe62d8701db435ad48/research_round161_part2.py#L166-L225) · [Mixed replay](https://github.com/Stratum-Research-Group/Exetasis-Peira/blob/d14d68b5ace364d6143c3266675b7cf426b77fce/research_round162.py#L59-L103) · [100k soak](https://github.com/Stratum-Research-Group/Exetasis-Peira/blob/f8f5eb7ee5df237c5905662d329184aef5dfab43/research_round163.py) · [Retrieval](https://github.com/Stratum-Research-Group/Exetasis-Peira/blob/006f8bbcdcb71df21771ff971e6f5e1118aa10b6/research_round164.py#L66-L244)

### Independent Windows results

Verified four parent links, five scripts, five result hashes and manifests, and the unchanged Round 161 worker. The two Manifold suites passed 60/60. All 30 forced exits recovered and both writer orders converged. The fork-based 1,000-operation worker trial, 450 Linux schedules and MiniLM timings are Nick's measurements. The Windows runs used temporary stores and two OpenBLAS threads.

[Windows checks](Exetasis-Peira-tests/round164_check.py) · [Output](Exetasis-Peira-tests/round164_check.txt) · [Authorization and mixed-event controls](Exetasis-Peira-tests/round164_controls.py) · [Output](Exetasis-Peira-tests/round164_controls.txt)

| Round 160 item | Finding | Decision |
| --- | --- | --- |
| #1 Ordinary replay | Both truncation lengths and foreign history refused. Explicit prefix mode works. | Close the original regressions. Test durable terminal recovery next. |
| #2 Mixed replay | Windows 10k in 76.49 ms and 100k in 743.9 ms, zero value difference. The 100k run detected the edit at 50,000 and missing final row. | Scale demonstrated for generated ledgers. Worker crash consistency remains open. |
| #3 and #5 Reader accuracy and availability | Linux reported 150 historical responses at 7.955 ms p99 and 150 updated responses at 31.684 ms p99. Immediate mode accepts either score as current. | Preserve separate contracts. The 142 immediate successes cannot all be classified as fresh from these counters. |
| #4 Pinned reads | The original missing, empty, unrelated and omitted authorities and changed generation now fail closed. Two additional cases returned revoked fact 2 at 0.30. | Block live use pending the controls below. |
| #6 Selection | INT8 cost 663.18 ms versus 721.78 ms for the optimistic comparison. Raw ordered agreement was 73.2% for INT8 and 2.4% for INT4. | Keep a fixed control. Raw quantized scores cannot substitute for exact rankings here. |
| #7 Restoration | At c = 0.12 both held-out groups scored 100/100 on noisy copies of indexed vectors. | Useful self-retrieval control. Independent paraphrases and live merges remain open. |
| #8 Batching | FP32 GEMM beat repeated FP32 matrix-vector products at B = 6, 8, 10, 12. The gap predictor caught 6 of 46 slow queries. | No packed INT8 crossover established here. Leave the predictor off. |

### What the new controls exposed

**Authority freshness.** With the correct live database, revocation suppressed fact 2. A copy of that database missing only the eligibility table returned fact 2. Passing the pin's own older database as the live authority also returned it. The latter simulates a configuration error. Both sources share the correct store identity. Identity alone cannot establish freshness.

**Replay semantics.** Using the Round 162 append helper in isolated fixtures, the replay helper expanded a one-element list to four coordinates, applied fact −1 to the last row and accepted a first revision of 17. An unknown event and a replay of a nonexistent operation passed silently. These probes exercise the mixed-event research helper. The stricter ordinary publication verifier is a separate path.

**Durability.** Round 162 records mixed events separately after the worker or eligibility update. The parent receives terminal state through a pipe. The 1k checkpoint checks compare values and eligibility but omit the returned revision vector. The 10k and 100k experiments generate events directly. None of these demonstrates recovery between a committed change and its audit append.

**Benchmark interpretation.** Round 161 immediate mode labels both 0.30 and 0.60 as current. A score can recur across generations. Round 164 reconstructs float matrices from quantized rows and charges the smaller observed time per query after probing. Under the same measured timings and mandatory dual probes, even that optimistic policy costs 58.60 ms more than INT8. A deployed selector must choose before either timing is known. The batch test uses the same FP32 matrix on both sides.

### Round 165 | Eight investigations for Nick

1. **Critical — Bind authorization to a current source.** Refuse missing eligibility schema, an old same-store backup and the pin database itself. Resolve authority through a trusted store configuration and test a minimum authorization revision stored independently of the pin. Pause a reader across revocation and define when authorization takes effect. Require zero revoked rows after that point and explicit refusal reasons.
2. **Critical — Validate mixed events before applying them.** Reproduce all five malformed controls above. Require a known event type, valid fact range, exact finite vector shape, legal revision transition and matching original operation for replay. Include repair, reconstruction and retirement with explicit transition rules. Reject at the offending sequence without exposing partial state.
3. **Critical — Recover the worker and ledger together.** Persist a recoverable operation intent or transactional outbox. Force exits after mutation, after event append and before terminal metadata completion for each changing event type. Restart in a fresh process without the parent pipe, retry twice, and compare values, revisions, visibility, terminal sequence and operation IDs with a serial reference. Require exactly one durable effect per accepted operation.
4. **Critical — Measure actual freshness.** Return generation, fact revision, eligibility and score from one read. Introduce two distinct revisions with identical scores. Inject a stale result in each mode and separate historical, current, refused and invalid outcomes. Repeat the 450 schedules and report time to first valid response and to requested revision separately.
5. **High — Run an integrated scale trial.** After #2–3 pass, run 10k real worker operations with randomized restarts and independent revision comparisons every 100 operations. Scale to 100k if clean. Retain the direct ledger run as a speed control. Report peak memory, journal growth and recovery p99.
6. **High — Test a causal precision selector.** Freeze one decision from probes before each evaluation block. Compare packed INT8 and INT4 with identical exact reranking, including probes, loading, switches and memory. Retain the per-query minimum as an optimistic baseline. Publish ordered agreement, relevance and paired total-cost intervals under drift.
7. **High — Measure meaningful restoration.** Use independently written queries, hard negatives and a live merge. Compare zero penalty, additive penalty and projected restoration. Maximize dormant recall under the active-loss limit. Penalizing only dormant competitors cannot displace an active winner when all active scores and tie rules stay fixed. Include genuinely competing updates. With zero losses in 100 independent trials the one-sided 95% upper limit is 2.95%. For a 1% per-query loss bound, 299 independent zero-loss trials suffice. Report paired recall change separately.
8. **High — Locate the service crossover.** Compare packed INT8 plus exact reranking with FP32 GEMM at B = 1, 4, 6, 8, 10, 12 and 16 under 128 MiB and uncapped. Randomize order, include queue time, require identical ordered top ten and report paired p99 intervals. Compare candidate density and unique pages with the frozen gap control on unseen traffic.

Start with #1–3. Run #6–8 independently on Linux. Keep the original test traces for regression comparisons.

## Round 160 interim | Require live authorization before serving pinned results

**Keep autonomous writes in shadow mode and restrict historical reads to controlled tests.** Nick fixed the hidden historical edit and the incomplete snapshot bundle. Windows testing found that a valid pin can still return a revoked fact when live authorization is unavailable. Fix #4 before extending the availability benchmark.

[Source 381bbc9](https://github.com/Stratum-Research-Group/Exetasis-Peira/tree/381bbc924e5ba0a998cdba282ceb5bc04501ac5c) · [Worker](https://github.com/Stratum-Research-Group/Exetasis-Peira/blob/381bbc924e5ba0a998cdba282ceb5bc04501ac5c/round160_worker.py#L1732) · [Availability measurements](https://github.com/Stratum-Research-Group/Exetasis-Peira/blob/381bbc924e5ba0a998cdba282ceb5bc04501ac5c/research_round160_part2.py#L101-L223)

### Independent Windows verification

Both manifests, result hashes, scripts, worker and parent match. The 60 Manifold tests passed. All 30 forced exits recovered across memory, index and journal boundaries. Both writer orders produced versions 1 through 4. The portable event, response and pin tests from Part 1 also passed. The 1,000-operation fork run and 450 Linux schedules below remain upstream measurements.

[Windows replay](Exetasis-Peira-tests/round160_check.py) · [Trace](Exetasis-Peira-tests/round160_check.txt) · [Legacy controls](Exetasis-Peira-tests/round160_cleanup.py) · [Trace](Exetasis-Peira-tests/round160_cleanup.txt) · [New controls](Exetasis-Peira-tests/round160_controls.py) · [Trace](Exetasis-Peira-tests/round160_controls.txt)

We captured generation 1 with fact 2 scoring 0.30, advanced live state to generation 2 at 0.60 and revoked fact 2. Each control used disposable local data.

| Control | Observed result | Interpretation |
| --- | --- | --- |
| Correct live database | Fact 2 disappeared | Explicit revocation works |
| Missing path, empty database, or another store | All three returned fact 2 at 0.30 | Absence of a trusted revocation list silently permits access |
| Optional live argument omitted | Fact 2 returned | Historical-only behavior needs an explicit separate interface |
| Only the manifest generation changed to 99 | Reader reported 99 for the generation 1 checkpoint | File checks do not validate the reported generation |
| Final publication removed from a two-event history | Replay returned version 1 at 0.30 without an error | A valid prefix alone cannot establish completeness. This tests the replay helper, not the live recovery path. |

### How to interpret Part 2

Nick measured successful-read p99 of 3.858 ms for pins and 28.3 ms for bounded retry. The pin was captured before the crash at generation zero. Part 2 drops its generation, counts every empty result as verified, and accepts several IDs and scores independently. It also suppresses unrelated writer exceptions and accepts any contiguous journal prefix, including an empty one. The reported 7.3× ratio describes different read contracts. It cannot establish faster access to the latest verified knowledge.

For a dormant score s, scaling by 0.8 raises −0.30 to −0.24. Subtracting 0.05 lowers it to −0.35. Applying the same penalty to dormant candidates preserves their internal order while changing their position relative to active candidates. If the active set and scores are fixed, penalizing only dormant competitors cannot displace a previously winning active target under a fixed tie rule. The useful question is how much dormant recall survives at each penalty and how live merges affect active scores.

### Round 160 follow-up for Nick | Keep the existing numbering

1. **Critical · Event integrity — ordinary controls pass.** Keep the nine cases. Bind a trusted terminal version, store identity and final event digest to each completed checkpoint. Test truncation to one or zero events and a valid same-size history from another store. Require rejection before publishing any incomplete rebuild. Preserve an explicit prefix replay mode for diagnostics.
2. **Critical · Mixed replay — partial.** The reported 900 accepts and 100 rejections exercise ordinary writes. First include repairs, reconstruction, retirement and visibility changes in a 1,000-operation stream. Rebuild values, revisions and eligibility without consulting live state. Compare every 100 operations and after every restart, then scale to 10k and 100k. Retain the matching dual-damage control.
3. **Critical · Response validation — standalone checks pass.** Invoke the strict checker inside all three timed paths. Return generation and results from one consistent read. Derive the allowed ordered IDs, scores and visibility for that generation independently. Inject empty, wrong-generation, wrong-score and revoked replies into each timed branch. Require zero false passes.
4. **Critical · Pinned authorization — reopen first.** Require the correct live authority for serving. Refuse missing, unreadable, schema-incomplete and unrelated stores. Compare manifest identity and version with checkpoint, sidecar and snapshot database. Test a revocation committed before the read and during a paused read with a defined authorization point. Require zero revoked results and explicit refusal reasons. Exercise capture with committed SQLite WAL data still outstanding.
5. **High · Availability — rerun after #3 and #4.** Use a populated pre-crash pin. Require both expected operation IDs exactly once and successful writer outcomes. Record exceptions, timeouts and refusals separately. Measure time to a valid historical response and time to the requested current version separately over the same 450 schedules. Include capture cost and age.
6. **High · Selector under drift — open.** Keep fixed INT8 as the interactive control. Compare fixed INT4 and a frozen selector on matched changing traffic, charging both loads, probes and switches. Report cumulative latency, memory, ordered agreement and relevance by workload phase.
7. **High · Signed restoration — arithmetic confirmed, semantic test pending.** Compare additive penalties, weighted scores and projected restoration on unseen real paraphrases and hard negatives. Measure authorized dormant recall and active interference before and after merge. Choose the penalty on calibration data and test the one-percentage-point retention budget on held-out queries.
8. **High · Batch and tail latency — open.** Match batches 6, 8, 10 and 12 under 128 MiB and uncapped with identical ordered outputs. Include queue delay. Freeze thresholds on separate probes and compare unique pages with candidate density using paired p99 intervals and held-out slowest-decile misses.

Run #4 and #1 first. The retrieval experiments can proceed independently on Linux. Keep IMF separate from this Exetasis-Peira evaluation.

## Round 159 and Round 158 Part 3 | Replay milestone reached, reader verification still open

**Keep permanent writes in shadow mode. Use fixed INT8 as the interactive control.** The three Round 158 legacy regressions are fixed. Ordinary writes now carry enough information to rebuild final values. Historical integrity and reader correctness need separate checks before deployment.

Verified the two new parent links, three scripts, worker hashes, result hashes and manifests. Both Round 159 artifacts share one commit. [Round 158 Part 3](https://github.com/Stratum-Research-Group/Exetasis-Peira/blob/cd258f7ebd6ed25c13252871c30b06ae96de1aa4/research_round158_part3.py) · [Round 159 replay](https://github.com/Stratum-Research-Group/Exetasis-Peira/blob/ba166d286242131bccc6d81bb2d54ef099dc18da/research_round159.py) · [Availability and normalization](https://github.com/Stratum-Research-Group/Exetasis-Peira/blob/ba166d286242131bccc6d81bb2d54ef099dc18da/research_round159_part2.py#L97-L185)

### Independent Windows results

60/60 Manifold tests passed and 30/30 hard exits recovered. Both writer orders produced 1,2,3,4. The intact legacy store accepted one successor. The SQL fact mismatch, changed JSON session and unexplained extra version all blocked publication and preserved the legacy intent. [Replay](Exetasis-Peira-tests/round159_check.py) · [Output](Exetasis-Peira-tests/round159_check.txt) · [Legacy matrix](Exetasis-Peira-tests/round159_cleanup.py) · [Output](Exetasis-Peira-tests/round159_cleanup.txt)

[Additional controls](Exetasis-Peira-tests/round159_controls.py) · [Output](Exetasis-Peira-tests/round159_controls.txt). Faults below were injected only into temporary fixtures.

| Control | Observation | Implication |
| --- | --- | --- |
| Two ordinary writes to fact 2 | Independent replay reproduced 0.3 then 0.6 | Confirms final-value replay on Windows |
| Change the earlier committed value from 0.3 to 0.8, keeping its recorded hash and later 0.6 update | Replay still reported a live match | The later event hides the earlier discrepancy. Comparing two copies of the recorded hash does not verify the value. |
| Supply a single-element list for a four-dimensional value | NumPy repeated 0.25 across all four coordinates. The final comparison caught the mismatch. | Enforce exact shape and finiteness before assignment. |
| Save a fresh checkpoint under a snapshot filename | Missing identity sidecar caused refusal before any update | Record refusal reasons. The snapshot file alone is incomplete. |
| Copy the original checkpoint and identity sidecar together | Read succeeded before write and was rejected as stale after write | A historical snapshot also needs consistent generation metadata and an explicit authorization policy. |
| Query [1,1,0,0] while updating the third coordinate | Winner remained fact 0 at 0.125 across both writes. An aligned query returned fact 2 at 0.3 then 0.6. | Use a query whose answer distinguishes generations. |

### What the Linux results establish

**Persistence.** Nick's 1,000-operation run reports 900 accepts, 100 explicit rejections, no unexpected exceptions, ten matching checkpoints and detection of a 0.5 change applied to both live copies. This meets the ordinary-value replay milestone. The helper requires committed_value, so recovery events carrying verified_origin and older records need explicit handling. Validate revisions and eligibility as well as vectors.

**Availability.** Immediate reads returned 120/150 times, bounded retry 150/150 and the pinned path 0/150. Retry p95 was 10.699 ms. The retry loop counts a nonthrowing call as verified without checking its result. The immediate path permits an empty response and does not verify the expected score. The pinned branch catches every exception without recording its cause. Windows reproduced a missing sidecar with the same snapshot setup. The Linux refusal breakdown remains unknown. The three modes run sequentially on one fixture and only retry overlaps recovery. The reported zero unverified reads cannot establish correctness under simultaneous access.

**Retrieval.** The Round 158 Part 3 selector chose INT8 for both corpora. From the recorded timings, charging each method for its own probes and the selector for both sets yields the following totals in milliseconds. These are arithmetic totals excluding unreported loading and switching costs.

| Corpus | Fixed INT8 | Fixed INT4 | Selector | Extra cost vs INT8 |
| --- | ---: | ---: | ---: | ---: |
| SciFact | 53.38 | 92.39 | 66.74 | 13.36 |
| NFCorpus | 40.07 | 73.37 | 50.95 | 10.87 |

**Restoration.** Renormalization removed the effect of every positive scale tested. At 0.9 the dot product changed 90/400 winners and cosine changed none. The negative-score control supports using a separate eligibility mask. A change in winner is not itself a recall improvement. For negative scores, reducing a positive multiplier moves the score toward zero and can improve its rank.

### Round 160 | Eight follow-ups for Nick

1. **Critical — Validate every event before replay.** Reproduce the 0.3 → 0.8 edit hidden by 0.6. Bind the exact committed vector, dtype, shape, operation, store, fact, revision and generation to an independently checked record of the commit. Reject the first inconsistent event even when final state agrees. Include scalar, short, oversized and nonfinite payloads.
2. **Critical — Rebuild mixed histories.** Add ordinary, repair, reconstruction, retirement and eligibility events. Rebuild values, revisions and visibility from an initial snapshot and durable history alone. Define a migration boundary for older records. Compare every 100 operations and each restart. Start with 1,000 mixed operations and scale to 10,000 then 100,000 only after controls pass.
3. **Critical — Verify returned reads.** Use queries that change winner and score across generations. Record generation, ID, score and eligibility from the same read snapshot. Inject empty, stale, wrong-score and unauthorized responses to prove the checker catches them. Separate time to any valid response from time to the new generation.
4. **Critical — Test actual pinned snapshots.** Capture a consistent checkpoint, identity sidecar and metadata view. Test an unchanged pin before recovery, then a newer generation and a revoked fact. Require explicit refusal causes and no resurrection of revoked knowledge. Keep the live reader's integrity checks intact.
5. **High — Compare availability fairly.** Use independent matched stores per mode, five crash boundaries and 30 seeds each. Start reader, retry and unrelated writer at a barrier. Include lock wait and enforce a wall-clock deadline. Record exception classes, unfinished recovery threads, final journal order and p50/p95/p99.
6. **High — Price the selector under drift.** Compare fixed INT8, fixed INT4 and a frozen selector on the same changing workload. Include both load costs, probes, storage, switching, exact ordered rankings and relevance. Report cumulative cost at several volumes and retain fixed INT8 if selection never saves time.
7. **High — Test signed scores and semantic restoration.** Compare post-normalization score weighting with a calibrated additive penalty and projected restoration. Use real paraphrases, negative scores and hard negatives. Apply authorization separately. Evaluate held-out recall and interference during live merges against a one-percentage-point retention-loss budget.
8. **High — Resolve the batch and latency questions.** Compare batches 6, 8, 10 and 12 with identical final rankings and queueing at 128 MiB and uncapped. Freeze latency thresholds on separate probes. Compare candidate density with unique pages on held-out queries. Report paired p99 intervals and slowest-decile misses.

Run 1–4 before expanding the soak. Keep original results intact and publish separate test records for each new control.

## Round 158 interim review | Parts 1 and 2 through 09eae44

**Continue Round 158. Items 4 and 7 remain open.** The original Round 157 failures now pass on Windows. Keep autonomous permanent writes in shadow mode until the journal and replay checks below pass. Use fixed INT8 as the interactive control. For recall, specify whether the serving index normalizes rows after restoration.

Verified both parent links, worker, script and result hashes and manifests. [Worker](https://github.com/Stratum-Research-Group/Exetasis-Peira/blob/5ca5cef90648421f2c360f67a32f7e1de759e55e/round158_worker.py#L638-L693) · [Persistence test](https://github.com/Stratum-Research-Group/Exetasis-Peira/blob/5ca5cef90648421f2c360f67a32f7e1de759e55e/research_round158.py#L170-L231) · [Retrieval test](https://github.com/Stratum-Research-Group/Exetasis-Peira/blob/09eae44642362d98f3908459aa86df16004f800a/research_round158_part2.py)

### Windows recovery evidence

60/60 unit tests and 30/30 process exits passed. Both writer orders produced 1,2,3,4. The worker refused the missing earlier publication, SQL version mismatch and changed verified origin. The intact legacy fixture recovered. [Replay](Exetasis-Peira-tests/round158_check.py) · [Trace](Exetasis-Peira-tests/round158_check.txt) · [Legacy fault tests](Exetasis-Peira-tests/round158_cleanup.py) · [Trace](Exetasis-Peira-tests/round158_cleanup.txt)

Three new tests deliberately changed disposable legacy fixtures. Each accepted the subsequent unrelated write. These tests establish gaps in validation under injected faults. No spontaneous corruption was observed.

| Fixture | Change before recovery | Outcome |
| --- | --- | --- |
| legacy_extra | Append a contiguous v4 while the checkpoint still ends at v3 | Writer appended another v4, leaving 1,2,3,4,4 |
| legacy_fid | Change the SQL fact ID for v3 to 2 while JSON still says 0 | Journal disagreement survived recovery |
| legacy_session | Change the JSON session to other while SQL still says S | Mixed session accepted |

### Remaining work by original item number

1. **Journal continuity, partial.** The current range ends at the number of records. Require the last version and count to equal the expected checkpoint generation for this full-history fixture. Quarantine an unexplained suffix before clearing intent or accepting a writer. Test legitimate pending publications separately.
2. **Payload identity, partial.** The origin recomputation works. Cross-check session, fact, operation, revision, version and payload across SQL, JSON and the expected operation. Use the named publications table. Require all three new fixtures to fail without a charge or intent deletion.
3. **Persistence milestone reached, independent replay open.** Nick ran 1,000 operations across ten Linux child processes with 900 publications. The script groups exceptions with rejections. Separate exceptions, explicit rejections and deferrals and fail on unexpected exceptions. The final check compares memory and index within tolerance. Ordinary [publication records](https://github.com/Stratum-Research-Group/Exetasis-Peira/blob/5ca5cef90648421f2c360f67a32f7e1de759e55e/round158_worker.py#L603-L612) omit the committed value. Persist a replayable value or immutable payload reference. Rebuild from initial state plus events without reading live memory or index. Compare every 100 events and at restarts. Inject matching damage in both live copies. Require detection before scaling to 10k and 100k.
4. **Recovery availability, outstanding.** Run 30 hard exits at each of five boundaries with simultaneous reader, retry and writer. Compare immediate refusal, bounded retry and pinned snapshots. Record eligibility, fact, score, generation and time to a verified result. Preserve failing schedules.
5. **Batch crossover, partial.** At batch eight the Linux medians were 21.83 ms FP32 and 21.94 ms INT8, about 0.5% apart. Treat this as a near tie. FP32 sorts FP32 scores, and INT8 only constructs its final ordered list when candidates exceed k. Return ordered IDs on every path and compare with exhaustive FP64, including exactly k candidates. Include queueing, p99 and paired intervals under 128 MiB and uncapped.
6. **Latency prediction, negative result.** Density correlated 0.3051 with measured in-memory latency and missed 72% of the slowest decile. The threshold was computed on the same 500 samples. Freeze it on separate probes, compare unique pages and score gap at k=1,5,10,50 and measure overhead cold and warm. Keep density out of latency routing for now.
7. **Second-domain selector, outstanding.** Compare both fixed precisions with a frozen selector on FiQA and another labelled collection. Include loading, probes, switching, memory, returned IDs and cumulative time. Report actual supported query counts and paired relevance metrics.
8. **Restoration, synthetic evidence only.** The experiment copies scaled random rows into a dense array and queries with noisy vectors. Test actual text paraphrases, projected restoration, concurrent versioned merges and a separately maintained authorization list with a deliberate leakage control. Part 2 sets all_ok from item 8 alone.

### Independent mathematical check for the Manifold

For a positive strength λ the dot product obeys q·(λx) = λ(q·x), while cosine(q, λx) = cosine(q, x) for nonzero vectors. A pipeline that normalizes after scaling discards this control. To retain it, test a separate score weight after normalization. Keep authorization independent, since a zero score can outrank a negative one.

I reproduced seed 158800 at λ=0.9 (99.5% retained, 96% restored) and compared 100 additional paired seeds. [Experiment](Exetasis-Peira-tests/round158_scale.py) · [Output](Exetasis-Peira-tests/round158_scale.txt)

| λ | Dot-product retained | Dot-product restored | Mean changed winners vs full strength per 400 |
| --- | ---: | ---: | ---: |
| 0.5 | 99.13% | 20.28% | 159.36 |
| 0.8 | 99.12% | 92.90% | 13.26 |
| 0.9 | 98.99% | 96.97% | 4.15 |
| 1.0 | 98.53% | 98.38% | 0 |

With row normalization, zero of 120,000 reduced-strength comparisons changed winner. Log vector norms and score ordering immediately before and after the real index merge to identify which behavior survives deployment.

**Run order for Nick.** Finish items 4 and 7 under the existing numbering. Prioritize the three legacy regressions and independent replay before approving writes. Preserve the original two result sets and publish follow-ups separately.

## Round 157 | Original failures fixed, journal verification still incomplete

**Keep permanent writes in shadow mode and fixed INT8 as the retrieval control.** Nick addressed all eight topics. The original missing-digest and missing-v3 reproductions now fail safely. Three additional disposable-store tests exposed gaps in legacy recovery. The disk test ran 20 real operations, short of the requested 1,000-operation first milestone.

Verified three distinct commits, parent links, scripts, result hashes, manifests and the worker hash. Part 3 was reported twice and counted once. [Integrity](https://github.com/Stratum-Research-Group/Exetasis-Peira/blob/407d92671288426ce8bd36e2dcc6b7e4949bcd28/research_round157.py) · [Retrieval](https://github.com/Stratum-Research-Group/Exetasis-Peira/blob/127c68ef92784c135fd8c08826dcb8c868bdbad0/research_round157_part2.py) · [Disk verifier](https://github.com/Stratum-Research-Group/Exetasis-Peira/blob/7b930dfc931f4445770eb171e07f9049d206e747/research_round157_part3.py#L58-L83)

### Independent Windows evidence

60/60 Manifold unit tests passed. All 30 hard exits recovered. Both writer orders produced 1,2,3,4. All 90 exception interruptions followed by concurrent repair, read and write finished with ordered journals and matching final state. Readers returned fact 0 at 0.125 in 79 cases and fact 1 at zero in four. Seven reads refused a digest mismatch. The zero scores belonged to an eligible orthogonal row. [Replay](Exetasis-Peira-tests/round157_check.py) · [Trace](Exetasis-Peira-tests/round157_check.txt) · [Race](Exetasis-Peira-tests/round157_race.py) · [Counts](Exetasis-Peira-tests/round157_race.txt)

I created real Round 154 cleanup interruptions and varied one journal field or record per fixture. [Reproducer](Exetasis-Peira-tests/round157_cleanup.py) · [Trace](Exetasis-Peira-tests/round157_cleanup.txt)

| Legacy fixture | Round 157 recovery and subsequent write | Part 3 disk check |
| --- | --- | --- |
| Intact | Reached v4 once | Passed |
| Remove v3 | Blocked | Detected |
| Remove v2 while keeping v3 | Accepted, leaving 1,3,4 | Detected after write |
| Set SQL version to 99 while JSON still says 3 | Accepted, leaving SQL versions 1,2,99,4 | Passed |
| Change verified_origin in JSON from 0.125 to 0.875 while retaining the old payload hash | Accepted | Passed |

These faults were deliberately introduced. No spontaneous corruption was observed. The [legacy check](https://github.com/Stratum-Research-Group/Exetasis-Peira/blob/7b930dfc931f4445770eb171e07f9049d206e747/round157_worker.py#L638-L661) searches for one matching JSON record. It trusts the stored payload hash. Part 3 checks JSON sequence and count plus memory/index agreement. It cannot establish that the journal would reproduce the same state.

### Assessment against review 1324d5b

| # | Demonstrated | Remaining evidence |
| --- | --- | --- |
| 1 | Missing digest and changed origin refused | After the index exit the intent was already cleared on refusal. Verify logical state before and after each refusal. |
| 2 | Missing repair record blocked | Earlier gap, column disagreement and edited origin accepted. |
| 3 | Linux 45 hard-exit races, no bad reads, 29 refusals | Compare retry and pinned snapshots at five boundaries with measured recovery latency. |
| 4 | 20 real operations, five child processes, 15 accepted, five rejected | Independent journal reconstruction and scaled restart testing. |
| 5 | 50 FiQA probes selected INT8 for 950 disjoint evaluations | Fixed INT8 2,870.3 ms versus adaptive 3,064.2 ms. Selection cost 193.9 ms extra. Repeat on a second labelled domain with complete ranking and load cost. |
| 6 | Batch eight scan medians 14.30 ms FP32 versus 14.38 ms INT8 | The timing omits queueing, selection and exact reranking. Treat eight as a near tie pending matched full-request measurements. |
| 7 | INT4 density versus extra candidate count gave Spearman 0.9847 at k=10 | Both counts use the same radius test with different thresholds. The slowest decile uses candidate count on those same 300 queries. Validate against held-out wall time. |
| 8 | Gaussian perturbations of random vectors gave 99% retained and 95% restored at lambda 0.9 | Real text paraphrases, projection, live merges and independent authorization checks remain open. The preauthorization check selects only from eligible IDs by construction. |

### Independent recall replication

I reproduced the original seed and paired 100 new seeds across the same scaling sweep. The baseline is retained recall at zero restoration. [Experiment](Exetasis-Peira-tests/round157_recall.py) · [Results](Exetasis-Peira-tests/round157_recall.txt)

| Strength | Mean retained | Mean restored | At least 99% retained and 95% restored | Retained loss at most 1 pp |
| --- | ---: | ---: | ---: | ---: |
| 0.8 | 99.03% | 92.99% | 13/100 | 100/100 |
| 0.9 | 98.92% | 97.32% | 65/100 | 100/100 |
| 1.0 | 98.41% | 98.60% | 34/100 | 85/100 |

Full restoration gained 1.275 percentage points of restored recall over 0.9 on average. It breached the one-point retention budget in 15 trials. Keep 0.9 as a useful synthetic control. Select the deployed strength on separate validation data.

### Round 158 | Eight investigations for Nick

1. **Critical — Validate the complete journal prefix.** Remove each earlier version in turn, reorder records and inject duplicates. Verify insertion order through the checkpoint before accepting legacy recovery. Require refusal before intent deletion or a new reservation. Test a correct restart twice.
2. **Critical — Recompute payload identity.** Cross-check SQL columns, JSON and checkpoint for session, operation, version, fact and payload. Recompute the repair payload from canonical origin and proof. Replay legacy_column and legacy_origin plus one-field variants. Require both worker and offline audit to reject every mismatch.
3. **Critical — Rebuild from disk independently.** Start with 1,000 worker events. Reconstruct values, revisions and eligibility in an empty reference store using only initial state and ordered publications. Report missing event fields. Compare every 100 events and after process restarts. Inject matched corruption in both memory and index as a positive control. Scale to 10,000 and 100,000 only after detection succeeds.
4. **Critical — Measure recovery availability.** Run 30 hard exits per boundary including both sides of completion commit. Release three processes at a barrier. Compare immediate refusal, bounded retry and pinned last-good reads. Record fact, score, eligibility, generation and time to first verified result. Preserve metadata on rejected repairs and report any side effect.
5. **High — Measure the complete batch crossover.** Compare batch sizes 6, 8, 10 and 12 under 128 MiB and uncapped. Include queueing, candidate selection, exact reads and ordered output. Run ten paired launches, require exact parity and report confidence intervals for throughput and p99.
6. **High — Predict actual tail latency.** Freeze the density threshold on training queries. On disjoint queries predict the slowest wall-time decile at k=1,5,10,50. Compare score gap, density and unique page count. Include predictor overhead, false negatives and calibration under warm and cold storage.
7. **High — Test adaptive selection on a second domain.** Run fixed INT8, fixed INT4 and a frozen policy on FiQA and a separately labelled corpus. Randomize order and charge loading, probing, switching and both indexes. Return ordered IDs and report cumulative time, memory and relevance per domain.
8. **High — Test semantic restoration through the live index.** Use independently authored queries, overlapping facts and hard negatives. Compare strengths 0.8, 0.9 and 1.0 against projected restoration. Interleave updates and merges. Evaluate actual returned IDs against an external authorization list with a known leakage control. Report recovery under the one-point retention budget on held-out queries.

Run 1–4 first. Keep the retrieval timings isolated from the recovery workload. Preserve failed fixtures and report partial runs separately.

## Round 156 | All 15 topics addressed, two recovery failures remain

**Keep permanent writes in shadow mode.** The original changed-origin tests and genuine Round 154 migration now pass on Windows. Two additional damaged-store tests still accept an unrelated write. For interactive retrieval keep AVX-512 INT8 as the baseline on Nick's host. Measure complete requests before choosing a batch threshold.

Verified the parent chain, five script hashes, worker, five result hashes, manifests and all_ok flags through [bf07128](https://github.com/Stratum-Research-Group/Exetasis-Peira/commit/bf07128de4c917b2b269dcb1436148efa0cca0ff). The flags cover the assertions implemented by each script. The table below compares those assertions with the [original programme](https://github.com/kevinmccairn-arch/imf-engineering-review-temp/blob/10c511e/Exetasis-Peira.md).

### Windows findings

[Recovery test](Exetasis-Peira-tests/round156_check.py) · [Output](Exetasis-Peira-tests/round156_check.txt) · [Transaction and migration tests](Exetasis-Peira-tests/round156_cleanup.py) · [Output](Exetasis-Peira-tests/round156_cleanup.txt) · [Race test](Exetasis-Peira-tests/round156_race.py) · [Output](Exetasis-Peira-tests/round156_race.txt)

60/60 Manifold unit tests passed. All 30 process exits at the original boundaries recovered. Both sides of the completion commit recovered, changed operation ID was refused and both writer orders produced 1,2,3,4. Across 90 separate exception interruptions followed by simultaneous reader, repair and writer processes, every final state and journal order matched. Eight reads refused a digest mismatch and three returned score zero. The race harness logged scores without fact IDs, so those three reads cannot establish which row was served.

| Deliberate fault in a temporary fixture | Windows result |
| --- | --- |
| Change only pending origin after memory or index exit | Both writes refused. After index exit, reconciliation had already removed the pending checkpoint intent. |
| Real Round 154 cleanup exit, intact journal | Two retries and a new write succeeded, versions 1,2,3,4. |
| Same legacy exit with only the v3 journal record removed | Two retries and write accepted. Journal ended at 1,2,4. |
| After memory exit change origin from 0.125 to 0.875 and remove its saved payload digest | Write accepted. Memory stayed 0.125 while index and journal held 0.875. |

These are injected inconsistencies. No spontaneous corruption was observed. In the [worker](https://github.com/Stratum-Research-Group/Exetasis-Peira/blob/bf07128de4c917b2b269dcb1436148efa0cca0ff/round156_worker.py#L665-L719), legacy validation checks the checkpoint without checking the publication journal. The [pending repair path](https://github.com/Stratum-Research-Group/Exetasis-Peira/blob/bf07128de4c917b2b269dcb1436148efa0cca0ff/round156_worker.py#L806-L825) checks the saved digest only when present. Before index publication there is no checkpoint entry to catch a missing digest.

### Evidence against the 15 requirements

[Part 1](https://github.com/Stratum-Research-Group/Exetasis-Peira/blob/bf07128de4c917b2b269dcb1436148efa0cca0ff/research_round156.py) · [Part 2](https://github.com/Stratum-Research-Group/Exetasis-Peira/blob/bf07128de4c917b2b269dcb1436148efa0cca0ff/research_round156_part2.py) · [Part 3](https://github.com/Stratum-Research-Group/Exetasis-Peira/blob/bf07128de4c917b2b269dcb1436148efa0cca0ff/research_round156_part3.py) · [Part 4](https://github.com/Stratum-Research-Group/Exetasis-Peira/blob/bf07128de4c917b2b269dcb1436148efa0cca0ff/research_round156_part4.py) · [Part 5](https://github.com/Stratum-Research-Group/Exetasis-Peira/blob/bf07128de4c917b2b269dcb1436148efa0cca0ff/research_round156_part5.py)

| # | Evidence | Remaining question |
| --- | --- | --- |
| 1 | Original payload changes blocked | Missing digest permits inconsistent recovery. |
| 2 | Valid legacy fixture recovered | Missing publication accepted. |
| 3 | Linux hard-exit races 30/30, 17 reader refusals | Expand from ten to thirty per cut and include both completion boundaries. |
| 4 | Recovery after four delays | Compare bounded retry against pinned snapshots with reader IDs and latency. |
| 5 | 60 comparisons on a Python list of 6,009 events | Rebuild from actual persisted worker events across restarts. |
| 6 | Older results consolidated | No new frozen selector ran on 50 probes and 950 held-out queries. |
| 7 | INT8 p50 4.26–4.78 ms over seven settings | No crossover observed. A 100-query pilot cannot establish a reliable p99 or minimum feasible cap. |
| 8 | 200 queries, page ordering p99 5.01 to 4.89 ms | Randomize order, isolate cache effects and estimate paired uncertainty. |
| 9 | Gap correlation −0.609 at k=1 and −0.069 at k=10 | Predict slow queries out of sample using density near rank k. |
| 10 | 6,528 numerical checks, zero violations | Derive per-kernel depth beyond the shared d+16 allowance. Compare padding and exact winners. |
| 11 | INT8 scan won at batches 1 and 4, FP32 GEMM at 16 and 64 | Batch 8 untested. Include queueing, selection and reranking. |
| 12 | Previous domain results reused | Recompute rankings, relevance and paired intervals on each corpus. |
| 13 | Delta packing timed with 20-query parity checks | Include concurrent queries, version pinning and merge costs. |
| 14 | Scaling restore rows by 0.5 reached perfect self-query recall | Test independent queries, interference and projected recall against matched controls. |
| 15 | 100,000 simulated events, 100 array comparisons | Both arrays receive the same increments. The harmful counter stays at initialization. No measured harmful-write rate or durable restart evidence. |

Linux timing figures above come from Nick's reports. The Windows runs independently exercised recovery and concurrency.

### Round 157 | Priority experiments for Nick

1. **Critical — Require an independent payload check.** Repeat drift_missing from the Windows fixture. Remove the saved digest before and after index publication, with and without an origin change. Validate before changing metadata, memory, intent, eligibility or ledger. Require an independently matching durable payload or explicit quarantine. Compare logical state before and after refusal.
2. **Critical — Validate legacy journal continuity.** Run legacy_gap and variations with wrong version, payload, fact and operation. Match the journal to the checkpoint before clearing the intent. Block new writes on unresolved gaps. If a verified rebuild is possible, require exactly one v3 before v4 and a second idempotent restart.
3. **Critical — Establish reader semantics during recovery.** Cross five hard-exit cuts with 30 barrier races each. Record selected ID, score, eligibility and generation. Compare immediate refusal, bounded retry and pinned snapshots under 0–100 ms delay. Reject any unverified result. Publish retry p99 and permanent refusal count separately.
4. **Critical — Make replay and the soak independent.** Start with 1,000 actual worker operations. Destroy the test process, reopen disk state and reconstruct a second store from journal records and the initial snapshot alone. Compare every 100 generations. Inject a known harmful update and dropped publication as positive controls. Require both detected before scaling to 10,000 then 100,000 events. Record actual restart count, memory growth and first mismatch.
5. **High — Execute the selector.** Freeze on 50 real probes, save the choice, then execute on 950 disjoint FiQA queries and a second labelled domain. Charge loading, calibration, both indexes and switching. Compare cumulative elapsed time against fixed INT8 and INT4. Report no break-even if warranted by the new measurements.
6. **High — Locate the end-to-end batch crossover.** Run batches 4, 6, 8, 10, 12, 14 and 16 on matched queues under 128 MiB and uncapped. Include all reads, top-k and reranking. Require identical ordered results and ten paired launches. Report throughput under a declared p99 target.
7. **High — Predict and control reranking cost.** Compare the top gap with the count of approximate scores close to rank k, scaled by row uncertainty. Fit only on probes. Predict the slowest decile and report false negatives and actual latency at k=1,5,10,50. Never drop candidates solely on the predictor.
8. **High — Test genuine selective recall under live updates.** Use distinct paraphrased queries, hard negatives and overlapping retained and restored facts. Compare scaling, projection, full restoration and no restoration through a versioned overlay with periodic merges. Require zero unauthorized returns and at most one percentage point retained-recall loss. Report the recovery curve and merge p99.

Prioritize 1–4 before enabling permanent writes. Run retrieval separately from storage stress. Preserve the original Round 156 numbers and attach raw records for each new result.

## Round 155 | Journal order restored. Validate the repair payload before automatic recovery

**Keep autonomous writes in shadow mode. Keep AVX-512 INT8 as the baseline on the tested host.** Round 155 fixes the original cleanup window and preserves journal order in the Windows runs. A damaged pending repair can still produce a successful write with different values in memory and the index. Round 155 #6 remains open and continues below as Round 156 #6.

Verified both parents, scripts, worker hash, result hashes and manifests. [Worker](https://github.com/Stratum-Research-Group/Exetasis-Peira/blob/963841cf049a59b4b208ab028b67be9acb172b0f/round155_worker.py#L757-L838) · [Linux recovery experiments](https://github.com/Stratum-Research-Group/Exetasis-Peira/blob/963841cf049a59b4b208ab028b67be9acb172b0f/research_round155.py) · [Retrieval experiments](https://github.com/Stratum-Research-Group/Exetasis-Peira/blob/e158f64f01e9f9af4c15c8b72a792746cf7326ae/research_round155_part2.py)

### Windows evidence

The two Manifold suites passed 60/60. All 30 original hard exits recovered. Both writer-first and repair-first produced 1,2,3,4 in insertion order. A changed operation ID was refused. [Replay](Exetasis-Peira-tests/round155_check.py) · [Trace](Exetasis-Peira-tests/round155_check.txt)

After exception-based interruptions I released three Windows processes for repair, write and read. All 90 schedules finished with the expected journal and final state. Four of 30 readers immediately after index interruption refused a digest mismatch. The other 86 returned 0.125. Nick's Linux runs use hard exits followed by randomized sequential calls. Combining hard exits with simultaneous recovery remains open. [Race harness](Exetasis-Peira-tests/round155_race.py) · [Counts](Exetasis-Peira-tests/round155_race.txt)

| Independent disposable-store experiment | Observed result |
| --- | --- |
| Exit immediately before or after the new completion transaction commits | Both recovered after two retries and an unrelated write. No pending intent remained. |
| Real Round 154 exit before cleanup, then Round 155 restart | Both retries and unrelated write refused. A completed repair and one intent remained at v3. |
| Change only pending origin_json from 0.125 to 0.875 after memory exit | Unrelated write accepted. Final memory 0.125, index 0.875, journal 0.875. |
| Same change after index exit | Write accepted. Memory and index 0.125, journal 0.875. Journal and checkpoint payload hashes differed. |

The last two cases deliberately inject inconsistent metadata. They establish a missing consistency check under that fault model. No spontaneous corruption was observed. A valid sequence of version numbers alone cannot certify replay. [Transaction, migration and fault tests](Exetasis-Peira-tests/round155_cleanup.py) · [Trace](Exetasis-Peira-tests/round155_cleanup.txt)

### 128 MiB retrieval

Recomputed from Nick's ten paired Linux launches on 1,000 FiQA queries repeated against 100,000 documents. Means of launch percentiles in ms. Each method matched the ordered reference 10,000/10,000 times.

| Packed method | p50 | p95 | p99 | Mean candidates | Mean reported peak RSS |
| --- | ---: | ---: | ---: | ---: | ---: |
| AVX-512 INT8 | 4.27 | 5.67 | 6.75 | 12.2 | 73.3 MB |
| AVX2 INT8 | 4.72 | 6.34 | 7.59 | 12.2 | 73.3 MB |
| AVX-512 INT4 | 6.27 | 14.87 | 35.03 | 305.6 | 56.2 MB |

AVX-512 INT8 beat AVX2 on p99 in 9/10 launches. My 50,000-resample paired 95% interval for the difference was −1.71 to −0.16 ms. INT4 saved about 17 MB at a 5.19× p99 cost. Nick observed zero violations in 9,216 arithmetic checks. Windows independently matched the exhaustive top five on 300/300 masked cases per kernel at four query scales. This tests correctness on synthetic vectors. The timing evidence comes from Linux. [Native tests and analysis](Exetasis-Peira-tests/round155_avx.py) · [Output](Exetasis-Peira-tests/round155_avx.txt)

## Round 156 | 15 overnight research directions for Nick

**Linux run order.** Start with 1–3 on disposable stores. Run 6 and 7 early while the corpus is available. Keep 4–5 and 8–15 independent of repair outcomes. Run timed jobs alone, pin thread counts, record actual caps and swap, and pilot one cell before expanding. Reserve the final 20 minutes for verification. Save each cell immediately with seed, commit, settings, status, raw observations and elapsed time. Resume missing cells only. Preserve failing fixtures and report skipped or unavailable data explicitly. Windows replay stays with the reviewer.

### Critical integrity experiments

1. **Bind pending repairs to their original payload.** Reproduce both origin changes above before applying a fix. Persist the accepted canonical payload identity at creation. Compare session, fact, proof, origin and operation against it before automatic drain. Cross-check any existing checkpoint and journal entry. Vary one field at a time at each cut. Require refusal before any new charge, mutation or eligibility change and exact success on unchanged controls.
2. **Recover legacy completed repairs.** Create the fixture with the actual v154 worker exiting at cleanup. Restart v155 or its successor. Reconcile a leftover intent only when store, operation, proof, version, payload, file digest and journal agree. Require two idempotent retries and a fresh writer to reach v4 once. Quarantine mismatches and retain the evidence.
3. **Combine crashes with simultaneous recovery.** Run 30 seeds per cut after memory, index and journal and on both sides of completion commit. Release reader, retry and unrelated writer at a process barrier. Save start and finish times, returned IDs, generations, ledger and insertion order. Require a legal serial history, no stranded intent and no duplicate charge.
4. **Bound reader unavailability.** Delay index reconciliation by 0, 5, 25 and 100 ms. Compare immediate refusal, bounded retry and a pinned last-good snapshot. Measure refusal rate, stale age, p99 and recovery time. Distinguish a genuinely foreign file from an announced successor. Never serve an unverified row.
5. **Rebuild independently from the journal.** Replay 10,000 mixed writes, repairs, rejections and retries into an empty reference store using only the agreed initial state and durable events. Compare every 100 generations and after restarts. Check per-fact values, eligibility, version, payload and query winners. Report the earliest divergent event even when final versions match.

### Retrieval and mathematical validation

6. **Finish Round 155 #6, adaptive precision.** Freeze the selector on 50 probes and log the choice before 950 disjoint evaluations. Compare fixed INT8, fixed INT4 and the selector on the same orders. Repeat on a second labelled domain using its actual available query count. Charge both index footprints, load, probes and switches. Report cumulative cost and the first sustained break-even volume, or no break-even.
7. **Locate the memory crossover.** Sweep 64, 80, 96, 112, 128 and 160 MiB and uncapped using isolated cgroups. Start with 100 matched queries per cell. Expand near the crossover to ten paired 1,000-query launches. Include FP32 and scalar INT8 controls. Record cold and warm reads, memory.peak, faults, p99 and out-of-memory outcomes. Identify the smallest feasible cap for each method.
8. **Explain the INT4 latency tail.** Log candidates, unique backing pages, bytes read and latency per query. Compare random candidate order, page-sorted reads and coalesced reads on identical candidate sets. Require equal winners. Report how much p99 changes when page count falls at fixed candidate count.
9. **Predict reranking cost from score gaps.** For each query count eligible rows whose approximate score plus radius times query norm reaches the kth exact seed score. Compare predicted extras excluding seeds with actual reads at k = 1, 5, 10 and 50. Test whether a cheaper initial score-gap statistic predicts high-cost queries on held-out data. Report calibration and false negatives for the slowest decile.
10. **Derive and test a kernel-specific error bound.** For accumulation followed by rounded scaling, check the product term in (1 + gamma_m)(1 + u) − 1. Derive m from each kernel's accumulation, horizontal reduction and scalar tail. Compare fixed 1e−5, current and derived radii on cancellation, near ties, extreme finite scales and dimensions around vector boundaries. Record violations, extra rows and exact k=5/10 agreement.
11. **Measure batching versus interactive latency.** Test batch sizes 1, 4, 16 and 64 under steady and bursty arrivals. Compare packed scans with batched FP32 matrix multiplication at 128 MiB and uncapped. Include queue time, throughput and p99. Select the highest throughput satisfying a declared latency target.
12. **Test generalisation across query domains.** Run FiQA, SciFact and NFCorpus separately using cached queries and relevance labels. Track ordered agreement with FP64 separately from recall, MRR and nDCG@10. Stratify by score gap and document length. Report actual unique queries and paired uncertainty within each domain.

### Manifold integration and long-run behaviour

13. **Update a live packed index.** Interleave 1%, 5% and 20% document updates with reads. Compare full rebuild, immutable delta overlay and periodic merge. Pin each query to one generation and check against exhaustive scoring at that generation. Measure stale hits, merge cost, write amplification and peak bytes.
14. **Exercise selective forgetting through retrieval.** Use labelled retain, retire and restore sets. Sweep reactivation strength from 0 to 1 in tenths. Compare projected restoration with full restore and no restore at matched storage. Maximise recovered recall subject to at most one percentage point loss on retained facts. Count retired facts returned before authorisation separately.
15. **Run a resumable shadow soak.** Mix queries, delayed evidence, duplicate requests, repairs and controlled restarts for up to 100,000 events within the remaining window. Compare to a serial reference every 1,000 events. Save memory growth, p99, unresolved work, budget, harmful writes and exact replay parity. Stop the affected stream on divergence and retain a minimal replay. Never publish test changes into live memory.

**Morning decision.** Report each item as passed, failed, partial or blocked. Lead with the first divergent fixture, the smallest cap meeting the latency target and whether adaptive precision recovered its total cost. Keep fixed INT8 as control until measured evidence changes that choice.

## Round 154 | Correct repair versions, a cleanup crash that blocks writes, and faster INT8 at p99

**Keep permanent writes in shadow mode.** The duplicate journal version and changed operation ID cases from Round 153 now pass. A process exit immediately after repair completion can still block subsequent writes. **Use AVX-512 INT8 as the baseline on the tested uncapped Linux host.** Its p99 advantage over AVX2 held across all ten launches.

Verified both parent links, scripts, worker, result hashes and manifests through [fe88b39](https://github.com/Stratum-Research-Group/Exetasis-Peira/commit/fe88b394925f6a6383bbc04633f3720c3db9d7f4). The Windows Manifold suites passed 60/60. [Replay](Exetasis-Peira-tests/round154_check.py) · [Trace](Exetasis-Peira-tests/round154_check.txt) · [Linux integrity script](https://github.com/Stratum-Research-Group/Exetasis-Peira/blob/1ee0f3a7b47eb81dc8b2a17cf6ebaf50fc54d879/research_round154.py)

### Windows recovery findings

**Completion and cleanup are separate commits.** I forced a child process to exit at entry to the intent cleanup function, after the [repair transaction](https://github.com/Stratum-Research-Group/Exetasis-Peira/blob/fe88b394925f6a6383bbc04633f3720c3db9d7f4/round154_worker.py#L1363-L1386). Memory and index both held 0.125 at v3. SQLite held a completed repair and its pending intent. Validation requires a pending operation, so two identical retries and an unrelated fact-2 write all failed. Reading still worked. This is a write availability failure. [Reproducer](Exetasis-Peira-tests/round154_cleanup.py) · [Trace](Exetasis-Peira-tests/round154_cleanup.txt)

**Journal sequence depends on who recovers first.** The ordinary replacement checks and all 30 hard exits at the three original repair boundaries recovered. A changed pending ID was refused. Writer-first now assigns v3 to the repair correctly, yet appends v4 before v3. The Linux test sorts versions and runs the two calls sequentially. A consumer advancing a version watermark on every arrival could miss v3.

In a separate experiment I interrupted repair with an exception and released three Windows processes together for read, retry and unrelated write. All 90 schedules ended at v4 with fact 0 equal to 0.125 in memory and index. The journal column and JSON versions agreed. [Race harness](Exetasis-Peira-tests/round154_race.py) · [Counts](Exetasis-Peira-tests/round154_race.txt)

| Interruption | Insertion order 1,2,3,4 | Insertion order 1,2,4,3 | Reader refusals |
| --- | ---: | ---: | ---: |
| After memory | 30 | 0 | 0 |
| After index | 17 | 13 | 1 digest mismatch |
| After journal | 30 | 0 | 0 |

### Retrieval results and scope

I recalculated Nick's uncapped Linux results on 100,000 documents and 1,000 held-out FiQA queries. Entries are means of run-level percentiles in milliseconds. INT4 had one launch. Each other method had ten. [Source](https://github.com/Stratum-Research-Group/Exetasis-Peira/blob/fe88b394925f6a6383bbc04633f3720c3db9d7f4/research_round154_part2.py) · [Windows kernels and timing analysis](Exetasis-Peira-tests/round154_avx.py) · [Trace](Exetasis-Peira-tests/round154_avx.txt)

| Method | p50 | p95 | p99 | Mean exact candidates | Ordered top-ten agreement |
| --- | ---: | ---: | ---: | ---: | ---: |
| FP32 mmap | 6.556 | 7.701 | 8.637 | 100,000 | 10,000/10,000 |
| AVX2 INT8 | 3.774 | 4.586 | 5.162 | 12.186 | 10,000/10,000 |
| AVX-512 INT8 | 3.389 | 4.161 | 4.643 | 12.186 | 10,000/10,000 |
| AVX-512 INT4 | 4.565 | 6.521 | 7.900 | 305.572 | 1,000/1,000 |

AVX-512 INT8 won 10/10 paired launches at each percentile. With 50,000 paired bootstrap resamples the p99 difference versus AVX2 was −0.836 to −0.309 ms (95% interval). The previous five-launch interval crossed zero. Windows independently checked the three native functions using the worker selector, eight seeds and an exhaustive FP64 reference. Each matched 300/300 synthetic ordered top-five cases including ties and sparse masks. The Windows checks assess correctness only.

The timed kernels now use a rounding allowance. The proof still needs to account for multiplying by the scale after summation while the residual uses individually rounded decoded rows. The 128 MiB comparison, scalar control, separate cold/warm logs and paired fixed-padding comparison remain outstanding. The 50/950 split appears in comments. The script executes a single full INT4 pass without a measured switching decision. Fixed INT8 is the best measured choice here. General switching economics remain open.

### Round 155 | Six investigations for Nick

1. **Critical — Commit completion and intent deletion atomically.** In the same SQLite transaction delete only the matching intent and finish the repair. Recover existing completed-plus-pending fixtures only after validating store, operation, generation, digest and journal. Exit before and after commit. Require two retries and an unrelated writer to succeed with one repair record, no additional charge and no leftover intent. Refuse a mismatched fixture.
2. **Critical — Prevent journal gaps visible to consumers.** Finish pending repair publication before the next writer, or expose only a contiguous committed prefix. Pause after v4 and before delayed v3. Restart a watermark reader at that boundary. Require exactly-once delivery of 1,2,3,4 in order without sorting the test result. Check both journal fields and replayed state.
3. **Critical — Race real processes after hard exits.** Combine the exit and barrier tests. Run 30 schedules at each original boundary and the cleanup boundary, including ordinary replacement first. Record reader generation, fact ID, eligibility, ledger charge, remaining intents and journal insertion order. Distinguish a valid old snapshot from transient refusal. Require no incorrect read and bounded recovery for any refused read.
4. **High — Complete constrained retrieval measurements.** Run ten paired launches at 128 MiB and uncapped with identical 1,000-query orders for scalar INT8, FP32, AVX2 INT8 and both AVX-512 precisions. Record effective limits, threads, startup, cold and warm per-query times, IDs, faults and bytes. Report paired p99 intervals and INT4 memory savings.
5. **High — Validate the numerical bound against the implemented arithmetic.** Separate the residual against the exact scaled integer vector from accumulation, horizontal reduction and final scaling error. Compare derived padding and fixed 1e-5 on identical native inputs. Check cancellation, near ties, non-unit queries and tail dimensions. Report maximum bound violation, missed winners and extra candidate cost for k=5 and 10.
6. **High — Execute the selector and publish its decisions.** Freeze a rule on 50 probes, log the selection before the remaining 950 queries, and evaluate against both fixed policies on identical orders. Repeat on a second labelled domain. Charge loading, both indexes, probes and switching. Report cumulative time and memory at several query volumes, including cases where INT8 alone wins.

## Round 153 | Reconstruction recovers on Windows. A later writer can take its journal version

**Keep permanent writes in shadow mode. Use fixed INT8 as the retrieval baseline.** Windows reproduced the fixes for both Round 152 failures. A new writer can still leave two operations recorded at version 4 with no record at version 3. For uncapped retrieval, AVX-512 improved median and p95 latency on all five paired launches.

Verified both parent links, both scripts, the worker, both result hashes and every manifest entry. [Part 1](https://github.com/Stratum-Research-Group/Exetasis-Peira/blob/7e4c5facdd0b0770965d635a0ca60d329aa3581c/docs/research-round153.md) · [Worker](https://github.com/Stratum-Research-Group/Exetasis-Peira/blob/7e4c5facdd0b0770965d635a0ca60d329aa3581c/round153_worker.py#L1311-L1331) · [Part 2 implementation](https://github.com/Stratum-Research-Group/Exetasis-Peira/blob/bbb10e3ec284ae705c613b05ca2d7f3278f3f074/research_round153_part2.py#L155-L222)

### Windows verification and remaining integrity issues

[Recovery harness](Exetasis-Peira-tests/round153_check.py) · [Trace](Exetasis-Peira-tests/round153_check.txt) · [Kernel and timing checks](Exetasis-Peira-tests/round153_avx.py) · [Results](Exetasis-Peira-tests/round153_avx.txt)

The two Manifold suites passed 60/60 on Windows with two OpenBLAS threads. All six ordinary replacement interruptions recovered. Three readers waited for repair. Reconstruction recovered 10/10 after each of memory, index and journal writes. The six incomplete-metadata controls and initialization passed. The previous substituted file with a missing digest now blocks both reading and unrelated publication.

I interrupted reconstruction immediately after its index write at version 3. After restarting, I varied which operation ran first and retried the repair twice. These are controlled interleavings. The harness prints the journal evidence even when the worker returns success.

| First operation after exit | Recorded versions in observed order | Final fact 0 memory / index |
| --- | --- | --- |
| Repair | 1, 2, 3, 4 | 0.125 / 0.125 |
| Unrelated fact-2 write | 1, 2, 4, 4 | 0.125 / 0.125 |
| Fact-2 write after deliberately changing only the pending operation ID | 1, 2, 4, 4 | 0.125 / 0.125 |

The worker reconciles the pending file using version and digest, discarding the operation ID at line 664. After the unrelated write, repair journals the current store version, which has advanced to 4. The recovered values agree, but the journal loses the original generation. Nick's #3 checks the final score and metadata after a sequential writer-first run. Those checks cannot detect the missing generation.

### Retrieval evidence and limits

I recalculated all 15 Linux launch summaries. Each method matched the reference top ten on 1,000 FiQA queries repeated five times. Times below are means of launch percentiles in milliseconds. The last column enumerates all 3,125 ordered bootstrap resamples of the five paired launch differences. Negative values favor AVX-512.

| Metric | FP32 mmap | AVX2 INT8 | AVX-512 INT8 | AVX-512 minus AVX2, 95% interval |
| --- | ---: | ---: | ---: | ---: |
| p50 | 6.445 | 4.647 | 4.244 | −0.451 to −0.356 |
| p95 | 7.715 | 5.968 | 5.629 | −0.463 to −0.220 |
| p99 | 8.513 | 7.123 | 6.746 | −0.738 to +0.087 |

The 1.52× median speedup compares AVX-512 INT8 with FP32. Against AVX2 the median fell 8.7%. The p99 interval includes zero. Five uncapped launches leave the requested 128 MiB, scalar, cold/warm and ten-launch comparisons open. Windows verification covered numerical correctness. The real-corpus Linux timings are from Nick's saved results.

**Top-five verification.** Part 2 scores decoded rows in FP64. Its nonempty sparse checks assign `exp = got`. The timed native top-ten path still uses fixed 1e-5 padding. The reported gamma bound exceeds this padding, which by itself says nothing about how many actual rounding errors exceed it. Independently, I compiled the AVX2 and AVX-512 functions on Windows and passed their scores through the worker selector with eight seeds, k=5 and the proposed radius. Both matched an independent exhaustive reference in 300/300 cases each, including ties and eligible counts 0, 1, 3, 5, 6, 7, 8, 9, 12 and 1,024. Both functions used the same AVX-512-capable build.

**Precision switching.** Part 2 reads Round 151 AVX2 medians. With savings of −2.545 ms per query there is no break-even for that switch. The experiment did not execute a selector on held-out traffic or measure AVX-512 INT4.

### Round 154 | Six investigations for Nick

1. **Critical — Preserve reconstruction generation.** Bind the repair's assigned version to its durable operation before file replacement. Drain unfinished publication before advancing the generation. Replay both Windows schedules after each repair exit. Require exactly one journal record per operation, repair at v3 and unrelated write at v4, consistent record JSON and no additional charge after double retry.
2. **Critical — Validate pending operation identity.** Match the intent to the durable proposal or repair, operation type, store, base, successor and proof or payload. Vary only the ID, then use a different valid operation ID. Require refusal before metadata advancement or intent deletion. A valid intent must still recover.
3. **Critical — Race recovery processes.** Start a reader, exact retry and unrelated writer behind a barrier after each crash point. Include an ordinary replacement pending first. Run 30 schedules per boundary on Linux and retain the seeds for Windows replay. Check serial histories, journal versions, eligibility, ledger charges and zero stranded work. Fail the script on any discrepancy.
4. **High — Complete matched tail measurements.** Compare FP32, scalar INT8, AVX2 and AVX-512 on identical 1,000-query orders at 128 MiB and uncapped over ten randomized paired launches. Save cold and warm per-query IDs, scores, faults and latency. Verify actual limits and thread counts. Report paired p95 and p99 uncertainty separately.
5. **High — Apply the bound to the timed kernel.** Account for integer products, FP32 accumulation and reduction, final scale multiplication and decoded-row rounding. Bound the difference against the same mathematical reference used for reranking. Run fixed and derived padding through the actual selector on sparse masks, cancellation, ties crossing rank five and ten, and real queries. Require zero missed winners and report extra rows and latency.
6. **High — Execute a precision selector.** Fit on a separate query split and freeze the rule. Measure fixed INT4, fixed INT8 and switching on two labelled query domains with the same hardware path. Charge loading, both index sizes, probing and switching. Compare predicted and measured cumulative time at multiple volumes and retain fixed INT8 if savings stay nonpositive.

## Rounds 150 Part 5 through 152 | INT8 leads on real documents. Reconstruction still needs crash recovery

**Use fixed INT8 as the retrieval baseline for the AI Manifold. Keep permanent writes in shadow mode.** The new worker closes the previous unrelated-write failure with intact metadata. Two reconstruction crash points now block legitimate retries. A separate fault-injection test exposed an unsafe write when a stored digest is missing.

Checked three parent links, four scripts, four result hashes and manifests, and the Round 151 worker hash. [Real corpus](https://github.com/Stratum-Research-Group/Exetasis-Peira/blob/2920750d30de809268ff4508142d228d491f630d/docs/research-round150-part5.md) · [Worker](https://github.com/Stratum-Research-Group/Exetasis-Peira/blob/2920750d30de809268ff4508142d228d491f630d/round151_worker.py) · [Query regimes](https://github.com/Stratum-Research-Group/Exetasis-Peira/blob/2491308bfe86f788f7ab08571c93f4c678e8e036/research_round151_part2.py) · [AVX-512 benchmark](https://github.com/Stratum-Research-Group/Exetasis-Peira/blob/79f7e09187dfcda304ce0e48da8608d865ecde00/research_round152.py)

### Independent Windows results

[Recovery test](Exetasis-Peira-tests/round152_check.py) · [Recovery trace](Exetasis-Peira-tests/round152_check.txt) · [Native kernel test](Exetasis-Peira-tests/round152_avx.py) · [Timing recalculation and kernel trace](Exetasis-Peira-tests/round152_avx.txt)

Python 3.12.14, NumPy 2.3.5, two OpenBLAS threads. All 60 unit tests and six base validation checks passed. Three readers waited for reconstruction and selected fact 1. The additional process-exit tests use disposable stores. The trace reports failed retries explicitly.

| Interrupted operation | Exact retries recovered | Observation |
| --- | ---: | --- |
| Ordinary replacement, six boundaries including both sides of file replacement | 6/6 | Fact 0 returned 0.425. Changed predecessor refused. |
| Reconstruction after memory write | 10/10 | Exact retry restored eligibility and consistent metadata. |
| Reconstruction after index write | 0/10 | Checkpoint v3, expected v2. Reads refused. |
| Reconstruction after journal write | 0/10 | Same mismatch even with the journal entry present. |

**Recovery regression.** The normal publisher stores an intent before replacing its checkpoint. Reconstruction saves directly at worker line 1291 and records metadata after the journal. Re-entry validates the base at line 1193 before it can finish the pending repair. Memory and index both contain 0.125, yet the store cannot serve the read. Preserve the digest check and make the repair recoverable.

**Incomplete metadata.** With a substituted v4 checkpoint, the worker correctly refused replay and a different fact's update. I then deleted only the SQLite store_meta.ckpt_sha256 entry in that disposable fixture. An unrelated fact-2 write succeeded and produced v5. Fact 0 became searchable at 0.875 while memory still held 0.425. This required deliberate metadata loss as well as file substitution. Its frequency in ordinary operation is unknown.

### What the retrieval evidence supports

Round 150 Part 5 uses 57,638 FiQA and 42,362 TREC-COVID documents. All 1,000 queries are FiQA (648 test, 352 development). The second corpus supplies distractors. INT8 averaged 12.2 candidates against 305.5 for INT4. Ordered agreement with the exhaustive ranking and relevance to users are separate measures. Reported Recall@10 was 0.4521 and nDCG@10 was 0.3777. The warm FP32 run used 100 queries versus 1,000 for packed methods per repetition. The initial pass used 50 each. Use Round 152 for the matched comparison.

**Linux times in milliseconds**, recomputed as the means of three run-level percentiles on the same first 200 queries per method. Each cell matched the ordered reference 600/600 times across repeated queries.

| Memory | FP32 mmap p50 / p95 | AVX2 INT8 p50 / p95 | AVX-512 INT8 p50 / p95 |
| --- | ---: | ---: | ---: |
| 128 MiB | 60.09 / 73.22 | 5.03 / 6.48 | 4.64 / 7.34 |
| Uncapped | 6.36 / 7.31 | 4.95 / 6.42 | 4.67 / 5.88 |

AVX-512 reduced p50 relative to AVX2 by 7.7% and 5.7% respectively. The 12.95× and 1.36× ratios compare the entire packed retrieval path against FP32. At 128 MiB one AVX-512 run reached 10.99 ms p95. The direct kernel comparison in the script checks only Q[0]. On Windows I compiled both functions with Zig and checked 300 masked queries per kernel on paired near-duplicate rows at dimensions 30, 384 and 386. All ordered top tens matched exhaustive FP64 scoring after reranking. This checks numerical behavior on synthetic inputs. Linux cgroup and storage timings come from Nick's artifacts.

**Remaining evidence gaps.** Round 151 tests the winner among five seeds in three synthetic regimes. The real-data timing uses eight seeds for one winner. The adaptive decision compares two aggregate medians. Neither establishes top-five performance or the cost of an executed adaptive policy. The real corpus milestone is met. Per-query traces and paired uncertainty remain outstanding.

### Round 153 | Six investigations for Nick

1. **Critical — Recover reconstruction after index and journal exits.** Persist the repair key, proof, base version and digest, and exact intended successor before replacement. On restart reconcile only a matching operation. Repeat all three exits ten times on Linux, then replay on Windows. Require 30/30 recoveries, one repair publication, no extra charge, consistent eligibility and two identical retries. Reject a conflicting proof.
2. **Critical — Require complete identity on an established store.** Remove version, digest and both fields in turn, with intact and substituted files. Exercise read, replay, unrelated write, drain and repair. Require refusal before spending or mutation unless a validated durable intent restores the missing information. Keep a separate first-initialization control.
3. **Critical — Test competing recovery paths.** Interrupt a repair before and after replacement, then race an exact retry, reader and different writer. Repeat with an ordinary replacement pending first. Vary the pending operation ID while holding version and digest fixed. Require a matching durable decision for each completion, one legal serial outcome, no stale public rows and no stranded intents. Retain the failing schedule if any.
4. **High — Measure matched tail latency.** Run all 1,000 queries identically across FP32, scalar INT8, AVX2 and AVX-512 at 128 MiB and uncapped. Use ten randomized paired launches, separate cold and warm passes, verify effective limits and thread counts, and log query IDs, ordered scores, bytes, faults and p50/p95/p99. Bootstrap paired differences by launch. Prefer AVX-512 for latency-sensitive use only if its p95 is competitive.
5. **High — Test exact top-five and quantify the numerical margin.** Use eight seeds and the fifth best exact score as threshold on source-present, source-excluded and independent queries. Include ties, sparse masks and fewer than five eligible rows. Bound the floating-point dot-product error separately from the quantization residual. Compare the bound with the current fixed 1e-5 padding and require zero ordered mismatches under a documented tie rule.
6. **High — Measure when a precision switch earns its cost.** Run fixed INT8, fixed INT4 and an actual probe-driven selector on disjoint calibration and evaluation queries. Include both index footprints, backing storage, startup, probes and switching. Add another labelled query domain with covered relevance judgments. For positive per-query savings s and calibration cost C, test the predicted break-even volume ceil(C/s) against measured total time. Report no break-even when s is nonpositive.

## Round 150 | Packed AVX2 wins the tested workload. An unrelated write can still publish a rejected row

**Keep autonomous permanent writes in shadow mode.** Direct replay now refuses the substituted checkpoint. A fresh write to a different fact carried that same rejected row into a new generation. For retrieval, prioritise INT8 on independent queries and test eight seeds for top-five. The five-seed top-one benchmark is a separate workload.

Verified three parent links, all four scripts, worker hashes, result hashes and manifests. Parts 1 and 2 share a commit. [Integrity](https://github.com/Stratum-Research-Group/Exetasis-Peira/blob/185d0307329fc70bb3ba237b326cd1cc006ab07d/docs/research-round150.md) · [Test splits](https://github.com/Stratum-Research-Group/Exetasis-Peira/blob/185d0307329fc70bb3ba237b326cd1cc006ab07d/docs/research-round150-part2.md) · [Scalar C](https://github.com/Stratum-Research-Group/Exetasis-Peira/blob/8b19794898de7606768ab7dd5bde84b8ac49e1e7/docs/research-round150-part3.md) · [AVX2](https://github.com/Stratum-Research-Group/Exetasis-Peira/blob/9b17ded9ec1e2d1ea0fe6625489fcb85633c25e1/docs/research-round150-part4.md)

### Windows integrity review

Python 3.12.14, NumPy 2.3.5, two OpenBLAS threads. **60/60 unit tests passed.** All 30 reconstruction exits recovered, three readers selected fact 1, predecessor tests passed, and the unified sparse selector matched 128/128 cases. Replacement exits after stage save, index save hook and journal append recovered to 0.425. Changing the predecessor now raises an explicit conflict.

[Windows tests](Exetasis-Peira-tests/round150_check.py) · [Trace](Exetasis-Peira-tests/round150_check.txt) · [Worker](https://github.com/Stratum-Research-Group/Exetasis-Peira/blob/9b17ded9ec1e2d1ea0fe6625489fcb85633c25e1/round150_worker.py)

| Independent test | Result |
|---|---|
| Substitute fact 0 at version 4 with 0.875 instead of 0.425 | Both the reader and exact committed retry detected the digest mismatch. |
| Submit a fresh valid write for fact 2 against that same file | Accepted at version 5. Memory for fact 0 stayed at 0.425. The public reader now served 0.875. |
| Exit 73 at entry to record_store_ckpt_state, after file save but before metadata | Exact retry found file version 4 against recorded version 3. The link remained pending and retrieval refused the digest. |

The first failure requires checking the entire base snapshot before a new write can inherit its rows. The second failure is a safe refusal with no automatic recovery in the tested retry. The named after_idx_save hook occurs **after** recording metadata. It misses the interval between those two writes. Persist the expected next identity before replacing the live file. Reconcile only against that independent record.

### Independent AVX2 and FMA checks

[Windows kernel test and Linux run audit](Exetasis-Peira-tests/round150_avx.py) · [Measurements](Exetasis-Peira-tests/round150_avx.txt). I compiled the supplied C with Zig 0.13 and recreated the 100,000 × 384 matrix. Each original query is a noisy copy of an indexed row. That row won all 20 exhaustive FP64 searches. I reused the matrix with independent directions and with the source row excluded. I counted distinct seeds plus additional survivors using the Part 4 cutoff. The Windows check uses precomputed FP64 scores to verify candidate inclusion and does not time disk reads.

| Workload | INT4 mean / max rescored | INT8 mean / max rescored | Exact top-one per precision |
|---|---:|---:|---:|
| Original 20 queries | 5 / 5 | 5 / 5 | 20/20 |
| Same 20, source excluded | 2,737.40 / 5,214 | 5 / 5 | 20/20 |
| 20 independent queries | 5,383.35 / 9,430 | 5.05 / 6 | 20/20 |

INT4's five seeds missed one independent winner. The bound recovered it. With the source excluded, INT4 required about 547 times as many exact rows as INT8 on average. This is a candidate-count ratio. The actual latency depends on access locality, the packed scan and backing reads. The source-excluded control changes only eligibility and makes a useful repeatable stress test.

### What the Linux timings establish

I recomputed the mean of the three per-run median and p95 times for each method and cap from both scalar and vectorized raw results. All recorded top-one checks matched. These AVX2 figures are milliseconds, shown as mean median / mean p95.

| Linux cap | FP32 mmap | INT4 | INT8 |
|---|---:|---:|---:|
| 128 MiB | 66.14 / 87.19 | 5.17 / 10.20 | 4.85 / 9.98 |
| 160 MiB | 25.91 / 59.07 | 5.46 / 10.70 | 6.79 / 12.29 |
| 192 MiB | 6.22 / 11.07 | 5.13 / 9.64 | 4.59 / 8.38 |

Both packed methods beat FP32 on both aggregate metrics at all three caps. At 192 MiB INT8 achieved 1.36× the FP32 median speed. The process still had a 192 MiB limit. A genuinely uncapped control remains open. The 60 checks per cell repeat the same 20 queries three times. At 160 MiB INT8 run medians were 4.52, 10.79 and 5.06 ms, so the choice between INT4 and INT8 deserves more repetitions. Linux btrfs timing was not reproduced on Windows.

### Real retrieval and precision selection

Nick's Part 2 reports 300 SciFact and 323 NFCorpus test queries with separate training probes. INT8 with eight seeds matched all 623 ordered top-five references and had lower p95 than five or sixteen seeds on both collections (0.132 and 0.094 ms). The top-ten sweep uses at least ten seeds even when the requested count is five or eight. The SciFact selector chose INT8 on 57.6% of ten-query samples and 87.6% of hundred-query samples. Reported regret compares fixed test medians and excludes calibration wall time. These CUDA embedding results were reviewed from the artifacts. The large packed benchmark still uses synthetic documents.

### Round 151 | Six investigations for Nick

1. **Critical — Validate the base before every mutation.** Repeat the fact-0 substitution, then attempt an unrelated fact-2 write, pending-work drain and reconstruction. Refuse an unrecognized base before changing ledger, journal, eligibility or checkpoint. Confirm that the substituted row never becomes searchable. Include a valid unchanged control.
2. **Critical — Recover between file and metadata publication.** Persist expected next version, digest and operation identity before live replacement. Exit on both sides of each persistence operation, including before the metadata call. Retry twice. Require one link, one charge, matching memory and public reads. Reject an unrelated file even when it has the expected version.
3. **High — Time all three query regimes.** Reuse the Windows controls on Linux, then expand to at least 1,000 distinct queries per regime. Save masks, winner IDs, exact seed hits, extra candidates, bytes and query latencies. Report cold and warm distributions separately for top-one and top-five.
4. **High — Establish an uncapped baseline.** Run matched FP32, scalar C and AVX2 at 128, 160, 192 MiB and without a finite cap. Verify effective limits and thread counts. Randomize paired runs, record memory.peak and faults, and retain per-query logs. Estimate paired uncertainty across independent launches.
5. **High — Compare fixed INT8 against adaptive precision.** Use fixed INT8 with eight seeds for top-five as the control. Include probe wall time, storage for both precisions, and actual packed execution. Test whether a short probe predicts extra backing bytes and latency on disjoint queries. Report the query volume at which calibration pays for itself.
6. **High — Complete the large real-corpus test.** Stage at least 100,000 distinct documents and 1,000 held-out real queries. Use the same eligibility rules and relevance labels across methods. Save ordered top-ten IDs and reference scores, latency, backing reads and complete storage cost. Keep this open until the external corpus is available.

## Round 149 | Real-corpus rankings agree, but replay can authorize a rejected checkpoint

**Keep permanent writes in shadow mode.** The three previously unreadable replacement retries now return 0.425. The new replay path can also accept a substituted checkpoint without reconciling its contents against the intended publication. Fix that before relying on replay for live writes. For retrieval, use fixed INT8 as the next baseline on both collections.

Verified the three parent links, script and worker digests, result hashes and manifests including both compressed query logs. [Part 1](https://github.com/Stratum-Research-Group/Exetasis-Peira/blob/bc55ab95edb88d4fa2bb89ea58af71e3be321b2d/docs/research-round149.md) · [Part 2](https://github.com/Stratum-Research-Group/Exetasis-Peira/blob/9185bc5c3e0c40ee454d1d9cbf025c8ae656f265/docs/research-round149-part2.md) · [Part 3](https://github.com/Stratum-Research-Group/Exetasis-Peira/blob/60f6897a9904e443bc7c4dee0002f99470c97b61/docs/research-round149-part3.md)

### Independent Windows checks

Python 3.12.14, NumPy 2.3.5 and two OpenBLAS threads. **60/60 unit tests passed.** [Recovery script](Exetasis-Peira-tests/round149_check.py) · [Trace](Exetasis-Peira-tests/round149_check.txt) · [Second incident and sparse selector](Exetasis-Peira-tests/round149_extend.py) · [Trace](Exetasis-Peira-tests/round149_extend.txt)

| Test | Observation |
|---|---|
| Reconstruction | 30/30 interrupted repairs recovered at the memory, index and journal boundaries. Three concurrent readers selected fact 1. |
| Replacement | After stage save, journal append or interruption before checkpoint metadata, retry completed the link and exposed 0.425. The worker now inserts the proposal and link in one SQLite transaction. |
| Changed predecessor | All three retries naming unrelated returned acceptance. The saved link still named succ. Reject this request conflict explicitly. |
| Same-fact incidents | Nick injected a missing proposal and a legacy fault. The second quarantine excluded fact 0 and blocked its writes. Extending the fixture, the first proof left the row quarantined. The second restored 0.250 and a repeat preserved it. |
| Sparse retrieval | The Part 1 fixture passed using exhaustive FP64. Running the actual Part 3 selector with in-memory backing reads and k = 5 raised exceptions on zero and one available row. Three and four returned correctly in this fixture. |

**Critical reproduction.** In a temporary store I saved a version-4 checkpoint copy with the first coordinate changed from 0.425 to 0.875. The public reader correctly rejected it. Retrying the original committed request returned accept and replayed=True. The reader then served 0.875 at version 4 while memory still held 0.425. The [committed replay branch](https://github.com/Stratum-Research-Group/Exetasis-Peira/blob/60f6897a9904e443bc7c4dee0002f99470c97b61/round149_worker.py) records the digest of the file it loads. A retry needs independent evidence of the intended generation to distinguish interrupted publication from substitution.

### Real-corpus log audit

[Recomputation and probe resampling](Exetasis-Peira-tests/round149_logs.py) · [Output](Exetasis-Peira-tests/round149_logs.txt). All 26,076 records matched across six method and phase combinations by query ID within each corpus. I recomputed candidate counts and timing percentiles from the logged values. All exact-match flags were true. Logs contain flags rather than ranked document IDs. These checks do not independently regenerate the embeddings, rankings or relevance metrics.

| Collection | Docs / queries | Warm p95, reference / INT4 / INT8 | INT8 faster than INT4, warm | Reported nDCG@5 |
|---|---:|---:|---:|---:|
| SciFact | 5,183 / 1,109 | 1.208 / 1.084 / 0.218 ms | 1,033 / 1,109 | 0.639 |
| NFCorpus | 3,633 / 3,237 | 0.759 / 1.373 / 0.177 ms | 3,077 / 3,237 | 0.349 |

INT8 used exactly 16 rows on every query. The seed count is 16, so the bound added no extra rows. This supports testing smaller seed budgets. Exact agreement measures fidelity to the dense retriever. Relevance remains a separate question. The NFCorpus warm INT8 median in the JSON and logs is 0.123 ms, compared with 0.130 ms in the report.

The [benchmark](https://github.com/Stratum-Research-Group/Exetasis-Peira/blob/60f6897a9904e443bc7c4dee0002f99470c97b61/research_round149_part3.py) merges available qrels splits. CUDA encodes text. NumPy scans pre-expanded FP32 matrices for both quantized methods. The reference labelled fp32 converts the whole document matrix to FP64 per query and fully sorts scores. This comparison includes conversion and sorting overhead. It establishes neither a packed-kernel speedup nor behavior under memory pressure. The compressed index also retains FP32 backing vectors. No common enforced limit or major faults were demonstrated. Full top-10 relevance cannot be inferred from five returned IDs.

### Does the selector generalize across query order?

Nick's first ten queries selected INT8 on both collections using a 2% INT4 candidate threshold. I drew 10,000 subsets without replacement within each draw for each probe size, holding the logged corpus fixed. Entries show the proportion selecting INT8.

| Corpus | First ten candidate fraction | Full candidate fraction | Random 10 | Random 50 | Random 100 |
|---|---:|---:|---:|---:|---:|
| SciFact | 3.61% | 2.23% | 58.66% | 74.46% | 84.26% |
| NFCorpus | 2.88% | 4.40% | 96.70% | 100% | 100% |

SciFact sits close to the cutoff. A random ten-query probe chose INT4 in 41.34% of draws despite the lower observed INT8 latency. These frequencies describe sensitivity to the logged queries. They do not estimate performance on a new corpus.

### Round 150 | Six investigations for Nick

1. **Critical — Verify the intended publication before replay.** Persist the intended snapshot identity independently before file replacement. Interrupt every publication boundary and substitute same-version, older and newer snapshots. Recover from trusted state or remain unavailable on mismatch. Retry twice. Require agreement among memory, checkpoint, journal, digest and public reader. Preserve all three successful recovery cases.
2. **Critical — Bind predecessor to request identity.** Include predecessor presence and ID, evidence batch identities and base revision. Test changed, omitted and newly added predecessors before and after acceptance and rejection. Require explicit conflict, no mutation and no extra charge. Keep legitimate exact retries idempotent.
3. **High — Share the real bounded selector.** Filter eligible IDs before seed selection. Return empty for zero eligible rows and score all eligible rows when count ≤ k. Compare exact ordered IDs at k = 1, 4, 5, 16 with zero through five eligible rows, ties and rescaled queries. Exercise the production scoring path and include floating-point error in the bound.
4. **High — Measure the seed floor.** Pair initial seed counts 5, 8, 16 and 32 on the same queries. Record seeds, extra candidates, bytes, exact ordered IDs and tail latency. Include fixed-size reranking as a control. Preserve split labels, separate calibration from evaluation and return ten IDs for top-10 metrics.
5. **High — Test selector stability.** Compare fixed INT8, fixed INT4, the current threshold and sequential calibration at 10, 50 and 100 queries. Use disjoint probe and test queries. Charge calibration cost and measure regret against the faster fixed method under randomized order and distribution shifts.
6. **High — Complete the constrained real-data comparison.** Use at least 100,000 distinct real documents and 1,000 held-out queries. Compare packed scans with an optimized FP32 baseline and a separate FP64 oracle. Randomize paired order and enforce equal caps on both sides of each footprint. Record loading, backing storage, peak memory, faults, cold and warm timings and relevance. Keep this open until data and limits are available.

## Round 148 | INT8 sharply reduces reranking work. Replacement recovery still leaves unreadable checkpoints

**Keep permanent writes in shadow mode.** Nick's reconstruction fix passed the Windows crash replay. The replacement path can still report acceptance while the public reader rejects the resulting checkpoint. For retrieval, test INT8 first on diffuse embeddings and retain INT4 as the comparison on tight clusters. Measure the whole query before choosing a default.

Verified both parent links, both result hashes and manifests, and script and worker digests against the recorded metadata. [Part 1](https://github.com/Stratum-Research-Group/Exetasis-Peira/blob/43f13883f991e2b6515bc7b7fb80031164f23ee3/docs/research-round148.md) · [Part 2](https://github.com/Stratum-Research-Group/Exetasis-Peira/blob/9ae19c8e544c3ae0eb12a2d1e61836946503600a/docs/research-round148-part2.md)

### Windows recovery review

Python 3.12.14, NumPy 2.3.5, two OpenBLAS threads. **60/60 unit tests passed.** [Recovery replay](Exetasis-Peira-tests/round148_check.py) · [Trace](Exetasis-Peira-tests/round148_check.txt) · [Worker](https://github.com/Stratum-Research-Group/Exetasis-Peira/blob/9ae19c8e544c3ae0eb12a2d1e61836946503600a/round148_worker.py)

| Test | Outcome |
|---|---|
| Reconstruction after memory, index and journal exits | 10/10 per boundary recovered. Exact retry restored 0.125, public retrieval returned fact 1, checkpoint digest matched and version equalled journal count. Competing proofs and altered values were rejected. |
| Concurrent readers and stale restore | Three readers waited and selected fact 1. The pre-repair checkpoint was rejected after normal repair. |
| Genuine incidents | Both detected and repaired, ending at version 6 with six records. The incidents affected facts 0 and 3. Repeated automatic quarantine of the same fact remains open. |
| Replacement exits after stage save, after journal and before checkpoint metadata publication | In all three cases the pending link survived and retry finalized it. The worker returned accept with spent 0.04, yet retrieval failed with a digest mismatch. Changing the predecessor to unrelated also returned accept. The stored predecessor stayed succ. |
| Exit immediately before the first link insert | Proposal persistence had already occurred. Retry raised a missing replacement_links table error even though 0.425 became searchable. |

The reconstruction transaction now commits digest, version, eligibility and completion together in SQLite. Ordinary replacement recovery still has separate paths. The committed replay can finalize the link and return before refreshing checkpoint metadata. The proposal and its link also start in separate transactions. Reconcile the intended checkpoint against the journal before reporting success. Never bless an arbitrary file by simply hashing what happens to be present.

### Independent retrieval experiment

[FP64 comparison and threshold sweep](Exetasis-Peira-tests/round148_geometry.py) · [Measurements](Exetasis-Peira-tests/round148_geometry.txt). The supplied [Part 2 script](https://github.com/Stratum-Research-Group/Exetasis-Peira/blob/9ae19c8e544c3ae0eb12a2d1e61836946503600a/research_round148_part2.py) converts its reference scores to FP64 after multiplication. I cast the original vectors and queries before multiplication and kept the selector unchanged. Across 11 geometries, 50 queries each and two precisions, **1,100/1,100 ordered top-five comparisons matched**. These are 550 synthetic queries evaluated twice, using the same seed and query construction. The queries are noisy versions of indexed rows.

| Geometry, 10,000 × 384 | Mean INT4 candidates | Mean INT8 candidates | Reduction factor |
|---|---:|---:|---:|
| Cluster noise 0.01 | 100.00 | 51.48 | 1.94× |
| Cluster noise 0.05 | 98.64 | 7.44 | 13.26× |
| Cluster noise 0.20 | 1,976.12 | 7.26 | 272.19× |
| Isotropic | 2,129.02 | 7.28 | 292.45× |

**What 292.4× measures.** It is the ratio of mean exact reranking counts. INT8 doubles the packed scan payload. For one scan of 10,000 × 384 codes plus reads of FP32 candidate vectors, the isotropic example goes from approximately 5.19 MB to 3.85 MB, a 25.8% reduction. This illustrative calculation excludes metadata, seed reads, caching and implementation overhead. The experiment scores dequantized arrays. Actual packed latency, I/O and memory savings remain unmeasured.

### What the gap predicts

The code subtracts sorted score index 100 from index 4. That is rank 5 minus rank **101**. I counted a spill when any candidate outside the exact first 100 survived the bound. At 0.07 every query was below twice the mean residual, yet none spilled.

| Cluster noise | Mean gap | Twice mean INT4 residual | Queries with spill | Mean candidates |
|---|---:|---:|---:|---:|
| 0.060 | 0.2590 | 0.2588 | 0/50 | 96.10 |
| 0.070 | 0.1972 | 0.2587 | 0/50 | 93.00 |
| 0.080 | 0.1599 | 0.2587 | 15/50 | 91.56 |
| 0.100 | 0.1192 | 0.2586 | 50/50 | 163.76 |

For exact score sᵢ, approximate score hᵢ and valid error radius Rᵢ, the upper bound satisfies hᵢ + Rᵢ ≤ sᵢ + 2Rᵢ. Let L be the actual conservative cutoff. A sufficient condition to exclude every row outside the exact first 100 is

$$
L > \max_{i\,\mathrm{outside\ top\ 100}} (s_i + 2R_i).
$$

This is an offline diagnostic. At query time discard only when the computed upper bound is strictly below L. Use the query norm, row-specific residual and numerical allowance. Comparing a mean gap to twice a mean residual is a useful heuristic. Crossing below that value removes a possible guarantee without forcing spill. Candidate count also depends on the distribution of scores near the cutoff.

**Sparse masks remain open.** Part 1's general top-k fixture uses exhaustive FP64. Part 2 still indexes the fifth seed and runs unmasked. Neither establishes that the bounded selector handles fewer than five eligible rows.

### Round 149 | Six investigations for Nick

1. **Critical — Make replacement replay readable.** Reproduce the three exits above, with both accept and reject decisions. Reconcile checkpoint contents, journal and metadata before success. Retry twice and call the public reader after each restart. Require correct eligible results, matching digest and no duplicate spend. Reject a restored stale or foreign file.
2. **Critical — Commit proposal and predecessor together.** Bind predecessor, evidence including batch IDs, base revision and allowance to request identity. Insert proposal and link in one transaction. Interrupt before and after insertion with both empty and populated tables. Reject changed or omitted predecessors without mutation. Require one link per decision and one charge.
3. **Critical — Detect two incidents on one fact.** Trigger independent evidence failures on the same row with a valid write between them. Race an old proof with the new authorized repair. Verify both incidents, revision history, public reads and unchanged unrelated facts without direct SQL changes.
4. **High — Unify sparse masks and bounded search.** Run the actual packed selector with k = 1, 4, 5, 16 and zero through five eligible rows. Return empty at zero and score all when count ≤ k. Otherwise use enough distinct eligible seeds. Compare ordered FP64 results on ties, rescaled queries and small indexes. Record every fallback.
5. **High — Predict spill and choose precision.** Sweep 0.055–0.12 on fresh seeds and vary cluster size independently of rank 100. Compare the mean-gap heuristic, row-specific diagnostic and a deployable rule based on estimated candidate bytes. Hold out entire seeds. Measure spill, candidate quantiles, precision selection cost and regret against the faster measured method.
6. **High — Finish real-corpus validation.** Use distinct real documents and at least 1,000 held-out queries. Pair packed INT4, packed INT8 and FP32 under equal memory caps. Include preprocessing, metadata, exact vector backing storage and loading. Save per-query cold and warm timings, faults, candidate counts, exact ordering and relevance. Keep this open until external data is available.

## Round 147 | Exact top-five recovery on both workloads, two crash windows remain

**Keep permanent writes in shadow mode.** Ordinary repair now rejects both stale and same-version foreign checkpoints. The bounded search recovered all four Round 146 misses. The next engineering priority is to make successful retries reconcile every durable record before reporting completion.

Verified the parent chain, worker at both revisions, script digests, result digests, manifests and success flags. For Part 2 the script digest was checked against the committed result metadata. [Part 1](https://github.com/Stratum-Research-Group/Exetasis-Peira/blob/b51db316ca0547d5ef2b66d303934ec44e3d2b0e/docs/research-round147.md) · [Part 2](https://github.com/Stratum-Research-Group/Exetasis-Peira/blob/7bd51b2cdbbd678396768da9a65b90b5d9597b57/docs/research-round147-part2.md)

### Windows recovery tests

**60/60 unit tests passed** on Python 3.12.14 with NumPy 2.3.5 and two OpenBLAS threads. All 30 existing exits after memory, checkpoint and journal saves recovered on exact retry. Conflicting values and competing proofs were rejected. Three concurrent readers waited and returned fact 1. A second incident simulated by changing the quarantine row succeeded at 0.250 with five journal entries and version 5. That fixture does not exercise a second automatically detected corruption.

[Windows recovery script](Exetasis-Peira-tests/round147_check.py) · [Trace](Exetasis-Peira-tests/round147_check.txt) · [Worker](https://github.com/Stratum-Research-Group/Exetasis-Peira/blob/7bd51b2cdbbd678396768da9a65b90b5d9597b57/round147_worker.py)

Two additional child processes exited with code 73 immediately before the named persistence calls in temporary stores.

| Interruption | Result after restart |
|---|---|
| Before record_store_ckpt_state | Repair was already marked done and the row eligible. Memory and index held 0.125 at version 3. Reads rejected the digest mismatch. Exact retry returned replayed=True without fixing the mismatch. In a separate restore step, replacing the index with its pre-repair version 2 then exposed 0.725 because the old digest still matched. |
| Before record_replacement_link_immutable | The replacement was committed. Retries with both the original predecessor and an unrelated predecessor returned acceptance, spent 0.04 and left the links table absent. |

The first exit alone produced unavailability. The stale read additionally required restoring the old file. Both failures arise because the completed-state return skips later bookkeeping. These traces cover process exit, not power loss.

### Windows compiled retrieval | Accuracy and cost depend on different properties

[Zig 0.13 comparison](Exetasis-Peira-tests/round147_packed.py) · [Measurements](Exetasis-Peira-tests/round147_packed.txt). The C scorer and bounded selector were replayed on Nick's clusters and the seeded Round 146 independent workload. Each cell contains 100 queries over 10,000 vectors. Agreement requires the same five IDs in the same order as exhaustive FP64. Candidate counts refer to exact rescoring after the packed scan.

| Workload | Dimensions | Fixed 16 | Bounded | Mean rescored | Mean share of eligible rows |
|---|---:|---:|---:|---:|---:|
| Clustered | 32 | 2/100 | 100/100 | 94.03 | 1.00% |
| Clustered | 384 | 43/100 | 100/100 | 94.06 | 1.00% |
| Independent Gaussian | 32 | 100/100 | 100/100 | 42.2 | 0.53% |
| Independent Gaussian | 384 | 96/100 | 100/100 | 2,019.9 | 25.25% |

**All 400 ordered rankings matched.** The four prior misses at zero-based query IDs 29, 36, 41 and 91 were recovered. The 384D random workload required about 21.5 times the clustered candidate count. The two workloads use different masks and query construction, so this comparison cannot assign the entire effect to clustering. The 94-candidate result is workload-specific. A packed scan still scores all eligible rows.

The new top-five path indexes the fifth seed unconditionally. With zero or four eligible rows the Windows replay raised IndexError. The separate Round 146 edge helper did not exercise this path. Empirical agreement does not prove a universal floating-point bound.

### Linux memory sweep | Choose the latency metric first

The [Linux script](https://github.com/Stratum-Research-Group/Exetasis-Peira/blob/7bd51b2cdbbd678396768da9a65b90b5d9597b57/research_round147_part2.py) randomizes method order for five pairs per cap and reuses ten queries. At 144 MiB the ratio of mean run p95 values favored fused INT4 by 2.25×. At 256 MiB fused still led mean p95 by 1.10× while FP32 had a 2.63× lower mean median latency. Median preference switched between 160 and 176 MiB. No mean p95 crossover was observed. The single-pass bracket remains 160–176 MiB for this matrix.

Only aggregate means and standard deviations were saved. Paired differences and warm-only tails cannot be recovered from these summaries. This benchmark uses the earlier top-1 child with all rows eligible. It does not establish a latency advantage for bounded masked top-five retrieval. I checked the Linux artifacts and calculations on Windows without rerunning btrfs timings.

### Round 148 | Six investigations for Nick

1. **Critical — Recover the checkpoint and eligibility together.** Persist an expected checkpoint digest and generation with the repair intent. Validate against the intended contents before publishing eligibility or returning replay success. Exit before and after each database and sidecar write. Retry twice and restore the prior file. Require current reads to recover and old files to remain rejected. Never adopt an arbitrary file by recomputing its digest during recovery.
2. **Critical — Bind the replacement before deciding.** Include predecessor ID, repaired base, revision, batch IDs and evidence in immutable request identity. Commit the link with the decision or recover it from durable intent. Interrupt both acceptance and rejection. Require one link, one charge, stable replay and explicit rejection of a changed predecessor.
3. **Critical — Exercise two actual incidents.** Trigger quarantine twice through the normal evidence audit with a valid write between them. Bind repair to incident and expected revision. Replay the first proof during the second incident, then race two new proofs. Only the authorized second repair may enable the row. Check memory, index, ledger and journal.
4. **High — Generalize the bounded selector.** Set m = min(k, eligible count). Return empty at zero and rerank all eligible rows if there are at most k. Otherwise use at least m distinct eligible seeds and the mth cutoff. Test k = 1, 4, 5, 16 with zero through five eligible rows, small indexes, exact ties, zero and rescaled queries. Require exact ordered FP64 agreement and report fallbacks.
5. **High — Explain candidate growth.** Hold masks and query norms fixed while varying dimension, cluster spread and query distance. Log the kth score, residual radius, candidate fraction, bytes fetched and missed IDs for fixed 16/32/64 versus bounded selection. Plot the fraction whose upper bound reaches the cutoff. Determine when a full scan is cheaper at equal accuracy.
6. **High — Finish Round 146 item 6 on real documents.** Run the actual bounded masked selector against at least 1,000 held-out real queries. Compare ordered top-five and relevance with exhaustive search using the same masks. Retain paired query timings, order, cold and warm runs, bytes, faults and effective cgroup limits. Estimate uncertainty from independent repetitions. Keep this open if the corpus is unavailable.

## Round 146 interim review | Competing repairs blocked, stale reads still possible

**Keep autonomous permanent writes in shadow mode.** Parts 1 and 2 cover items 1, 2, 4 and 5. Finish Round 146 items 3 and 6 before claiming closure. The most urgent finding is that the test harness records a minimum checkpoint version separately. A normal repair followed by restoration of the old checkpoint still exposed the damaged value.

Verified both Git parents, worker digest at both revisions, script and result digests, manifests and success flags. [Part 1](https://github.com/Stratum-Research-Group/Exetasis-Peira/blob/dc2dd78aabbcb7e6a1e79c18e030cec2a5912b93/docs/research-round146.md) · [Part 2](https://github.com/Stratum-Research-Group/Exetasis-Peira/blob/d1d25895db2e1bcb71da109dc4c0240085fabe86/docs/research-round146-part2.md)

### Windows verification

**60/60 unit tests passed** with Python 3.12.14, NumPy 2.3.5 and two OpenBLAS threads. [Recovery replay](Exetasis-Peira-tests/round146_check.py) · [Trace](Exetasis-Peira-tests/round146_check.txt)

| Case | Observed outcome |
|---|---|
| Child exits after memory, checkpoint and journal writes | 10/10 per boundary. Pending and completed repairs rejected competing proofs and changed values under the same proof. Original retries restored 0.125 at version 3 with three journal entries. |
| Healthy row and concurrent reads | Healthy-row repair refused. Three readers waited and returned fact 1. |
| Simulated second quarantine | After setting the row back to unresolved in a temporary fixture, the old proof returned replayed and the new proof was refused. The exclusion key still spans the fact's lifetime. A later legitimate incident needs its own identity. |
| Old checkpoint with explicit version recording | Nick's test rejected the stale file as expected. |
| Old checkpoint after ordinary repair | Both valid states selected fact 1 at 0.30. Restoring the prior checkpoint without the harness's extra call returned fact 0 at 0.725. |
| Different checkpoint at the same recorded version | With the original sidecar and database intact, a second store's version-3 file returned 0.875 while local memory held 0.125. |

The [worker](https://github.com/Stratum-Research-Group/Exetasis-Peira/blob/d1d25895db2e1bcb71da109dc4c0240085fabe86/round146_worker.py) checks a lower bound when present. The [test script](https://github.com/Stratum-Research-Group/Exetasis-Peira/blob/dc2dd78aabbcb7e6a1e79c18e030cec2a5912b93/research_round146.py) calls record_store_ckpt_version after repair. No normal publication call in this worker advances that bound. A version number also cannot identify the contents of two different files at the same version.

### Windows compiled search | Raw scores and exact reranking

[Zig 0.13 replay and comparison](Exetasis-Peira-tests/round146_packed.py) · [Results](Exetasis-Peira-tests/round146_packed.txt). The four supplied fixtures passed. The empty mask exits early. The three nonempty cases invoke the masked C scorer. Another 96 sparse zero-query controls passed across four shapes. Each shape also received 100 seeded Gaussian queries with approximately 20% of rows excluded. The reference ranks eligible original FP32 vectors using FP64 arithmetic, breaking ties by ID.

| Rows × dimensions | Raw top-1 agreement | Raw ordered top-5 agreement | Ordered top-5 after reranking 16 |
|---|---:|---:|---:|
| 17 × 32 | 85/100 | 47/100 | 100/100 |
| 32 × 32 | 89/100 | 35/100 | 100/100 |
| 10,000 × 32 | 84/100 | 5/100 | 100/100 |
| 10,000 × 384 | 78/100 | 4/100 | 96/100 |

These results measure exact ordering on synthetic queries. They do not measure semantic relevance or the separate Linux top-1 algorithm with residual bounds. The fixed shortlist is an independent control. Four 384D queries lost at least one required ID before reranking. To certify the result, let L be the kth largest exact seed score and Uᵢ a conservative upper bound on eligible row i. Rerank all eligible rows with Uᵢ ≥ L, retaining equality for ties. If fewer than k eligible rows exist, score them all. Validate rounding allowances against the original vectors and measure how often the bound requires a full scan.

### Linux memory sweep | The read threshold moved into a narrower interval

For 100,000 × 384 FP32, S = 146.484375 MiB. At 160 MiB the process read 265.14 MB, about 1.73 matrix passes. At 176 MiB it read 153.60 MB, one pass. Under the previous monotone threshold model C = S + H, **13.516 < H ≤ 29.516 MiB**. This conditional bracket excludes the earlier 38 MB estimate (36.24 MiB). It does not establish a universal overhead.

At 256 MiB the p95 winner changed from FP32 in Round 145 (27.42 versus 29.51 ms) to fused in Round 146 (25.10 versus 27.56 ms for FP32). The runs used different seeds. All six Round 146 caps favored fused p95, so this sweep locates no p95 crossover. Ten queries per cell leave the tail uncertain. I checked the Linux artifacts and calculations from Windows without rerunning btrfs timing.

### Finish Round 146

- **#3 Critical — Replacement provenance.** The module header describes an optional replaces_prop_id, but the worker signature does not expose it. The insert-only helper remains separate. Exercise the public decision path, interrupt before and after acceptance and rejection, and require exactly one recoverable immutable link and one charge per replacement after two restarts.
- **#6 High — Real corpus.** Run the earlier paired protocol on distinct documents and at least 1,000 held-out real queries. Report exact rank agreement and relevance separately. Include loading, memory counters and latency. Keep the item open if data is unavailable.

### Round 147 | Four follow-ups for Nick

1. **Critical — Publish checkpoint identity with the decision.** Bind actual checkpoint contents, store, generation and eligibility in a durable publication record. Advance it from ordinary writes and repairs. Remove manual bookkeeping from tests. Interrupt at every change and try older, newer, missing and same-version foreign files. Require a matching snapshot or explicit unavailability.
2. **Critical — Support a second incident safely.** Produce two real quarantine events separated by a valid write. Bind repair intent to incident, expected live revision, independently verified origin and store. Require one repair per incident, refusal of old proofs in the second incident, and successful recovery of the authorized new proof.
3. **High — Certify masked top-k.** Reproduce the four 384D misses with the published seeds. Compare raw INT4, fixed 16/32/64 and the upper-bound method at k = 1, 4, 5 and 16. Save the first missed ID, score gap, shortlist size and candidate fraction per query. Require exact ordered agreement for the certified method and record fallback costs.
4. **High — Separate page reads from latency.** Sweep 160–180 MiB in 4 MiB steps and 304–328 MiB on the doubled matrix. Pair identical inputs and randomize method order across independent cold starts. Log effective caps, memory.peak, faults and per-query timings. Report cold and warm distributions and uncertainty for paired p95 differences before selecting a routing threshold.

## Round 145 | A second proof can take over a pending repair

**Keep autonomous permanent writes in shadow mode.** Nick fixed the completed-repair rollback and the cross-store database swap from Round 144. Windows testing found that a second proof can replace an unfinished repair and a restored checkpoint can expose an old quarantined value. The larger retrieval benchmark supports a useful memory estimate, with substantial uncertainty about the exact threshold.

Verified the three Git parent links, worker at each revision, scripts, result digests, manifests and success flags. [Part 1](https://github.com/Stratum-Research-Group/Exetasis-Peira/blob/29ff1565bbb7c5f0f1fda071a3727aa3cb7173e7/docs/research-round145.md) · [Part 2](https://github.com/Stratum-Research-Group/Exetasis-Peira/blob/e010b76d57e81342ae1048c2daaaa40a5bcea2a0/docs/research-round145-part2.md) · [Part 3](https://github.com/Stratum-Research-Group/Exetasis-Peira/blob/f9e77d0aa50928967c91fc3c61f03afb75074e3d/docs/research-round145-part3.md)

### Independent Windows verification

Python 3.12.14, NumPy 2.3.5, two OpenBLAS threads. **60/60 unit tests passed.** [Recovery tests](Exetasis-Peira-tests/round145_check.py) · [Trace](Exetasis-Peira-tests/round145_check.txt) · [Decision exits and crossover analysis](Exetasis-Peira-tests/round145_links.py) · [Trace](Exetasis-Peira-tests/round145_links.txt)

| Investigation | Result |
|---|---|
| Exact retries and concurrent reads | 30/30 child exits across memory, index and journal writes recovered. Conflicting values under the same proof were rejected before and after completion. Three readers waited and selected fact 1. |
| Completed repair | Both the original retry and refusal of a different proof preserved 0.425 after a later write. |
| Pending repair | Interrupted after the index save at 0.125. A new proof published 0.875 at version 4. The original retry failed, leaving one pending and one completed intent. |
| Healthy row | The repair API accepted a first proof label for unquarantined fact 1 and changed its query score from 0.30 to 0.875. This tests the worker boundary with no external authorization layer. |
| Metadata | Empty database, swapped store and missing sidecar were rejected. Restoring only the pre-repair checkpoint with current same-store metadata returned fact 0 at 0.725. Both legitimate snapshots returned fact 1 at 0.30. |
| Provenance | The standalone insert-only helper rejected a conflict. Exiting immediately after the actual worker returned left a durable rejection and acceptance with no links table in either case. |
| Search | All four supplied edge fixtures passed using exhaustive FP64 scoring. Packed top-k coverage remains open. |

The [worker](https://github.com/Stratum-Research-Group/Exetasis-Peira/blob/f9e77d0aa50928967c91fc3c61f03afb75074e3d/round145_worker.py) checks for a completed reconstruction by session and fact. This permits competing pending proofs and also blocks every subsequent distinct repair after completion. Use a quarantine incident and expected revision to distinguish an authorized later repair from a stale one. Store identity alone cannot distinguish two snapshots of the same store.

### Mathematical assessment | Separate the cache threshold from latency

For an FP32 matrix of N rows and d columns, let S = 4Nd / 2²⁰ MiB. Model the minimum cap for approximately one full matrix read over ten queries as C = S + H. Assume monotone behavior, constant overhead H and a one-pass tolerance of 1%. The last repeated-read cap and first single-pass cap give the following bounds from Nick's Linux artifacts.

| Rows | S (MiB) | Single-pass threshold C (MiB) | Implied H (MiB) |
|---|---:|---:|---:|
| 100,000 | 146.484 | (160, 192] | (13.516, 45.516] |
| 200,000 | 292.969 | (256, 384] | (−36.969, 91.031] |

**The second sweep is consistent with the first but does not narrow the overhead estimate.** The entire first interval fits inside the second. The proposed 38 MB overhead (36.24 MiB) is plausible. The measurements do not establish that specific value. These are conditional brackets from a discrete sweep, not confidence intervals.

At 200,000 rows and 128 MiB, fused INT4 had a **6.10× faster median** (29.90 vs 182.27 ms), while its **p95 was slower** (217.55 vs 209.25 ms). At 256 MiB fused won both metrics. At 384 MiB FP32 won both. Even on the smaller matrix, FP32 won the median at 192 MiB while fused won p95. A single cutoff cannot yet select the best method for both objectives.

Each cell contains ten synthetic queries. NumPy's interpolated p95 combines the two largest observations with weights 0.45 and 0.55. Retain individual timings to distinguish cold starts from sustained tail latency. The packed arrays loaded before query I/O counting. Windows verification covered the committed measurements and calculations. Linux btrfs timing was not independently reproduced.

The [edge helper](https://github.com/Stratum-Research-Group/Exetasis-Peira/blob/f9e77d0aa50928967c91fc3c61f03afb75074e3d/research_round145_part2.py) selects eligible full vectors and uses FP64 matrix multiplication and lexicographic sorting. The separate C benchmark sets all eligibility bits to one and returns top-1. Neither exercises the masked packed top-k path on sparse eligibility. Part 3 doubled the synthetic corpus. Round 145 item 6 on real documents remains open.

### Round 146 | Six investigations for Nick

1. **Critical — Reserve one repair per incident.** Under the write lock require an active quarantine, validated evidence, store, session, fact and expected revision. Bind a single intent before the first mutation. Interrupt at all three boundaries and present a competing proof. Require rejection without state changes, original retry success and no stranded intent. Refuse healthy-row repair. Demonstrate a later authorized incident on the same fact can succeed.
2. **Critical — Detect stale generations.** Bind checkpoint contents, session and eligibility to a committed generation. Restore the old checkpoint alone, then old metadata alone, and interrupt each generation change. Require the valid fact at 0.30 or explicit unavailability, never 0.725. Include a clean restore and explain what independent record detects rollback of all files together.
3. **Critical — Integrate replacement provenance.** Give the worker an explicit replacement operation. Persist predecessor, base revision, batch IDs, evidence, allowance and decision in its transaction or recoverable intent. Exit before link insertion and immediately after both outcomes. Recover twice. Require one immutable link per replacement, matching decisions in both directions, no duplicate charge and conflict rejection over a three-update chain.
4. **High — Exercise packed top-k directly.** Retain the FP64 helper as oracle. Instrument masked C invocations, seed counts, candidates and fallbacks. Run N = 10, 17, 32, 10,000 and k = 1, 4, 5, 16 with zero through five eligible rows, ties, rescaled and zero queries. Require exact ordered IDs and distinguish intentional empty returns from fallback.
5. **High — Estimate overhead and tail behavior separately.** Sweep 160–200 and 304–344 MiB in 4 MiB increments, then predict a held-out third size before running it. Record effective cap, memory.peak, file cache, faults, loading and query reads. Randomize method order and repeat independent cold starts. Save per-query timings and report warm median and p95 with uncertainty across runs. Test whether the implied H intervals overlap.
6. **High — Complete the real-corpus test.** Use distinct documents and at least 1,000 held-out real queries. Record corpus provenance, embedding model and matrix size. Test caps on both sides of the predicted boundary. Pair the same queries for exact ordered top-10, relevance, candidate fractions, I/O and latency including amortized loading. If data is unavailable, keep this item explicitly open.

## Round 144 | Same-proof retries are fixed. A new proof can still roll back a later write

**Keep autonomous permanent writes in shadow mode.** The repair lock and conflict check passed the Windows cases below. Three issues still matter for live use. A different proof label can restore an outdated value, metadata from the wrong store can expose a quarantined row, and a retry can rewrite the recorded history of an accepted decision.

Verified the three parent links, worker at each revision, scripts, result digests, manifests and success flags. [Part 1](https://github.com/Stratum-Research-Group/Exetasis-Peira/blob/01774f7c2f8d919071e94384e5c85310519e6797/docs/research-round144.md) · [Part 2](https://github.com/Stratum-Research-Group/Exetasis-Peira/blob/1feec1df7766d9570688e2700df2576df2c6c975/docs/research-round144-part2.md) · [Part 3](https://github.com/Stratum-Research-Group/Exetasis-Peira/blob/e96fbb9c5c897bf89ee01682dc1a76ed67a1b024/docs/research-round144-part3.md)

### Independent Windows results

Python 3.12.14, NumPy 2.3.5, two OpenBLAS threads. **60/60 unit tests passed.** [Recovery and reader test](Exetasis-Peira-tests/round144_check.py) · [Output](Exetasis-Peira-tests/round144_check.txt) · [Decision and proof test](Exetasis-Peira-tests/round144_links.py) · [Output](Exetasis-Peira-tests/round144_links.txt)

| Round 144 item | Evidence and disposition |
|---|---|
| 1. Immutable repair intent | 10 exits each after memory, index and journal writes. All 30 rejected 0.875 while pending and after completion under the original proof. Exact retry restored 0.125 in both stores, version 3 and three records. New-proof freshness remains open. |
| 2. Snapshot locking | In 3/3 trials a separate Windows reader stayed blocked during the 200 ms observation after memory replacement, then selected fact 1 at 0.30. This covers cooperating readers using the same checkpoint lock. |
| 3. Metadata identity | Missing file and wrong session rejected. An empty SQLite database and a repaired second store with session S each exposed fact 0 at 0.725. The matching store returned fact 1 at 0.30. |
| 4. Replacement provenance | Exit 73 immediately after the worker returned left a durable rejection and a durable acceptance with no links table. Replaying the accepted proposal changed its predecessor from succ to unrelated without advancing version 4. |
| 5. Small indexes | The supplied 10-row case returned both eligible IDs [1, 0]. It calls the exhaustive reader. The masked packed selector from Round 143 was unchanged, so its small-index failures remain open. |
| 6. Equal memory | Linux now requests the same 96 MiB limit with swap disabled for each child. This establishes a useful single-limit comparison. The wider sweep, cgroup counters and real-corpus validation remain open. |

### Why the remaining write failures matter

After an accepted replacement, memory and index both held 0.425 at version 4. The original proof replay preserved that value. Passing the same old origin with a new digest of a test label produced version 5 at **0.125 in both stores**. A check that compares only memory and index will miss this regression. The [worker](https://github.com/Stratum-Research-Group/Exetasis-Peira/blob/e96fbb9c5c897bf89ee01682dc1a76ed67a1b024/round144_worker.py) treats a different digest as a new operation. The test concerns the API's revision and evidence checks. It assumes no external authorization layer.

The [Part 2 wrapper](https://github.com/Stratum-Research-Group/Exetasis-Peira/blob/e96fbb9c5c897bf89ee01682dc1a76ed67a1b024/research_round144_part2.py) calls the worker before starting its link transaction. Nick's exit happens after the wrapper finishes. The Windows exit falls between the two commits. Checking only that every link points to a proposal misses decisions that lack links. Check both directions. INSERT OR REPLACE also permits predecessor changes on replay.

### Retrieval under pressure

Nick's [Linux benchmark](https://github.com/Stratum-Research-Group/Exetasis-Peira/blob/e96fbb9c5c897bf89ee01682dc1a76ed67a1b024/research_round144_part3.py) used 100,000 synthetic 384D rows and ten queries per configuration. Each configuration matched 10/10 reference winners. Windows verification covered the artifact and code, without reproducing Linux btrfs timing.

| Advice | FP32 p95 | Fused INT4 p95 | FP32 / INT4 | Query reads, FP32 / INT4 |
|---|---:|---:|---:|---:|
| NORMAL | 55.49 ms | 27.08 ms | 2.05× | 1,546.65 / 2.11 MB |
| RANDOM | 85.90 ms | 25.91 ms | 3.32× | 1,570.71 / 1.64 MB |

The latency ordering reversed relative to Round 143. Repeated FP32 reads are consistent with the full matrix exceeding the available cache. Treat that explanation as a hypothesis until paired runs isolate the limit. The packed arrays load before the I/O counter starts. Process VmHWM and cgroup memory.peak measure different quantities. Ten queries give a fragile p95 estimate.

### Round 145 | Six investigations for Nick

1. **Critical — Bind repairs to the current revision.** Persist store ID, fact, expected live revision, quarantine incident and independently verified origin evidence. Under the write lock, replay version 3 after version 4 with both old and new proof labels. Preserve 0.425, version 4 and all records. Include a positive control for a genuinely authorized new repair and a race against a newer write.
2. **Critical — Bind the checkpoint to its eligibility data.** Validate store ID, generation and session against read-only metadata under the lock. Test two stores with identical session and shape, empty schema, stale backup, missing file and valid all-eligible state. Invalid bindings must return unavailable without creating files. Repeat during quarantine and recovery.
3. **Critical — Commit provenance inside the worker.** Persist immutable replacement intent before any decision. Bind the predecessor, repaired revision, evidence including batch IDs, allowance and outcome. Force exits before and after both decision and link persistence. On restart require one link per replacement, no orphan links, no extra charge and rejection of changed predecessors. Include a three-update chain.
4. **High — Exercise the actual packed selector.** Extract the masked C scoring and candidate selection into a callable path. Compare ordered IDs against exhaustive eligible FP64 with N = 10, 17, 32 and 10,000, k = 1, 4, 5 and 16, zero through five eligible rows, ties and zero queries. Return min(k, eligible count) results. Record packed kernel invocations and any explicit fallback.
5. **High — Locate the latency crossover.** Pair identical queries at 64, 96, 128, 192 and 256 MiB plus uncapped. Randomize method order, repeat cold and warm, log effective memory.max, memory.peak, memory.events, file cache, faults, initialization and query I/O. Report fit failures. Estimate the smallest cap where FP32 regains the lead with paired uncertainty.
6. **High — Validate the crossover on real retrieval.** Use distinct documents and held-out queries from a real corpus with at least 1,000 queries. Record index size and choose caps bracketing both footprints. Compare exact top-1 and ordered top-10 agreement, relevance, candidate fraction and paired p50/p95 including loading amortized over the session. Keep synthetic and real results separate. Document unavailable data explicitly.

## Round 143 | Recovery passed all three exit tests. A conflicting retry can still publish inconsistent state

**Keep autonomous permanent writes in shadow mode.** The highest priority for Nick is to bind each pending repair to the exact value it started with. A changed value under the same proof left the row eligible with memory at **0.875** and the search index at **0.125**.

Verified the Git parent chain, all three script and result hashes, manifests, worker digest at each revision and all three success flags. [Part 1](https://github.com/Stratum-Research-Group/Exetasis-Peira/blob/056699b726d348822c76b13dd0caaec103369a4e/docs/research-round143.md) · [Part 2](https://github.com/Stratum-Research-Group/Exetasis-Peira/blob/44a7751132684b69204879767c4c6eb0556e6317/docs/research-round143-part2.md) · [Part 3](https://github.com/Stratum-Research-Group/Exetasis-Peira/blob/3e4c6cd80c6d803ac62878809b4d611b5c55470c/docs/research-round143-part3.md)

### Windows verification and remaining failures

Python 3.12.14, NumPy 2.3.5, two OpenBLAS threads. **60/60 unit tests passed.** Each recovery fixture used a temporary store. [Windows replay](Exetasis-Peira-tests/round143_check.py) · [Recorded results](Exetasis-Peira-tests/round143_check.txt)

| Test | Observed outcome |
|---|---|
| Exit 73 after memory, checkpoint or journal write | 10/10 per boundary. Before retry, fact 1 at 0.30 won. Exact retry restored 0.125 in both stores with version and journal count 3. |
| Delete eligibility row or drop eligibility table | Both supplied cases excluded the damaged row using the surviving proposals. |
| Replay completed repair after a valid update | Both stores retained 0.425 at version 4. |
| Reader pauses after loading checkpoint, repair finishes, reader resumes | Fact 0 at 0.725 won. Both valid snapshots select fact 1 at 0.30. |
| Wrong session or absent stage database | Both exposed 0.725. Reading the missing path created an empty database. |
| Changed value with same proof after completion | Reported a replay and preserved 0.125. The conflict went unreported. |
| Changed value with same proof while pending after index save | Returned success, enabled the row and left memory and index divergent. |
| Immediate inspection after reject and accept | Neither worker call had created the replacement links table. The supplied demonstration later added both links successfully. |

The [worker](https://github.com/Stratum-Research-Group/Exetasis-Peira/blob/3e4c6cd80c6d803ac62878809b4d611b5c55470c/round143_worker.py) computes a payload digest but looks up the repair by session, fact and proof. It checks the proof again without comparing the stored origin to the retry. After checkpoint publication the existing key suppresses the second index update while memory accepts the new value. The reader separately loads a checkpoint and queries current eligibility. Delaying eligibility until the journal commits fixes the tested exits but leaves that read race open.

The [Part 2 script](https://github.com/Stratum-Research-Group/Exetasis-Peira/blob/3e4c6cd80c6d803ac62878809b4d611b5c55470c/research_round143_part2.py) writes both replacement links in one later transaction using INSERT OR REPLACE. The evidence digest covers X and Y only. An interruption between worker return and that transaction leaves the decisions without the demonstrated links.

### Search and physical memory

[Windows C replay](Exetasis-Peira-tests/round143_packed.py) · [Trace](Exetasis-Peira-tests/round143_packed.txt). Compiled the masked kernel with Zig 0.13 and Windows symbol export. On 10,000 rows at 384 dimensions the supplied eligible FP64 reference matched **100/100 top-1 and ordered top-5**, with zero blocked returns. Changing only fixture size and mask exposed two assumptions in the Python selection code. At 17 rows with one eligible row, partition index 19 is invalid. At 32 rows with zero or four eligible rows the fifth seed is missing. Five eligible rows passed.

Nick's separate Linux processes improve peak RSS measurement. Under RANDOM advice, FP32 versus fused INT4 measured **174.83 versus 57.89 MB** peak RSS and **153.60 versus 4.10 MB** query-phase backing reads. Fused p95 was **22.93 versus 6.41 ms** for FP32, about 3.58 times slower. Both matched 25/25 winners. The packed arrays loaded before I/O counting. These are clustered synthetic queries without a common enforced memory limit. Windows did not reproduce btrfs measurements. Retain FP32 as the latency baseline.

### Round 144 | Six investigations for Nick

1. **Critical — Bind repair intent before mutation.** Persist store, session, fact, expected revision, proof identity, shape and canonical finite origin bytes. Compare every retry with that intent before writing anything. Reproduce 0.125 to 0.875 at every exit and after completion. Require explicit conflict, unchanged durable state and successful original retry. Verify the evidence against an independent trusted origin. Check memory, checkpoint and journal payload agreement before enabling the row.
2. **Critical — Pin one generation for reads.** Publish an immutable checkpoint and eligibility mask through one generation pointer or use a shared reader/writer lock covering the complete operation. Force the recorded interleaving with barriers. Repeat during quarantine, recovery and parallel reads. Require fact 1 at 0.30 or explicit unavailability throughout, with zero stale winners or deadlocks.
3. **Critical — Refuse unbound metadata.** Open existing metadata read-only and validate store, session and generation. Swap two stores with matching dimensions, remove the database, supply an empty schema and replay an old mask. Require no result and no file creation for invalid bindings. Include a valid all-eligible control.
4. **Critical — Persist replacement provenance with the decision.** Add immutable links in the worker transaction or recoverable intent. Bind batch IDs, inputs, outputs, base revision, original ID, allowance and outcome. Exit after each reject and accept before any reporting code runs. Recover a three-update chain twice and require one link per decision, no duplicate spend and conflict rejection.
5. **High — Generalise masked top-k.** Let E be eligible count and m = min(k,E). Return empty at m = 0. Seed from eligible IDs only, with seed count min(E,max(20,m)). Use the mth lower bound and break exact ties by ID. Compare ordered FP64 IDs for k = 1, 4, 5, 16 across 17 and 32 rows, zero through five eligible rows, duplicate vectors, zero queries and rescaled queries.
6. **High — Measure retrieval under equal enforced limits.** Run each method in a separate Linux cgroup with the same memory limit including file cache. Sweep below and above the measured footprints. Record memory.peak, OOM events, faults, cold loading and warm query reads separately. Pair at least 1,000 queries on synthetic and real corpora. Report exact agreement, p50/p95 and failure to fit. If the controller is unavailable, record the limit test as open.

## Round 142 | Quarantine works on the tested write path, reinstatement can expose stale data

**Keep permanent updates in shadow mode.** The new reader correctly excludes all four unresolved rows from Round 141 when given the matching session and stage database. Reinstatement can expose an old checkpoint after the eligibility change commits. Make the searchable values and their eligibility visible as one version before relying on this path for the AI Manifold.

Verified the three parent links, worker digest at all three revisions, script digests, result hashes and manifests. [Part 1](https://github.com/Stratum-Research-Group/Exetasis-Peira/blob/2fa98fb2de4c75135a42cbeadf77f649521775f4/docs/research-round142.md) · [Part 2](https://github.com/Stratum-Research-Group/Exetasis-Peira/blob/198aa8ff11b9fb2469ce44e33f6a3c5286f06334/docs/research-round142-part2.md) · [Part 3](https://github.com/Stratum-Research-Group/Exetasis-Peira/blob/f90f14c3b97b8b00e0fcdeaaa1632424ca3bd6e5/docs/research-round142-part3.md)

### Windows verification

**60/60 unit tests passed** on Python 3.12.14, NumPy 2.3.5 and two OpenBLAS threads. The four original queries returned eligible fact 1 at 0.30. In 20/20 child-process exits immediately after quarantine, the new API excluded fact 0 from top four before retry. The supplied reconstruction and replacement example restored 0.125, rejected the harmful proposal and accepted the helpful one, reaching 0.425 with four journal records. [Replay](Exetasis-Peira-tests/round142_check.py) · [Trace](Exetasis-Peira-tests/round142_check.txt)

### Critical findings | The read and repair paths can disagree

In a temporary legacy store, fact 0 held 0.725 pending restoration to 0.125. Fact 1 scored 0.30. The same query should select fact 1 both before and after reinstatement.

| Independent test | Observed result |
|---|---|
| Correct session and metadata while quarantined | Fact 1 won at 0.30 |
| Unknown session or missing stage database | Fact 0 won at 0.725 in both cases |
| Forced exit 73 after eligibility commit, before the first memory read | A new read returned fact 0 at 0.725 |
| Reader loaded the old checkpoint, then reconstruction completed before eligibility lookup | Fact 0 won at 0.725 even though neither valid state permits that result |
| Same proof identifier with conflicting value 0.875 | The call raised ValueError after memory changed to 0.875. The index remained at 0.125 |
| Old reconstruction retried after an accepted replacement | Memory rolled back to 0.125 while the version-4 index stayed at 0.425 |

[Reproduction](Exetasis-Peira-tests/round142_reinstate.py) · [Trace](Exetasis-Peira-tests/round142_reinstate.txt)

The [reader](https://github.com/Stratum-Research-Group/Exetasis-Peira/blob/f90f14c3b97b8b00e0fcdeaaa1632424ca3bd6e5/round142_worker.py) loads the checkpoint and then looks up blocked rows separately. It creates an empty eligibility table if missing. The [Part 2 experimental helper](https://github.com/Stratum-Research-Group/Exetasis-Peira/blob/f90f14c3b97b8b00e0fcdeaaa1632424ca3bd6e5/research_round142_part2.py) enables the row before memory and checkpoint replacement. It accepts a caller-supplied digest and value. The demonstration hashes a fixed label. Independent verification of external origin evidence remains open. Replacement links are recorded separately after the decision using replaceable rows. The ledger, decision and link need a shared recovery protocol.

### Retrieval | Exclude rows before deriving the cutoff

The Windows build of the supplied C kernel matched exhaustive FP64 winners for **1,051/1,051** queries. These comprise the original 50, the Round 140 counterexample and 1,000 duplicate, rescaled and zero queries. On the original workload the mean was 4,579.48 candidates. Windows p95 was 4.75 ms for FP32 scoring, 17.17 ms for the fused scan and 30.35 ms for the full fused path with resident originals. [Compiled replay](Exetasis-Peira-tests/round142_fused.py) · [Trace](Exetasis-Peira-tests/round142_fused.txt)

The fused benchmark has no eligibility input. For eligible IDs $E$, exact seeds $S$ must come from $E$. With conservative score intervals $[L_i,U_i]$, use

$$
B_E=\max\left(\max_{i\in E} L_i,\max_{j\in S} q^T x_j\right),\qquad
C=\{i\in E:U_i\ge B_E\}.
$$

Use a conservative lower bound for each finite-precision seed score. Return an empty result when no row is eligible. This expression covers top-1. For top-k, use the kth largest lower bound across distinct eligible IDs after tightening the seeds. Keep all eligible rows when fewer than k exist.

A 17-row control has 16 blocked perfect matches and one eligible orthogonal row. Filtering only at the end sets a cutoff near 1 and loses the sole valid answer. Filtering before seeds and lower bounds retains row 16. This is an integration test case for the packed implementation. [Control](Exetasis-Peira-tests/round142_mask.py) · [Trace](Exetasis-Peira-tests/round142_mask.txt)

### Physical memory | The equal-limit experiment remains open

Nick's [Linux artifact](https://github.com/Stratum-Research-Group/Exetasis-Peira/blob/f90f14c3b97b8b00e0fcdeaaa1632424ca3bd6e5/runs_v3/research_round142_part3/results.json) reports 25/25 winners for each method and advice mode. Under random-access advice, fused reads were 4.10 MB versus 153.60 MB for FP32, **97.3% fewer backing bytes**, with p95 of 25.38 versus 6.98 ms. The packed index and metadata were loaded before the read counter started. This measures query-phase I/O on a clustered synthetic workload. The four identical 1,397.84 MB peak readings do not distinguish method footprints. Separate processes ran without an enforced common cap. The Windows experiment did not reproduce Linux btrfs I/O.

### Round 143 | Six investigations for Nick

1. **Critical — Publish a single searchable version.** Bind checkpoint, eligibility mask, store and session identity to one durable generation. Pin that generation for the entire read. Race a continuous reader against quarantine and reinstatement. Force exits before and after every persistence boundary. In the 0.725 fixture only fact 1 at 0.30 may win, including after restart.
2. **Critical — Reject missing or mismatched read metadata.** Open metadata read-only. Test wrong session, absent database, empty table, swapped checkpoint and stale mask. Require an explicit unavailable result without creating files or exposing unverified rows. Distinguish an authenticated all-eligible snapshot from missing metadata.
3. **Critical — Make reconstruction safe to retry.** Verify origin evidence and bind it to the row, exact value, expected revision and store before mutation. Reject conflicting proof reuse without changing any state. Retry after a later valid write and preserve 0.425 in both stores. Crash through the full lifecycle and reconcile every repair key, journal record and charge.
4. **High — Apply eligibility throughout packed top-k search.** Run the 17-row fixture, all-blocked rows, fewer than k eligible rows, identical vectors and rescaled queries. Test k = 1, 4 and 16. Require exact agreement with exhaustive eligible FP64 results, deterministic ID ordering and zero excluded eligible winners.
5. **High — Couple provenance to replacement decisions.** Record original and replacement IDs, evidence including batch identities, repaired revision, allowance and outcome in the durable decision path. Interrupt immediately after acceptance and rejection. Require one immutable link per decision, no overwrite on conflict and no duplicate spend. Include a three-update dependent chain with independent and reused evidence.
6. **High — Enforce the same physical memory limit.** Use an isolated launcher and measured per-run cap covering file-backed pages. Test limits below and above the full index size, include a real corpus and at least 1,000 queries per workload. Separate index loading from warm and cold queries. Report peak memory, faults, reads, paired p95, correctness and explicit failures to fit.

Run each linked test with the Exetasis-Peira checkout as the first argument and `OPENBLAS_NUM_THREADS=2`. The Windows compiled replay takes a Zig executable as the optional second argument. It uses Zig 0.13.0 and adds a DLL export to a temporary C source copy. Nick's repository and the separate IMF project remain unchanged.

## Round 141 | Recovery passes, unresolved rows still win searches

**Keep autonomous writes in shadow mode. Prioritize read isolation.** The worker protects ambiguous legacy rows from further writes. In four Windows fixtures the ordinary index scorer still ranked an unresolved row first, including after retry and reload. A reader relying on that score can select data the worker has already identified as untrustworthy.

Verified all three parent links, script digests, result hashes and manifests, plus the worker digest at each revision. [Part 1](https://github.com/Stratum-Research-Group/Exetasis-Peira/blob/a30343bb3b2a09a8471d30cb4b70870e602b4763/docs/research-round141.md) · [Part 2](https://github.com/Stratum-Research-Group/Exetasis-Peira/blob/549abb3155a5f8580fa32878809fccd55c674305/docs/research-round141-part2.md) · [Part 3](https://github.com/Stratum-Research-Group/Exetasis-Peira/blob/1253738d2a4652c628154f5265e20c08798db081/docs/research-round141-part3.md)

### Windows recovery and evidence

| Check | Result |
|---|---|
| Unit tests and codec | 60/60 passed. All 256 byte values, four tested scales and 1,000 random rows matched the reference exactly. |
| Two recovery writers after forced exit | 80/80 passed, 20 per cut. Both publication orders occurred at every cut. |
| Additional exits around the initial repair transaction | 10/10 before entry and 10/10 immediately after return. |
| Dependent chain | Three original requests stayed suspended. Replacements restored 0.30 to 1.20 with nine checkpoint versions and nine journal records. |

The Windows harness starts separate interpreters, releases both writers through a barrier and checks the complete arrays, five publication records and matching checkpoint keys, versions and hashes. The extra harness wraps the transaction method in the exiting process only. These tests cover process exits on a verified-predecessor history. [Main test](Exetasis-Peira-tests/round141_check.py) · [Results](Exetasis-Peira-tests/round141_check.txt) · [Transaction test](Exetasis-Peira-tests/round141_transaction.py) · [Results](Exetasis-Peira-tests/round141_transaction.txt)

The replacement chain uses fresh noisy inputs and separate request IDs. The fixture associates originals and replacements by naming and order. Directly recording which suspended request each replacement resolves, with its evidence identity and allowance, remains open.

### Critical finding | Read visibility after quarantine

I created an empty-key fault with Round 134 and a dependent write with Round 135. Round 141 allowed an unrelated update, recorded `unresolved_corrupt` for the ambiguous history and blocked the affected write. After reloading, I queried `ImmutableIndexStoreV2.snapshot_and_score` along the affected direction. The valid alternative scored 0.30 in every case.

| Starting value | Unresolved row score | Highest-scoring row |
|---:|---:|---|
| 0 | 0.600 | Unresolved |
| +0.125 | 0.725 | Unresolved |
| −0.125 | 0.475 | Unresolved |
| 0.10 | 0.700 | Unresolved |

The worker preserves the underlying evidence, as intended. The [index scorer](https://github.com/Stratum-Research-Group/Exetasis-Peira/blob/1253738d2a4652c628154f5265e20c08798db081/manifold_v2.py) has no corresponding eligibility check. This reproduces exposure through the scoring API. It establishes no claim about a separate downstream filter. [Reproduction](Exetasis-Peira-tests/round141_read.py) · [Trace](Exetasis-Peira-tests/round141_read.txt)

### Compiled retrieval | Keep the exact rerank

I compiled Nick's embedded C scorer on Windows with Zig 0.13.0 using its Clang frontend and added a DLL export declaration. I combined its scores with norm-scaled residual bounds, 16 exact seed scores and FP64 reranking. The reference was exhaustive FP64 search. All 352 queries agreed after reranking.

| Fixture | Queries | Raw packed winner disagreements | After reranking |
|---|---:|---:|---:|
| Part 3 original, 100,000 × 384 | 50 | 0 | 0 |
| Round 140 counterexample | 1 | 0 | 0 |
| Duplicate pairs, three query scales and one zero query | 301 | 255 | 0 |

The duplicate stress set deliberately contains close alternatives. The raw disagreement rate is specific to this fixture. The kernel accumulates in FP32 before storing a double. The largest absolute score difference against decoded FP32 was 3.58 × 10⁻⁷ on the original queries and 6.71 × 10⁻⁴ across the rescaled stress set. A single absolute tolerance is sensitive to query scale. Measure exclusion and final winner agreement as well.

On the original Windows workload p95 was **4.58 ms** for direct FP32 scoring, **14.39 ms** for fused scoring and **16.38 ms** for fused scoring with bounds and reranking. The original vectors were resident and the mean survivor count was one. This is a favorable reranking workload. [Compiled test](Exetasis-Peira-tests/round141_fused.py) · [Results](Exetasis-Peira-tests/round141_fused.txt)

Nick's Linux 4.14× improvement compares fused scoring with reference tile unpacking. The 20 MB figure counts packed vectors, scales and inverse norms. It excludes the output, bound metadata and exact originals. The kernel avoids a decoded tile. The [benchmark](https://github.com/Stratum-Research-Group/Exetasis-Peira/blob/1253738d2a4652c628154f5265e20c08798db081/research_round141_part3.py) checks score differences on five queries and times 50. Part 1 separately reports corrected Linux reads of 59.29 MB with normal advice and 7.78 MB with random advice, with 100 mean candidates and 50/50 winners. Those disk measurements use the lookup decoder. **The isolated equal-memory fused retrieval comparison remains open.** I did not repeat btrfs measurements on Windows.

### Round 142 | Six investigations for Nick

1. **Critical — Exclude unresolved rows from serving.** Persist a versioned eligibility mask with each searchable snapshot. Apply it before scoring cutoffs, seed selection and reranking in dense and packed paths. Reproduce the four rows above. Require the eligible 0.30 alternative to win, no unresolved IDs in top-k and an explicit empty result when all candidates are excluded. Keep audit reads available.
2. **Critical — Publish eligibility and values together.** Race two writers and a continuous reader across quarantine, restart and reinstatement. Inject exits before and after mask, checkpoint and journal persistence. Record the version of every response. Require no mixed snapshots or newly issued reads of a quarantined row after the quarantine commit. Define behavior for in-flight requests.
3. **High — Resolve ambiguous origins explicitly.** Supply verified import evidence for positive, negative and non-exact FP32 origins. Exercise missing and conflicting records, stale approval and repeated delivery. Require the exact FP64 base or continued isolation, one reinstatement event and no duplicate spend.
4. **High — Link replacement evidence durably.** Store the suspended ID, repaired revision, replacement ID, evidence identity and allowance. Compare reused evidence with independent draws in a mixed helpful/harmful chain. Reject stale links and reconcile decisions, publication keys and spend after restart.
5. **High — Integrate the fused kernel into bounded search.** Compare against exhaustive FP64 on at least 1,000 queries per workload, including duplicates, rescaling, non-unit vectors and the 32-row counterexample. Check the bound against the actual C arithmetic and report excluded winners, final IDs, candidate counts and score error by norm. Include a deterministic tie policy.
6. **High — Enforce equal physical memory.** Run isolated direct FP32, lookup and fused paths with the same measured cap and disk-backed originals. Include a real corpus. Separate cold and warm repetitions, record peak resident memory, page faults, backing bytes and full p95. Report inability to fit as an outcome. Claim a crossover only at matched accuracy.

Reproduce with the source Git checkout as the first script argument, Python 3.12, NumPy 2.3.5 and two OpenBLAS threads. The compiled test accepts a Zig executable path as its second argument. Tests use pinned files and temporary directories. The separate IMF project and Nick's repository remain unchanged.

## Round 140 | All 480 Windows migration exits pass, packed retrieval can exclude the winner

**Keep permanent updates in shadow mode and use direct FP32 when the originals fit.** The Round 139 crash window is fixed in the tested matrix. Two issues still need attention. Migration can erase a nonzero starting value when the first valid write follows damage. The packed search benchmark also uses a different decoder from the one used to calculate its error bounds.

### Verification and scope

I checked both parent links, both worker digests, both scripts and three result files against their manifests. The [first commit](https://github.com/Stratum-Research-Group/Exetasis-Peira/commit/7567beb20f2bf7c2a1c1327c3c69a619f8064ac7) contains worker `14873148…` and Part 1 result `731e38db…`. The [second commit](https://github.com/Stratum-Research-Group/Exetasis-Peira/commit/5b25de4a24ae85a987538ca71e11e7665cba8fe8) contains worker `25cfe863…`, replacement Part 1 result `918200e0…` and Part 2 result `ae286441…`. Windows ran the final worker with Python 3.12.14, NumPy 2.3.5 and two OpenBLAS threads. [Verification script](Exetasis-Peira-tests/round140_check.py) · [Trace](Exetasis-Peira-tests/round140_check.txt)

| Test | Windows outcome |
|---|---|
| Manifold v1/v2 unit tests | 60/60 passed |
| Memory replaced, checkpoint saved, journal appended, status recorded | 120/120 actual process exits at each cut |
| Full migration matrix | 480/480, each of 16 combinations passed 30/30 |
| Supplied origin fixtures | 12/12 passed under the supplied tolerances |
| Suspended correction and helpful replacement | Harmful replacement rejected with zero publications. Helpful replacement published once and restored 0.30. |

Windows launched separate Python interpreters in place of Linux fork. Four independent batches used separate stores. The checks include both complete arrays, exactly three checkpoint keys and journal entries, matching versions and payload hashes, exit code 73 and stable retry spend. This covers the four supplied cuts. Concurrent recovery writers and exits immediately around the initial transaction remain separate tests.

### Critical finding 1 | The committed numerical result contradicts the report

The [Part 2 report](https://github.com/Stratum-Research-Group/Exetasis-Peira/blob/5b25de4a24ae85a987538ca71e11e7665cba8fe8/docs/research-round140-part2.md) gives zero maximum unpack difference. The [committed JSON](https://github.com/Stratum-Research-Group/Exetasis-Peira/blob/5b25de4a24ae85a987538ca71e11e7665cba8fe8/runs_v3/research_round140_part2/results.json) records **`max_unpack_diff = 0.036834716796875` and `ok = false`** for item 6. Windows reproduced the difference. A matching manifest confirms file identity even when a recorded test fails.

The [reference codec](https://github.com/Stratum-Research-Group/Exetasis-Peira/blob/5b25de4a24ae85a987538ca71e11e7665cba8fe8/research_round126.py) subtracts 7 from each nibble. The [Part 2 lookup tables](https://github.com/Stratum-Research-Group/Exetasis-Peira/blob/5b25de4a24ae85a987538ca71e11e7665cba8fe8/research_round140_part2.py) subtract 8 in both items 5 and 6. Row normalization can change the direction of the resulting vector. The bound $q^T x \le q^T\hat x + \lVert q\rVert_2\lVert x-\hat x\rVert_2$ requires the same reconstruction $\hat x$ in the score and residual. The benchmark mixes two reconstructions.

**Counterexample.** Normalize 32 vectors of dimension 384. Row 0 is proportional to (7,1,…,1), all other rows to (1,1,…,1). Query with row 0 itself. The original packed path gives the true winner an upper score of 0.336834 against a cutoff of 0.957518. It discards row 0 and returns row 1. [Reproduction and offset control](Exetasis-Peira-tests/round140_decode.py) · [Results](Exetasis-Peira-tests/round140_decode.txt)

| Measurement | Published offset 8 | Temporary offset 7 |
|---|---:|---:|
| Maximum unpack difference on the supplied 1,000-row sample | 0.036834717 | 0 |
| Counterexample winner | 1 | 0 |
| Mean candidates on the supplied 50 queries | 80.94 | 100.00 |
| FP64 winners excluded on those 50 queries | 0 | 0 |

The correction changes the candidate set, so repeat the physical read and latency measurements before relying on the reported 94.9% saving. Nick's Linux measurement is for the original implementation. The Windows control measured candidate selection in memory. No source patch was applied upstream.

### Critical finding 2 | Nonzero origin followed by a damaged first write

I started with matching initialized rows, varied whether a valid +0.30 preceded the fault, induced an empty-key Round 134 failure, then let Round 135 commit a successor against the damaged base. Round 140 suspended the successor. The restored value depended on whether a valid predecessor existed. [Script](Exetasis-Peira-tests/round140_origins.py) · [Trace](Exetasis-Peira-tests/round140_origins.txt)

| Origin | Expected without predecessor | Observed without predecessor | Observed with one valid predecessor |
|---:|---:|---:|---:|
| 0 | 0 | 0 | 0.30 |
| +0.125 | +0.125 | **0** | 0.425 |
| −0.125 | −0.125 | **0** | 0.175 |
| 0.10 | 0.10 | **0** | 0.40 |

Both memory and index stayed at zero after retry in the three failing cases. The [worker](https://github.com/Stratum-Research-Group/Exetasis-Peira/blob/5b25de4a24ae85a987538ca71e11e7665cba8fe8/round140_worker.py) assumes zero when the earliest committed proposal follows the fault and there is no saved origin. Ordering alone cannot establish the starting value. Recover a verified earlier base or isolate the affected row. Keep independent rows available.

### What remains open in Part 2

- The revalidation test uses a new proposal ID with the same evidence arrays. It demonstrates a fresh decision and the correct publication count. Independent evidence, explicit linkage to the suspended proposal and a dependent chain still need tests.
- The Linux script retains original, decoded and reference arrays during the disk benchmark. It evicts once per 50-query run and sets advice on a descriptor separate from the path-based NumPy mapping. It does not enforce a shared physical memory limit. The resulting p95 combines initial and subsequent accesses.
- The lookup experiment measures NumPy unpack and normalization. Its scratch estimate counts one decoded tile. Include lookup temporaries and peak working memory before selecting a tile size.

### Round 141 | Six investigations for Nick

1. **Critical — Unify the packed codec.** Derive the lookup from the reference codec once. Test every nibble in both positions, zero rows, extreme scales and randomized tiles. Require identical decoded vectors and normalized scores within a declared rounding budget. Fail the run on any failed item and generate the report from the saved JSON.
2. **Critical — Verify safe exclusion end to end.** Include the 32-row example, duplicates, rescaled queries, near ties and the original 50 queries. Build residuals from the exact search decoder. Check every excluded row against FP64 scores and require zero lost winners and deterministic smallest-ID selection. Recompute all disk results after the fix.
3. **Critical — Preserve unknown legacy origins.** Cross both legacy faults with all four origins, zero/one/three valid predecessors and a subsequent accepted write. Test absent and conflicting provenance. Require exact recovery when verified or an unresolved status with the row blocked. No silent reset to zero.
4. **High — Extend transaction recovery.** Exit immediately before and after the initial SQLite commit, then at each existing cut. Start two waiting recovery writers in both orders. Verify the expected events, keys, full arrays, versions and spend after two restarts. Report each combination separately.
5. **High — Trace a replacement through dependent decisions.** Persist the original ID, repaired base, evidence identity and new allowance. Compare reused evidence with independent evidence and include a three-update chain. Keep the original suspended, reject stale bases, publish accepted replacements once and reconcile all charges.
6. **High — Measure packed retrieval under equal memory.** Use isolated processes, a measured shared limit, verified advice on the file actually mapped, and separate cold and warm trials. Compare reference unpack, corrected lookup, fused scoring and direct FP32 on identical synthetic and real queries. Include scratch, resident pages, faults, bytes and paired end-to-end p95. Report any design that cannot fit.

Run the linked Windows scripts with the source Git checkout as first argument and `OPENBLAS_NUM_THREADS=2`. They extract pinned files into temporary directories. The separate IMF project remains unchanged.

## Round 139 | A crash can leave the index serving a withdrawn value

**Keep permanent AI Manifold writes in shadow mode.** Round 139 prevents all three harmful sign reversals tested in Round 138. During migration, an exit between changing memory and recording the repair can still leave memory at zero and the published index at 0.60. Nonzero starting values also need protection when a valid write predates the fault.

Verified the parent chain from `df656c9`, both scripts, both result hashes and manifests, and the worker digest at both commits. [Part 1](https://github.com/Stratum-Research-Group/Exetasis-Peira/blob/d586610efa9183875017d055308e859bb649e3ef/docs/research-round139.md) · [Part 2](https://github.com/Stratum-Research-Group/Exetasis-Peira/blob/65f3b63edb461d97e1c619bb441987572d0770ce/docs/research-round139-part2.md)

### Windows verification

- **60/60 unit tests passed** with Python 3.12.14, NumPy 2.3.5 and two OpenBLAS threads. At offsets 0.30, 0.50 and 0.80, the worker restored zero and returned `needs_revalidation` on retry. This safely suspends those decisions. A new acceptance still requires evidence. The supplied missing-row, origin and key-collision checks passed.
- **120/120 ordinary publication exits passed** with two waiting writers. Each boundary passed 30/30 and both writer orders occurred at every boundary. The inherited v134 driver label refers to the harness running the Round 139 worker. [Script](Exetasis-Peira-tests/round139_waiters.py) · [Trace](Exetasis-Peira-tests/round139_waiters.txt)
- **112/128 migration exits passed** under Nick's assertions. All 128 child processes exited with code 73. [Windows verification and crossed experiment](Exetasis-Peira-tests/round139_check.py) · [Trace](Exetasis-Peira-tests/round139_check.txt)

### Why 120 Linux passes and 16 Windows failures are compatible

The [Linux driver](https://github.com/Stratum-Research-Group/Exetasis-Peira/blob/65f3b63edb461d97e1c619bb441987572d0770ce/research_round139_part2.py) selects the cut, fault and successor from the same two low bits of the case number. It repeats four combinations 30 times each. The memory-replacement cut always gets the empty-key reversal, whose index already equals zero. The Windows driver independently varies the four cuts, two faults and two successor types. It uses fresh Python processes and eight repeats per combination. The test designs differ, so there is no basis for attributing this failure to Windows.

| Exit after | Reversal, both faults | Forward, both faults | Total passing |
|---|---:|---:|---:|
| Repair memory replacement | 16/16 | **0/16** | 16/32 |
| Repair checkpoint save | 16/16 | 16/16 | 32/32 |
| Repair journal append | 16/16 | 16/16 | 32/32 |
| Repair status | 16/16 | 16/16 | 32/32 |

The [worker](https://github.com/Stratum-Research-Group/Exetasis-Peira/blob/65f3b63edb461d97e1c619bb441987572d0770ce/round139_worker.py) changes the successor's status before persisting the repair intent. After an exit at memory replacement, the next audit omits the suspended successor from committed history. No pending repair exists. In all 32 cases at this cut, version and journal count agree at two. That equality hides the missing third event. In the 16 forward cases, the stale index exposes the discrepancy.

**Diagnostic control.** I stored the repair intent and successor status changes in one SQLite transaction before memory replacement in a temporary worker copy. It passed **32/32** across all 16 combinations, including a stricter requirement of three journal entries. This is a smaller diagnostic run. The upstream worker remains unchanged. [Control](Exetasis-Peira-tests/round139_control.py) · [Trace](Exetasis-Peira-tests/round139_control.txt)

### A trusted origin must survive the first valid write

I initialized matching memory and index rows, committed +0.30 with Round 134, then induced its empty-key failure. An unrelated Round 139 write triggered migration. Without a saved origin, the audit assumes zero when prior history exists. This invalidates a legitimate earlier write.

| Initial value | Expected after retaining the valid increment | Recovered memory and index |
|---:|---:|---:|
| 0 | 0.30 | 0.30 within index precision |
| +0.125 | 0.425 | **0** |
| −0.125 | 0.175 | **0** |
| +0.10 | 0.40 | **0** |

The ±0.125 controls without a prior valid write passed. For 0.10 without a prior write, restoring from FP32 yielded 0.10000000149011612 in FP64 memory. An imported checkpoint alone cannot recover the exact original FP64 value. [Origin tests](Exetasis-Peira-tests/round139_origins.py) · [Trace](Exetasis-Peira-tests/round139_origins.txt)

### Retrieval | Accurate on these workloads, equal-memory performance still open

The supplied zero, 0.001, 1 and 1,000 query-scale tests each reported zero exclusions and zero tie mismatches on Windows. I also ran all three end-to-end paths on the same 50 queries per synthetic workload. All methods matched the reference on all 150 queries each. Windows p95 in milliseconds follows. [Search script](Exetasis-Peira-tests/round139_search.py) · [Trace](Exetasis-Peira-tests/round139_search.txt)

| Workload | Direct FP32 | Predecoded INT4 | Tiled packed INT4 |
|---|---:|---:|---:|
| Original | 4.57 | 17.56 | 340.86 |
| Similar | 4.64 | 6.63 | 277.96 |
| Near duplicates | 4.48 | 6.62 | 286.05 |

Use direct FP32 when the originals fit. Both compressed paths access the resident 153.6 MB original array for exact scores. Packed arrays and metadata add 21.8 MB, giving at least 175.4 MB of named arrays for that path before scratch. The 85.8% reduction concerns index representation. Neither run enforced equal resident memory, measured cold backing reads, or used real documents. Windows timing is a small local comparison and other tests ran concurrently.

### Round 140 | Six investigations for Nick

1. **Critical — Persist repair intent before changing memory.** Commit the operation, affected IDs, old and revised targets and all successor status changes in one transaction. Exit before and after that commit and at each subsequent side effect. Require exactly one repair event, correct row projections and unchanged spend on duplicate retry. Compare against the temporary control.
2. **Critical — Bind the initial FP64 state.** Capture it at creation or verified import before any valid proposal. Cross 0, ±0.125 and 0.10 with zero, one and three valid predecessors before damage. Preserve the verified prefix. If legacy origin evidence is ambiguous, isolate the affected row and allow unrelated work. Never silently default to zero.
3. **Critical — Reconcile the events expected from the fixture.** Run all 16 combinations on Linux and Windows, at least 30 times per cell. Add two recovery writers. Check the specific user, repair and unrelated keys, payloads, ordered versions, stages, all rows and charges. A reversal whose index already equals the target must still have its repair recorded. Report both missing events and stale values.
4. **High — Complete revalidation.** Test a harmful correction, a helpful forward increment and dependent chains. Bind fresh evidence to the restored base and a new decision with explicit risk accounting. Replaying an old request must leave it suspended. Require one publication for an approved replacement, none for a rejection and a traceable connection to the original.
5. **High — Measure retrieval under an enforced cap.** Run each method in its own process with the same memory limit. Map originals from disk for exact scoring. Count resident pages, scratch, faults, backing bytes and p95 across cold and warm runs, both advice modes and identical queries. Include a real corpus. Report any method that cannot fit.
6. **High — Reduce packed scan cost.** Compare the Python tile decoder with fused unpack-and-score and vectorized alternatives under the same cap. Sweep tile size and batch size. Separate scan, bound, gather and rerank time. Retain the norm-scaled conservative cutoff and smallest-ID rule. Require zero winner disagreements against FP64 on duplicate, rescaled and real queries before claiming an advantage.

For reproduction, run the linked scripts with the Exetasis-Peira Git checkout as first argument and `OPENBLAS_NUM_THREADS=2`. They extract pinned source in temporary directories. The waiter harness requires Windows. The control changes its temporary copy only. IMF remains separate.

## Round 138 | A correction can become harmful when its starting value changes

**Keep AI Manifold permanent writes in shadow mode.** The earlier 0.90 failure now gives the intended 0.60. A different case shows why the worker must check whether a correction remains justified after it repairs the starting value. The retrieval work is ready for a bounded-memory benchmark with normalized queries.

Checked both parent links, both scripts and result digests, both manifests and the worker digest at both revisions. [Part 1](https://github.com/Stratum-Research-Group/Exetasis-Peira/blob/b8b66501d5ede5d8525203d8618b335052043aff/docs/research-round138.md) · [Part 2](https://github.com/Stratum-Research-Group/Exetasis-Peira/blob/df656c97b327c7ae01a24d14eb7c313659f70c23/docs/research-round138-part2.md) · [Windows replay](Exetasis-Peira-tests/round138_check.py) · [Results](Exetasis-Peira-tests/round138_check.txt)

### What passed

- Windows Python 3.12.14, NumPy 2.3.5 and two OpenBLAS threads passed **60/60 unit tests** and the supplied chain and residual audit cases, including zero, one and three successors for both legacy faults.
- **120/120 Windows process exits** recovered with both waiting writers observed. Each of the four cuts passed 30/30. Both acquisition orders occurred at every cut. This test covers ordinary publication on fresh stores. The inherited v134 driver runs the Round 138 worker. [Driver](Exetasis-Peira-tests/round138_waiters.py) · [Trace](Exetasis-Peira-tests/round138_waiters.txt)
- Nick's Linux run now uses genuine child exits. The [Part 2 driver](https://github.com/Stratum-Research-Group/Exetasis-Peira/blob/df656c97b327c7ae01a24d14eb7c313659f70c23/research_round138_part2.py) applies them to the first proposal, 625 per cut. Across 10,000 sessions Nick reports 66 neutral acceptances, one harmful acceptance, 1,379 deferrals and zero reconciliation mismatches. The one-sided 95% upper bound on a non-improving session was 0.8182%. This workload does not establish safety for migrated histories.

### Critical finding | Recheck the evidence after changing the base

A failed Round 134 write leaves a positive offset $a$ in memory. Evidence says the target is zero. Round 135 correctly accepts $-a$, returning the value to zero. Round 138 removes the invalid starting offset but keeps the correction, producing $-a$ during an unrelated write. Retrying the correction returns the prior acceptance. A fresh verification on clean zero rejects it.

| Offset | Before upgrade | After repair | Squared error after repair | Clean verification |
|---:|---:|---:|---:|---|
| 0.30 | 0 | −0.30 | 0.09 | Reject |
| 0.50 | 0 | −0.50 | 0.25 | Reject |
| 0.80 | 0 | −0.80 | 0.64 | Reject |

For base $m$, increment $d$ and target $y$, the reduction in squared error is $G(m,d)=2d^T(y-m)-\lVert d\rVert^2$. Moving the base to $m'$ changes that gain by $-2d^T(m'-m)$. Here the gain flips from $+a^2$ to $-a^2$. A prior acceptance cannot justify the new update by itself. [Counterexample](Exetasis-Peira-tests/round138_gain.py) · [Trace](Exetasis-Peira-tests/round138_gain.txt)

### Additional recovery findings

| Isolated Windows fixture | After two calls | Implication |
|---|---|---|
| Initialized memory and checkpoint both at 0.125, no committed proposal | Memory 0, index 0.125 | Zero origin must be verified or enforced before repair. |
| Simulated missing committed proposal with surviving publication | Memory 0, index about 0.60 | Missing history and an empty store need separate handling. |
| Ordinary successor repair | Checkpoint version 3, journal versions 1 and 3 | Internal correction version 2 lacks a matching publication entry. |
| Existing unrelated user key `child:r138_rebase` | Memory 0.30, index about 0.60 | The worker treats an occupied repair key as proof that it already wrote the correction. |

The last two findings follow from the [repair implementation](https://github.com/Stratum-Research-Group/Exetasis-Peira/blob/df656c97b327c7ae01a24d14eb7c313659f70c23/round138_worker.py). It derives a key from the proposal ID and updates saved bases and targets in place. Preserve the original decision and link any correction to it. [History tests](Exetasis-Peira-tests/round138_history.py) · [Results](Exetasis-Peira-tests/round138_history.txt)

### Retrieval | Strong normalized results, two separate numerical paths

The Windows replay reproduced **70,563.24 → 4,486.21** mean candidates on the original synthetic corpus, a 93.64% reduction. Both sibling workloads averaged 100. With 16 seeds all 3,000 winners agreed. Windows p95 was 4.16, 0.41 and 0.55 ms respectively. Timing begins after the decoded scores, bounds and lower cutoff have been computed. These are reranking times only.

The standalone Q5 safety experiment passed at dimensions 128, 384 and 768. Q4 uses a unit-query radius and a fixed tolerance. Its two-sided radius for general queries should be $\lVert q\rVert_2\lVert x_i-\hat x_i\rVert_2$, with rounding allowances. In a separate 10,000-row near-duplicate test, unit queries excluded 0/300 FP32 winners. Multiplying those queries by 1,000 excluded **124/300** with Q4 and **0/300** with the scaled radius. This stress case is outside Q4's normalized workload. With exact duplicates Q4 selected the later identical row 149/300 times. Equal scores can still yield different document IDs. [Scale and tie tests](Exetasis-Peira-tests/round138_scale.py) · [Results](Exetasis-Peira-tests/round138_scale.txt)

Nick's Linux btrfs factorial isolates the storage effect. Under random-access advice the learned layout reduced backing reads from 18.74 to 16.41 MB (12.4%). On the learned layout normal advice read 54.35 MB but had a lower mean p95 of 2.03 ms versus 2.29 ms. The byte result supports testing learned layout under bandwidth pressure. The latency evidence remains workload-specific. The full Linux run and btrfs measurements were reviewed from source and artifacts.

### Round 139 | Six investigations for Nick

1. **Critical — Revalidate changed decisions.** Run the three sign reversals above, helpful controls and mixed chains. Evaluate each successor against its repaired base using preserved evidence and a valid risk allowance. When evidence or statistical justification is missing, isolate the row. Require no silent harmful reversal, no duplicate spend and continued unrelated writes. Preserve original decisions.
2. **Critical — Establish the starting state.** Bind the initial FP64 row and checkpoint identity to the store. Test zero, ±0.125, an existing imported index, missing proposals, revision gaps and mismatched journal keys. Require exact reconstruction and FP32 projection or an explicit unresolved row. Reject unsupported initial states before mutation.
3. **Critical — Account for every repair publication.** Separate internal and user keys, verify operation identity on retry and journal the correction with its original and revised targets. Repeat the occupied-key case and interrupt before and after checkpoint, journal and proposal updates. Require each version to be explainable once, with no divergence after two retries.
4. **High — Combine migration and actual exits.** Include damaged histories in a randomized campaign. Force exits during repair, later proposals and partial evidence, with same-row and independent waiters. Compare all data against a separately constructed expected history. Report unresolved rows, changed decisions, harm and reconciliation by cut. Retain a reproducible trace of every failure.
5. **High — Use one numerical path for pruning and selection.** Enforce unit queries or use norm-scaled bounds on both sides, including the lower cutoff. Subtract in FP64 before computing residual norms. Test zero queries, scaling, near ties and duplicates across seed and extra rows. Require no excluded high-precision winners and deterministic smallest-ID tie resolution.
6. **High — Measure the whole search under equal RAM.** Compare direct FP32, tiled packed INT4 and predecode on a real corpus and the three synthetic controls. Include scan, bound construction, selection, reads and reranking. Pair cold and warm runs with both advice modes. Report peak resident bytes, backing bytes, unique reads, end-to-end p95 and paired intervals. Require a measured advantage at equal accuracy before changing the default.

To reproduce, run each linked Windows script with the source Git checkout as the first argument and `OPENBLAS_NUM_THREADS=2`. Tests use pinned source files in temporary directories. The separate IMF project and Nick's repository remain unchanged.

## Round 137 | Recovery passes on Windows, previously contaminated commits still need review

**AI Manifold decision.** Keep permanent writes in shadow mode. Round 137 fixes direct quarantine migration and large-value replay. A store that accepted a later update on top of damaged memory can still carry that error forward. The strongest retrieval result is a 93.64% reduction in candidates on the original synthetic workload by scoring 16 originals before pruning.

Verified the parent chain from `c7c521d`, both scripts, both result files, their manifests and the worker digest at both commits. [Part 1](https://github.com/Stratum-Research-Group/Exetasis-Peira/blob/1cc2a2674fcc3a870071f7bb4db655ca3118e7f2/docs/research-round137.md) · [Part 2](https://github.com/Stratum-Research-Group/Exetasis-Peira/blob/1276e749a9ac3407ef4504f713f8f54088d0b29f/docs/research-round137-part2.md) · [Windows checks](Exetasis-Peira-tests/round137_check.py) · [Trace](Exetasis-Peira-tests/round137_check.txt)

### Integrity and statistical evidence

Windows ran Python 3.12.14, NumPy 2.3.5 and two OpenBLAS threads. **60/60 unit tests passed.** The supplied migration, FP64 restoration and positive and negative boundary tests passed. The independent tests used actual older workers to create the damaged stores.

| History | Expected final value | Windows result |
|---|---:|---:|
| Round 134 empty key → 135 quarantine → 137 → valid +0.30 | 0.30 | 0.30 |
| Nonzero committed base 0.30 → failed write → 137 → valid +0.30 | 0.60 | 0.60 |
| Round 135 committed a successor on the damaged row before upgrade → 137 → another +0.30 | 0.60 | **0.90** |
| Round 136 marked a 0.0000005 residual repaired → 137 → valid +0.30 | 0.30 | **0.3000005** |

**Why the larger discrepancy survives.** A failed Round 134 write left 0.30 in memory without publication. Round 135 accepted a +0.30 successor from that base, committing 0.60. Round 137 trusts the latest committed FP64 target and marks the original quarantine repaired. The next valid increment takes the value to 0.90. The two valid increments sum to 0.60 from the known zero origin. For a real store, revalidate any evidence that depended on the contaminated base before deciding whether to reapply its increment.

The second discrepancy survives because the recovery scan skips `invalid_quarantined_repaired` records. Both cases require a history check. Agreement between the latest proposal and checkpoint cannot establish that the original base was valid. [Migration script](Exetasis-Peira-tests/round137_legacy.py) · [Trace](Exetasis-Peira-tests/round137_legacy.txt)

| Recovery experiment | Evidence and scope |
|---|---|
| Windows, two waiting writers | 120/120 actual exits passed across stage save, memory replacement, index save and journal append. Both orders occurred at every cut. At the first cut the same-fact successor went first 17 times and the unrelated writer 13 times. The v134 label identifies the inherited test driver. It loads Round 137. [Script](Exetasis-Peira-tests/round137_waiters.py) · [Trace](Exetasis-Peira-tests/round137_waiters.txt) |
| Windows, interrupted partial verification | 40/40 child processes exited with code 73 after stage one. An unrelated write committed before resumption. All rows, committed keys, journal versions and combined spend of 1/30 checked out after retry. This is a controlled recovery test. [Script](Exetasis-Peira-tests/round137_partial.py) · [Trace](Exetasis-Peira-tests/round137_partial.txt) |
| Linux, Nick's 10,000 sessions | 61 neutral writes, zero observed harm, 1,383 deferrals and zero reported serial mismatches. The one-sided 95% upper bound for non-improvement was 0.7521%. The [driver](https://github.com/Stratum-Research-Group/Exetasis-Peira/blob/1276e749a9ac3407ef4504f713f8f54088d0b29f/research_round137_part2.py) issues 2,500 partial calls in the same process. A process-exit trial at this scale remains open. |

### Retrieval | Use an exact score to tighten the cutoff

For a unit query, let $h_i=q^T\hat x_i$ and $r_i=\lVert x_i-\hat x_i\rVert_2$. Cauchy–Schwarz gives $h_i-r_i\le q^Tx_i\le h_i+r_i$. Nick uses the largest lower bound as a cutoff. Instead, score the 16 highest decoded candidates against their original vectors. Let $B$ be the largest of those exact scores. **Retain every row with $h_i+r_i\ge B$.** The true maximum is at least $B$, so no excluded row can win in exact arithmetic. Retaining equality preserves possible ties. Both cutoffs can also be combined by taking their maximum.

| 100,000 × 384 corpus, 1,000 queries each | Fixed 16 / 64 misses | Nick's mean candidates | New mean unique rows including seeds | New rerank disagreements |
|---|---:|---:|---:|---:|
| Original | 0 / 0 | 70,569.559 | **4,486.208** | 0 |
| Similar, σ = 0.010 | 81 / 0 | 100 | 100 | 0 |
| Near duplicates, σ = 0.003 | 436 / 39 | 100 | 100 | 0 |

The Windows extension reproduced Nick's inclusion counts and reranked the survivors against the original vectors. The original workload's p95 was about 8,427 unique rows. The test also computes exhaustive FP32 winners for comparison. Candidate counts measure potential original-vector reads. The decoded scan still covers all 100,000 rows and the diagnostic code can rescore seeds. No latency speedup follows from these counts alone. The inherited 10⁻⁵ padding worked here. A numerical guarantee still needs a rounding bound for the deployed kernel. [Experiment](Exetasis-Peira-tests/round137_rank.py) · [Trace](Exetasis-Peira-tests/round137_rank.txt)

### Physical storage

Nick's Linux btrfs test at σ = 0.04 and k = 1,000 reduced merged calls by 43.1%. Learned layout read 45.57 MB with normal readahead and 16.50 MB with random-access advice. Random layout under normal advice read 19.86 MB. The 16.9% saving compares two changes together. Random layout under random-access advice is the missing control. These are Linux reranking measurements on synthetic vectors. Windows did not reproduce the btrfs experiment.

### Round 138 | Six investigations for Nick

1. **Critical — Trace committed successors back to a trusted base.** Generate both invalid legacy cases followed by zero, one and three dependent commits. Verify each saved base against the previous trusted target, journal identity, revision and checkpoint key. Re-evaluate dependent evidence or isolate the row. Require the known two-increment fixture to recover 0.60 or explicitly block it. Never mark the 0.90 history healthy.
2. **Critical — Audit previous repair statuses.** Include records marked repaired by Round 136. Test ±0.0000005, nonzero origins, missing FP64 history and inconsistent journal or checkpoint evidence. Interrupt repair before and after memory replacement and status persistence. Two restarts must preserve the verified result or an explicit unresolved status, without changing unrelated rows or charging again.
3. **High — Combine randomized evidence and real exits.** Preselect 2,500 process exits within 10,000 sessions. Record the actual exit code and persisted stage. Interleave a writer between looks. Compare all rows, keys, versions, proposal identities and charges with a serial reference. Report per-cut counts, neutral and harmful outcomes, deferrals and the overall one-sided 95% bound. Require zero reconciliation errors and an upper bound ≤5%.
4. **High — Benchmark exact-score cutoffs.** Sweep 1, 4, 16 and 64 seed rows, lower-bound only and the combined maximum. Reuse seed scores. Compare tiled packed INT4, predecoded and direct FP32 under an equal resident-memory cap. Include the three pinned workloads and real near-duplicates. Report unique reads, scratch, p50/p95 and winner disagreements over at least 1,000 held-out queries per workload.
5. **High — Test numerical exclusion safety.** Derive outward rounding allowances for residual storage, query normalization and each dot-product kernel. Include ties, near ties, rescaled queries and dimensions 128, 384 and 768. Compare against higher-precision scores and a deterministic tie rule. Fall back to exact evaluation when uncertainty overlaps the cutoff. Record every excluded winner.
6. **High — Separate layout from readahead.** Run the full random/learned × normal/random-advice comparison on the same files and queries with at least ten randomized paired cold repetitions. Include a real corpus, verify returned document IDs and measure end-to-end search, reranking, faults and backing bytes. Report paired intervals for each factor and their interaction before choosing a default.

To reproduce, pass the source Git checkout as the first argument to each linked Python script with `OPENBLAS_NUM_THREADS=2`. Scripts extract pinned files in temporary directories. The waiter test requires Windows. Nick's source repository and the separate IMF project were left unchanged.

## Round 136 | Windows recovery passes, upgrades through Round 135 can still double a write

**Keep permanent AI Manifold writes in shadow mode.** The new worker fixes the lost increment from Round 135. The first priority is upgrading stores that Round 135 already quarantined. A valid +0.30 write can still leave both memory and index at 0.60 on that path.

Checked the parent chain from `789ae9f`, all three supplied script and result digests, all three manifests and the worker digest. Sources are [Part 1](https://github.com/Stratum-Research-Group/Exetasis-Peira/blob/7ca442ddaa7757fb1b096ab26b8ffa91fdb73f24/docs/research-round136.md), [Part 2](https://github.com/Stratum-Research-Group/Exetasis-Peira/blob/ba01f1390ffbdc245af7f2dd6ff81e67a08759c0/docs/research-round136-part2.md) and [Part 3](https://github.com/Stratum-Research-Group/Exetasis-Peira/blob/c7c521d70bfb246c370450c914f295b4396238db/docs/research-round136-part3.md). Windows used Python 3.12.14, NumPy 2.3.5 and two OpenBLAS threads. **60/60 unit tests passed.**

### Windows integrity review

| Test | Observed outcome | Decision |
|---|---|---|
| #1 Supplied same-fact successor | 120/120 across four exit points | Passed |
| #1 Independent same-fact successor and unrelated waiter | 120/120, both arrival orders observed at every cut | Passed for observed schedules |
| #2 Real Round 134 failures upgraded directly to 136 | Negative index and empty key both recovered from a zero base | Passed |
| #2 Round 134 → 135 → 136 | Previously quarantined 0.30 survived, next +0.30 produced 0.60 | Critical |
| #3 Invalid fresh width and FP32 overflow | Zero allowance spent, next valid write received 0.025 | Passed |
| #3 Replay of a large valid commit | First request accepted, identical retry raised overflow | Open |

[Verification script](Exetasis-Peira-tests/round136_check.py) · [Results](Exetasis-Peira-tests/round136_check.txt) · [Two-waiter test](Exetasis-Peira-tests/round136_waiters.py) · [Results](Exetasis-Peira-tests/round136_waiters.txt) · [Legacy and replay tests](Exetasis-Peira-tests/round136_legacy.py) · [Results](Exetasis-Peira-tests/round136_legacy.txt)

**Recovery.** Both waiters encountered the Windows lock before the first process exited. At the stage-save cut, the same-fact successor went first 10 times and the independent writer went first 20 times. All 30 ended with 0.50 on fact 0 and 0.30 on fact 1. The inherited v134 driver label in the trace identifies the harness. It loads the unmodified Round 136 worker. These are process exits, with no power-loss test.

**Upgrade.** The worker scans pending intents. Round 135 has already moved damaged entries to `invalid_quarantined`, so they escape the repair. A second issue affects direct upgrades. With a stranded increment of 0.0000005, the absolute tolerance of 0.000001 left the increment in place while recording a successful repair. With a committed FP64 base of 0.30, copying back the FP32 checkpoint restored 0.30000001192092896. That last difference is small but matters to exact base comparisons.

**Replay.** A delta of 2 × 10³⁸ from zero fits FP32. On retry, the worker checks the live value plus the delta before looking up the committed request. The hypothetical 4 × 10³⁸ overflows. The persisted value stayed finite and the ledger retained one charge. This is a boundary case in retry handling.

### Evidence safety and retrieval

**#4 — Statistical result supported within the tested workload.** Nick's 10,000 sessions yielded 93 neutral and one harmful write, 1,382 deferrals and a one-sided 95% upper bound of 1.11% for a session with a non-improving write. The script varies arrival order and retries in one process. Independent writes occur between proposals. The final numeric comparison checks row 0 against the index. Forced exits, between-look contention and independent reconstruction of all rows and keys remain open at scale.

On Windows I replayed the first 100 sessions with independent expected arrays and key sets. All 108 publications reconciled. Three neutral writes, zero harmful writes and 19 deferrals gave a 7.27% upper bound. The smaller sample fails the 5% statistical criterion, explaining `ok=False`. It shares the original seed and is a consistency check. [Sample](Exetasis-Peira-tests/round136_sample.py) · [Trace](Exetasis-Peira-tests/round136_sample.txt)

**#5 — Direct FP32 remains the resident baseline.** Windows median batch times for direct versus predecoded INT4 plus rerank were 3.94 vs 4.72 ms (1), 15.33 vs 19.47 ms (10) and 26.31 vs 44.98 ms (50). The decoded copy occupies 153.6 MB alongside the 153.6 MB originals and 19.4 MB packed data with scales. The equal-RAM packed execution experiment remains open.

The independent Windows test counted how many decoded scores strictly exceed the score of the FP32 winner. Each row uses 1,000 queries and 100,000 vectors in 384 dimensions. The two stress rows use 100 siblings per center and query noise 0.02. Counts give optimistic inclusion under ties.

| Synthetic workload | Winner rank ≤ 1 | ≤ 16 | ≤ 64 | Worst rank |
|---|---:|---:|---:|---:|
| Original seed 136500 | 726 | 1,000 | 1,000 | 12 |
| Sibling noise 0.010 | 323 | 929 | 1,000 | 61 |
| Sibling noise 0.003 | 101 | 587 | 955 | 98 |

At least **413/1,000** winners cannot be recovered by reranking 16 candidates in the tightest case. This is a controlled stress result. Real-corpus prevalence remains unknown. [Rank experiment](Exetasis-Peira-tests/round136_rank.py) · [Trace](Exetasis-Peira-tests/round136_rank.txt)

**#6 — Fewer calls can cost more bytes.** Nick decoded the retrieved bytes and checked winners on Linux btrfs. At σ = 0.04 and k = 512, calls fell 26.4% while backing bytes rose 130.4%. At σ = 0.08 the same k increased p95 from 1.65 to 2.02 ms despite 19.9% fewer calls. These measurements cover reranking after candidate selection. The experiment covered k = 128 and 512 on synthetic data. The k = 1,000 physical trial, real corpus and repeated cold runs remain open. I did not repeat btrfs measurements on Windows.

### Round 137 | Six investigations for Nick

1. **Critical — Migrate prior quarantine records.** Build fixtures through 134 → 135 → 136 using both invalid IDs, including a later valid write on the affected row. Scan old quarantined and pending states. Reconstruct from verified committed history where possible. Isolate ambiguous rows and allow unrelated writes to continue. Crash before and after the repair status change, then retry twice. Require one valid increment, stable keys and no new charge.
2. **Critical — Restore the exact committed base.** Prefer validated FP64 targets with matching journal and checkpoint identity. Exercise 0, 0.30, negative and large bases with stranded changes on both sides of 10⁻⁶. Include a partially verified successor. Require exact FP64 history, its FP32 projection and identical successor decisions after restart. Where the base cannot be established, report an unresolved row.
3. **Critical — Separate retry validation from fresh target arithmetic.** Resolve existing request identity and consumed evidence before checking a hypothetical new addition. Use the saved base for a retry. Test both signs of 2 × 10³⁸, immediate replay, replay after later revisions, changed evidence and actual fresh overflow. Require identical prior decisions, no extra publication and no extra spend.
4. **High — Combine interruption and evidence tests.** Preselect crash positions independently of outcomes in 10,000 randomized sessions. Interleave another writer between looks and restart from disk. Compare every row, key, version, journal payload and charge with an independent serial history. Report conditional counts by arrival and crash pattern, preserve the harmful example and require zero reconciliation errors plus an overall one-sided 95% upper bound ≤5%.
5. **High — Test adaptive shortlist width under a memory cap.** Include the sibling workloads above and real near-duplicates. Compare fixed 16/64/128, adaptive widening and an exact fallback against direct FP32. For normalized queries, use the bound |q·(x−x̂)| ≤ ‖x−x̂‖₂ to retain any candidate whose upper score could beat the best exact result. Account for rounding, ties, bounds, scratch and original-vector reads. Report misses, peak resident bytes and paired p95 under equal limits.
6. **High — Measure when clustering helps storage.** Add k = 1,000 and a real corpus. Cross random and learned layouts with default and reduced readahead where supported. Repeat at least 10 paired cold runs in randomized order. Report candidate selection, decode, rerank, total p95, physical bytes, faults and exact winners. Require a paired latency improvement with unchanged winners before adopting the layout.

Run each linked script with the source Git checkout as its first argument and `OPENBLAS_NUM_THREADS=2`. The scripts use pinned files in temporary directories. The independent waiter harness requires Windows.

## Round 135 | Windows recovery can silently lose an accepted update

**Keep permanent AI Manifold writes in shadow mode.** The Windows worker can record both revisions and leave memory and index agreeing on the wrong value. Check each against an independent reconstruction of the accepted updates before enabling autonomous writes.

Verified both parent links, the worker, both scripts and both result hashes against the supplied digests and result manifests where applicable. [Part 1](https://github.com/Stratum-Research-Group/Exetasis-Peira/blob/10d2456fe3852e43d6433974f65279050383d493/docs/research-round135.md) and [Part 2](https://github.com/Stratum-Research-Group/Exetasis-Peira/blob/789ae9f2a36e925d37682708ce87d0d5b9b3cb8c/docs/research-round135-part2.md) follow review `68a1e8f`. On Windows, Python 3.12.14, NumPy 2.3.5 and two OpenBLAS threads, **60/60 unit tests passed**. I replayed items 1–5 and measured item 6's geometry separately. Linux btrfs measurements remain Nick's. [Replay code](Exetasis-Peira-tests/round135_check.py) · [Results](Exetasis-Peira-tests/round135_check.txt)

### Three integrity findings

1. **Recovery uses an outdated base.** Writer A accepts +0.30 on fact 0 and exits after saving the stage. A successor B (+0.20 on fact 0, expecting revision 1) and independent C (fact 1) both encounter the held Windows lock. When B acquires it first, B drains A, checks the updated revision and constructs its new target from the earlier `mv_check` snapshot. The result is 0.20 where serial execution gives 0.50. The journal still records revisions 1 and 2. When C drains A first, B sees the correct base.
2. **Quarantine leaves legacy damage behind.** The supplied stranded-intent fixtures passed. I also let the actual Round 134 worker fail after changing memory, once with fact −1 and once with an empty proposal ID. Round 135 quarantined each intent and allowed an unrelated write. Both affected rows still held 0.30 in memory and zero in the index. A later valid +0.30 published 0.60 where the clean history gives 0.30.
3. **Invalid output width spends risk allowance.** The four supplied invalid requests spent zero. A one-component delta with matching evidence outputs against a four-component store raised a shape error after reserving 0.025, leaving a `verifying` entry. The next valid proposal received 0.00833. Replay protection did reject an edit to stage 2 of a committed three-stage proposal. [Legacy and shape tests](Exetasis-Peira-tests/round135_legacy.py) · [Trace](Exetasis-Peira-tests/round135_legacy.txt)

| Crash boundary | Published worker | Temporary reload after draining |
|---|---:|---:|
| Stage saved | 15/30 | 30/30 |
| Memory replaced | 30/30 | 30/30 |
| Index saved | 30/30 | 30/30 |
| Journal appended | 30/30 | 30/30 |
| **Total** | **105/120** | **120/120** |

For the stage cut with B first, the original failed 15/15 and the temporary control passed 10/10. Lock acquisition order varied between runs. The control reloads persisted memory at base selection under the lock. It changes only a temporary copy. The inherited v134 harness label refers to the driver, which imports the v135 worker. [Original test](Exetasis-Peira-tests/round135_waiters.py) · [Trace](Exetasis-Peira-tests/round135_waiters.txt) · [Control](Exetasis-Peira-tests/round135_reload_control.py) · [Trace](Exetasis-Peira-tests/round135_reload_control.txt)

### Incremental evidence and publication

The supplied 1,000-session replay reproduced 1,000 useful writes, 11 neutral writes, zero harmful writes and zero reconciliation or SQL errors. The one-sided 95% upper bound for a session with a non-improving write was 1.79%. Its independent write follows the proposal loop.

I delayed batch 0 until after batches 1–8 and inserted another fact after the first look at proposal 2 every tenth session. Across 1,000 sessions, the main proposals produced 1,000 useful writes, nine neutral writes, zero harmful writes, 1,989 rejections and two deferrals. All 1,109 records including the extra writes reconciled with the expected publications and checkpoint keys. This run tested arrival order without forced process exits. [Independent test](Exetasis-Peira-tests/round135_arrival.py) · [Trace](Exetasis-Peira-tests/round135_arrival.txt)

### Retrieval economics

Predecoding removes repeated unpacking. It also creates a 153.6 MB FP32 array, equal in size to the original vectors, alongside 19.4 MB of packed data and scales. Reranking still needs access to originals. Decoding took 218 ms once. With 100,000 × 384 synthetic vectors, all three methods matched the direct winner for every tested query. These are warm batch timings in ms, median / p95 over 20 rotated repetitions after warm-up. [Benchmark](Exetasis-Peira-tests/round135_perf.py) · [Trace](Exetasis-Peira-tests/round135_perf.txt)

| Batch | Predecoded INT4 + rerank | FP32 shortlist + rerank | Direct FP32 argmax |
|---:|---:|---:|---:|
| 1 | 5.86 / 8.64 | 5.96 / 6.99 | **4.05 / 4.64** |
| 10 | 18.34 / 21.81 | 19.03 / 21.81 | **13.46 / 15.35** |
| 50 | 49.69 / 54.38 | 48.52 / 61.59 | **24.31 / 28.40** |

**Cluster overlap explains much of the layout result.** I held the workload at 250 queries and counted merged read ranges for the exact top 16. At high noise, even sorting by true labels cuts calls by only 5.1%. At low noise, learned k = 1,000 cuts calls by 43.8%. Shortlist concentration is a useful predictor of whether reordering deserves a physical trial.

| Noise σ | Mean distinct true clusters per shortlist | Random | Learned 128 | Learned 1,000 | True labels |
|---:|---:|---:|---:|---:|---:|
| 0.15 | 12.304 | 3,999 | 3,996 | 3,940 | 3,795 |
| 0.04 | 1.000 | 3,997 | 3,751 | 2,248 | 2,079 |

These Windows counts model ranges. Nick's Linux physical reads fell by 0.84% in bytes at σ = 0.15 and k = 128, with p95 falling from 2.031 to 1.597 ms. The Linux loop preselects FP32 candidates and discards the read buffers. End-to-end retrieval from the stored bytes remains open. [Layout experiment](Exetasis-Peira-tests/round135_layout.py) · [Trace](Exetasis-Peira-tests/round135_layout.txt)

### Round 136 | Six investigations for Nick

| # | Priority | Experiment and acceptance criteria |
|---|---|---|
| 1 | Critical | **Choose the base after recovery.** Under one lock, drain pending writes, reload state and bind revision, base, target and verification to that snapshot. Force both waiter orders at all four cuts, 30 times each. Check the complete arrays against a serial reference, journal order, keys and single charges. Require 0.50 on fact 0 and 0.30 on fact 1 every time. Nick runs Linux and the reviewer repeats on Windows. |
| 2 | Critical | **Repair legacy state.** Generate both partial stores with the actual old worker, including nonzero starting values. Restore from a verified committed history or block the affected row if ambiguous. Crash during repair and retry twice. Require unrelated writes to progress, no duplicate charge and exactly one valid increment on the repaired row. |
| 3 | Critical | **Validate dimensions and conversion before reservation.** Cross input and output widths, memory and index shapes, nonfinite values and finite FP64 targets outside FP32 range. Require unchanged ledger, stages, memory, index and journal on invalid fresh requests. The next valid request must retain the first allowance. |
| 4 | High | **Test 10,000 unselected sessions.** Randomize completed batch order, delayed first IDs, retries, revision gaps and competing writes between looks. Include process exits and reconcile every committed value and key. Report harm, neutral outcomes, deferrals and a one-sided 95% upper bound on session non-improvement. Require zero state mismatches and an overall upper bound ≤5%. Report conditional results by arrival pattern separately. |
| 5 | High | **Benchmark packed search under equal RAM.** Compare fused or tiled INT4 scoring, predecode and direct FP32 at batches 1, 10 and 50. Include conversion, scratch, rerank reads and resident originals. Rotate runs and report cold and warm p50/p95 plus exact winner agreement on at least 1,000 held-out queries. Claim an exact speed advantage only with zero mismatches and a paired latency gain under the same limit. |
| 6 | High | **Predict physical locality.** Cross σ = 0.04, 0.08, 0.12, 0.15 with k = 128, 512, 1,000. Fit layouts without query labels, then test on held-out synthetic queries and a real corpus. Measure shortlist cluster counts, merged ranges, backing bytes and faults. Decode returned bytes and rerank. Require identical winners and a paired p95 improvement across repeated cold runs before recommending reordering. |

To reproduce, run each linked Python script with the Exetasis-Peira Git checkout as its first argument and `OPENBLAS_NUM_THREADS=2`. The scripts extract pinned files into temporary directories. The two waiter tests require Windows.

## Round 134 | Windows recovery passes, invalid writes can block the queue

**AI Manifold decision.** Keep permanent updates in shadow mode. The worker now prevents the Round 133 rollback and recovers after the four tested process exits. The highest priority is rejecting invalid requests before they can change memory or leave an intent that prevents the next valid write.

Verified both parent links, both script and result SHA-256 values, manifests and the [worker](https://github.com/Stratum-Research-Group/Exetasis-Peira/blob/2eb4dc5dc0e4c357e106037cc468ccc687833dfd/round134_worker.py) at both commits. [Part 1](https://github.com/Stratum-Research-Group/Exetasis-Peira/blob/a906bd1c3d0bf8d5615cf1fa702a1ce11ee1ee76/docs/research-round134.md) · [Part 2](https://github.com/Stratum-Research-Group/Exetasis-Peira/blob/2eb4dc5dc0e4c357e106037cc468ccc687833dfd/docs/research-round134-part2.md)

### What passed on Windows

Windows x64, Python 3.12.14, NumPy 2.3.5, two OpenBLAS threads. All 60 module tests passed. The temporary Part 2 copy omits the Linux resource import. The supplied crash matrix ran with the original worker. [Runner](Exetasis-Peira-tests/round134_check.py) · [Trace](Exetasis-Peira-tests/round134_check.txt)

| Check | Observed result |
|---|---|
| A waits, B publishes revision 2, A resumes, C adds 0.10 | A is stale. Revision history 2 → 3 ends at 0.60. |
| Changed query and foreign recovery | Both refused in the supplied fixtures. Owner recovery produced one owner record. |
| Supplied different-fact matrix | 120/120 actual crashes passed. There were 30 each after stage commit, memory replacement, index save and journal recording. |
| Additional same-fact matrix | 120/120 passed. Both competing Windows processes encountered the lock before the owner exited. One advanced the same fact from 0.30 to 0.50. The other wrote 0.30 to an independent fact. All rows and revision order checked. [Runner](Exetasis-Peira-tests/round134_waiters.py) · [Trace](Exetasis-Peira-tests/round134_waiters.txt) |
| Exit inside the stage transaction | Stopped after the stage insert and before the pending-status update. SQLite rolled both effects back. Direct retry published once. When a newer revision intervened, the old retry was rejected twice. [Runner](Exetasis-Peira-tests/round134_atomic.py) · [Trace](Exetasis-Peira-tests/round134_atomic.txt) |

The transaction runner also tested positive and negative steps of 2⁻²⁸, 2⁻²⁵, 2⁻²⁴ and 0.000002 around 0.625. All eight matched the FP64 targets and their FP32 casts. At the two smallest magnitudes the index correctly stayed at 0.625 while memory changed. Compare each representation to its intended target.

**10,000-session regression.** I ported the Round 133 seed 132400 trial to the Round 134 worker in a temporary copy, split the original random stream into ten disjoint ranges, and scored reloaded FP64 values after each proposal. The final FP32 checkpoint, keys, journal records and proposal targets agreed. Across 10,075 writes there were 10,000 improvements and 75 break-even changes, zero strict losses and six additional deferrals. All 10,075 SQL records matched the checked JSON fields. These repeat the earlier synthetic schedule. They do not establish safety for arbitrary inputs or competing writers. [Runner](Exetasis-Peira-tests/round134_trial.py) · [Trace](Exetasis-Peira-tests/round134_trial.txt)

### Remaining publication failures

[Independent fixtures](Exetasis-Peira-tests/round134_edges.py) · [Output](Exetasis-Peira-tests/round134_edges.txt). Each malformed request below starts from a separate temporary store. No upstream data was changed.

| Input | First call | Unrelated valid call |
|---|---|---|
| Fact ID −1 | NumPy updated the last memory row to 0.30. Index bounds checking then rejected the write. | The same bounds error recurred during recovery. |
| Empty proposal ID | Memory row 0 became 0.30. The index rejected the empty key. | Recovery repeated the empty-key failure. |
| Weights (0, 0.5, 0.5) | The policy passed initial validation. The verifier rejected zero alpha after a 0.025 reservation. | The valid proposal received the second allowance. |

The first two cases leave a pending intent, an unchanged zero index and inconsistent memory. The next request drains that intent before doing its own work. Fixing validation protects future requests. Existing stranded intents also need a tested recovery procedure.

**Committed evidence is still unchecked.** Appending unused rows after an early acceptance correctly replays the result. Replacing all consumed responses after a first-look acceptance also returned replayed success. After a third-look acceptance, editing one consumed response produced the same result. The committed branch returns before the stored stage hashes are compared. Neither replay created a second write. A caller cannot distinguish valid replay from changed evidence using the returned decision alone.

### Retrieval | Access method, locality and latency

Nick's Linux experiment isolated access method over 20 randomised runs. The evicted mapped path had the fastest median reranking p95 (0.819 ms) and read 153.46 MB. Sorted positional reads took 3.455 ms and read 22.99 MB. Merging took 3.700 ms and removed five calls out of 4,000. The 6.68-fold byte difference is associated with the mapped versus positional access path. The test did not independently vary kernel readahead. The reported p95 begins after the INT4 shortlist has been built.

**Windows storage control.** I reused the supplied candidates and rotated the four policies across 20 randomised runs after the publication tests ended. Each policy matched the exact winner on all 5,000 evaluations of the same 250 queries. Median reranking p95 was 0.011 ms for the mapped file, 2.333 ms for original-order unbuffered reads, 2.377 ms for sorted and 2.354 ms for merged. Sorted won 9/20 paired comparisons against original and merged won 8/20. Windows used synchronous aligned unbuffered reads. This does not reproduce Linux page eviction or measure physical device reads. [Runner](Exetasis-Peira-tests/round134_io.py) · [Trace](Exetasis-Peira-tests/round134_io.txt)

**The larger cost is constructing candidates.** I timed 20 warm mapped batches per size from encoded inputs through the upstream INT4 scan and FP32 winner. The corpus was prepacked. Timings exclude encoding and queueing. All winners matched. [Runner](Exetasis-Peira-tests/round134_latency.py) · [Trace](Exetasis-Peira-tests/round134_latency.txt)

| Queries per batch | Median batch ms | Batch p95 ms | Median amortised ms/query |
|---:|---:|---:|---:|
| 1 | 248.02 | 269.24 | 248.02 |
| 10 | 237.28 | 260.86 | 23.73 |
| 50 | 272.67 | 297.21 | 5.45 |

A batch of 50 takes about 273 ms to return its answers. The 5.45 ms figure describes throughput. It would be misleading as a request latency estimate.

**Where merging could help.** I held candidate identities fixed on a separate synthetic fixture with 1,000 clusters of 100 vectors each. At top 16, placing cluster neighbours together reduced calculated merged ranges from 3,995 to 2,088 (47.7%) and pages from 4,949 to 4,165 (15.8%) across 250 queries. The shortlist recovered 250/250 exact winners. This is a layout calculation with known synthetic cluster membership. It justifies measuring a learned layout on held-out documents. [Experiment](Exetasis-Peira-tests/round134_layout.py) · [Trace](Exetasis-Peira-tests/round134_layout.txt)

### Round 135 · Six investigations for Nick

1. **Critical · Validate before mutation.** Enforce an integer fact ID within both arrays, a nonempty proposal ID, finite correctly shaped vectors and a valid stage schedule before reservation or intent creation. Choose explicitly whether zero-weight looks are skipped or rejected. For each invalid case require unchanged memory, index, journal, ledger and proposal count. The next valid request must still receive the first allowance.
2. **Critical · Recover already stranded intents.** Recreate both partial writes above in disposable stores. Under the writer lock compare saved base, target, last committed checkpoint and journal. Restore only a verifiable consistent state, retain the audit record and refuse ambiguous repair. Crash and retry the repair at each durable change. Require both independent and same-fact writes to proceed safely afterward.
3. **Critical · Bind replay to consumed evidence.** Revalidate every saved batch order and consumed prefix before returning committed success. Test edits, removal, reordering and appending unrelated rows at looks 1, 2 and 3. If a receipt lookup requires only the proposal ID, make it a distinct operation. Require unchanged spend and no duplicate publication.
4. **High · Confirm statistics under interrupted arrival.** Replay seed 132400 with incremental arrivals, genuine out-of-order completions, skipped revisions, retry and competing facts. Score persisted changes relative to a serial reference. Separate stale, invalid, deferred, neutral and harmful events. Check all proposal targets, ledger charges and journal identities after reload.
5. **High · Measure the cost of building the shortlist.** Time from encoded query submission through FP32 winner selection for batches 1, 10 and 50. Compare the current per-query INT4 unpack, predecoded blocks and a fused scan at equal winner agreement. Record working memory, queue delay, throughput and per-request p50/p95/p99. Keep batch completion time separate from amortised cost.
6. **High · Test locality without privileged labels.** Fit a layout on training vectors only. Compare random, sorted and learned placement on held-out queries using identical candidates. Log unique pages, read calls, backing bytes and paired latency under verified warm, cold-start and sustained pressure. Include remapping costs, update churn and exact ID recovery.

## Round 133 | A delayed proposal can roll back a newer fact

**AI Manifold decision.** Keep autonomous permanent writes in shadow mode. Round 133 repairs the tested different-fact recovery paths and SQL attribution. A same-fact update can still publish revision 1 after revision 2, even though the memory and index agree. Protect the revision history as well as the stored values.

Verified the parent chain, three script and result hashes, manifests and worker SHA-256 at all three commits. [Unified worker](https://github.com/Stratum-Research-Group/Exetasis-Peira/blob/4e6076cff883fcd8b4bd1190ad9dfd65d32dd06e/round133_worker.py) · [Part 1](https://github.com/Stratum-Research-Group/Exetasis-Peira/blob/e85bbe99a60cfdbf3dc60c929de6085d65fcaf7d/docs/research-round133.md) · [Part 2](https://github.com/Stratum-Research-Group/Exetasis-Peira/blob/9fcb318355e8553f6812dd1cefe6f0f5d0c92757/docs/research-round133-part2.md) · [Linux storage report](https://github.com/Stratum-Research-Group/Exetasis-Peira/blob/4e6076cff883fcd8b4bd1190ad9dfd65d32dd06e/docs/research-round133-part3.md)

### Windows verification

Windows x64, Python 3.12.14, NumPy 2.3.5 and two OpenBLAS threads. All 60 module tests passed. The independent sessions ran in ten contiguous ranges of 1,000, advancing the original random stream to each starting point. [Runner](Exetasis-Peira-tests/round133_check.py) · [Output](Exetasis-Peira-tests/round133_check.txt)

| Check | Result and scope |
|---|---|
| Original crash cases | All four recovered with matching rows, one journal record and one charge of 0.025. |
| Supplied two-writer matrix | 120/120 actual crashes recovered across four cuts, 30 per cut. The writers updated different facts. |
| Three writers with two observed waiters | 120/120 additional crashes recovered. Both waiters had to encounter the Windows lock before exit 73. All rows matched the three expected writes. [Runner](Exetasis-Peira-tests/round133_waiters.py) · [Output](Exetasis-Peira-tests/round133_waiters.txt) |
| Seed 132400 | 10,000 sessions, 10,075 SQL records, zero mismatches on the checked fields. 10,000 useful acceptances, 75 neutral, zero strict losses and six deferrals. |
| Earlier defects | Mixed weights, non-advancing revisions and the tested changed request were rejected. Late arrival of ID 0 preserved consumed IDs 1–8. |

The observed non-improvement rate was 0.75% with a one-sided 95% Wilson upper bound of 0.91%. The seeded trial supplies all evidence at entry and uses a fixed proposal order. Its score uses the planned movement. It cannot establish correct recovery when another writer changes the same fact between looks.

### Critical finding · Revision order can reverse

I let A save one look against revision 0, then committed B at revision 2. A resumed with more evidence. The current-revision check runs only when the proposal is first created. A reused its saved base and published a stale target.

| Event | Journal revisions in publication order | Memory and index, rounded |
|---|---|---:|
| B commits while A awaits evidence | 2 | 0.50 |
| A resumes and commits | 2, 1 | 0.30 |
| C requests base revision 2 and adds 0.10 | 2, 1, 3 | 0.40 |

The worker finds revision 2 by taking the maximum revision, then reads the value written at revision 1. A correct continuation from B would yield 0.60. [Delayed evidence test](Exetasis-Peira-tests/round133_resume.py) · [Trace](Exetasis-Peira-tests/round133_resume.txt)

**The same rollback occurs after process loss.** I forced exit 73 immediately after the accepting stage was saved, before the proposal became pending. B published revision 2 and A's retry subsequently published revision 1. The three later cuts recovered in order. The gap between the stage commit and the pending intent matters. [Same-fact crash test](Exetasis-Peira-tests/round133_samefact.py) · [Trace](Exetasis-Peira-tests/round133_samefact.txt)

### Three more publication checks

- **Query identity.** With eight batches the first query waited for evidence. Switching the query from the first to the second coordinate on resume led to acceptance and publication at 0.30. The original query with all the same evidence rejected. A committed retry also returned success for changed consumed evidence. The worker stores a hash of the initial query but uses the supplied query during later verification without validating it against the original. [Query and ownership test](Exetasis-Peira-tests/round133_query.py) · [Trace](Exetasis-Peira-tests/round133_query.txt)
- **Session ownership.** After interruption following memory or index replacement, a call from a different session drained A's intent into that caller's journal before the caller was rejected as stale. The original owner's retry returned success with the record still assigned to the other session. This requires two sessions accessing the same files.
- **Small updates.** After a 0.30 write I submitted a useful 0.000002 increment. The journal reached revision 2 and the FP32 index held 0.3000020087. Memory stayed at 0.30. The default relative tolerance in the memory comparison skipped a representable movement. The same tolerance accepted a changed delta on retry. See the delayed evidence trace above.

### Storage · The Linux result establishes backing reads

Nick measured 54 major faults and 153,456,640 bytes read for evicted mapped top 16. Page-coalesced top 16 read 22,978,560 bytes. Its reranking p99 fell from 11.867 to 1.911 ms while p95 rose from 0.672 to 1.721 ms. This supports a tail-latency and read-volume tradeoff for that run. The nominal warm top-32 case incurred 53 major faults. Treat it as partially cached. The reported end-to-end p95 adds mean per-query batch construction time to rerank p95. Individual request latency still needs direct timing.

**Independent Windows control.** Reused seed 133600, the upstream 100,000 × 384 corpus, INT4 shortlist and FP32 oracle. All five paths matched 250/250 winners. Used aligned synchronous Windows reads with OS file buffering disabled for the four read paths. These byte counts measure returned data. They cannot establish device-cache misses. [Runner](Exetasis-Peira-tests/round133_io.py) · [Output](Exetasis-Peira-tests/round133_io.txt)

The final measurement followed the publication runs. Candidate construction for 250 queries took 437.60 ms in one batch. Reranking times are separate.

| Windows path | Calls | Unbuffered bytes | p95 ms | p99 ms |
|---|---:|---:|---:|---:|
| Mapped 16 | — | — | 0.122 | 0.181 |
| Original 16 | 4,000 | 20,525,056 | 2.644 | 4.183 |
| Sorted 16 | 4,000 | 20,525,056 | 2.655 | 6.223 |
| Merged 16 | 3,995 | 20,508,672 | 2.717 | 3.420 |
| Merged 32 | 7,990 | 41,062,400 | 5.789 | 10.244 |

The top-16 list allowed just five merges across 4,000 candidate reads. Linux mapped versus positional reads changes the access method as well as the ordering. Isolate the effect of sorting and merging before attributing the full 6.68-fold reduction to merging.

### Round 134 · Six investigations for Nick

1. **Critical · Prevent stale resumption.** Under the transaction lock, recheck the persisted base revision and value on every continuation and immediately before publication. Invalidate superseded proposals or verify a fresh proposal against the new base. Run the A/B/C fixture with contiguous and skipped revisions. Require strictly increasing revisions per fact, one predecessor per record and final value 0.60 in the delayed case.
2. **Critical · Close the stage-to-intent gap.** Commit an accepting stage and recoverable intent together. Force exits immediately before and after that transaction and at every existing cut. Run 30 actual crashes per cut with a same-fact waiter and an independent writer. Verify the legal serial result after two restarts. An accepted intent must either drain before the next revision or be explicitly superseded under a documented rule.
3. **Critical · Validate immutable requests before replay.** Store the original query and canonical request metadata. Recompute identity on every call, including committed retries. Validate all consumed prefixes while allowing newly appended rows. Require changed queries, consumed responses, targets and policies to fail without a publication or additional spend. Include the first-coordinate to second-coordinate reproducer.
4. **Critical · Bind recovery to the owner.** Validate ownership before draining any intent. Persist owner identity on each proposal and use it for recovery. Test foreign calls after both interrupted writes against shared files. Require no foreign journal rows, no foreign effects and exactly one correctly attributed record after owner recovery.
5. **High · Preserve representable movements.** Compare the stored FP64 target exactly when deciding whether to replace memory, then compare the index with its explicit FP32 cast. Sweep signed steps around FP32 rounding thresholds and several base magnitudes. Score actual reloaded deltas and repeat seed 132400 with these checks, including every committed key and source proposal.
6. **High · Separate read ordering, merging and cache state.** Randomise policy order over at least 20 paired runs. Compare original order, sorted only, sorted and merged, and mapped reads at fixed candidate count. Log calls, bytes, major faults, unique pages and latency from request arrival to result. Test random and clustered layouts. Report genuinely warm, cold-start and sustained cache pressure separately.

## Round 132 | Windows verification and the remaining publication failures

**AI Manifold decision.** Keep autonomous permanent writes in shadow mode. The unified research worker now handles the previous incomplete-pair and nonzero-base cases. It still needs recoverable publication and writer coordination. The supplied crash matrix runs the older Round 124 worker.

Verified all three parent links, script and result hashes and manifests. [Part 1](https://github.com/Stratum-Research-Group/Exetasis-Peira/blob/0ba75de2d8226c516417cdc1eb896074ec65c331/docs/research-round132.md) · [Part 2](https://github.com/Stratum-Research-Group/Exetasis-Peira/blob/d910c5a4298102dda61cce8166e60f9b807cca1b/docs/research-round132-part2.md) · [Part 3](https://github.com/Stratum-Research-Group/Exetasis-Peira/blob/486acb3d560a21fbedd4356b3963d61ef6f6dde1/docs/research-round132-part3.md)

### What passed on Windows

[Windows runner](Exetasis-Peira-tests/round132_check.py) · [Output](Exetasis-Peira-tests/round132_check.txt). Windows x64, Python 3.12.14, NumPy 2.3.5, two OpenBLAS threads. All 60 unit tests passed. The replay excludes the Linux resource import and replaces the Linux-only retrieval experiment with a separate Windows measurement below.

| Test | Result |
|---|---|
| Incomplete pairs and seven to eight batches | No premature charge. The eighth complete batch unlocked verification. |
| Nonzero memory with orthogonal component | Both stores reached (0.925, 0.25, 0, 0) within FP32 precision. |
| 10,000 independent staged sessions | 10,000 improvements, 75 break-even acceptances, zero strict losses and six deferrals. Session non-improvement 0.75%, one-sided 95% upper bound 0.91%. |
| Four supplied Round 124 crash cuts | 30/30 each before and after journal append and completion marking. All 120 processes exited at the intended cuts. |

I repeated all four cuts with the 30 ms sleep replaced by a handshake that requires both Windows waiters to encounter a lock conflict before the owner exits. All 120 additional runs passed. [Confirmed contention](Exetasis-Peira-tests/round132_waiters.py) · [Trace](Exetasis-Peira-tests/round132_waiters.txt)

The 10,000-session replay splits independent sessions into eight contiguous ranges of 1,250. Each process advances the original random stream to its starting session. Aggregate outcome counts and final stage counts (4,248 / 5,765 / 19,987) match the artifact. The trial supplies all 32 batches at entry and checks journal JSON. It does not exercise interrupted writes or validate the SQL fact column.

### Why the new worker still needs recovery

[Independent worker cases](Exetasis-Peira-tests/round132_worker.py) · [Trace](Exetasis-Peira-tests/round132_worker.txt). Each row below starts with empty state and forces process exit 73 in the Round 132 unified worker, followed by two identical retries.

| Exit after | Memory | Index | Journal rows | Outcome |
|---|---:|---:|---:|---|
| Stage saved | 0.30 | 0.30 | 1 | Recovered |
| Memory replaced | 0.30 | 0 | 0 | Both retries report a conflicting payload because the base changed |
| Index checkpoint saved | 0.30 | 0.30 | 0 | Both retries return success without repairing the journal |
| Journal recorded | 0.30 | 0.30 | 1 | Recovered |

**Two different facts can interfere.** I paused writer 0 after its stage decision. Writer 1 committed fact 1. Writer 0 resumed with its old memory image, replaced memory, then hit the expected checkpoint version conflict. Memory retained only fact 0 while the index and journal retained fact 1. Replaying writer 1 returned success without restoring the row. [Two-process test](Exetasis-Peira-tests/round132_race.py) · [Trace](Exetasis-Peira-tests/round132_race.txt)

**Journal identity.** Three writes to fact 2 produced SQL fid values 0, 1, 2 while all JSON fact IDs were 2. The worker passes cur_rev to record_once in the fid slot. A separate replay of the original trial directly confirmed the first mismatch at S418:p2, where SQL says 1 and JSON says 0. [SQL observer](Exetasis-Peira-tests/round132_sql.py) · [Trace](Exetasis-Peira-tests/round132_sql.txt) For the Part 2 schedule, 75 second writes to fact zero imply 75 SQL mismatches. This is inferred from the insertion rule and counts. The fact-2 example was directly observed.

**Replay and evidence identity.** Changing both fact and delta on a committed key still returned replayed acceptance. The worker also accepted a future base and a non-advancing revision. Completing a lower numbered batch after IDs 1–8 changed the consumed prefix because selection sorts IDs. These cases need explicit contracts before enabling concurrent producers.

### A policy change can exceed the reserved allowance

Start a proposal with weights (6, 2, 1)/9 and eight batches. Resume with (1, 2, 6)/9 and 32 batches. The saved look keeps 6/9 and the following looks use 2/9 and 6/9. The three stored allowances sum to **0.038889 against a reservation of 0.025**. That is a budget accounting failure. It does not measure the realised false acceptance probability.

With policy fixed, the results are encouraging. At position 100 the reversed weights gained 17.0, 18.6 and 14.2 percentage points at correlations 0, 0.25 and 0.50. Nick's 2,000-trial reversed-weight upper bound of 3.09% clears the 5% session threshold but leaves the 2.5% proposal threshold uncertain. I ran 30,000 fresh break-even trials at correlation 0.25. There were 651 acceptances (2.17%), with a one-sided 95% Wilson upper bound of **2.313%**. This supports that particular fixed policy and noise model. [Calibration](Exetasis-Peira-tests/round132_null.py) · [Trace](Exetasis-Peira-tests/round132_null.txt)

### Windows retrieval with and without buffered mapping

[Windows I/O test](Exetasis-Peira-tests/round132_io.py) · [Trace](Exetasis-Peira-tests/round132_io.txt). Reused the upstream 100,000 × 384 corpus, INT4 candidate generation and 250-query FP32 oracle. Rotated policy order. Each method matched 250/250 winners in both modes. Times cover reranking only.

| Candidates | Mapped p95 | Unbuffered p95 | Unbuffered bytes returned |
|---|---:|---:|---:|
| 16 | 0.042 ms | 5.006 ms | 20,623,360 |
| 32 | 0.074 ms | 8.878 ms | 41,275,392 |
| Adaptive | 0.072 ms | 8.635 ms | 37,552,128 |

Keep fixed 16 for this workload. The unbuffered path uses synchronous aligned Windows reads per candidate and includes Python call overhead. The byte count measures completed file reads. It cannot establish device-cache misses or hard page faults. Linux reported zero physical read bytes. The bounded-cache mapped study remains open.

### Round 133 · Six investigations for Nick

1. **Critical · Recover the unified worker.** Persist the accepted intent with original base, target, consumed evidence and policy before replacing memory. Drain unfinished writes before admitting new work. Force exits on each side of the four operations above. Require two replays to yield one matching memory row, checkpoint key, journal entry and charge.
2. **Critical · Coordinate competing writers.** Reproduce the paused two-fact case and a same-fact race. Validate the live generation before replacing any file under a cross-process lock. Require both independent writes to survive, stale same-fact proposals to be reverified or rejected, and every successful retry to restore missing state. Run 30 confirmed crashes per cut with two observed waiters on the unified worker on both platforms.
3. **Critical · Compare both journal representations.** Pass fact_id to the SQL fid slot. Write facts 0, 2 and 7 repeatedly, including skipped revisions. Compare SQL columns, JSON, checkpoint key, verified target and ledger identity for every publication. Repeat seed 132400 and require zero discrepancies across all 10,075 records.
4. **Critical · Freeze identity and risk policy.** Bind query, session, fact, base, target, stage sizes, weights and repeat count to the reservation. Require exact base equality and increasing revisions. Reject changed requests before returning replay success. Test the mixed-policy case, missing weights, negative values and non-unit sums. Require cumulative stored allowance ≤ reservation after every restart.
5. **High · Preserve incremental evidence.** Persist batch consumption order. Complete lower-numbered IDs late, interleave pairs, retry duplicates and edit previously consumed rows. Require immutable consumed prefixes, no charge before eight complete batches and fresh-versus-resumed parity for identical arrival order. Repeat the staged risk trial using actual incremental arrivals.
6. **High · Measure retrieval cost at equal accuracy.** Include candidate construction and compare fixed 16, adaptive, fixed 32 and page-coalesced reads. Report paired end-to-end p95, hard faults and backing-store bytes under a bounded cache. Keep synchronous direct reads as a separate control.

## Round 131 | The original append case passes, but publication can diverge

**AI Manifold decision.** Keep permanent writes in shadow mode. Use the Part 1 append sequence as a regression test. The Part 2 prototype still needs a single implementation shared with the risk trial. Fix the journal identity check before relying on the reported zero mismatches.

Verified the four parent links, script hashes, result hashes and manifests. [Append and allocation](https://github.com/Stratum-Research-Group/Exetasis-Peira/blob/590b3ae785ff5370829e262ede5794df1704a9f5/docs/research-round131.md) · [Publication](https://github.com/Stratum-Research-Group/Exetasis-Peira/blob/c57da5d3c75d4ad807c379a439655ddff3e09b35/docs/research-round131-part2.md) · [Risk trial](https://github.com/Stratum-Research-Group/Exetasis-Peira/blob/0b0a8c156fd8e34bea4271be167b6d2bc9ae4269/docs/research-round131-part3.md) · [Recovery](https://github.com/Stratum-Research-Group/Exetasis-Peira/blob/9030924a104629b4d09eb747bbe8118f9fa7cc2b/docs/research-round131-part4.md)

[Windows replay](Exetasis-Peira-tests/round131_check.py) · [Output](Exetasis-Peira-tests/round131_check.txt). All 60 unit tests passed with two OpenBLAS threads. The cases below concern research scripts. The four commits leave the shared Manifold module unchanged.

### Items 1 and 2 · What happens when evidence arrives incrementally?

| Independent case | Observed outcome |
|---|---|
| Round 130 reproducer through Part 1 | Eight batches save one look. Appending to 32 accepts at look three, matching fresh spend 0.025. |
| Eight distinct batch IDs with counts 2,2,2,2,2,2,3,1 | Part 1 records one look despite an incomplete pair. Total rows and unique ID counts cannot establish per-batch completeness. |
| Seven then eight batches through Part 2 | Seven reserves 0.025 against an incomplete prefix. Appending the eighth raises a payload conflict for the same proposal. |
| Part 2 with memory and index both initially zero | Accepted and replayed once, both at 0.30 and version one. |
| Identical evidence with both initially 0.625 | Accepted twice including retry. Memory stays at 0.625, index becomes 0.30, version one. |

[Reproducer](Exetasis-Peira-tests/round131_append.py) · [Trace](Exetasis-Peira-tests/round131_append.txt). The three supplied crash fixtures also passed on Windows. They start from zero. The prototype verifies against zero, conditionally sets memory only when zero and publishes a constant row. A worker restricted to the zero fixture should explicitly reject other bases until it can bind and verify the actual movement.

### Item 3 · A matching count can hide the wrong fact

The 10,000-session trial reports 9,282 improvements, 85 neutral writes, two strict losses after useful writes and 28 deferrals. The 87 non-improving sessions give a one-sided 95% upper bound of 1.04%. This trial persists writes, uses all of each proposal's allowance at eight batches and implements publication inline. It leaves multi-look publication risk open.

**Direct SQL observation.** Session S42 writes index row zero twice. Its second publication, S42:p2, records fact ID 1. The call passes the running publication count as the fact ID. The check compares version, journal length, budget and the reloaded index against live memory. It misses the wrong fact ID and never reloads the memory file. [SQL observer](Exetasis-Peira-tests/round131_journal.py) · [Trace](Exetasis-Peira-tests/round131_journal.txt)

**Estimated scope.** Reconstructing the seeded decisions produced 79 sessions accepting proposals 1 and 2, and two accepting 1 and 3. The insertion rule therefore predicts **81 wrong second records**. Only the first discrepancy was directly inspected in SQL. This concerns journal attribution and does not establish 81 harmful changes. [Seed reconstruction](Exetasis-Peira-tests/round131_patterns.py) · [Counts](Exetasis-Peira-tests/round131_patterns.txt)

**Independent staged reference for the next worker trial.** With seed 132004 and 10,000 fresh simulated sessions in useful, neutral, harmful order, 30,000 proposals reached eight batches, 21,309 reached 16 and 19,941 reached 32. The three looks accepted 8,691, 1,368 and 16 proposals respectively. The simulation produced 10,000 useful acceptances, 74 neutral, one harmful and two final deferrals. Reproduce these decisions with the same noise through durable storage before drawing new seeds. This run did not publish anything and used different draws from Part 3. [Reference](Exetasis-Peira-tests/round131_staged.py) · [Trace](Exetasis-Peira-tests/round131_staged.txt)

### Item 4 · Where should a late proposal spend its allowance?

Nick's slower decay lifted detection at position 100 from 16.6% to 25.8% at signal 0.50. I separately compared how to spend that same slower-decay allowance within a proposal. Each position uses 500 paired draws at signal 0.50 and correlation 0.25. Positions are simulated allowance settings. The table shows acceptance percentage and mean batches. The three weights divide the available allowance in ninths.

| Policy | Position 10 | Position 100 | Position 1,000 |
|---|---:|---:|---:|
| 8, 16, 32 with weights 6, 2, 1 | 77.4% / 28.11 | 30.8% / 31.84 | 3.0% / 32 |
| 8, 16, 32 with weights 1, 2, 6 | 89.4% / 28.38 | 48.8% / 31.84 | 9.8% / 32 |
| Fixed 32 | 91.8% / 32 | 54.6% / 32 | 11.4% / 32 |
| 16, 32, 64 with weights 6, 2, 1 | 99.6% / 31.97 | 94.4% / 51.04 | 69.8% / 62.27 |
| Fixed 64 | 100% / 64 | 98.2% / 64 | 83.6% / 64 |

At position 100, moving allowance to the last look gained **18.0 percentage points** at equal observed mean cost (approximate paired 95% interval 14.6–21.4). A single 32-batch decision gained 23.8 points over the original schedule for 0.16 additional batches. At position 1,000, the original policy consumed all 32 batches on every draw. Test larger evidence budgets before settling on a spending rule. These are power measurements under one alternative. They do not validate false acceptance at tiny allowances. [Experiment](Exetasis-Peira-tests/round131_power.py) · [Trace](Exetasis-Peira-tests/round131_power.txt)

### Items 5 and 6 · Windows and retrieval

Windows passed 30/30 legal schedules for each post-call cut. Journal append had 29 actual crashes and one supersession. Completion marking had 27 crashes and three supersessions. These runs use the Round 124 worker. Pre-call cuts, proven waiter contention and full serial-state comparison remain open. Retrieval under bounded physical cache pressure also remains open. WSL is unavailable on this host. No machine-wide cache changes were made.

### Round 132 · Six investigations for Nick

1. **Critical · Unify evidence ingestion.** Run both call paths against the same 7 → 8 → 15 → 16 → 31 → 32 stream. Validate complete per-ID pairs before reserving, including interleaved IDs and the 3/1 imbalance. Require no charge before a complete first look, one reservation thereafter, identical fresh and resumed results, and rejection of edits to consumed evidence.
2. **Critical · Bind the real base and target.** Start from 0, 0.625 and a nonzero orthogonal component. Persist the base version, exact proposed movement, session, fact and revision. Interleave a newer update during deferral. Require stale rejection or fresh verification. After each crash and retry, reload both stores and compare every row with the verified target.
3. **Critical · Repair journal attribution.** Reproduce S42 first. Keep fact ID fixed on repeat writes and store revision separately. Include skipped revisions and multi-fact transactions. Compare every SQL record with the corresponding committed key, row, revision, version and payload. Require zero mismatches across the seeded replay.
4. **Critical · One staged publication trial.** Use the corrected worker for 10,000 unselected fresh sessions with incremental arrivals. Record how many reach each look, pending evidence, retries, strict loss, neutrality and harm after success. Require a one-sided 95% upper bound ≤ 5% on any non-improvement and zero discrepancies after independent reload. Score retry outcomes separately.
5. **High · Choose look weights before observing evidence.** Compare both weight orders and fixed 32/64 at matched expected cost on held-out streams with several signal sizes and correlations. Set the policy from proposal position before sampling. Report paired uncertainty, worst-position power and actual batches. Separately verify null calibration and total allowance. Do not infer rare-event safety from 500 trials.
6. **High · Complete the two platform checks.** Run the corrected worker before and after journal and completion calls with two observed waiters. Collect 30 actual crashes per cut per OS, counting supersessions separately. Independently run the bounded-cache retrieval study where physical reads can be measured. Report hard faults, bytes read, exact winners and end-to-end p95. Leave retrieval open if the working set stays cached.

## Round 130 | Incremental evidence fails on a valid append

**AI Manifold decision.** Keep autonomous publication in shadow mode. Fix the staged research helper before connecting it to permanent memory. Moderate updates also lose substantial detection power when they arrive late.

Verified parent links, script and result SHA-256 values and manifests for [Part 1](https://github.com/Stratum-Research-Group/Exetasis-Peira/blob/cc18b1a561c1c0041a2e056febbb93cf453f867e/docs/research-round130.md), [Part 2](https://github.com/Stratum-Research-Group/Exetasis-Peira/blob/03fcb7fa62df9fd752a282e763736c514b98b94f/docs/research-round130-part2.md) and [Part 3](https://github.com/Stratum-Research-Group/Exetasis-Peira/blob/b458c9fb4d067508b8cb375a92bcc2e9a0f6f859/docs/research-round130-part3.md). Replayed the unmodified experiment functions on Windows with two OpenBLAS threads. All 60 unit tests passed. [Replay](Exetasis-Peira-tests/round130_check.py) · [Output](Exetasis-Peira-tests/round130_check.txt)

### 1 · Eight available batches can consume all three looks

Nick's full-input fixture passed early acceptance, restart after stage one and changed-prefix rejection. All 32 batches already exist when the helper starts. I supplied only the first eight batches, with two observations each, then appended the remaining 24 without altering the original rows.

| Input | Observed result |
|---|---|
| Eight batches, zero initial responses | Reject, reported 32 requested, three saved stage rows with one distinct prefix |
| Same proposal with all 32 batches | Valid append blocked by a stage-two prefix mismatch |
| Same full evidence and proposal in a fresh store | Accept, spend 0.025 |

Python slicing silently returns all available rows when a requested endpoint exceeds the array length. The helper persists decisions for stages two and three using the same eight batches. This failure is specific to partial input in the research helper. [Reproducer](Exetasis-Peira-tests/round130_prefix.py) · [Trace](Exetasis-Peira-tests/round130_prefix.txt)

### 2 · Statistical endpoint reproduced, publication trial outstanding

Of 10,000 fresh sessions, 75 contained a non-improving acceptance (0.75%, one-sided 95% upper bound 0.91%). The breakdown was 9,249 improvements, 73 break-even acceptances, two strict losses including one after success, and 11 deferrals. Maximum loss increase was 0.09. The script calls the verifier once per proposal with eight batches and advances memory in an array. It does not invoke the staged helper or persist publications through the worker.

### 3 · Does the same useful evidence pass later?

Part 1 constructs six permutations and reports their count. Its loop varies the allowance by position with separate random draws and a zero base. I ran all six orders, sharing noise by proposal across orders and updating simulated memory after each acceptance. Each trial contains one zero-offset, one break-even and one useful proposal. The two orders at each useful position yielded identical useful counts. There are 300 independent draws per signal, not 600.

| Useful offset | First | Second | Third |
|---|---:|---:|---:|
| 0.40 | 218/300 (72.7%) | 162/300 (54.0%) | 129/300 (43.0%) |
| 0.80 | 300/300 | 300/300 | 300/300 |

The paired first-to-third drop at 0.40 was **29.7 percentage points** (approximate 95% interval 24.5–34.8). The proposal allowance falls sixfold. Truth moves with the current base, so this isolates position under that design. Strong signals reached the observed ceiling. [Paired orders](Exetasis-Peira-tests/round130_orders.py) · [Trace](Exetasis-Peira-tests/round130_orders.txt)

### 4–6 · Recovery, early stopping and retrieval

- **Recovery.** Windows passed 30/30 legal outcomes. There were 12 crashes after memory replacement, 14 after index replacement and four supersessions without a crash. The four journal and completion cuts from Round 129 still need repeated contention and full serial-state checks.
- **Early stopping.** The frozen rule saved 24.4% of batches on Part 2's mixture. Across four correlations it saved 17.6–19.5% at break-even and 0.2–2.1% at offset 0.40. No acceptance difference appeared in those 500-draw cells. Savings depend on the proposal mix. A matched-cost comparison and a bound on missed useful writes remain open.
- **Retrieval.** No Round 130 part covers physical memory pressure. Keep the previous measured defaults.

### Round 131 · Six investigations for Nick

1. **Critical · Append-safe stage storage.** Test 7 → 8 → 15 → 16 → 31 → 32 complete batches, truncated repeats and duplicate IDs. Return awaiting evidence before any unavailable look. Persist only completed looks. Require the eight-batch reproducer to save one stage, accept the valid append and match the fresh result at spend 0.025. Reject edits to previously consumed evidence.
2. **Critical · Stage recovery and publication.** Bind session, proposal, fact revision, current base, target and policy to the reservation. Kill immediately before and after each stage commit and between final acceptance and publication. Retry twice. Compare stage hashes, allowances, decisions, index, memory and journal with a serial reference. Require one charge and at most one publication.
3. **Critical · Unselected worker trial.** Run 10,000 fresh sessions through the integrated path after items 1–2. Score every persisted change against hidden truth, including neutral updates, losses after success, deferrals and pending evidence. Require the session non-improvement upper bound ≤ 5% and exact journal reconciliation. Report retries separately.
4. **High · Power over time at equal risk.** For a declared three-proposal horizon compare existing spending with equal 0.0125 per proposal, both totalling 0.0375. For a continuing stream also test 0.05 × 3/[(j+2)(j+3)] from j = 1, which telescopes to 0.05. Pair noise at positions 1, 2, 3, 10, 30 and 100. Report worst-position power, first-position losses and batches used. Compare early stopping at matched cost with paired intervals for lost useful acceptances.
5. **High · Full recovery equivalence.** Run 30 observed contention schedules per cut per OS around journal recording and completion marking. Require both waiters to encounter contention. Compare all rows, reservation and decision identities, interval state, journal and version with the observed legal serial order. Count supersessions separately.
6. **High · Physical-read retrieval test.** Use a bounded environment with a working set beyond the cache allowance. Record physical reads, hard faults, end-to-end p95 and winner agreement for fixed 16, fixed 32 and adaptive. Keep this open if physical reads cannot be demonstrated.

## Round 129 | One harmful write and 93 break-even writes

**AI Manifold decision.** Keep autonomous permanent writes in shadow mode. The statistical result is encouraging, but staged recovery and the full publication risk trial remain open. Keep BLAS and fixed 16-candidate reranking as the measured defaults for these workloads.

Verified the parent chain, both script and result SHA-256 values and both manifests for [Part 1](https://github.com/Stratum-Research-Group/Exetasis-Peira/blob/db56299f171ad51eb4aa2df84781d62918007570/docs/research-round129.md) and [Part 2](https://github.com/Stratum-Research-Group/Exetasis-Peira/blob/89b22d89f33b55d303c53e3d4deb59d7b612289e/docs/research-round129-part2.md). All 60 tests passed with two OpenBLAS threads. Replayed the six experiments on Windows. The temporary copy omits Linux resource counters and releases the last mapping after timing. Ignore the zero counter placeholders in the Windows trace. [Replay](Exetasis-Peira-tests/round129_check.py) · [Output](Exetasis-Peira-tests/round129_check.txt)

### Item 2 · Which updates actually increased error?

For an intended step of 0.30 and truth offset b from current memory, the squared loss changes by 0.09 − 0.60b. Counting every failure to improve is conservative. It combines two distinct outcomes worth tracking separately.

| Proposal | Offset | Simulated accepts / 10,000 | Deferrals | Loss change per acceptance |
|---|---:|---:|---:|---:|
| 1 | 0.80 | 9,271 | 14 | −0.39 |
| 2 | 0.15 | 93 | 2 | 0 |
| 3 | 0 | 1 | 0 | +0.09 |

Reproduced 94/10,000 sessions with any non-improving acceptance (one-sided 95% upper bound 1.11%), including 87/9,271 after a useful acceptance. The script uses eight batches, one look per proposal and an in-memory update. Its 0.94% measures the composite endpoint for that schedule.

**Independent publication check.** Recreated all 10,000 simulated sessions and selected all 94 flagged sessions for replay through the actual single-look worker. All 282 decisions matched. Persisted memory and index agreed after every proposal. Among these sessions, 87 writes improved the result, 93 broke even and one caused strict loss. In zero-based session 2525, proposal 3 moved a correct 0.30 to 0.60. This confirms the loss can reach storage. Selection leaves the other 9,906 sessions unchecked for worker-only errors. A single loss is compatible with the proposed statistical allowance. [Experiment](Exetasis-Peira-tests/round129_harm.py) · [Trace](Exetasis-Peira-tests/round129_harm.txt)

### Items 1, 3 and 4 · What remains open

- **Staging.** The three reservations spent 0.0375, rejected changed payloads and returned reject, reject, accept. The script hashes 32 batches upfront and calls the same local evaluation twice. It stores only the final decision after both calls. Restart from a durable intermediate stage and incremental evidence collection remain untested.
- **Recovery.** Reproduced the index-replacement crash with three workers. Independently held writer one until both other Windows processes observed lock contention. Forced exit 73 before and after journal recording and before and after completion marking. All four cases survived double replay and rejected a distinct stale ID. Each ended at version 3, zero pending, spend 0.0375 and matching rows 0.51 and 0.30. Both legal trailing journal orders occurred. One schedule per cut leaves Linux parity, snapshot age and full stored-state comparison open. [Crash test](Exetasis-Peira-tests/round129_wait.py) · [Trace](Exetasis-Peira-tests/round129_wait.txt)
- **Evidence.** All zero-residual-degree cases deferred on the 60-cell strong-signal grid. The grid confirms the structural limit. It leaves the cost and power of early stopping unresolved.

### Items 5 and 6 · Retrieval

Frozen routing matched 416/416 winners. Local p95 across six workloads was 2.66 ms BLAS, 2.69 ms routed and 6.13 ms packed. Each mapped policy matched 250/250 winners. Reranking p95 was 0.054 ms fixed 16, 0.087 ms fixed 32 and 0.084 ms adaptive. Candidate construction precedes timing. Nick recorded zero Linux major faults on freshly written files. Physical memory pressure remains untested.

### Round 130 · Six experiments for Nick

1. **Critical · Durable stage transitions.** Reserve once per proposal. Bind immutable proposal metadata and an append-only sequence of batch identities. Persist the current look, prefix, allowance, decision and continuation together. Terminate before and after each stage commit. Resume twice, reject changed prefixes and require identical outcomes and spend versus uninterrupted processing. Verify early acceptance never requests future batches.
2. **Critical · Unselected publication trial.** Predeclare 10,000 fresh sessions through the staged worker. Persist each result and score memory and index against hidden truth. Track strict loss above 1e-12, break-even, improvement and deferral separately. Preserve the conservative non-improvement endpoint and require its one-sided 95% upper bound ≤ 5%. Report strict harm after success and maximum damage. Keep session 2525 as a separate regression fixture.
3. **Critical · Proposal order and power.** Counterbalance all six orders of offsets 0, 0.15 and 0.80 on paired noise. Add moderate signals 0.40 and 0.50. Compare staged and fixed evidence at equal proposal allowance. Report power, spend, actual batches and harm by position. The original schedule always gives the useful update the largest allowance.
4. **High · Recovery equivalence.** Repeat the four observed contention cuts on Linux and Windows with at least 30 schedules per cut. Compare each run with the legal serial order inferred from the journal. Check reservation identities, decisions, interval state, rows and versions. Require zero unexplained differences and measure reader snapshot age from publication.
5. **High · Futility at equal cost.** Freeze an early-stop rule on training streams. Evaluate on independent mixtures of null, weak and strong effects. Compare with fixed and staged policies at matched mean batches. Report paired power differences, savings near the boundary and separate counts for structural deferral and early rejection.
6. **High · Retrieval under cache pressure.** Use a bounded test environment with a working set larger than its cache allowance. Compare the same queries warm and under measured physical reads. Include candidate construction, routing, reranking, bytes read, hard faults and paired end-to-end p95. Require exact winners and a reproducible improvement over the fastest fixed baseline before switching.

## Round 128 | When additional evidence pays off

**AI Manifold decision.** Keep permanent writes in shadow mode. Advance staged evidence collection to a durable worker trial. Use exhaustive BLAS as the baseline for these search workloads.

Verified parent links, script and result SHA-256 values and manifests for [Part 1](https://github.com/Stratum-Research-Group/Exetasis-Peira/blob/3716a758456be3a363aa2959fed57350ea29b1f1/docs/research-round128.md), [Part 2](https://github.com/Stratum-Research-Group/Exetasis-Peira/blob/3b73c5cff214ce6bd056b1df0f6f38495faeb4fb/docs/research-round128-part2.md) and [Part 3](https://github.com/Stratum-Research-Group/Exetasis-Peira/blob/fcf20bcf9fea4f563c80347d6d06414032eb6cf8/docs/research-round128-part3.md). Replayed all six investigations and passed 60/60 unit tests on Windows with two OpenBLAS threads. The temporary replay copy releases the last mapped file after timing for Windows cleanup. [Replay](Exetasis-Peira-tests/round128_check.py) · [Trace](Exetasis-Peira-tests/round128_check.txt)

### Items 1 and 6 · Power at equal statistical allowance

The break-even move from zero to 0.30 changes squared error by 0.09 − 0.60β. At β = 0.15 the replay reproduced 406/10,000 sessions with an acceptance (one-sided 95% upper bound 4.40%). Moving the truth to the new midpoint after each simulated update yielded 67/2,000 sessions with an acceptance (upper bound 4.08%, 68 total accepts). The first acceptance already determines this endpoint. To measure damage after memory changes, start with useful accepted writes and score later harmful publications separately.

**Four batches cannot estimate residual noise here.** Four independent batch means fit four directions, leaving zero residual degrees of freedom. Even β = 10 deferred in the independent check. Mark 4 × 2 as structurally unidentifiable for this test. Eight singletons missed 80% power on the tested grid. At two repeats, the first sampled β reaching 80% fell from 0.74 to 0.50 to 0.38 for 8, 16 and 32 batches.

Part 3 compared fixed eight at α = 0.025 with three looks totalling 0.0375. I gave each fixed method the full 0.0375 and tested all policies on the same nested observations, 2,000 fresh trials per row, two repeats and ρ = 0.25. Entries show acceptance percentages. The final column gives paired approximate 95% intervals in percentage points.

| β | Fixed 8 | Fixed 16 | Fixed 32 | Staged 8 → 16 → 32 | Mean batches | Staged minus 16 |
|---|---:|---:|---:|---:|---:|---:|
| 0.15 | 4.20 | 3.70 | 3.25 | 3.75 | 31.25 | +0.05 [−0.85, +0.95] |
| 0.40 | 35.50 | 71.15 | 95.80 | 81.20 | 21.79 | +10.05 [8.16, 11.94] |
| 0.50 | 56.60 | 93.70 | 99.85 | 98.15 | 15.76 | +4.45 [3.41, 5.49] |
| 0.60 | 76.70 | 99.40 | 100 | 100 | 11.54 | +0.60 [0.26, 0.94] |

**At β = 0.50, staging improves power while averaging slightly fewer than 16 batches.** At 0.40 it buys accuracy with more evidence. Near break-even it uses almost the full 32. Equal risk allowances leave a substantial cost difference when ambiguous proposals dominate. [Paired experiment](Exetasis-Peira-tests/round128_matched.py) · [Trace](Exetasis-Peira-tests/round128_matched.txt)

### Items 2 and 3 · Recovery under observed contention

Part 2 reproduced both file replacement recoveries. Its sleep-based schedule leaves timing ambiguous. In a separate Windows test, writer one paused until writer two experienced a failed lock attempt. I then forced exit 73, let writer two finish and retried revision one twice.

| Exit point | Published revisions | Memory and index, rounded |
|---|---|---:|
| Before decision and interval SQLite commit | 2 | 0.30 |
| Immediately after that commit | 1, 2 | 0.51 |
| After memory replacement | 1, 2 | 0.51 |
| After index replacement | 1, 2 | 0.51 |

All rows agreed within floating-point tolerance. Spend stayed at 0.033333 in each case, including the precommit case where revision one never published. Retain this conservative charge in the reference model. One observed schedule per cut establishes reproducibility only. [Windows test](Exetasis-Peira-tests/round128_wait.py) · [Trace](Exetasis-Peira-tests/round128_wait.txt)

Three readers each saw all 103 generations with zero errors and p99 call duration 21.30 ms. Call duration does not measure snapshot age. Retrying the same stale ID also leaves genuinely late, distinct corrections untested.

### Items 4 and 5 · Search economics

All 1,152 winners matched. Local p95 across workload medians was 4.45 ms for BLAS, 4.63 ms routed and 17.47 ms packed. Each mapped-file strategy matched 250/250. Local p95 was 0.047 ms for fixed 16, 0.076 ms for fixed 32 and 0.079 ms adaptive. The adaptive advantage over 32 did not reproduce here. Recently written replicas may remain cached. Physical reads and page faults remain unmeasured.

### Round 129 · Six investigations for Nick

1. **Critical · Budget across proposals and looks.** For proposal j starting at one, reserve 0.05/[j(j+1)] once. Split it across the three looks with weights (6, 2, 1)/9. Persist stage, evidence identity and spend. Crash before and after each stage and resume twice. Require identical decisions, no reused allowance for changed data and total spend ≤ 0.05.
2. **Critical · Actual harmful publications.** Run 10,000 independent worker sessions with beneficial, boundary and harmful proposals interleaved. For a desired movement δ under the 0.3 update rule submit m + δ/0.3. Score the persisted movement against hidden truth. Report any harmful publication per session, harm after useful writes, power by proposal number and deferrals. Require the one-sided 95% upper bound ≤ 5% for the prespecified session endpoint.
3. **Critical · Durable state after process loss.** Extend the observed lock handshake to journal append and completion marking, with distinct late IDs and three writers on Windows and Linux. Check all decisions, reservations, interval caches, journal order, pending rows and snapshot contents against a serial reference after two restarts. Require zero unexplained differences. Record snapshot age from publication separately from read time.
4. **High · Cost of inconclusive evidence.** Sweep independent batches 4–12, rank 1–4 and repeat counts 1, 2, 4. Record retained rank, residual degrees of freedom and deferral reason. Compare an early stop for futility against staged and fixed policies on held-out mixtures. Require explicit deferral at zero degrees of freedom and report power at matched average batch cost.
5. **High · Search crossover.** Freeze selector weights before testing unseen cluster imbalance, dimensions and batch sizes. Randomise execution order and include routing and allocation. Require exact winners including ties and a paired p95 improvement over BLAS before enabling routing.
6. **High · Mapped retrieval under memory pressure.** Compare fixed 16, fixed 32 and adaptive on the same query order with warm pages and a working set larger than available cache. Record physical bytes read, hard faults and p50/p95/p99. Require exact winners and replicated latency gains over the fastest eligible fixed policy. Label cache state unknown if counters are unavailable.

## Round 127 | Windows checkpoint and evidence regressions pass

**AI Manifold decision.** Close the two Round 126 reproducers. Keep permanent writes in shadow mode pending the durable worker risk and crash tests below. Use exhaustive BLAS by default for the measured imbalanced workloads. Keep the packed search as an experimental option.

Verified all parent links, script and result digests and manifests for [Part 1](https://github.com/Stratum-Research-Group/Exetasis-Peira/blob/dddc3bf16782fa67b7934eae820434ca56239c81/docs/research-round127.md), [Part 2](https://github.com/Stratum-Research-Group/Exetasis-Peira/blob/5319e72d035ddefd9420c9427c120c130282623a/docs/research-round127-part2.md) and [Part 3](https://github.com/Stratum-Research-Group/Exetasis-Peira/blob/bdb7f54dd75d0845cd0704fcae636bf941d68977/docs/research-round127-part3.md). [Windows replay](Exetasis-Peira-tests/round127_check.py) · [Output](Exetasis-Peira-tests/round127_check.txt). All 60 unit tests passed with two OpenBLAS threads. Reviewed against the final module.

### Integrity and lifecycle

| Item | Independent result | Scope |
|---|---|---|
| 1 · Checkpoints | 30 runs × 24 writes, 750 exact reads, zero errors, at least 24 distinct generations per run. Longest measured read 19.04 ms. | Prior Windows replacement failure did not recur. Timing is local. |
| 2 · Endpoint reuse | All five changed or unchanged evidence cases matched fresh verification. Unchanged cap-one continuation accepted. | The input fingerprint fixes the reported mismatch. Retain the earlier queue and rank controls. |
| 3 · Crash recovery | Forced exits after memory and index replacement both recovered to version 2, equal rows, equal journal and ledger spend, zero pending. | The next writer starts after child exit. Test a writer already waiting at the SQLite commit boundaries and compare every stored row. |
| 7 · Readers | 2,768 uninterrupted and 2,537 interrupted reads, all 103 generations in each arm, zero errors. Equal index, memory, journal, version and spend at 102 writes. | The fixture annotates each version with its expected scores. Delayed corrections, age limits and complete decision, reservation and cache comparisons remain open. |

### Item 4 · The most informative null is the break-even point

For this fixture let the true output be $\beta e_1$ and move from zero to $0.3e_1$. The squared-error change is $(0.3-\beta)^2-\beta^2=0.09-0.6\beta$. The boundary for strict improvement is **β = 0.15**. A zero-signal null is well inside the harmful region.

Reproduced 0/400 sessions with any acceptance at zero and 399/400 at 0.8 using durable reservations and decision records. The script invokes the verifier directly with fixed starting memory. These counts measure acceptance, not completed publication through the worker.

[Boundary sweep](Exetasis-Peira-tests/round127_boundary.py) · [Output](Exetasis-Peira-tests/round127_boundary.txt). Five attempts per session, cycling correlation as in Part 3. Same draws across the first five rows. The final row uses an independent seed.

| β | Interpretation | Sessions with any acceptance |
|---:|---|---:|
| 0 | Harmful | 9/2,000 (0.45%) |
| 0.14 | Slightly harmful | 82/2,000 (4.10%) |
| 0.15 | No improvement | 91/2,000 (4.55%) |
| 0.16 | Slightly useful | 101/2,000 (5.05%) |
| 0.80 | Strong benefit | 1,991/2,000 (99.55%) |
| 0.15 | Independent boundary run | 410/10,000 (4.10%) |

The one-sided 95% Wilson upper bound at the boundary was 5.38% in the smaller sample and 4.44% in the independent larger sample. The larger result supports the 5% target for this simulated design. The sharp difference in power between 0.16 and 0.80 makes a full power curve important. Neither run includes a changing committed base or durable publication failures.

### Items 5–6 · Retrieval and routing

**Retrieval.** Query 345 expanded and recovered the FP32 winner. All three policies matched 750/750 fresh queries. Adaptive expanded 609/750, averaging 28.992 candidates. [Rotated-order pilot](Exetasis-Peira-tests/round127_memmap.py) · [Output](Exetasis-Peira-tests/round127_memmap.txt). Reused Part 3's 250 queries and cycled all six policy orders. Each policy matched all 250. Adaptive p95 was 0.08379 ms when first and 0.00910 ms when third. Fixed 16 measured 0.04282 and 0.00744 ms respectively. These are rerank times on a newly written memory-mapped file. First position does not guarantee cold storage. Do not attribute the third-position speed advantage to the adaptive rule.

**Routing.** Reproduced 15/18 correct selections and an estimated routed p95 equal to exhaustive search. [Part 3](https://github.com/Stratum-Research-Group/Exetasis-Peira/blob/bdb7f54dd75d0845cd0704fcae636bf941d68977/research_round127_part3.py#L134-L184) chooses between already measured method times. That omits the cost of the four-query probe when falling back to BLAS.

[Timed routing pilot](Exetasis-Peira-tests/round127_router.py) · [Output](Exetasis-Peira-tests/round127_router.txt). Refit the upstream model, packed-search the first four queries, reuse their answers, then choose the remaining 60. Rotate execution order for six repetitions. All 1,152 held-out query winners matched on every repetition. Across 18 workload medians, p95 was **4.91 ms exhaustive, 7.65 ms routed and 19.60 ms packed**. Exhaustive beat both alternatives on all 18 local medians. This is a separate Python implementation and local timing pilot, not a universal ranking. Construction was excluded.

### Round 128 | Recommended experiments for Nick

| # | Priority | Experiment and acceptance criterion |
|---|---|---|
| 1 | Critical | Exercise the actual worker at β = 0, 0.14, 0.15, 0.16 and 0.80 with 10k independent sessions per condition. Separate fixed-base tests from moving-base streams. Score each committed delta against its actual pre-write state. Report any non-improving publication per session, power, deferrals and one-sided bounds. |
| 2 | Critical | Put a second writer behind the lock before terminating the first immediately before and after reservation, decision/cache commit, publication and journal commit. Recover twice. Require serial equivalence of payloads, reservations, decisions, cache, journal and index, with no duplicate spending. |
| 3 | Critical | Add late corrections, superseded proposals and multiple readers to the 102-write fixture. Compare each snapshot with its legal serial generation. Record freshness, missed generations, p99 waits and longest interval without successful reads on both operating systems. |
| 4 | High | Measure a live selector from first probe through final IDs. Include no-probe BLAS, fixed packed and a selector using only precomputed index statistics. Report paired end-to-end p95 and regret versus the faster fixed policy on fresh mixed batches. |
| 5 | High | Balance policy order with independent file replicas, distinguish warm and first-access tests, and record bytes read, page faults, process peak and full scan time. Retain query 345 and evaluate whether adaptive beats fixed 32 at equal agreement. |
| 6 | High | Estimate the smallest useful change that reaches 80% power under a fixed evidence budget. Vary independent batches separately from repeated samples. Validate any evidence-acquisition rule on fresh seeds under the same cumulative risk limit. |

## Round 126 | Queue repair confirmed. Windows checkpoint replacement remains open

**AI Manifold decision.** Keep permanent autonomous publication in shadow mode. The original shortened-queue failures are fixed. Prioritize checkpoint availability under live reads and binding saved endpoint calculations to the evidence that produced them.

Verified the parent chain, script digests, manifests and supplied result hashes for [Part 1](https://github.com/Stratum-Research-Group/Exetasis-Peira/blob/b6dbbaee12327719aac709f683e972f6cf419dc1/docs/research-round126.md) and [Part 2](https://github.com/Stratum-Research-Group/Exetasis-Peira/blob/833d58afe2c0668d3cbdb2ee0b2c597df166195c/docs/research-round126-part2.md). [Windows replay](Exetasis-Peira-tests/round126_check.py) · [Output](Exetasis-Peira-tests/round126_check.txt). All 58 tests and six prior fault cases passed. The temporary harness explicitly closes the queue test's SQLite connection after its transaction. Without that change, Windows raised error 32 during temporary directory cleanup. No upstream edits.

### 1–4 · Verification and write risk

- Rebuilding traversal from the full interval rejected both truncated queues. The empty queue deferred and the positive control accepted. Sample 345 still used 325 unique evaluations at caps 32 and 64. Repeated tree visits, serialized bytes and cap-one latency remain unmeasured.
- [Endpoint reuse test](Exetasis-Peira-tests/round126_endpoint.py) · [Trace](Exetasis-Peira-tests/round126_endpoint.txt). Start with nine batches of sizes 128 and eight singletons, all inputs one, outputs 0.8. Save the first endpoint at cap one. Change the large batch's output to zero. Clean verification rejects. Passing the old state directly to the module accepts. With unchanged evidence both accept. This deliberately tests mismatched caller state. The worker separately checks request identity, and this experiment does not demonstrate an erroneous worker publication.
- Reproduced 209/10,000 null sessions with an acceptance, a one-sided 95% upper bound of 2.34% and five deferrals. The [experiment](https://github.com/Stratum-Research-Group/Exetasis-Peira/blob/b6dbbaee12327719aac709f683e972f6cf419dc1/research_round126.py#L117-L150) uses the verifier directly with fixed design and correlation. It does not exercise durable retries, changing bases, power or transaction failures. Repeating the prior six cases leaves the competing-writer commit-boundary matrix open.

### 5 · Retrieval and the missing regression

[3,000-query extension](Exetasis-Peira-tests/round126_retrieval.py) · [Results](Exetasis-Peira-tests/round126_retrieval.txt). The original 750/750 matches reproduced. Restoring 1,000 queries per seed exposed the earlier top-16 miss at seed 126701, zero-based query 345. Its gap of 0.03127 triggered expansion under the 0.05 rule.

| Policy | FP32 winner matches | Mean candidates |
|---|---:|---:|
| Fixed 16 | 2,999/3,000 | 16 |
| Fixed 32 | 3,000/3,000 | 32 |
| Adaptive 16→32 | 3,000/3,000 | 28.864 |

Adaptive expanded 2,412 queries and saved 9.8% of candidate evaluations versus fixed 32. Both still build the same top-32 shortlist. These are reused regression seeds. Hold out fresh data before selecting a default.

### 6 · Measure rows as well as tiles

The learned clusters preserved all 256 exhaustive winners. In the original replay, exhaustive BLAS won all four conditions. [Contiguous-block pilot](Exetasis-Peira-tests/round126_blocks.py) · [Results](Exetasis-Peira-tests/round126_blocks.txt). I gathered each tile once before timing instead of copying indexed rows inside the query loop. The pilot retained all 256 winners.

| Noise | Tiles skipped | Rows skipped | Prepacked ms | Exhaustive ms in pilot |
|---:|---:|---:|---:|---:|
| 0.50 | 82.5% | 77.6% | 3.09 | 3.13 |
| 0.70 | 67.8% | 52.4% | 6.11 | 1.91 |
| 0.74 | 63.7% | 61.5% | 6.27 | 2.86 |
| 0.80 | 36.5% | 26.8% | 10.86 | 2.53 |

The 0.70 case skipped more tiles but fewer rows than 0.74. Estimate work using tile sizes. Treat 0.50 as a near tie in one run. Packing time and duplicate storage were excluded. The experiment learns clusters and compares two search methods. A learned selector still needs a held-out comparison.

### 7 · Concurrent readers on Windows

The submitted final parity passed on Nick's machine. Locally, two attempts with the original reader failed at checkpoint replacement with Windows error 5. A temporary bounded writer retry reached version 102 but recorded three reader errors per arm. The reader counted exceptions without identifying their cause.

[Locked-reader pilot](Exetasis-Peira-tests/round126_snapshot_pilot.py) · [Results](Exetasis-Peira-tests/round126_snapshot_pilot.txt). Taking the existing transaction lock only while loading the reader checkpoint and scoring after release passed two paired runs. Every sampled score matrix matched the expected serial version. Both arms agreed on memory, index, journal, version 102, total ledger spend and zero pending decisions. The uninterrupted/interrupted reader counts were 4/45 and 2/40. This is a correctness control with sparse sampling. It provides no reader availability guarantee. The upstream reader checks only a nonnegative version. Delayed corrections and comparison of every saved decision, reservation and cache entry remain open.

### Round 127 | Recommended investigations

| # | Priority | Experiment and acceptance criterion |
|---|---|---|
| 1 | Critical | Explicitly close SQLite and checkpoint handles. Compare locked loads, bounded replacement retries and immutable version files with a small current-version pointer. Record exception type, wait time, distinct generations and longest reader stall. Require zero failed writes and serially correct snapshots across 30 paired Windows and Linux runs. |
| 2 | Critical | Bind resumable state to evidence, query, base, allowance, bounds, tolerances and verifier version. Reject or recompute mismatched state. Reproduce the endpoint test and require the clean decision or safe deferral. Preserve legitimate cap-one progress. |
| 3 | Critical | Inject process exits on both sides of decision/cache commits and publication boundaries with a waiting writer. Recover twice. Compare canonical rows of all stores, reservations, decisions and interval work with a serial reference. |
| 4 | Critical | Run 10k durable worker sessions per condition under null and useful alternatives. Include drift, changed targets, retries and rank transitions. Report false publications per session, power, deferrals, wall time and confidence bounds. |
| 5 | High | Keep query 345 as a named test. Freeze thresholds before testing fresh seeds and labelled queries. Compare 16, 32 and adaptive with cold FP32 reads, total p95 latency and process peak. |
| 6 | High | Pack one contiguous index with offsets. Fit a cost selector using candidate row count, bytes, tile count and batch size. Include probe time, amortized construction and memory. Require exact ID parity and held-out p95 improvement against the faster fixed policy. |
| 7 | High | Add delayed corrections and continuous readers to the 102-write stream. Compare scores and winner IDs at each observed generation, log missed generations and bound snapshot age. Repeat after restart and compare full durable contents. |

## Round 125 | Rank-change retry fixed. A shortened queue still changes the decision

**AI Manifold decision.** Keep autonomous publication in shadow mode. Close the original rank-change bug. Keep recovery of incomplete verification state open. The new result below is from deliberately injected damage in a temporary database. I saw no evidence that ordinary operation generated that damage.

Verified both parent links, script digests, manifests and supplied result hashes for [Part 1](https://github.com/Stratum-Research-Group/Exetasis-Peira/blob/57e65295ac59e0b2041498fc780243ca741df73e/docs/research-round125.md) and [Part 2](https://github.com/Stratum-Research-Group/Exetasis-Peira/blob/ee4d1f001346907d52a3ae85b52fa2b8f1a2c8ab/docs/research-round125-part2.md). [Windows replay](Exetasis-Peira-tests/round125_check.py) · [Output](Exetasis-Peira-tests/round125_check.txt). All 57 tests and six previous fault cases passed with two OpenBLAS threads. The original retry deferred twice, both controls rejected twice and all three indexes stayed at version zero.

### Critical test for Nick

[Fault injection](Exetasis-Peira-tests/round125_queue.py) · [Trace](Exetasis-Peira-tests/round125_queue.txt) · [Resume code](https://github.com/Stratum-Research-Group/Exetasis-Peira/blob/ee4d1f001346907d52a3ae85b52fa2b8f1a2c8ab/manifold_v2.py#L948-L972)

One evidence batch contains 128 copies with first output 0.8. Eight singleton batches have zero output. All inputs equal one. The proposed first output moves from 0 to 0.30. At correlation zero the fitted first output is $128(0.8)/136\approx0.753$. At correlation one each batch counts equally and the estimate is $0.8/9\approx0.089$, below the midpoint 0.15. Checking the entire interval matters.

After one evaluation I changed only the pending interval list in a temporary copy of the saved state. Each case used the same request and evidence.

| Pending range on retry | Worker decision | Published value |
|---|---|---:|
| Original [0, 1] | Reject | 0 |
| Empty | Defer | 0 |
| Shortened [0, 1/64] | Accept | 0.30 |
| Point [0, 0] | Accept | 0.30 |

**Temporary pilot.** [Code](Exetasis-Peira-tests/round125_queue_pilot.py) · [Results](Exetasis-Peira-tests/round125_queue_pilot.txt). Keep the empty-queue guard. For nonempty resumes, restart traversal at the original bounds and reuse cached endpoint evaluations. Both damaged cases now reject, the empty case defers and a uniformly positive control accepts. This pilot trusts cached endpoint values and can repeat tree traversal. It does not address altered cached values, mismatched policies or the runtime cost of long continuations.

### Where the seven requested investigations stand

| Item | Assessment |
|---|---|
| 1 · Rank-change retry | Original failure resolved. Add a direct unsplittable-midpoint fixture. |
| 2 · Incomplete state | Empty list handled. Nonempty truncation remains open as shown above. |
| 3 · Transaction boundaries | Six earlier cases passed. The suite does not force exits on both sides of every decision/cache commit with competing writers. |
| 4 · Statistical risk | Zero false acceptances across five selected singular-value ratios. These deterministic cases cannot estimate a 10,000-session false-publication rate. |
| 5 · Retrieval | Reproduced 199/200 at depth 8 and 200/200 at 16, 32 and adaptive. Cold reads and whole-process peak remain unmeasured. |
| 6 · Search timing | Alternating method order and paired bootstrap improve the comparison. The benchmark still compares fixed methods on known, balanced clusters. The online path returns a visit count, so verify winner IDs in this sweep too. |
| 7 · Lifecycle | All index rows, memory rows, journal records and version 102 matched after the tested interruption. Live readers, delayed corrections, retrieved winners, ledger, decisions and saved interval states remain outside that comparison. |

### Retrieval and timing checks

[Extended retrieval](Exetasis-Peira-tests/round125_retrieval.py) · [Output](Exetasis-Peira-tests/round125_retrieval.txt). Three 1,000-query batches with 100k synthetic vectors each. Seed 125700 reproduces the seven earlier misses. Seeds 126700 and 126701 are fresh. The exhaustive reference ran in batches of 50.

| Reranking | FP32 matches | Mean FP32 candidates |
|---|---:|---:|
| Fixed 8 | 2,980/3,000 | 8 |
| Fixed 16 | 2,999/3,000 | 16 |
| Fixed 32 | 3,000/3,000 | 32 |
| Adaptive 8 or 32 | 3,000/3,000 | 29.824 |

Adaptive expanded 2,728/3,000 queries. It saved 6.8% of rerank candidates versus fixed 32. All policies still construct the same top-32 shortlist. The adaptive rerank took 9–11 ms after scans of 916–1,103 ms. Keep fixed 32 as the high-agreement control and 16 as the lower-cost comparison. These are empirical winner matches, with no exactness guarantee.

At noise 0.735 the [submitted paired interval](https://github.com/Stratum-Research-Group/Exetasis-Peira/blob/ee4d1f001346907d52a3ae85b52fa2b8f1a2c8ab/runs_v3/research_round125_part2/results.json) for online minus exhaustive time was [−0.239, +0.017] ms. It includes zero. The local mean was +0.13 ms versus Nick's −0.12 ms. At 0.740 both machines favored exhaustive search. Treat the switch point as a range that depends on the machine.

### Round 126 | Recommended investigations

| # | Priority | Experiment and acceptance criterion |
|---|---|---|
| 1 | Critical | Reconstruct unresolved coverage from the original interval or validate a complete partition of certified and outstanding intervals. Test shortened queues, missing siblings, point intervals, out-of-range entries and stale endpoint data. Require agreement with clean verification or safe deferral. |
| 2 | Critical | Bind resumable state to the request, base revision, allowance, bounds, numerical tolerances and verifier version. Compare full recomputation, the pilot and normal resume on sample 345 at caps 1/32/64. Count new endpoint evaluations, repeated traversal, bytes and p95 time. |
| 3 | Critical | Force exits immediately before and after decision/cache commits and publication steps with a competing writer. Restart twice. Require serial parity of complete state, one reservation per unchanged request and no inconsistent reads. |
| 4 | Critical | Run 10k independent worker sessions per condition under the null and useful alternatives. Vary rank, drift, changed bases and retry caps. Report any harmful publication per session, one-sided bounds, power and reasons for deferral. |
| 5 | High | Compare fixed 16/32 with adaptive 16→32 on held-out seeds. Retain the seed 126701 miss as a regression. Measure scan plus cold fetch, process peak, p95 and agreement. Require a measured end-to-end benefit before preferring adaptive selection. |
| 6 | High | Return winner IDs from both methods. Compare a validation-fitted selector with fixed methods on imbalanced learned clusters and mixed batches. Include probe costs and ties. Bootstrap the crossover per seed and report p95 latency. |
| 7 | High | Extend the 102-write stream with concurrent snapshot readers, delayed corrections and retrieval. Compare every visible generation with a legal serial history and compare full ledger, decision and cache contents after two restarts. |

## Round 124 | An unresolved interval can disappear on retry

**AI Manifold decision.** Keep permanent autonomous publication in shadow mode. All six Round 123 regression scenarios passed. A separate numerical failure still allows a harmful write after a retry. Fix that before increasing the write budget.

Verified the parent chain, script digests, manifests and reported result hashes for [Part 1](https://github.com/Stratum-Research-Group/Exetasis-Peira/blob/6e70d6868c28295879c3ea945d9bfbe159cb15a5/docs/research-round124.md) and [Part 2](https://github.com/Stratum-Research-Group/Exetasis-Peira/blob/5730328937f4b4fdc17eea27038b1ec62993ad0c/docs/research-round124-part2.md). [Windows replay](Exetasis-Peira-tests/round124_check.py) · [Output](Exetasis-Peira-tests/round124_check.txt). Both scripts ran against the final checkout files with two OpenBLAS threads. All 56 unit tests passed.

### Critical finding for Nick

[Fresh-process reproducer](Exetasis-Peira-tests/round124_rank.py) · [Trace](Exetasis-Peira-tests/round124_rank.txt) · [Verifier loop](https://github.com/Stratum-Research-Group/Exetasis-Peira/blob/5730328937f4b4fdc17eea27038b1ec62993ad0c/manifold_v2.py#L1018-L1066)

Use three batches with mean probe rows $(1,0)$, $(0,2\times10^{-10})$, $(0,0)$ and counts $(16,1,1)$. All outputs are zero. Query the first coordinate and propose a move from zero to $0.3e_1$. The unweighted design has numerical rank two. At zero correlation the first row gains a factor of four, bringing the singular-value ratio to $5\times10^{-11}$, below the relative cutoff $10^{-10}$.

| Call | Decision | Unique evaluations | Index |
|---|---|---:|---:|
| Initial request | Defer on rank change | 1 | 0 |
| Identical request in a fresh process | Accept | 1 | 0.30 |

The verifier pops an interval, detects a rank change and saves an empty work queue. The next call skips the loop and returns acceptance. Squared error against the known zero target rises by **0.09**. Both controls rejected twice, one with equal counts and one with the small coefficient raised to $10^{-8}$. This is a deterministic counterexample. It does not measure frequency in natural data.

**Diagnostic fix tested in temporary files only.** [Pilot](Exetasis-Peira-tests/round124_guard_pilot.py) · [Output](Exetasis-Peira-tests/round124_guard_pilot.txt). Return no resumable state on endpoint rank failure or an unsplittable interval. Clear obsolete saved work in the same decision transaction. Preserve continuation for exhausted evaluation budgets. The failing pair became defer → defer with version zero, both controls rejected, and all six upstream scenarios passed. This pilot does not repair previously stored empty queues. Quarantine those before resuming old decisions. The midpoint branch needs its own fixture.

### Evidence against the eight criteria

| Items | What reproduced | Remaining work |
|---|---|---|
| 1–3 | Missing direction deferred, covered control accepted, foreign owner blocked, both memory crash schedules recovered and cap-one continuation worked. | Numerical deferral above. The cache case shows successful continuation. Inject exits on both sides of SQLite commit and verify state after restart. |
| 4 | Stationary 68/2,000 and repeated caps 44/2,000 false sessions. One-sided upper bounds 4.13% and 2.81%. The same missing-direction fixture deferred 1,000 times. | These are direct verifier calls. Run the durable worker, changing targets, near-rank cases, drift and power controls over 10k independent sessions per condition. |
| 5–6 | All 6,400 synthetic winners matched. At noise 0.73 local online/exhaustive medians were 1.87/1.93 ms. At 0.74 they were 2.76/2.20 ms. | The local crossover was 0.73–0.74 versus Nick's 0.74–0.75. The sweep compares two fixed methods. A calibrated router with measured selection overhead, paired intervals, learned clusters and p95 remains open. |
| 7 | The 50-query sample matched FP32 at 8, 16 and 32. See the larger independent test below. | Adaptive shortlist expansion, cold reads, whole-process peak and labelled relevance remain open. |
| 8 | Both execution modes returned version 103, 103 journal entries, original replay version 1 and equal selected state fields. | The returned summary samples two rows and counts records. Compare every row, journal payload, identity, allowance and cache entry. Include concurrent readers, retrieval and delayed corrections. |

### Retrieval on 100,000 synthetic vectors

[Fresh-seed extension](Exetasis-Peira-tests/round124_retrieval.py) · [Results](Exetasis-Peira-tests/round124_retrieval.txt). Seed 125700, 384 dimensions, 1,000 queries. The upstream streamed scanner ran all queries together. The exhaustive FP32 reference ran in batches of 50.

| FP32 rerank depth | Exact winner agreement | Rerank time after scan |
|---:|---:|---:|
| 8 | 993/1,000 | 5.76 ms |
| 16 | 1,000/1,000 | 9.41 ms |
| 32 | 1,000/1,000 | 10.86 ms |

The shared top-32 scan cost 894.2 ms locally. Depth 16 is a useful next baseline. The sample cannot certify exact retrieval. [The implementation](https://github.com/Stratum-Research-Group/Exetasis-Peira/blob/5730328937f4b4fdc17eea27038b1ec62993ad0c/research_round124_part2.py#L142-L191) retains the entire FP32 matrix for reranking. The reported 42.5 MB covers packed storage and traced extra allocations only. Including live FP32 backing gives about 196.1 MB for 50 queries and 279.7 MB for the larger batch, before other process costs. These sums are estimates, not measured process peaks.

### Round 125 | Recommended experiments

| # | Priority | Experiment and success criterion |
|---|---|---|
| 1 | Critical | Distinguish exhausted budget, invalid numerical rank, unresolved precision and certified completion. Add both controls and the failing fixture as worker regressions. No retry may accept an unresolved interval. Preserve legitimate cap-one progress. |
| 2 | Critical | Test recovery of existing empty, truncated and incompatible saved queues. Bind continuation to immutable inputs, allowance and verifier version. Require safe invalidation or clean recomputation with explicit accounting and no silent acceptance. |
| 3 | Critical | Inject exits immediately before and after each decision/cache commit and at every publication boundary. Resume twice with a competing writer. Require serial equivalence across complete durable state. |
| 4 | Critical | Run 10k worker sessions per condition, varying singular-value ratios around the cutoff, group sizes, drift, new evidence and retries. Compare chunked and uninterrupted decisions. Report harmful publications, power, deferral reasons and uncertainty. |
| 5 | High | Compare fixed 8/16/32 with adaptive shortlist expansion under identical query batches. Include the seven misses, ties, additional fresh seeds, cold FP32 reads, latency percentiles and measured process peak. |
| 6 | High | Fit search selection costs on validation data. Sweep noise by 0.005 with randomized execution order and paired seed intervals. Evaluate learned and imbalanced clusters, unrelated queries and mixed batches. Require a held-out p95 advantage over the best fixed method. |
| 7 | High | Add live readers and delayed corrections to the 103-write stream. Record visible generations and retrieved winners. Compare all rows and records after restart with read-only and uninterrupted controls. Keep external SciFact and NFCorpus validation separate until data are available. |

## Round 123 | The resumable verifier can accept an unmeasured direction

**AI Manifold decision.** Keep permanent autonomous publication in shadow mode. Restore the shared coverage check and ordered recovery before evaluating deployment. The new worker correctly invalidates a changed base and makes progress with one evaluation per process. Earlier safeguards do not all survive in this worker.

Verified the parent links, script digests, manifests and supplied result hashes for [Part 1](https://github.com/Stratum-Research-Group/Exetasis-Peira/blob/6ec2e27a378fb0eb8ae448b718143ccf3ea93d2e/docs/research-round123.md) and [Part 2](https://github.com/Stratum-Research-Group/Exetasis-Peira/blob/6ced645505355877c9ee051289bcfa37cb260a05/docs/research-round123-part2.md). [Windows replay](Exetasis-Peira-tests/round123_check.py) · [Results](Exetasis-Peira-tests/round123_check.txt). Both scripts ran against the final Part 2 worker, which patches the Part 1 script. All 55 module tests passed with two OpenBLAS threads.

### Critical mathematical counterexample

[Paired test](Exetasis-Peira-tests/round123_coverage.py) · [Output](Exetasis-Peira-tests/round123_coverage.txt) · [Resumable code](https://github.com/Stratum-Research-Group/Exetasis-Peira/blob/6ced645505355877c9ee051289bcfa37cb260a05/research_round123.py#L67-L173)

Set column four of the probe matrix $X$ to zero. For row-vector predictions consider $W_\pm=0.8I\pm e_4 e_1^T$. Both produce exactly $XW_\pm=0.8X$. Query $x=e_1+e_4$ and propose moving from zero to $\delta=0.3e_1$. The squared-error change is

$$\|\delta-xW_\pm\|^2-\|xW_\pm\|^2=0.09-0.6(0.8\pm1).$$

The move harms one compatible model (+0.21) and helps the other (−0.99). The module verifier defers. The resumable implementation projects the query onto the measured span and accepts. The worker actually publishes 0.30. For the covered control $x=e_1$, both verifiers accept and both models improve by 0.39. More interval evaluations cannot resolve the missing coordinate.

### Recovery and ownership

[Fresh-process fault tests](Exetasis-Peira-tests/round123_faults.py) · [Recorded traces](Exetasis-Peira-tests/round123_faults.txt) · [Worker](https://github.com/Stratum-Research-Group/Exetasis-Peira/blob/6ced645505355877c9ee051289bcfa37cb260a05/research_round123.py#L175-L314)

| Schedule in temporary stores | Observed result |
|---|---|
| Exit before memory replacement, retry the accepted request | Index 0.30 and one journal row, memory file absent. Replay completes publication without restoring memory. |
| Exit after v1 memory replacement, publish v2, retry v1 | Memory 0.51, index 0.30, journal revisions [2, 1]. The pending v1 was overtaken. |
| A publishes v1, B publishes v2 using a separate ledger on the same store | Both accepted. Round 122 single-owner binding is absent in this worker. |
| Exit after recording defer and before writing the cache | Identical retry raises FileNotFoundError. The database and JSON file have separate commit points. |

### Eight review criteria

| Items | Reproduced | Remaining evidence |
|---|---|---|
| 1–2 | Changed base invalidates v2 with original target 0.30. Two cap-one processes defer then accept. Sample 345 takes 325 unique evaluations at caps 32 and 64. | Sample 345 calls the helper in a JSON loop within one process using alpha 0.05. Exercise the full worker under ledger allowances and crash injection. |
| 3 | Stationary, drifting and repeated-deferral null counts 55, 52 and 59 per 2,000. | [Risk script](https://github.com/Stratum-Research-Group/Exetasis-Peira/blob/6ced645505355877c9ee051289bcfa37cb260a05/research_round123_part2.py#L77-L119) calls the module verifier. The bounds cannot be transferred to the divergent worker. Changed targets, power and 10k sessions per condition remain open. |
| 4 and 8 | Replay returned version 1 after 100 later writes. Immediate retry after one post-memory crash matched the uninterrupted index and journal. | The lifecycle comparison omits memory parity, competing writers, retrieval and delayed corrections. See fault cases above. |
| 5 | INT4 alone matched 740/1,000 FP32 winners. Reranking 4, 8, 16 and 32 matched 978, 998, 999 and 1,000 on 10k vectors. | Full FP32 backing, decoded scores and ordering must be costed. Measure cold reads, end-to-end p95 and process peak. No guarantee beyond the sample. |
| 6–7 | Original 3,840 synthetic winners matched. Batch routing chose the faster underlying method in the six reported cells locally. | It pays for probing and repeats the first tile on the online path. A fixed 85% rule missed the faster method between cells. |

### Fresh search timing around the transition

[Grid extension](Exetasis-Peira-tests/round123_transition.py) · [All nine cells](Exetasis-Peira-tests/round123_transition.txt). Reused the final search implementations with 10 fresh seeds per cell and rotated timing order. All 5,760 winners matched. These are local medians in milliseconds per 64-query batch, with 64 known clusters of 64 documents, 384 dimensions and equal query and document noise.

| Noise | Tiles skipped | Online | Exhaustive | Routed | Batches routed online |
|---:|---:|---:|---:|---:|---:|
| 0.70 | 97.8% | 1.00 | 2.08 | 1.93 | 10/10 |
| 0.72 | 95.8% | 0.98 | 1.93 | 1.98 | 10/10 |
| 0.73 | 93.7% | 1.75 | 2.07 | 2.73 | 10/10 |
| 0.74 | 90.5% | 2.15 | 1.77 | 2.76 | 10/10 |
| 0.75 | 86.2% | 2.68 | 2.02 | 3.00 | 8/10 |
| 0.76 | 80.2% | 3.84 | 2.12 | 3.27 | 0/10 |

The two fixed methods switched order between 0.73 and 0.74 here. That brackets a local crossover, with no universal threshold implied. Near 0.73 even choosing the faster method failed to cover routing overhead.

### Round 124 | Recommended experiments for Nick

| # | Priority | Experiment and acceptance criterion |
|---|---|---|
| 1 | Critical | Share input validation and coverage checks across both verifiers. Add the paired missing-direction case, zero delta, repeated columns and near-rank changes. Require no publication on the ambiguous pair and acceptance on the covered control. |
| 2 | Critical | Restore owner binding and ordered draining in the same worker. Under lock finish memory, checkpoint and journal in order before admitting another write. Require rejection of B and final 0.51 in both copies with revisions [1, 2] after the overtaking schedule. |
| 3 | Critical | Store decision, base, queue and endpoints in one transaction. Interrupt each boundary before and after commit. Require recoverable retries, one allowance and no reuse across different request identities. Compare full durable state after two restarts. |
| 4 | Critical | Run 10k null sessions per condition through the actual resumable decision path after fixes. Include missing directions, fresh evidence, changed targets and repeated caps. Report any false publication per session, upper bounds, power and abstention. |
| 5 | High | Cache first-tile scores and winner IDs. Fit routing cost on separate validation batches. Compare all-in latency against both fixed policies on held-out mixed queries and learned clusters. Require exact ties by smallest ID and paired p95 improvement before adoption. |
| 6 | High | Sweep noise 0.70–0.79 in 0.005 steps, varying tile, batch and dimension. Bootstrap by seed for the 50% pruning point, fixed-method equal time and routed break-even separately. |
| 7 | High | Compare streamed top-8/16/32 and adaptive shortlist expansion on 100k vectors. Include ordering, FP32 backing fetches, peak process memory and cold latency. Separate FP32 agreement from labelled relevance when SciFact and NFCorpus are available. |
| 8 | High | Run one lifecycle with read-only, uninterrupted and interrupted controls, 100 later writes, readers and delayed corrections. Compare complete memory, index, identities, reservations, journal, retrieved winners and harmful writes. |

## Round 122 | Recovery fixes pass. Deferred work still needs a stable starting point

**AI Manifold decision.** Keep permanent writes in shadow mode. The worker now rejects a second session, rejects a superseded deferred revision and replays the original publication version. The next integrity question is what happens when a deferred revision remains current but its underlying memory changes. For search, measure when pruning saves time before choosing it automatically.

Verified both parents, script digests, manifests and supplied result hashes for [Part 1](https://github.com/Stratum-Research-Group/Exetasis-Peira/blob/fcddedbdc9d5684e16b7d8ec702a6eb234b0bd02/docs/research-round122.md) and [Part 2](https://github.com/Stratum-Research-Group/Exetasis-Peira/blob/b2ef00d0f706943c8c3a83ad85a384c12a125226/docs/research-round122-part2.md). [Windows replay](Exetasis-Peira-tests/round122_check.py) · [Results](Exetasis-Peira-tests/round122_check.txt). All 55 unit tests passed with two OpenBLAS threads. The fixes reviewed here live in the experiment worker.

### Integrity and risk

| Items | Independent evidence | What remains |
|---|---|---|
| 1–3 | Owner B rejected, A recovered to 0.30 in both copies. Stale v1 left only v2 in the journal. Replaying v1 after v2 returned version 1. | Verify owner persistence through backup and restore, and longer replay histories. |
| 4 | The standalone JSON cache reproduced 325 unique evaluations for sample 345 at caps 1, 32 and 64. | The worker still starts the interval verifier again. The separate cache test reloads JSON within one process. |
| 5 | Ten mixed rounds of 16 Windows workers passed, zero process errors. | The check permits any nonempty monotone hot-row history. Require final revision 8, compare all stored rows, inject exits and collect tail waits over 30 rounds per OS. |
| 6 | Actual verifier gave 26/1,000 null sessions, one-sided 95% Wilson upper bound 3.56%, one deferral. | This covers a fixed design and ten steps. Drift, repeated deferrals, changing targets and power remain unmeasured. |
| 9 | Interrupted and uninterrupted three-write streams matched on the reported fields at version 3. | Add read-only control, retrieval, delayed feedback, and comparison of complete memory, index, decisions and allowances. |

**Changed-base reproducer.** [Fresh-process test](Exetasis-Peira-tests/round122_continuation.py) · [Trace](Exetasis-Peira-tests/round122_continuation.txt) · [Worker](https://github.com/Stratum-Research-Group/Exetasis-Peira/blob/b2ef00d0f706943c8c3a83ad85a384c12a125226/research_round122.py#L181-L260). Defer v2 against zero memory, commit v1, then retry v2. The persisted v2 target changes from 0.30 to 0.51 under the original 0.025 allowance. The final copies agree. This demonstrates a changed statistical test under the same reservation. It does not establish an actual error-rate excess. On unchanged memory three separate cap-one calls all deferred, then a larger cap accepted in two evaluations.

### Item 7 | Measured online search

The reported 2D grid reproduced. The approximate contour $r^2(1+s^2)=1$ locates a change in skippable fraction for this generator. To test actual search, I visited tiles in descending bound order and stopped when the next bound fell below the best score seen so far. Exhaustive scoring supplied the reference only.

[Online pilot](Exetasis-Peira-tests/round122_online.py) · [Output](Exetasis-Peira-tests/round122_online.txt). Twenty fresh seeds per cell, known clusters, 64 tiles of 64 documents, 384D FP64, 64 queries per batch. All 3,840 winners matched. Median times include query bounds and ordering, exclude index construction and alternate method order.

| Document noise r | Query noise s | Mean skipped | Online ms | Exhaustive ms |
|---:|---:|---:|---:|---:|
| 0.50 | 0.50 | 98.44% | 1.058 | 2.489 |
| 0.786 | 0.786 | 58.71% | 7.074 | 2.256 |
| 0.90 | 1.50 | 0% | 13.977 | 1.916 |

The tightest clusters gave a local 2.35× speedup. Near the theoretical contour, exhaustive search was 3.14× faster. These timings depend on hardware, batching and Python loop overhead. A deployment rule needs a measured cost model.

### Item 8 | INT4 accuracy and memory accounting

[Same-seed diagnostic](Exetasis-Peira-tests/round122_retrieval.py) · [Winner IDs and ranks](Exetasis-Peira-tests/round122_retrieval.txt). Using the exact 100k generator and 16 queries, streamed INT4 agreed with exhaustive FP32 on **11/16** winners. The other FP32 winners ranked 2, 7, 2, 2 and 3. All appeared in the INT4 top eight on this small sample. This motivates reranking and gives no general recall guarantee.

The [benchmark](https://github.com/Stratum-Research-Group/Exetasis-Peira/blob/b2ef00d0f706943c8c3a83ad85a384c12a125226/research_round122_part2.py#L149-L189) starts tracing after packing. The 19.4 MB packed arrays remain live alongside 20.76 MB traced additional allocations. Their sum is about **40.16 MB**, 73.9% below a 153.6 MB FP32 matrix alone. This is a partial accounting estimate. Full process peak and an equally instrumented FP32 baseline remain outstanding. SciFact and NFCorpus relevance were not tested here.

### Round 123 | Recommended investigations for Nick

| # | Priority | Experiment and acceptance criterion |
|---|---|---|
| 1 | Critical | Persist base revision and tested target with each reservation. Reproduce defer-v2 → commit-v1 → retry-v2. Invalidate the old test on base change and require an explicit new decision identity and risk accounting before publication. Keep the original record immutable. |
| 2 | Critical | Put the interval cache and pending queue into the actual worker transaction. Restart a fresh process per chunk. Require the two-evaluation fixture to finish in two cap-one calls, and sample 345 to use exactly 325 unique evaluations with its original allowance and fixture parameters. |
| 3 | Critical | Repeat the null audit over 10k independent sessions per condition, crossing unchanged restarts, changed bases, correlation drift and fresh evidence. Record any false publication per session, one-sided bounds, power, deferrals and spent alpha. |
| 4 | High | Combine owner restore, competing writers, 100 later publications and exits at each persistence boundary. Require final hot revision 8 for the eight-revision fixture, original replay versions, no orphan entries and parity with a serial history. |
| 5 | High | Compare FP32, streamed INT4 and streamed top-4/8/16/32 with FP32 reranking on 1,000+ held-out queries. Measure agreement, p95 time, backing reads and whole-process peak in isolated runs. Count any retained FP32 copy. |
| 6 | High | Fit a routing policy on validation queries using initial tile bounds and the first tile's best score. Include probe cost. On held-out learned clusters and unrelated queries require identical winners and lower paired latency than the best fixed method before adoption. |
| 7 | High | Estimate the 50% pruning contour separately from the equal-time contour with paired intervals. Sweep tile size, dimension, batch size and cluster imbalance. Report where the current approximation fails. |
| 8 | High | Replay read-only, uninterrupted and interrupted streams with retrieval and delayed corrections. Measure harmful writes, sparse forecast loss, relevance, recovery time and complete state parity. Keep external SciFact and NFCorpus results pending until labelled data is available. |

## Round 121 | Windows contention passed. Shared-store recovery remains open

**AI Manifold decision.** Keep autonomous publication in shadow mode. A single session now recovers the original interrupted write correctly. Until ownership is enforced, avoid sharing memory and checkpoints across sessions. No IMF changes.

Verified the parent chain, script digests, manifests and supplied SHA-256 values for [Part 1](https://github.com/Stratum-Research-Group/Exetasis-Peira/blob/642b74a4b93648a9fc69262c420a96f8d4754d18/docs/research-round121.md) and [Part 2](https://github.com/Stratum-Research-Group/Exetasis-Peira/blob/37c6e9e9ec273f559dc6b899b23301cb4e9396e4/docs/research-round121-part2.md). [Independent Windows replay](Exetasis-Peira-tests/round121_check.py) used the final module with two OpenBLAS threads for both scripts. [Output](Exetasis-Peira-tests/round121_check.txt) shows 55/55 unit tests and three successful 32-worker rounds, zero errors, p99 2.60–3.11 s. This resolves the local 24/32 reproducer. The requested 30 rounds per platform remain outstanding.

### Recovery and publication tests

[Fresh-process harness](Exetasis-Peira-tests/round121_interleaving.py) · [Observed traces](Exetasis-Peira-tests/round121_interleaving.txt) · [Worker implementation](https://github.com/Stratum-Research-Group/Exetasis-Peira/blob/37c6e9e9ec273f559dc6b899b23301cb4e9396e4/research_round121.py#L67-L265)

| Schedule | Outcome |
|---|---|
| A crashes after v1 memory replacement, A submits v2 | Correct. Memory and index both 0.51, journal revisions [1, 2]. |
| A crashes at the same point, B submits v2, A reconciles twice | Memory 0.51, index 0.30, journal revisions [2, 1]. Pending decisions and publication watermarks are session-scoped. Each session used its own required ledger with shared memory, checkpoint, decision DB and journal DB. |
| Defer v1, commit v2, resume v1 | Worker says v1 published and adds a second journal row for index version 1. The stale check occurs after the continuation branch. |
| Commit v1 and v2, retry v1 | Retry reports version 2 although the journal records v1 at version 1. The duplicate branch reads the current store version. |
| Defer at cap 1, restart with cap 1,000 on unchanged memory | Accepts with one reservation. The worker recomputes verification. It does not persist pending intervals or evaluated endpoints, and it recomputes the target from current memory. |

### A mathematical explanation for the pruning transition

Let $r=\sigma\sqrt d$ be document noise and $s$ the analogous query noise. Assume independent isotropic perturbations, unit centers, known clusters and a query drawn around a corpus center. In high dimension with fixed tile counts, a matching query-document dot product approaches $1/\sqrt{(1+r^2)(1+s^2)}$. For an unrelated tile, the query is nearly orthogonal to the center. Approximating the tile axis by the true center gives a cap upper bound near $r/\sqrt{1+r^2}$. The two cross at

$$r^2(1+s^2)=1.$$

With matched noise $s=r$, this predicts $r_*=\sqrt{(\sqrt5-1)/2}\approx0.78615$. This explains why 0.8 is interesting in Nick's generator. Empirical axes, extreme scores, finite dimension and cluster size can shift the observed crossover. This approximation is unsuitable as a hard search cutoff.

[Independent query sweep](Exetasis-Peira-tests/round121_geometry.py) · [Results](Exetasis-Peira-tests/round121_geometry.txt). Ten fresh seeds, 384D, 64 known tiles of 64 documents, 64 queries per condition per seed. All tile bounds covered their exact maxima in the pilot.

| Document noise r | Center query | Matched noise | Query noise 1.5 | Independent query |
|---|---:|---:|---:|---:|
| 0.6 | 98.44% | 98.44% | 32.70% | 0% |
| 0.8 | 98.43% | 46.10% | 0.007% | 0% |
| 1.0 | 53.04% | 0% | 0% | 0% |

These fractions use the exhaustive winner as a diagnostic threshold. Query quality strongly changes skippability even with the same index. Online latency remains unmeasured here.

### Remaining evidence against the original criteria

- **#1–4 and #10.** The original ordering, Windows and simple continuation cases passed. The three-write lifecycle reproduced, but still lacks the mixed retrieval and delayed-feedback controls. The table above gives the remaining integrity failures.
- **#5.** Reproduced 446/10,000 and the 4.81% upper bound. The [simulation](https://github.com/Stratum-Research-Group/Exetasis-Peira/blob/37c6e9e9ec273f559dc6b899b23301cb4e9396e4/research_round121_part2.py#L116-L142) draws independent Student-t statistics directly. It checks threshold spending under that null. It cannot establish the worker's error rate with adaptive retries, drift or correlated evidence.
- **#6–8.** The reported matched-noise curve reproduced. At 100k, directional scoring matched 20/20 winners, checking 3,308.55 rows on average. Local batch time was 144.8 ms vs 19.5 ms exhaustive. Packed codes plus metadata occupy 20.2 MB, 86.85% smaller than 153.6 MB. The script also holds original and decoded FP32 matrices of 153.6 MB each. Report peak working memory separately. SciFact and NFCorpus remain blocked offline.
- **#9.** Decay beat Hedge on frequent slow resets (0.1531 vs 0.1835), and neutral beat decay on rare fast changes (0.2500 vs 0.3684). Retain both controls.

### Round 122 | Recommended investigations

| # | Priority | Experiment and acceptance criterion |
|---|---|---|
| 1 | Critical | Bind every store to one owner and reject a second session before mutation, or make recovery and revision order store-wide. Test both crash orders with two ledgers. Require consistent memory, index and journal after two restarts. |
| 2 | Critical | Persist the base revision on deferral. Reject superseded revisions before verification. Where the base changed but the revision remains fresh, invalidate the old test and account explicitly for the new target. Require zero phantom journal entries. |
| 3 | Critical | Return the original committed response on replay. Retry v1 after 100 later writes and across restarts. Require unchanged version, allowance, decision record and journal. |
| 4 | Critical | Persist interval endpoints and work queue atomically. Repeat caps 1, 32 and 64 across process exits, including sample 345. Require 325 unique evaluations for that fixture and no repeated work or spending on unchanged evidence. |
| 5 | High | Run 30 contention rounds per OS with mixed shared and disjoint facts. Inject process exits at each durable boundary. Require serial equivalence and count all timeouts and retries alongside p99. |
| 6 | High | Compare direct Student-t controls with 10k sessions using actual probes and verification under drift, correlation mismatch and repeated deferrals. Report family-wise error bounds, power and abstention by condition. |
| 7 | High | Test the predicted curve on a two-dimensional r,s grid over 20 seeds, varying tile sizes and learned versus known centers. Estimate the 50% crossing with intervals. Include unrelated queries and measure tiles actually visited. |
| 8 | High | Benchmark streamed packed decoding against FP32 and the current predecoded implementation. Include resident peak, cold reads, deterministic ties and p95. Run held-out SciFact and NFCorpus with relevance labels when available. |
| 9 | High | Run a single read-only versus uninterrupted versus interrupted stream with retrieval and delayed corrections. Report harmful writes, relevance, sparse forecast loss, recovery time and replay parity before changing deployment status. |

## Rounds 119–120 | Finish pending writes before admitting the next revision

**AI Manifold decision.** Keep permanent autonomous writes in shadow mode. The original Round 118 reproducers now pass. A surviving writer can still overtake recovery on the same fact. Fix that ordering first.

Verified the four parent links, script digests, manifests and supplied result digests for [integrity](https://github.com/Stratum-Research-Group/Exetasis-Peira/blob/9e586af75a643badf3cc471a5a52b48c4b5061d9/docs/research-round119.md), [math](https://github.com/Stratum-Research-Group/Exetasis-Peira/blob/717032fd8dee2543f383c4aaac7c79a49ceca53a/docs/research-round119-math.md), [retrieval and forecasting](https://github.com/Stratum-Research-Group/Exetasis-Peira/blob/dade15c07d43772dcb5ea837a4f14c527f496211/docs/research-round119-final.md) and [Round 120](https://github.com/Stratum-Research-Group/Exetasis-Peira/blob/ea61ee2514e33a174e3684a66d6ec399d4ca8cc1/docs/research-round120.md). [Windows replay](Exetasis-Peira-tests/round120_check.py) with two OpenBLAS threads passed 55/55 unit tests. [Recorded output](Exetasis-Peira-tests/round120_check.txt) includes failures as well as successes.

### Three findings that affect integration

1. **Recovery order changes the answer.** Exit after v1 replaces memory. Let v2 publish on the same fact, then reconcile twice. Memory stays at 0.51, the index falls to 0.30 and journal revisions are [2, 1]. Recovering first yields 0.51 in both and [1, 2]. In [the worker](https://github.com/Stratum-Research-Group/Exetasis-Peira/blob/ea61ee2514e33a174e3684a66d6ec399d4ca8cc1/research_round119.py#L63-L217), the watermark guards memory while publication still uses the older saved target. Startup recovery alone misses a worker already running. [Test](Exetasis-Peira-tests/round120_interleaving.py) · [Trace](Exetasis-Peira-tests/round120_interleaving.txt)
2. **A deferred request stays deferred.** In the same trace, increasing the cap from 1 to 1,000 on an identical request replays the one-evaluation deferral. A fresh control accepts in two evaluations. The standalone interval cache works. The durable worker needs a continuation path.
3. **Windows contention failed locally.** The original collector aborted on a failed worker. I changed only the temporary Round 120 parent collector to drain all children and log errors. Disjoint rows gave 24 publications and 8 worker errors (Errno 36, resource deadlock avoided). Successful-worker p95 was 8.01 s. This shows failed requests, with no evidence of lost acknowledged writes. The hot row gave [7, 11, 32], 29 stale rejections and zero worker errors. Nick's 32/32 disjoint result remains valid for his run.

### Coverage of the 18 requests

| Items | What the evidence supports | Remaining question |
|---|---|---|
| 1–5 | Original crash cuts, ordinary replay, stale input, eight identity conflicts and 2/8 writers passed | Same-fact recovery ordering and portable 32-worker completion remain open |
| 6–7 | Reservation reuse and 325 unique evaluations at all three chunk sizes | Resume through the actual worker after restart and measure cumulative false acceptance |
| 8–10 | 13,921 → 13,468 evaluations. Local median batch time rose from 39.8 to 47.3 ms for two-sided DFS. Heterogeneous null gave 21/400, Wilson 3.46–7.89% | Four easy rejections do not establish accuracy near the cutoff. The interval includes 5% and higher rates |
| 11–13 | 50/50 matches at 10k, 500k random pairs without violations. Local directional batch 58.94 ms vs 2.84 ms exhaustive. Round 120 uses FP64 for both document and query arrays despite the FP32 table label | Measure 100k, ties, cold reads and actual resident bytes. The 80 kB metadata estimate assumes FP32 casts while bounds use FP64 |
| 14 | **Blocked offline** | SciFact and NFCorpus relevance transfer remains unmeasured |
| 15–17 | Periodic won 5/16 cells, Hedge 2/16. Fixed share reduced reset loss from 0.21154 to 0.19204 but raised stable loss from 0.07167 to 0.08453. Neutral beat decay in four sparse cells | Test the full expert set under sparse feedback and measure recovery time |
| 18 | Two writes to different facts survived one interruption | Mixed retrieval, delayed corrections, same-fact crashes and read-only controls remain open |

### New geometric control

[Spread sweep](Exetasis-Peira-tests/round120_geometry.py) · [Results](Exetasis-Peira-tests/round120_geometry.txt). Held the underlying Gaussian draws fixed at 10k documents, 384 dimensions, 64 known clusters and 100 queries. For unit tile axis u, minimum document cosine c and query cosine s, the spherical cap upper bound is 1 when s ≥ c, otherwise sc + √((1−s²)(1−c²)). Applied a 1e−6 cushion and checked every pair against exhaustive FP64 scores.

| Coordinate noise σ | Ball tiles skippable | Spherical cap tiles skippable |
|---|---:|---:|
| 0.10 | 0% | 0% |
| 0.05 | 0.016% | 0.016% |
| 0.04 | 56.97% | 59.08% |
| 0.03 | 98.44% | 98.44% |

These are retrospective fractions using the exhaustive winner as threshold. The single-seed result motivates measuring cluster tightness before choosing a search method. It gives no latency guarantee.

### Round 121 | Recommended experiments for Nick

| # | Priority | Experiment and acceptance criterion |
|---|---|---|
| 1 | Critical | Under the transaction lock, drain pending decisions before fresh verification. Persist base revision and enforce publication order. Reproduce both schedules above with identical final values, [1, 2] and one allowance per request. |
| 2 | Critical | Kill at decision, memory, checkpoint, journal and completion boundaries while another writer waits. Include same and different sessions sharing a store. Require serial equivalence after two restarts and prevent reads of mixed generations. |
| 3 | Critical | Use a bounded lock wait with backoff and explicit retryable outcomes. Run 30 paired Windows/Linux contention rounds. Collect every child before cleanup. Report all failures, p99 and eventual 32/32 distinct publications after idempotent retries. |
| 4 | Critical | Store deferred interval state with evidence identity, policy, base revision and allowance. Restart at caps 1, 32 and 64. Match uninterrupted decisions and unique evaluations. Invalidate stale bases and account separately for fresh evidence. |
| 5 | High | Simulate 10,000 independent null sessions with drift, repeated deferrals and fresh evidence. Measure any false write per session with one-sided bounds. Include near-cutoff high-precision references, power and deferrals. |
| 6 | High | Cross dimensions 64, 128, 384 and 768 with fixed σ√d, 20 seeds and learned versus known clusters. Measure actual tiles visited, recall and p95 latency. Fit a search fallback on separate validation queries. |
| 7 | High | Benchmark 10k and 100k with typed FP32 and FP64 references, rounded metadata, duplicates and near ties. Include decoding, backing reads, side data and peak bytes. Require preserved tie order and report the latency crossover. |
| 8 | High | When corpora are available, freeze the search policy and run SciFact and NFCorpus with labels. Report Recall@10, nDCG@10, winner agreement and paired query intervals separately. |
| 9 | High | Test all experts with delayed rare labels, hidden phase changes and stable controls. Measure excess Brier loss, steps to recovery and false resets. Changing future labels must leave earlier predictions unchanged. |
| 10 | High | Replay one stream of queries, corrections, interrupted writes and delayed labels against read-only and uninterrupted controls. Require recovery parity and report harmful writes, relevance, latency and bytes before reconsidering autonomous publication. |

## Round 118 | Concurrent writers passed. Identical retries can leave memory and index apart

**AI Manifold decision.** Keep permanent autonomous writes in shadow mode. Fix replay in the integrated worker before adding more writers. Continue retrieval and forecasting independently. This review covers Exetasis-Peira only.

### Independent checks

Verified [2a77236](https://github.com/Stratum-Research-Group/Exetasis-Peira/blob/2a77236314833c9928b90b16ff48351d6d571d94/docs/research-round118.md), its parent, the script digest and the result against the supplied digest and manifest. [Replay](Exetasis-Peira-tests/round118_check.py) and [output](Exetasis-Peira-tests/round118_check.txt) reproduce 54/54 unit tests and Q1, Q2, Q3 and Q5 excluding timing and allowing either writer to go first. The two distinct writes survived in reverse order here. Only acceptance published in the clean three-decision test.

**Recovery failure in [the integrated worker](https://github.com/Stratum-Research-Group/Exetasis-Peira/blob/2a77236314833c9928b90b16ff48351d6d571d94/research_round118.py#L66-L144).** The [fault test](Exetasis-Peira-tests/round118_extra.py) uses temporary stores and exits a child immediately after file replacement. With proposal e₁ and probe targets 0.3X, the initial move from 0 to 0.3 passes. Retry starts at 0.3 and tests a different destination, 0.7 × 0.3 + 0.3 = 0.51. The gate rejects before the idempotent publication code runs. A file lock serializes writers but cannot finish an interrupted transaction.

| Intervention | Observed after retry | Consequence |
|---|---|---|
| Exit after memory replacement | Memory 0.3, index 0, version 0, empty journal | Persistent divergence |
| Exit after checkpoint replacement | Both 0.3, version 1, empty journal | Missing publication record |
| Ordinary successful call then retry | Accept then reject, version 1, one record | Conflicting response for one request |
| Separate stale test with targets 0.8X, v2 then v1 | Journal revisions [2, 1], index version 2, value unchanged | Older revision earned a publication without applying its update |

[Observed traces](Exetasis-Peira-tests/round118_extra.txt). These are deterministic process-exit and ordering tests on Windows. Power-loss durability and other platforms remain untested.

**Interval verification.** Two-sided pruning saved 188 of 2,934 evaluations (6.4%) at equal acceptance counts (82/500). Sample 345 still needed 325. Local wall time increased from 132.5 to 141.6 ms in one replay. Timing needs replication and equal counts alone cannot establish identical decisions.

**Retrieval.** [CPU ONNX replay](Exetasis-Peira-tests/round118_embeddings.py) on the parent corpus of 567 paragraphs [reproduced](Exetasis-Peira-tests/round118_embeddings.txt) 2,662 → 2,114 FP32 checks, maximum 53 → 45 and 480/480 FP32 winners. Only 410/480 winners were the source paragraph. Fixed top four also matched every winner with 1,920 checks here, without a stopping guarantee. Fixed top two missed one. Three prefixes share each source. The directional calculation uses decoded vectors, FP64 metadata and a numerical cushion.

**Forecasting.** Hedge wins 2 of 16 cells against all four alternatives, both frequent irregular cells. Periodic wins six, neutral four, decay three and the half blend one. On frequent slow resets, Hedge improves periodic loss from 0.35447 to 0.15927 but decay reaches 0.14047. Preserve all controls.

### Round 119 research recommendations for Nick

Start with 1–4. Run 7–18 independently on frozen inputs. These are proposed tests and pass criteria. Save per-case decisions, seeds, timings, environment, script and result hashes. Use paired comparisons with uncertainty over independent streams or source documents.

| # | Priority and question | Experiment and decision criterion |
|---|---|---|
| 1 | Critical · Durable decision | Persist the accepted target, base version, payload identity and allowance before changing memory. Replay the three retry cases above twice. Require the same response, one reservation, one version and one journal row. |
| 2 | Critical · Stale revisions | Check the existing request first and enforce a per-fact revision watermark under lock for new requests. Shuffle v1–v5 with duplicates and concurrent writers. Require zero stale publications and monotone accepted revisions. |
| 3 | Critical · Recovery before reads | Stop workers at every durable boundary and restart without client retries. Reconcile pending decisions before exposing reads. Compare memory, index, journal and ledger with a serial reference after a second restart. |
| 4 | Critical · Request identity | Derive the identity inside the worker from canonical typed inputs including fact, revision, proposal, probes, groups and policy. Vary each field under a reused ID. Require conflict before mutation and stable replay for identical inputs. |
| 5 | High · Contention | Cross 2, 8 and 32 workers with hot-row and disjoint workloads on Windows and Linux. Record p99 waits, starvation and throughput. Every acknowledged write must appear in a legal serial history. |
| 6 | High · Deferred evidence | Retry identical capped evaluations and separately add fresh probes. Freeze the original evidence for resume. Require no double spending on continuation and separately accounted risk on new tests. Measure family-wise false acceptance. |
| 7 | High · Resumable intervals | Persist pending intervals and evaluated endpoints at caps 32, 64 and 128. Resume sample 345 and fresh rotations. Match uninterrupted decisions with no repeated endpoint work. |
| 8 | High · Pruning cost | Compare right-only, two-sided and widest-uncertainty-first splitting over 30 randomized paired runs. Require per-draw agreement, report deferrals, p95 evaluations and p95 wall time separately. |
| 9 | High · Numerical boundaries | Sweep nearly dependent probe columns, rescalings and correlations approaching one. Compare margins against high-precision checks near rank changes. Defer unresolved intervals and retain every false acceptance as a regression. |
| 10 | High · Correlation mismatch | Simulate batch-specific and drifting correlations with unequal group sizes under null and alternative. Report false accepts with binomial bounds, power and deferral by layout. Explicitly identify where the common-correlation assumption fails. |
| 11 | High · Retrieval cost | Compare FP32, fixed top four and both adaptive bounds at 567, 10k and 100k distinct documents. Include packed codes, side data, backing store, decoding, sorting and cold reads. Require measured latency gains at matched agreement. |
| 12 | High · Block pruning | Compute conservative tile maxima and visit promising tiles first. Sweep 32–512 rows per tile. Compare skipped blocks, bytes read and p95 time against full bound sorting with identical tie handling. |
| 13 | High · Finite precision | Test duplicate vectors, near ties, small norms and rounded scales. Derive an outward error allowance for each accumulation mode. Require zero upper-bound violations and deterministic smallest-ID ties against exhaustive search. |
| 14 | High · Relevance transfer | Freeze choices on reports and evaluate full SciFact and NFCorpus queries with relevance labels. Separate exact agreement from Recall@10 and nDCG@10. Stratify by FP32 winner gap and bootstrap by query. |
| 15 | High · Strongest forecast baseline | Compare all five predictors on every cell over fresh seeds. Track excess Brier loss against each fixed expert and a validation-selected policy. Require improvement on held-out streams before changing defaults. |
| 16 | High · Phase recovery | Compare fixed-share Hedge and a periodic bank with partial weight resets driven by observed delayed losses. Hide reset times. Measure recovery steps and false resets on stable off-grid periods. |
| 17 | Medium · Sparse feedback | Cross audit rates, missing labels and out-of-order delays. Score saved issue-time predictions. Require identical predictions under changes to future labels and report rare-fast loss relative to neutral 0.25. |
| 18 | Medium · Integrated shadow run | Combine accepted writes, delayed corrections, retrieval and forced restarts on one event stream. Compare with read-only and uninterrupted controls. Require replay parity and report relevance, harmful writes, tail latency and total bytes before any deployment decision. |

## Round 117 | Identical retries recover. Distinct concurrent writes can still be lost

**Manifold decision.** Keep permanent autonomous writes in shadow mode. The SQLite journal resolves the duplicate-log case. The next requirement is that every acknowledged update remains visible when different workers write at the same time.

I checked the parent, script digest, artifact hash and manifest at [1aa73c3](https://github.com/Stratum-Research-Group/Exetasis-Peira/blob/1aa73c39b7ad7f467ccc49e2448dd4f936825585/docs/research-round117.md). All 54 Windows tests passed. Q1, Q2, Q3 and Q5 reproduced. The independent MiniLM ONNX replay matched the reported adaptive rerank counts and FP32 winners on 567 candidates. Timings are machine-specific.

[Replay](Exetasis-Peira-tests/round117_check.py) · [Output](Exetasis-Peira-tests/round117_check.txt) · [Concurrency, interval and temporal pilots](Exetasis-Peira-tests/round117_extra.py) · [Measurements](Exetasis-Peira-tests/round117_extra.txt) · [Retrieval experiment](Exetasis-Peira-tests/round117_embeddings.py) · [Retrieval results](Exetasis-Peira-tests/round117_embeddings.txt)

### Round 118 Q1 · Critical · Serialize distinct writers across processes

The same-key crash recovery passed with two and eight workers. The sequential equal-array conflict test passed too. I then used two separate processes running the [Round 117 worker](https://github.com/Stratum-Research-Group/Exetasis-Peira/blob/1aa73c39b7ad7f467ccc49e2448dd4f936825585/research_round117.py) with different document IDs. A barrier paused each immediately before checkpoint replacement, after both had validated the old snapshot. Both exited successfully.

| Durable state | Observed |
|---|---|
| Journal | Two distinct updates, both claiming version 1 |
| Memory, first coordinate of rows 0 and 1 | 0.3 and 0.3 |
| Reloaded index, same coordinates | 0.0 and 0.3 |
| Persisted keys | Only test:doc1 |

The destination lock is local to one process. Atomic replacement protects an individual file write but leaves a gap between validation and replacement. This is a deterministic failure schedule, not a rate estimate.

**Experiment.** Use one process-safe transaction or writer authority for version allocation and committed updates. Treat snapshots as recoverable projections of durable committed records. If using a file lock, cover reload, parent validation, replacement and conflict handling. Never acknowledge a stale save as a successful publication. Repeat the barrier test for distinct rows, competing revisions of one row and identical retries. Crash between each durable step. Require either both updates to survive at distinct versions or an explicit conflict with no success record for the losing writer. Verify all acknowledged keys, vector contents and version order after reload.

### Round 118 Q2 · Critical · Join reservation, verification and publication

Q2 correctly rejected the marginal statistic at 0.025 and accepted a strong second revision at the next allowance. The Q1 recovery worker still resolves with a fixed true decision. Q2 writes a journal entry separately. Test the complete path in one worker.

Derive the intended delta from the loaded prior, reserve for the immutable request and pass the actual allowance into the interval verifier. Persist the decision with the prior version and evidence identity. On a concurrent change, revalidate before committing. Distinguish a retry from a new statistical test. Exercise accept, reject and defer, including the Q3 work limit. Require publication only for an accepted, current decision. Compare uninterrupted and restarted runs against an independent event history.

### Round 118 Q3 · High · Bound the prediction from both ends

Sample 345 accepts after 335 evaluations. A positive partial bound at the 300-call limit cannot clear the remaining intervals. Return a separate unresolved status and retain the pending work for resumption.

I tested a second lower bound using the left endpoint residual. For diagonal precision matrices $W_a\ge W_r\ge W_b$, fixed identifiable rank, $e_a=y-X\theta_a$ and $R_r$ the minimized weighted residual sum of squares, define

$$
D_a=\min\left(\sqrt{R_a-R_b},\ \|W_b^{-1/2}(W_a-W_b)e_a\|_2\right).
$$

The normal equations give $G_r(\theta_r-\theta_a)=X^\top(W_r-W_a)e_a$ with $G_r=X^\top W_rX$. Weighted projection bounds the drift in prediction by $h_bD_a$, where $h_b^2=x^\top G_b^{-1}x$. The first term follows from $L_r(\theta_a)-R_r\le R_a-R_b$. Take the larger of the existing right-end lower bound and the left-end expression $t_a-h_b(D_a+c\sqrt{R_a/\nu})$, with $t_a$ the predicted shift after the update offset and $c$ the Student cutoff.

Across the same 500 rotated draws at beta 0.19 and cap 1,000, both variants accepted 82. Total evaluations fell from 2,934 to 2,746, p95 from 28 to 25 and sample 345 from 335 to 325. The added arithmetic may offset the savings. Test wall time, per-sample agreement, floating-point slack and rank changes before adopting. Compare resuming the 300-call search with restarting at a larger cap.

### Round 118 Q4 · High · Tighten the INT4 shortlist with residual direction

The adaptive method recovered the FP32 winner in 480/480 cases. Correct source retrieval was 410/480 across three prefixes of the same 160 paragraphs. All 567 compressed vectors were scored per query. The reported fraction describes FP32 reranking only.

For unit decoded direction $z$, write the original vector as $d=cz+e$, where $c=z^\top d$ and $e$ is perpendicular to $z$. Given $s=q^\top z$, use

$$
q^\top d\le cs+\|e\|_2\sqrt{\max(0,\|q\|_2^2-s^2)}.
$$

| Prefix | Round 117 mean checks | Directional mean | Maximum, old → new |
|---|---:|---:|---:|
| 30% | 7.044 | 5.994 | 53 → 45 |
| 60% | 4.825 | 3.763 | 29 → 26 |
| 90% | 4.769 | 3.456 | 29 → 26 |

FP32 checks fell from 2,662 to 2,114, **20.6% fewer**, with all 480 winners preserved. P95 stayed at 30, 26 and 26. The pilot used FP64 bound calculations and a provisional 0.00005 cushion. It does not certify finite-precision safety or wall-clock speed.

**Experiment.** Compare fixed top four, the original bound and the directional bound. Account for coefficient storage, normalization, sorting, packed decoding and FP32 backing reads. Test outward rounding for both signs of the approximate score, unequal query norms and deterministic tie handling. Check every bound against exhaustive scoring on near ties and an independent corpus. Report end-to-end p95, bytes read and exact winner disagreements.

### Round 118 Q5 · High · Detect when periodic prediction stops working

Both reported age-predictor runs reproduced. In a separate 60-stream pilot per regime, I used a bank of 21 reversal periods and 32 phases per period, updating each fact's hypothesis weights only on audit arrival using its issue time. The simulation assumed 10% label noise. Neither 150 nor 750 was on the period grid.

| Frequent facts, MSE | Last-label decay | Periodic model | Equal blend |
|---|---:|---:|---:|
| Period 150 | 0.28678 | 0.23814 | 0.19034 |
| Period 750 | 0.11883 | 0.06940 | 0.07977 |
| Period 750, phase flip at 600 | 0.14047 | 0.35447 | 0.18849 |
| Irregular reversals, mean 750 | 0.11415 | 0.21518 | 0.12620 |

The periodic model also lost to neutral on rare period-150 facts at 0.28030. Keep it experimental. Compare fixed posterior weights, a change-point reset and a mixture that can revert to age, decay or neutral using delayed losses. Vary noise, phase resets and period jitter without exposing changes to the policy. Freeze selection on development streams. Require paired gains on regular streams and quantify worst-window loss, recovery time and rare-fact regressions on irregular ones.

## Round 116 | Sequential recovery holds. Concurrent retries can duplicate the log

**Manifold decision.** Retain the tighter interval bound for shadow evaluation. Keep autonomous permanent writes disabled pending concurrent recovery and enforcement of the actual ledger allowance. The INT4 shortlist merits a larger test with measured backing-store costs.

I verified the parent, script digest, manifest and result hash at [6eddd54](https://github.com/Stratum-Research-Group/Exetasis-Peira/blob/6eddd54a07dfac42fcfad8823029a8d614b2ec50/docs/research-round116.md). All 52 Windows tests passed. Q1, Q2, Q3 and Q5 reproduced excluding timing. Independent MiniLM ONNX scoring reproduced Q4's top-four agreement and gold counts. The additional retrieval experiment used precomputed exact scores and measures accuracy only.

[Replay](Exetasis-Peira-tests/round116_check.py) · [Output](Exetasis-Peira-tests/round116_check.txt) · [Concurrency, allowance and temporal tests](Exetasis-Peira-tests/round116_extra.py) · [Measurements](Exetasis-Peira-tests/round116_extra.txt) · [Embedding replay](Exetasis-Peira-tests/round116_embeddings.py) · [Retrieval results](Exetasis-Peira-tests/round116_embeddings.txt)

### Round 117 Q1 · Critical · Make publication and log reconciliation safe under concurrent retries

The original interruption now survives two sequential retries at one version, one reservation and one log entry. I repeated the checkpoint-to-log interruption and started two recovery processes. A barrier paused both after checking for a missing log entry and before appending. Both completed. The index stayed at version 1 and the ledger held one reservation, but the log contained **two records**.

A second reproduction opens two snapshots from the same parent. Writers A and B publish identical arrays under different keys. Both saves return version 1. Only A's key survives reload. The [checkpoint comparison](https://github.com/Stratum-Research-Group/Exetasis-Peira/blob/6eddd54a07dfac42fcfad8823029a8d614b2ec50/manifold_v2.py) checks the arrays and version without including the committed-key map.

**Test for Nick.** Make a transactional publication record authoritative with a unique session and operation key. Derive the append-only export from committed records. Include the canonical key map in snapshot identity and serialize the read, compare and replace across processes. Specify how equal-content writes with different keys merge or conflict. Require every acknowledged key to survive reload. Run 2 and 8 workers with identical retries, competing distinct writes, stale parents and interruptions before and after log reconciliation. Assert one record per logical publication and no acknowledged key loss. Preserve loading of older checkpoints explicitly.

### Round 117 Q2 · Critical · Reserve before evaluating the committed update

The memory and index both expose 0.3 in the published case. The [driver](https://github.com/Stratum-Research-Group/Exetasis-Peira/blob/6eddd54a07dfac42fcfad8823029a8d614b2ec50/research_round116.py) evaluates that example with default alpha 0.05 and passes a fixed acceptance flag to the worker. The worker then reserves its allocation. The first allowance is 0.025. With five singleton probes, four residual degrees of freedom and a statistic of 2.5, I reproduced acceptance at 0.05 and rejection at 0.025.

**Test for Nick.** Reserve first, derive the intended committed vector from the versioned prior, then evaluate that exact delta using the returned allowance. Persist the decision, evidence identity and prior version. Distinguish the document ID from the update ID so two legitimate revisions of one document can both commit. Exercise accept, reject, defer and a stale-version race. Require zero publications for rejection or deferral, no fresh test on replay and equality between the verified value and the served value.

### Round 117 Q3 · High · Characterize the remaining deferral and numerical limits

The tighter bound reduced deferrals from 50 to 1 across 3,000 draws. No interval acceptance was denied by the 2,001-point diagnostic grid. This comparison is directional. At beta 0.19 on the rotated design the grid accepted 82, the tighter verifier accepted 81 and one case deferred. The grid cannot establish continuous correctness.

**Test for Nick.** Save the unresolved sample and replay with evaluation caps of 100, 300, 1,000 and 3,000. Record interval widths, rank, smallest retained singular value, slack, endpoint margins and the two drift bounds. Check near-singular and zero-padded designs at actual ledger alphas. Use higher precision on ambiguous cases. Report accept versus reject, reject versus accept and defer separately. Retain deferral where coverage, rank or numerical sign remains uncertain.

### Round 117 Q4 · High · Find the smallest reliable INT4 shortlist

I held the original 160 queries per prefix fixed and expanded the candidate pool to all 560 eligible held-out paragraphs from the same report collection. These are 480 queries from 160 source paragraphs.

| Prefix | INT4 agrees at rank 1 | FP32 winner in top 2 | In top 4 | Correct after reranking |
|---|---:|---:|---:|---:|
| 30% | 155 | 159 | 160 | 123 |
| 60% | 145 | 160 | 160 | 142 |
| 90% | 160 | 160 | 160 | 146 |

Top-four FP32 agreement was **480/480**. Correct source retrieval was **411/480**. Storing both formats takes 1,730 bytes per document before metadata, versus 1,536 for FP32 alone. The 194-byte candidate representation saves hot memory when the FP32 backing is accounted for separately.

**Test for Nick.** Compare fixed K of 1, 2, 4 and 8 with a shortlist selected by score uncertainty. For unit query $q$, decoded vector $\hat d_i$ and original $d_i$, the dot-product error is bounded by $\|d_i-\hat d_i\|_2$. Store an upward-rounded bound per document. Rerank candidates whose upper score can still exceed or tie the best exact score seen. Count all extra bytes, reads, candidate comparisons and fallback scans. Compare with a calibrated score-gap heuristic on a separate corpus with distinct documents. Report FP32 agreement, gold accuracy, cold and warm p95, and memory by tier. Round 116 timed only reranking after the shortlist was built.

### Round 117 Q5 · High · Condition delayed evidence on age

I added a per-fact predictor to the same crossed simulator. It saves the last label $z$ and its age bin at prediction time. Each returning audit contributes signed agreement with that saved label, even if it arrives too late to replace current state. With 50-step bins and eight neutral prior observations, predict

$$
p=\tfrac12+(z-\tfrac12)\frac{\sum(2z-1)(2y_{\rm audit}-1)}{8+n}.
$$

The pilot uses no period labels. The first two numeric columns are pooled MSE on the original 40 streams. The final column gives the new predictor's mean and approximate 95% half-width across 100 fresh streams.

| Cell | Last-label decay | Age predictor | Fresh streams |
|---|---:|---:|---:|
| Frequent, 150 | 0.31288 | 0.24161 | 0.23285 ± 0.00395 |
| Rare, 150 | 0.37473 | 0.24885 | 0.24952 ± 0.00277 |
| Frequent, 750 | 0.14774 | 0.17608 | 0.15969 ± 0.00676 |
| Rare, 750 | 0.14975 | 0.22066 | 0.22089 ± 0.00572 |

There is a promising fast, frequent regime. The fast rare interval includes neutral 0.25, and decay still wins on both slow cells. Compare neutral, age, signed and decay experts using only delayed feedback. Score each unique audit once. Test unseen periods, drift, duplicate deliveries and changing label noise. Freeze selection on development streams and require a paired improvement over neutral on fast facts while preserving the better slow baseline within 0.005.

## Round 115 | The interval bound works on the narrow dip. Publication retries still need protection

**Manifold decision.** Retain the interval verifier for shadow evaluation. Keep autonomous permanent writes disabled. The ledger deduplicates reservations, but the Round 115 worker can publish the same accepted request repeatedly. Prioritize recovery before optimizing latency.

I verified the parent, script digest, manifest and result hash at [3fafac4](https://github.com/Stratum-Research-Group/Exetasis-Peira/blob/3fafac470ef4d8c52843f60fc0a08b27195482ef/docs/research-round115.md). All 50 Windows tests passed. Q1, Q2, Q4 and Q5 reproduced excluding timings. An independent ONNX MiniLM replay matched the raw and normalized top-1 counts for all 18 prefix and format combinations. The narrow dip was rejected in nine evaluations. The 101-point search missed it again.

[Replay](Exetasis-Peira-tests/round115_check.py) · [Output](Exetasis-Peira-tests/round115_check.txt) · [Recovery and bound experiments](Exetasis-Peira-tests/round115_extra.py) · [Measurements](Exetasis-Peira-tests/round115_extra.txt) · [Embedding replay](Exetasis-Peira-tests/round115_embeddings.py) · [Retrieval measurements](Exetasis-Peira-tests/round115_embeddings.txt)

### Round 116 Q1 · Critical · Recover from durable state alone

The published twin matches at its selected interruption points. Its driver precomputes decisions in a separate ledger, knows the injected crash stage and selectively repairs the run. The worker saves the index before appending the publication log. I terminated a separate process immediately after that save, then submitted the same accepted request twice through the unchanged worker.

| State | Index version | Log entries | Ledger reservations |
|---|---:|---:|---:|
| After exit between checkpoint and log | 1 | 0 | 1 |
| First retry | 2 | 1 | 1 |
| Second retry | 3 | 2 | 1 |

The vector content stayed constant. The extra versions and records violate once-only publication. This is a reproducer against the benchmark worker. It does not establish a failure of SQLite reservation uniqueness.

**Next test.** Persist an idempotency key with the published snapshot or make one transactional journal authoritative and rebuild the index from it. On restart, reconcile the key and committed version before publishing. Run the same recovery entry point at every failure point without giving it the crash label. Include concurrent identical retries and conflicting payloads. Require one visible version change, one recoverable publication record and one reservation per accepted ID. Reject and defer must leave the index unchanged.

### Round 116 Q2 · Critical · Verify the exact value that gets published

In my single-record test, initial memory was zero and the first proposal coordinate was one. Provisional resolution stored 0.3 while the index stored 1.0. The twin compares each store against its own counterpart, so both runs can agree while exposing different values. The published gate also evaluates a scalar example separately from the four-dimensional vector used by the worker.

Define whether the index represents committed memory or the raw proposal. If it serves committed memory, derive the candidate from the current version, pass the actual vector delta and worker reservation to the gate, resolve once and publish the committed value. If the representations intentionally differ, define and test the transform. Bind document ID, prior version, evidence snapshot, policy, proposal and result. Test a stale update and a near-threshold decision where changing the multiplier reverses the gain. Verify reads across both stores after every restart.

### Round 116 Q3 · High · Tighten the interval bound using the endpoint residual

Let $W_r$ be the diagonal precision matrix, $G_r=X^\top W_r X$, $e_b=y-X\theta_b$, $R_r$ the minimized weighted residual sum of squares and $h_r^2=x^\top G_r^{-1}x$. On the same fixed full-rank basis as Round 115, for $a\le r\le b$ the normal equations give

$$
G_r(\theta_r-\theta_b)=X^\top(W_r-W_b)e_b.
$$

Cauchy–Schwarz and the norm of the weighted least-squares projector give

$$
|x^\top(\theta_r-\theta_b)|\le h_b \left\|W_r^{-1/2}(W_r-W_b)e_b\right\|_2
\le h_b \left\|W_a^{-1/2}(W_a-W_b)e_b\right\|_2.
$$

The second inequality follows entrywise since $(w-w_b)/\sqrt{w}$ increases for $w\ge w_b>0$. Replace only the original drift term $\sqrt{R_a-R_b}$ inside the parentheses by the smaller of that term and the final residual norm. Keep the Student uncertainty term unchanged.

I compared both formulas with the same solver, 300-evaluation limit and Round 115 stress draws. Counts are accept / reject / defer.

| Beta | Original | Tighter | Evaluations p95, original → tighter |
|---|---|---|---|
| 0.15 | 18 / 480 / 2 | 20 / 480 / 0 | 2 → 2 |
| 0.19 | 147 / 337 / 16 | 162 / 338 / 0 | 127.1 → 32.05 |
| 0.25 | 423 / 68 / 9 | 432 / 68 / 0 | 89.35 → 31.05 |

No tighter-bound acceptance disagreed with a 2,001-point grid in these 1,500 draws. The grid is a diagnostic. Two additional zero-gain proposals were accepted. Evaluate fresh rotations, near-singular inputs, rank changes, heterogeneous noise and numeric precision before adoption. Record disagreement, null risk, power, deferrals and wall time. Keep the original bound as a control and defer on unstable coverage. The derivation assumes fixed rank and exact arithmetic.

### Round 116 Q4 · High · Measure what an INT4 shortlist preserves

The 160 fit paragraphs actually used came from 20 of the 56 eligible fit reports. Evaluation used 18 other reports. Packed INT4 used 31,040 bytes for 160 documents including scales. The following compares normalized INT4 retrieval with the FP32 winner, which can itself be wrong.

| Prefix | INT4 and FP32 agree at rank 1 | FP32 winner in INT4 top 2 | In top 4 | INT4 / FP32 correct |
|---|---:|---:|---:|---:|
| 30% | 156/160 | 159/160 | 160/160 | 124 / 125 |
| 60% | 145/160 | 160/160 | 160/160 | 143 / 142 |
| 90% | 160/160 | 160/160 | 160/160 | 147 / 147 |

At 60%, fifteen predictions differ despite only one net hit difference. Compare packed INT4 alone, INT8 and INT4 with 2, 4 or 8 candidates rescored from a separately costed source. The pilot reused already computed FP32 scores. Charge the backing store or re-encoding cost, memory traffic and p95 latency. Repeat on larger independent corpora, tracking gold recall, FP32 agreement and paired regressions separately.

### Round 116 Q5 · High · Restore matched temporal baselines

Round 115's decay is a normalized average of past labels. The earlier decay moved the last label toward 0.5 as it aged. The new signed predictor also differs from the earlier age-bin model. I reintroduced last-label decay and neutral predictions on the same held-out streams. These means pool observations, whereas Nick averages stream means.

| Predictor | Frequent MSE | Rare MSE |
|---|---:|---:|
| Round 115 decay | 0.24106 | 0.29505 |
| Round 115 signed | 0.21106 | 0.30695 |
| Selective | 0.23642 | 0.29682 |
| Last-label decay | 0.21820 | 0.25369 |
| Neutral | 0.25000 | 0.25000 |

Keep neutral available for sparse evidence. Cross fact frequency with reversal period so rarity and period vary independently. Initialize signed predictions at neutral before the first label. Compare scoring all unique delayed outcomes against dropping stale outcomes from scoring, while keeping the latest state monotonic. Count switches in both directions. Freeze on separate streams and report paired intervals by frequency and period. Require a rare-fact improvement over neutral before recommending a switch.

## Round 114 | The rank fix holds. A narrow rejection still escapes the search

**Manifold decision.** Keep permanent writes in shadow mode. Prioritize a bound over the entire correlation interval. For retrieval, use unprojected 384D INT8 as the baseline and investigate packed 4-bit storage.

I checked the parent, script digest, result SHA-256 and manifest at [10469e4](https://github.com/Stratum-Research-Group/Exetasis-Peira/blob/10469e49ef91e025da3dfe67cdaa96d4cf0e6fab/docs/research-round114.md). All 47 Windows tests passed. Zero padding preserved the margin exactly. I reproduced all four linear calibration rows and all five retrieval configurations, using the official MiniLM ONNX model for retrieval. My 50-call two-thread latency was 8.04 ms median and 10.20 ms p95, versus Nick's 7.51 and 8.44 ms.

[Replay](Exetasis-Peira-tests/round114_check.py) · [Output](Exetasis-Peira-tests/round114_check.txt) · [Embedding and packing experiment](Exetasis-Peira-tests/round114_embeddings.py) · [Retrieval results](Exetasis-Peira-tests/round114_embeddings.txt) · [Search counterexample and interval prototype](Exetasis-Peira-tests/round114_extra.py) · [Inputs and measurements](Exetasis-Peira-tests/round114_extra.txt)

### Round 115 Q1 · Critical · Bound every interval before accepting

I constructed a full-rank, seven-batch stress case with sizes 1, 2, 4, 8, 32, 256 and 2,048. I selected the response near the decision boundary to expose the numerical failure. This establishes a disagreement, not its frequency in deployment.

| Same input | Correlation returned or tested | Signed gain margin | Decision |
|---|---:|---:|---|
| Default grid and local refinement | 1 | +0.00005613 | Accept |
| Direct evaluation | 0.002 | −0.00005613 | Reject |
| 1,001 points and refinement | 0.004522 | −0.00032833 | Reject |

Refining only around the best sampled point misses the dip between 0 and 0.01. The attached prototype rejected this case after nine evaluations.

**Derivation for Nick.** Project each batch output onto the unit update direction, giving scalar response $y$. Work on a fixed full-rank identifiable basis with design $X$, covered target $x$, $B$ batches and $\nu=B-\mathrm{rank}(X)>0$. Set $W_r=\mathrm{diag}([r+(1-r)/n_i]^{-1})$, $G_r=X^\top W_r X$, and let $\theta_r$ minimize $L_r(\theta)=(y-X\theta)^\top W_r(y-X\theta)$. Write $R_r=L_r(\theta_r)$ and $h_r=\sqrt{x^\top G_r^{-1}x}$. For $a\le r\le b$, the weights decrease, so $R_b\le R_r\le R_a$ and $h_r\le h_b$. Weighted least squares gives

$$
\|\theta_r-\theta_b\|_{G_b}^2=L_b(\theta_r)-R_b\le R_a-R_b.
$$

By Cauchy–Schwarz, a lower bound on the directional decision margin throughout the interval, in units of gain divided by $2\|\delta\|$, is

$$
x^\top\theta_b-u^\top m-\|\delta\|/2
-h_b\left(\sqrt{R_a-R_b}+t_{\nu,1-\alpha}\sqrt{R_a/\nu}\right),
\qquad u=\delta/\|\delta\|.
$$

Reject on any observed nonpositive margin. Clear an interval only if its bound is positive with numerical slack. Bisect unresolved intervals and defer at the work limit. The inequality assumes exact arithmetic and fixed rank. The floating-point prototype uses a heuristic tolerance. Defer on unstable ranks or coverage and test roundoff separately.

### Round 115 Q2 · High · Measure power, abstention and cost together

On the same design with 500 fresh Gaussian draws per row and true correlation 0.25, the prototype used a 300-evaluation cap.

| Beta | Accept | Reject | Defer | Dense grid accepts | Median evaluations |
|---|---:|---:|---:|---:|---:|
| 0.15, zero gain | 18 | 480 | 2 | 20 | 2 |
| 0.25, useful | 445 | 52 | 3 | 448 | 9 |

No prototype acceptance was rejected by the dense grid in this pilot. A finite grid remains a diagnostic. Across independent rotations, leverage patterns, batch sizes and near-singular cases, compare current search, interval subdivision and known correlation. Count deferrals separately. Report useful-write power, false acceptance, evaluations and p95 latency with 1, 2 and 4 workers. Include the original Round 114 design, where at beta 0.19 the search accepted 20.00% versus 31.52% at known correlation.

### Round 115 Q3 · High · Compare packed retrieval under a total storage budget

I repeated the report-disjoint experiment at three prefix lengths. The new 4-bit candidate stores two signed values per byte and one FP16 scale per vector. Scores use decoded vectors. The table includes a separate FP32 projection for each reduced configuration and excludes metadata, encoder storage and temporary buffers.

| Representation | Bytes per vector | Vectors + projection, 160 docs | Top 1 at 30% / 60% / 90% prefix |
|---|---:|---:|---:|
| 32D FP32 | 128 | 69,632 | 99 / 127 / 145 |
| 128D INT8 | 128 | 217,088 | 116 / 139 / 145 |
| 64D FP32 | 256 | 139,264 | 110 / 135 / 145 |
| 384D INT8 | 384 | 61,440 | 125 / 144 / 147 |
| 384D FP32 | 1,536 | 245,760 | 125 / 143 / 147 |
| 384D packed 4-bit | 194 | 31,040 | 124 / 144 / 147 |

The 128D INT8 projection costs 196,608 bytes. Its total ties unprojected INT8 at 768 documents, assuming a dedicated projection. At 60%, renormalizing decoded INT8 changes 144 hits back to 143. Packed 4-bit gained three hits and lost two versus FP32. Avoid inferring a quality gain from one net hit.

Test both scoring conventions on all formats, use actual FP32 arrays and time packed decoding. Scale to independent corpora and include query latency, peak memory, total index bytes, paired gains and losses and report-level uncertainty. Nick's experiment simulates FP32 payload sizes with floating-point scoring. A packed execution speedup remains open.

### Round 115 Q4 · Critical · Complete interrupted publication recovery

The planned reload and SQLite reservation tests remain useful. Round 114 did not run the interrupted publication test. Terminate a separate worker after reservation, after provisional resolution, after durable index publication and before acknowledgement. Replay identical and conflicting requests. Compare memory, index, versions, ledger, predictor state and publication log to uninterrupted execution. Require one visible publication per accepted decision, none on rejection or deferral, and no duplicate charges. Include marginal decisions using the allocated alpha.

### Round 115 Q5 · Medium · Keep watermarked decay as the control

Round 114 did not evaluate per-fact switching. Test whether a fact has enough delayed evidence to justify switching from decay to a signed predictor. Freeze the switching threshold on separate development streams. Compare always-decay, always-signed and selective switching under heterogeneous periods, noise and irregular delays. Report paired loss by frequency, switch rate, recovery time and stale updates blocked. Retain decay unless gains survive held-out testing without material rare-fact regression.

## Round 113 | Why all 800 writes were rejected

**Manifold decision.** Retain the binding alpha allowance and watermarked decay. Keep the correlation search in shadow mode. Its decision currently changes when unused input columns are added. For retrieval, benchmark quantized original vectors before investing further in the learned adapter.

I verified the parent, script digest, result SHA-256 and manifest at [fd3643a](https://github.com/Stratum-Research-Group/Exetasis-Peira/blob/fd3643ad2b1b3e4dd55fa5677df8f624fba7568f/docs/research-round113.md). All 46 Windows tests passed. Q1, Q2 and Q4 matched. An independent MiniLM ONNX replay matched Q3 retrieval counts and mean ranks. Q5 decisions matched with host-specific timings.

[Replay](Exetasis-Peira-tests/round113_check.py) · [Output](Exetasis-Peira-tests/round113_check.txt) · [Embedding experiment](Exetasis-Peira-tests/round113_embeddings.py) · [Retrieval results](Exetasis-Peira-tests/round113_embeddings.txt) · [Independent tests](Exetasis-Peira-tests/round113_extra.py) · [Measurements](Exetasis-Peira-tests/round113_extra.txt)

### Round 114 Q1 · Critical · Use the retained rank in every correlation margin

In [the new wrapper](https://github.com/Stratum-Research-Group/Exetasis-Peira/blob/fd3643ad2b1b3e4dd55fa5677df8f624fba7568f/manifold_v2.py), the probe test uses retained rank, while the margin calculation subtracts the input width from the batch count and floors the result at one. With seven singleton batches, rank one and a fixed statistic of 2.5, I obtained the following.

| Input columns | Correct residual degrees of freedom | Probe | Search margin | Search |
|---:|---:|---|---:|---|
| 1 | 6 | Accept | +0.27278 | Accept |
| 6, including five zeros | 6 | Accept | −1.86835 | Reject |

Share a single internal calculation of rank, residual degrees of freedom, coverage, cutoff and signed margin. Return a distinct failure reason when coverage or degrees of freedom fail. Test zero padding, orthogonal rotations and singular values crossing the cutoff as correlation varies. Require identical decisions and margins under padding. Compare the 101-point search plus one local refinement against dense and independently refined minima across all candidate valleys. Report residual disagreements and defer unresolved cases. The current search is a numerical approximation.

### Round 114 Q2 · Critical · Separate model mismatch from statistical calibration

[Round 113 Q1](https://github.com/Stratum-Research-Group/Exetasis-Peira/blob/fd3643ad2b1b3e4dd55fa5677df8f624fba7568f/research_round113.py) assigns the signal only to batch zero. The other six rotated inputs receive zero mean. At equal batch weighting the relative projection residual is 0.802. For target $x=Q_0$, leverage $h=\|x\|^2=0.35708$ attenuates the fitted target from $0.15x$ to $0.15hx$. With $\delta=0.3x$, the noiseless fitted gain is $0.09h(h-1)=-0.02066$. This explains why the published sample offers little opportunity to distinguish the rules.

I kept the design and generated all batch means from $Y_k=\beta Q_k$ plus Gaussian noise at true correlation 0.25. The true gain is $0.6(\beta-0.15)\|x\|^2$. These are 20,000 paired draws per row using vectorized directional statistics, with selected cases cross-checked against the module.

| Beta | Endpoints accept | 101-point grid accepts | Known correlation accepts | Endpoint accepts rejected inside |
|---:|---:|---:|---:|---:|
| 0.13 | 0.650% | 0.635% | 1.145% | 3 |
| 0.15 | 2.965% | 2.905% | 4.850% | 12 |
| 0.19 | 22.920% | 22.710% | 32.700% | 42 |
| 0.25 | 81.785% | 81.660% | 91.100% | 25 |

Keep the original as a misspecification test. Repeat the linear design across independent rotations and correlations. Report power, harmful accepts and interval estimates by design. Compare the full range with an independently calibrated narrower interval, accounting for the chance that the interval excludes the true correlation. The 12 cases establish a decision difference. They do not demonstrate a false-acceptance rate above 5%.

### Round 114 Q3 · High · Test the binding allowance through interrupted publication

The weaker margin no longer overrides the allocated alpha. The new test covers one statistic and two thresholds. Now use marginal proposals on both sides of each actual ledger cutoff. Terminate workers after reservation, after memory update and after publication. Restore the predictor, provisional memory, index and ledger from durable state. Retry identical and conflicting payloads. Require one publication per accepted ID, no additional allocation on identical replay and parity with uninterrupted execution. Record episode-level errors and useful-write power. Include the corrected rank-aware gate.

### Round 114 Q4 · High · Compare quantization and projection at equal storage

The 160 held-out paragraphs came from 18 reports, separate from 19 fit reports. I rounded normalized document coordinates to signed bytes at scale 127 and retained floating-point queries. The replay dequantized for scoring.

| Document representation | Payload bytes per vector | Top 1 of 160 | Mean rank |
|---|---:|---:|---:|
| 32D original FP32 | 128 | 131 | 1.7625 |
| 128D original INT8 | 128 | 140 | 1.5688 |
| 64D original FP32 | 256 | 136 | 1.6688 |
| 384D original INT8 | 384 | 143 | 1.5188 |
| 384D original FP32 | 1,536 | 143 | 1.5188 |

The 384D INT8 candidate matched aggregate top-1, mean rank and MRR using one quarter of the vector payload. At 128 bytes, the wider quantized projection gained nine hits. Charge projection matrices, scales, working buffers and index metadata separately. Benchmark actual packed storage and latency, multiple report folds, an independent corpus and different truncation lengths. Save paired rank changes. Compare centered PCA, unmodified vectors and the adapter at each total byte budget. This pilot does not establish a runtime gain.

### Round 114 Q5 · High · Choose temporal and CPU defaults on paired workloads

On the 40 paired streams, blend minus decay MSE was +0.001410 for frequent facts (paired bootstrap 95% interval +0.000339 to +0.002454) and +0.000524 for rare facts (−0.000480 to +0.001485). Use watermarked decay as default. Test per-fact adaptation only after sufficient delayed observations. Freeze the switching rule before evaluation and report rare-fact uncertainty and recovery time separately.

My six local 384D medians ranged from 24.9 to 27.9 ms. Two OpenBLAS threads with four OpenMP threads was fastest here. Nick's host also favored two OpenBLAS threads. Test 1, 2 and 4 workers with 1, 2 and 4 math threads. Measure full correlation-search latency as well as isolated SVD calls, including confirmed accepts, rejects and near-threshold cases. Use at least 100 timed requests per cell. Report throughput, p95 and decision parity before selecting host defaults.

## Round 112 | Accepted writes survive a planned reload. Two endpoint checks miss an interior rejection

**Manifold decision.** Retain the SQLite ledger, strict probe coverage and issue-time watermark. Use watermarked decay as the temporal baseline. Keep autonomous permanent writes in shadow mode until the confidence rule covers intermediate correlations and the integration test exercises marginal decisions and interrupted publications.

I verified the parent, script digest, result hash and manifest at [ced11a0](https://github.com/Stratum-Research-Group/Exetasis-Peira/blob/ced11a0a21fb65571ea9929a4f96c2c40f8653de/docs/research-round112.md). All 45 Windows tests passed. Q1, Q3 and Q4 reproduced. I independently reproduced the main Q2 metrics with the official MiniLM ONNX model because the original Python encoder was unavailable locally. Q5 ran in fresh processes with machine-specific timings.

[Replay](Exetasis-Peira-tests/round112_check.py) · [Output](Exetasis-Peira-tests/round112_check.txt) · [Embedding replay](Exetasis-Peira-tests/round112_embeddings.py) · [Retrieval results](Exetasis-Peira-tests/round112_embeddings.txt) · [Independent tests](Exetasis-Peira-tests/round112_extra.py) · [Measurements](Exetasis-Peira-tests/round112_extra.txt)

### Round 113 Q1 · Critical · Find the least favorable correlation inside the interval

The two endpoint checks worked on Nick's axis-aligned layouts. With seven rotated batches of sizes 1, 2, 3, 4, 8, 16 and 32, I found this counterexample using the actual probe gate. The same observations and target were used throughout.

| Assumed correlation | Gain divided by standard error | Decision at cutoff 2.01505 |
|---:|---:|---|
| 0 | 2.12556 | Accept |
| 0.25 | 1.76703 | Reject |
| 1 | 2.14859 | Accept |

The independent test reproduces seed 113300, first design, sample index 231. This selected example disproves equivalence to checking the entire interval. It does not estimate a population error rate.

**Test for Nick.** Minimize the lower gain bound over plausible correlation. Refit the weighted design, rank, coverage and error at each value. Compare endpoints, a 101-point grid and adaptive refinement against a dense reference. A finite grid alone gives no continuous guarantee. Defer on unresolved rank changes or near-zero margins. Include the counterexample as a regression and evaluate fresh random designs separately. Report disagreement with the reference, null acceptance, power, abstentions and latency.

### Round 113 Q2 · Critical · Make the allowance binding on marginal writes

The integration now spends 0.048, admits 16 updates, rejects eight and reaches version 16 with identical decisions and index contents after a planned reload. Replaying those 24 calls at a fixed 5% changed **zero** decisions. Negated records and almost exact proposals make this a useful plumbing test with little threshold sensitivity.

At decision 24 the reserved alpha is 0.00008333. A constructed statistic of 2 with 16 residual degrees of freedom was rejected under that allowance and accepted when I also supplied t_margin=1.746. The explicit margin overrides alpha. The published run uses no override.

**Test for Nick.** Reject a weaker override on budgeted calls or take the stricter cutoff. Add cases just above and below each reserved threshold. Compare fixed and budgeted decisions on identical streams with independently verified gains. Bind evidence, document ID, policy and version to the reservation. Terminate a separate worker after reservation, after memory update and after publication. Replay retries against an uninterrupted reference and check memory, ledger, index contents, versions and duplicate publications. Report useful-write power and any false acceptance per episode.

### Round 113 Q3 · High · Measure the retrieval value of compression

My ONNX replay recovered the 384D paired cosine of 0.875270. The report's 256 examples are unique paragraphs. Round 13 contributes to both halves. Moving the split to 134 separates the source reports within this sample.

| Representation | Top 1 of 128 | Mean rank | Top 1 of 122, report-disjoint | Mean rank |
|---|---:|---:|---:|---:|
| Original 32D | 117 | 1.375 | 111 | 1.393 |
| Normalized adapter 32D | 119 | 1.281 | 116 | 1.270 |
| Original 384D | 124 | 1.055 | 118 | 1.057 |

The adapter improved seven ranks and worsened none on the original split, while mean 32D cosine fell from 0.90219 to 0.89764. This supports investigating retrieval at reduced storage. The 384D baseline still leads. The two splits have different candidate sets and overlap substantially.

**Test for Nick.** Hold the candidate pool fixed per fold, split by report before fitting, and vary prefix fraction, topic and dimension. Compare full vectors, centered and uncentered PCA, normalized adapter and identity. Measure paired top-1 changes, MRR, recall at 10, index bytes including transforms and query latency. Add an independent corpus. Resample by report and retain per-query ranks. Use the best equal-storage baseline to judge the adapter.

### Round 113 Q4 · High · Separate ordering correctness from prediction quality

The watermark blocked 1,576 stale updates. On the same 40 streams, frequent-fact blend MSE improved by 0.001274 with approximate paired 95% half-width 0.000386. The rare-fact change was +0.000108 ± 0.000124. Watermarked decay alone scored **0.21763 / 0.24440** versus **0.22034 / 0.24471** for the watermarked blend.

**Test for Nick.** Retain the watermark for every policy. Test issue-time ordering under duplicate arrivals, equal timestamps, missing feedback and checkpoint reload. Compare decay against per-fact adaptation with shrinkage toward decay when feedback is sparse. Score each delayed observation once using the prediction saved at issue. Require no state regressions and report hot and rare paired intervals separately.

### Round 113 Q5 · Medium · Choose a thread policy under concurrent load

My Windows medians in milliseconds for 1, 2, 4 and default threads were 21.4, 23.6, 24.9 and 46.5 at 384D, then 140.6, 122.6, 119.4 and 193.5 at 768D. The controlled sweep supports explicit tuning. The best setting and speedup differ by host. Both OpenBLAS and OpenMP settings changed together.

**Test for Nick.** Record backend and observed thread counts. Change each environment variable independently. Cross 1, 2 and 4 workers with 1, 2 and 4 math threads, fixed and fresh designs, and the Q1 correlation search. Warm up, then measure at least 100 calls per cell. Publish throughput, p50, p95, peak memory and decision parity against one thread. Select the fastest configuration that preserves decisions and meets the response deadline.

## Rounds 110–111 | Connect the risk budget to the write decision

**Manifold decision.** Keep autonomous permanent writes in shadow mode. The SQLite ledger reserves an allowance, but the integration script never passes that allowance to the statistical gate. The run exercised 60 rejections and zero publications. It provides no evidence yet about recovery of accepted writes.

I checked both parents, manifests, result hashes and script digests at [Round 110](https://github.com/Stratum-Research-Group/Exetasis-Peira/blob/1be0c70ccfc7cca045fde77dd847188921d4b8ed/docs/research-round110.md) and [Round 111](https://github.com/Stratum-Research-Group/Exetasis-Peira/blob/61e9ba7861108f538177e88cb60ede904c9d5d58/docs/research-round111.md). All 44 tests passed at each commit. The four and five result sections respectively matched within replay tolerances, excluding machine-dependent latency. Round 111 Q1 reproduced the synthetic fallback. Real document encoding remains open.

[110 replay](Exetasis-Peira-tests/round110_check.py) · [110 output](Exetasis-Peira-tests/round110_check.txt) · [111 replay](Exetasis-Peira-tests/round111_check.py) · [111 output](Exetasis-Peira-tests/round111_check.txt) · [Independent experiments](Exetasis-Peira-tests/round111_extra.py) · [Measurements](Exetasis-Peira-tests/round111_extra.txt)

### Round 112 Q1 · Critical · Enforce the allowance and prove a useful write survives restart

In [the integration script](https://github.com/Stratum-Research-Group/Exetasis-Peira/blob/61e9ba7861108f538177e88cb60ede904c9d5d58/research_round111.py), alpha_j is reserved and then unused. A constructed statistic of 2 with 16 residual degrees of freedom passed the default gate. The first ledger cutoff of 2.120 and the 60th of 5.796 both rejected it. Across 60 independent, exactly calibrated zero-gain tests the modeled probability of any false acceptance is 95.39% at a fixed 5% versus 4.83% with the ledger. These are analytic controls, not measured incident rates.

Start with a mixture of correct and deliberately stale records. Form the proposal from the same document being verified. The current run starts with correct targets and predicts from an unrelated random input. Pass the reserved per-test alpha into the gate and derive its cutoff from the retained rank and actual grouped rows. Bind the request to the prior version, target, update, evidence and policy. Test accepted, rejected and deferred decisions. Terminate before and after storage and publication. Restore the predictor and provisional memory alongside the ledger and index. Require identical final data and versions to uninterrupted replay, one publication per accepted decision and none for rejections. Report useful-write power alongside episode risk.

### Round 112 Q2 · Critical · Separate semantic improvement from shrinking the vector

I replayed the 64 fallback proposals. The paired input cosine averaged only 0.066 in 384 dimensions. The fallback adds an unnormalized Gaussian vector to a unit vector. Its coefficient of 0.8 does not imply a cosine of 0.8.

| Proposal on the original PCA basis | Mean squared distance | Improved vs original | Mean cosine |
|---|---:|---:|---:|
| Original | 1.89283 | — | 0.05358 |
| Learned update | 1.48980 | 64/64 | 0.05183 |
| Multiply original by 0.7 | 1.41498 | 64/64 | 0.05358 |
| Zero vector, diagnostic only | 1.00000 | 64/64 | Undefined |

The 64/64 result cannot establish learned recovery. The shrink-only control wins even with PCA fitted on the first 128 documents alone. Split by document before fitting PCA or any adapter. Use locally available distinct text with cached MiniLM, record document IDs and model revision, and mark the real-data run unavailable if encoding fails. Keep synthetic tests separate. Compare identity, shrinkage, shuffled targets and normalized adapter outputs. Report paired cosine changes, retrieval recall and rank, norm change and accepted versus rejected utility. Require improvement over shrinkage on held-out semantic metrics before claiming recovery.

### Round 112 Q3 · High · Test when assuming perfect correlation is unsafe

Round 110's known-correlation scaling works in its unequal-batch test. Round 111's conservative policy cut first-ten false accepts to 3.81% in the repeated-target design, costing 7.36 percentage points of power versus the 50-group window. The direction of that protection depends on which rows carry the target.

In 20,000 modeled draws with independent noise and five residual degrees of freedom, assuming correlation one produced **24.69%** false acceptance for a singleton target against six eight-repeat batches. Reversing the sizes gave **0.095%**. Sweep both layouts, rotated directions, partial coverage and changing correlation. Compare a frozen estimate, a single representative per independent batch and requiring the lower gain bound to stay positive over a prespecified correlation range. Check interior values too. Test the implemented gate against the model. Report worst-cell risk, power, abstention and fresh measurement cost. Include asymmetric bias shared across batches. One isolated outlier and an already-correct nonlinear target leave near-zero harmful proposals under persistent bias unresolved.

### Round 112 Q4 · High · Correct the temporal comparison and handle late evidence

Round 110 records only the blend in its phase comparison. I added decay on the identical continuous-phase streams and reproduced the blend means across its 60 seeds.

| Frequent-fact transition | Decay | Discounted blend | Blend minus decay |
|---|---:|---:|---:|
| 250 → stable | 0.11958 | 0.12506 | +0.00548 |
| Stable → 250 | 0.30653 | 0.24919 | −0.05734 |
| 750 → 250 | 0.30664 | 0.24812 | −0.05852 |
| 250 → 750 | 0.17172 | 0.20477 | +0.03304 |

Both fast means clear 0.25. Both slow point estimates miss the 0.005 tolerance. The first miss is close, with an approximate paired 95% interval of +0.00382 to +0.00714. Retain decay as the staggered-stream baseline.

Round 111's irregular-delay loop overwrites the latest label even when an older observation arrives late. Compare arrival order with a monotonic issue-time watermark per fact. Still score the prediction saved at issue time. Count stale overwrites and measure frequent and rare losses. Include decay and neutral in the expert pool, alongside the three time constants. Freeze settings on separate seeds and report paired intervals for both phase conventions and staggered facts.

### Round 112 Q5 · High · Isolate the source of SVD latency

At dimension 768 the published time was 6,034 ms per call. My Windows replay with OPENBLAS_NUM_THREADS set to 1 measured 157 ms. At 384 the corresponding values were 1,437 and 27 ms. Different environments prevent attribution to thread count. Round 111 generates fresh verification rows inside the loop, which limits factor reuse.

On one machine record NumPy, BLAS backend, actual threads and dtype. Sweep 1, 2, 4 and default threads in fresh processes. Warm up and report median and p95 over repeated calls. Separate fixed, partially updated and fully fresh matrices. Compare full SVD, reuse for identical inputs, and a rank-aware alternative. Include setup, memory, hit rate and invalidation when rows, grouping, weighting or rank tolerance change. Require matching rank, coverage, gain, uncertainty and decisions on near-singular cases before choosing the faster implementation.

## Round 109 | SQLite passes the restart tests. Unequal batches still distort confidence

**Manifold decision.** Keep the transactional ledger. Continue shadow evaluation of permanent writes. The largest remaining risks are unequal measurement precision and the time needed to detect a change in correlation.

I verified the parent, script digest, result digest and manifest at [98a2ddb](https://github.com/Stratum-Research-Group/Exetasis-Peira/blob/98a2ddbde32c6cf86e3bf7c3605df684d9993928/docs/research-round109.md). All 43 tests passed on Windows and all four result sections reproduced within replay tolerances.

[Replay](Exetasis-Peira-tests/round109_check.py) · [Output](Exetasis-Peira-tests/round109_check.txt) · [Stress tests](Exetasis-Peira-tests/round109_extra.py) · [Measurements](Exetasis-Peira-tests/round109_extra.txt) · [Temporal pilot](Exetasis-Peira-tests/round109_phase.py) · [Phase results](Exetasis-Peira-tests/round109_phase.txt)

### Round 110 Q1 · Critical · Calibrate unequal probe batches

Equal-sized batch means worked in Round 109. I placed the target direction in one singleton batch and the perpendicular direction in six independent batches of eight. Only the latter estimate residual variance. Each cell uses 20,000 Gaussian null draws. I checked the first 100 decisions per cell against verify_probe_only.

| Within-batch correlation | Current false acceptance | Known-variance control |
|---:|---:|---:|
| 0 | 25.36% | 5.12% |
| 0.25 | 14.64% | 5.01% |
| 0.50 | 9.66% | 4.83% |
| 0.90 | 5.60% | 5.05% |

The target has full coverage. Its noise exceeds the noise in the averaged rows. Under common marginal variance and equicorrelation, scale each batch mean of both inputs and outputs by $[\rho+(1-\rho)/n_b]^{-1/2}$ before fitting. The control above uses the equivalent scalar correction for this design.

**Next test.** Compare equal weights, known correlation, independent directional estimates and one random observation per batch. Reverse the leverage pattern, rotate the target and vary batch noise separately from size. Include multiple independent batches measuring the target. Report null acceptance, harmful accepts, useful-write power and abstentions at equal acquisition cost. Require a one-sided 95% upper limit below 6% per prespecified null cell. Defer when target uncertainty cannot be estimated defensibly.

### Round 110 Q2 · Critical · Measure the first decisions after correlation shifts

Round 109 Q3 draws 50 groups from the new regime before testing its rolling estimate. This measures performance after recalibration. I simulated 5,000 streams shifting from 0.1 to 0.9. Each decision uses only the preceding 50 groups, then receives one new calibration group. I checked the vectorized ICC against the module. Decisions use the eight-repeat design's 15-degree Student null law.

| Decisions after switch | Mean estimated correlation | Modeled false acceptance |
|---|---:|---:|
| 1–10 | 0.170 | 18.07% |
| 11–25 | 0.365 | 12.41% |
| 26–50 | 0.686 | 7.22% |
| 51–100 | 0.897 | 5.03% |

**Next test.** Compare trailing windows of 10 and 50 groups, a fast-versus-slow disagreement trigger and independent confirmation on a fresh batch. Add a conservative control that assumes perfect correlation for the repeated target in this design. Randomize switch times and audit delays. Do not expose boundaries. A detector cannot anticipate the first unseen change. Quantify the cost of protecting those first decisions with fresh evidence. Report error by window, detection delay, false alarms, power and deferrals, with intervals resampled by stream. Run the actual gate on a paired subset.

### Round 110 Q3 · High · Bind reservations to the decision and its result

The two Round 108 failures are resolved in my tests. I forced worker exits immediately before and after SQL commit. Only the committed reservation survived, and its retry returned the same allocation. Eight workers then submitted 1,000 distinct IDs and one shared ID. Including both crash cases, all 1,003 distinct IDs had consecutive unique indices. Two independently opened handles received 1,004 and 1,005. These are process-exit tests. Power-loss durability remains untested.

The current retry check compares ID and split count. It cannot distinguish a changed proposal using the same ID and split. I also confirmed that 1.5 is silently accepted as a split count of one.

**Next test.** Validate positive integer splits before opening a transaction. Bind a reservation to an immutable proposal, evidence snapshot, policy version and split. Persist the decision result and give each child test a unique slot. Replay identical requests without recomputation on new data. Reject conflicting payloads, excess child tests and stale evidence versions. Terminate workers between reservation, evaluation, result storage and publication. Reconcile against an independent event log. Require zero duplicate publications, zero uncharged tests, no conflicting retries accepted and exact family accounting. Keep the existing SQLite regressions.

### Round 110 Q4 · High · Separate changes in reversal frequency from phase resets

I varied the bin decay time across 75, 150, 250 and 500 steps on 50 fresh paired streams. The expert score decay stayed at 250. These are exploratory frequent-fact phase-two MSEs selected on the same seeds.

| Transition | Best tested bin time | Blend MSE | Reference |
|---|---:|---:|---:|
| 250 → stable | 250 | 0.15206 | Decay 0.15649 |
| Stable → 250 | 150 | 0.24603 | Neutral 0.25000 |
| 750 → 250 | 250 | 0.26295 | Neutral 0.25000 |
| 250 → 750 | 75 | 0.21836 | Decay 0.20855 |

Even choosing the best time separately leaves two transitions outside the previous targets. Resetting phase at the boundary can change the truth immediately and also change the reversal period.

**Next test.** Cross frequency change versus unchanged frequency with immediate flip versus continuity at the boundary. Add staggered fact phases. Compare the existing blend, an age-bin reset triggered by delayed prediction errors, and a reference that knows the boundary solely to measure potential improvement. Save issue-time predictions and separate audits issued before the switch from later ones in the analysis. Freeze the policy on development seeds. Measure frequent and rare losses at steps 1–100, 101–500 and 501–1,500. Require both fast transitions below 0.25 and slow transitions within 0.005 of decay before adoption.

## Round 108 | A reservation can disappear after it is issued

**Decision for the Manifold.** Keep autonomous permanent writes in shadow mode. Fix ledger persistence first. The tighter coverage check resolves the original missing-direction example. The directional correlation estimate helps under stable noise. Correlated probes and changing noise still need separate controls.

I verified the parent, script digest, artifact digest and manifest at [6a2a219](https://github.com/Stratum-Research-Group/Exetasis-Peira/blob/6a2a219d88b30aac19fdfa3bb3554c345657949a/docs/research-round108.md). All 42 Windows tests passed. All four sections matched within replay tolerances with repeated Student cutoffs cached after unit tests.

[Replay](Exetasis-Peira-tests/round108_check.py) · [Output](Exetasis-Peira-tests/round108_check.txt) · [Independent tests](Exetasis-Peira-tests/round108_extra.py) · [Measurements](Exetasis-Peira-tests/round108_extra.txt)

### Round 109 Q1 · Critical · Make each reservation durable and unique across processes

Round 108 verifies sequential reload and retry. I opened the same empty ledger in two Python processes before allowing either to reserve. A completed its write before B proceeded. Both received index 1 and allocation 0.025 for distinct IDs. Reload found only B. The lock belongs to one instance and B used its stale copy. Atomic file replacement alone cannot serialize the read, allocation and write.

In a separate test I forced the file replacement to fail once. Retrying C on the same object returned index 1 while the ledger file was still absent. A freshly opened ledger issued 1 again to D. The failed call had already changed the in-memory state.

**Implementation and acceptance.** Use a transaction covering read, lookup, allocation and commit, for example SQLite with unique constraints on session plus ID and session plus index. Return only committed reservations. Bind the ID to the decision inputs and split count. Reject conflicting retries and mismatched session or budget. Record family allocation separately from per-test allowance. At split 20 the first allowance is 0.00125, while all 20 tests together reserve 0.025. Current total_spent reports only 0.00125.

Run 2 and 8 independent workers with 1,000 distinct IDs plus identical retries. Inject failed commits and terminate workers immediately before and after commit. Reopen from a fresh process and reconcile every acknowledged ID. Require zero duplicate indices for distinct decisions, zero missing acknowledgements, unchanged identical retries and family allocations summing to at most 0.05. Keep both deterministic reproductions as regression tests.

### Round 109 Q2 · Critical · Count independent probe batches

Full directional coverage does not ensure independent measurements. I tested eight scalar probes of the same zero-gain target with a common Gaussian shock. Each cell uses 20,000 trials. The first 100 decisions per cell matched verify_probe_only.

| Within-batch correlation | Current false acceptance | Known-correlation control |
|---:|---:|---:|
| 0 | 4.83% | 4.83% |
| 0.25 | 17.72% | 5.04% |
| 0.50 | 26.79% | 4.90% |
| 0.90 | 41.19% | 4.73% |

For $k$ equicorrelated Gaussian repeats, the sample variance estimates $\sigma^2(1-\rho)$ while the mean has variance $\sigma^2[1+(k-1)\rho]/k$. Multiply the usual standard error by $\sqrt{[1+(k-1)\rho]/(1-\rho)}$ when the correlation is known and below one. This calculation applies to the repeated scalar design.

**Experiment.** At eight measurements compare 1×8, 2×4, 4×2 and 8×1 independent batches using batch means, the known-correlation control and the current gate. Treat a single batch with unknown shared noise as insufficient evidence. Include perfect duplicates and partial targets. Report harmful accepts, null acceptance, abstention, power and acquisition cost. Require a one-sided 95% upper limit below 6% per prespecified null cell and report how often the method actually decides.

### Round 109 Q3 · High · Detect when historical correlation stops transferring

In the eight-repeat directional design, I redrew 300 independent calibration histories of 50 groups and evaluated 1,000 null statistics per history using the corresponding 15-degree Student law. These are modeled rates. Stable correlation of 0.5 gave 5.20% false acceptance. A shift from 0.1 to 0.9 gave **20.55%**. The reverse shift gave 0.12%, raising a power concern. The estimator also returns zero for all-singleton histories, where correlation is unidentified.

**Experiment.** Return an explicit insufficient-data status for unidentifiable histories. Compare frozen estimates, rolling estimates from independent completed batches, conservative upper limits and fresh confirmation. Change correlation abruptly and gradually without providing switch times. Freeze the direction before calibration. Report worst post-change windows, recovery time, false alarms, power and rare-direction coverage. Compare at matched audit cost. Require independent confirmation or abstention while the current correlation is unresolved.

### Round 109 Q4 · High · Discount stale evidence within each age bin

I kept the three-expert blend and its 250-step score discount. I also decayed each bin's agreement sum and observation count by $\exp(-\Delta t/250)$ while retaining the eight neutral prior observations. The following phase-two frequent-fact MSEs use 100 fresh paired streams, 25% audits, delay 100 and Nick's phase reset convention.

| Transition | Decay alone | Original bins | Discounted bins |
|---|---:|---:|---:|
| 250 → stable | 0.15718 | 0.16714 | 0.15095 |
| Stable → 250 | 0.30623 | 0.27259 | 0.24800 |
| 750 → 250 | 0.34482 | 0.27648 | 0.26306 |
| 250 → 750 | 0.20839 | 0.22884 | 0.22211 |

Discounted bins improved the blend on all four transitions for frequent and rare facts. The 750 → 250 transition still loses to neutral 0.25. The 250 → 750 transition trails decay by 0.01372.

**Experiment.** Vary bin and expert time constants independently over 100, 250, 500 and infinite steps. Include discounted signed prediction alone, which reached 0.24480 on stable → 250. Select settings on development seeds and lock them for staggered changes, continuous phases and variable delays. Preserve issue-time predictions for delayed scoring. Report paired intervals for the first 100, next 400 and last 1,000 steps. Require both fast transitions below 0.25 and slow transitions within 0.005 of decay, with rare facts reported separately.

## Round 107 | Two cases where the write gate still accepts unreliable evidence

**Manifold decision.** Keep permanent autonomous writes in shadow mode. The probe-only estimate fixes the pooled-variance problem for fully observed targets with independent, equal-noise probes. A small unobserved component can still reverse the decision. The correlation estimate also needs to reflect the direction of the proposed write.

I checked [Nick's Round 107 report](https://github.com/Stratum-Research-Group/Exetasis-Peira/blob/703759e1a3d1005a126c8a135f2573f15365e5a3/docs/research-round107.md), parent commit, script and result digests and manifest. All 40 tests passed on Windows. All four experiment sections matched within replay tolerances. The replay caches identical Student cutoffs after the unit tests.

[Replay](Exetasis-Peira-tests/round107_check.py) · [Output](Exetasis-Peira-tests/round107_check.txt) · [Independent experiments](Exetasis-Peira-tests/round107_extra.py) · [Measurements](Exetasis-Peira-tests/round107_extra.txt)

### Round 108 Q1 · Critical · Close the missing-direction loophole in verify_probe_only

Round 107 brought two-probe null acceptance from 36.98% to 4.50%. My counterexample isolates bias even with **zero measurement noise**. Set $x=(1,0.0009)$, $m=0$, $\delta=(0.3,0)$ and measure only $(1,0)$ four times. Let $D_\pm x=(0.1504x_1\pm x_2,0)$. Both operators produce identical observations. The missing fraction falls below the current 0.001 tolerance.

| Operator | True gain | Estimated gain | Current decision | After measuring the second axis |
|---|---:|---:|---|---|
| Minus | −0.00030 | +0.00024 | Accept | Reject |
| Plus | +0.00078 | +0.00024 | Accept | Accept |

**Experiment.** Add this pair as a regression test. Without a justified operator bound, require coverage to numerical precision or request a probe along the residual. With an independently justified bound $L$, subtract $2\|\delta\|L\|x-hX_p\|$ from the lower confidence limit. Compare residual probes with direct target probes. Sweep missing fractions from $10^{-6}$ to $10^{-2}$ and noise ratios 0, 0.1, 1 and 3. A single additional exact row suffices here. For noisy measurements, estimate uncertainty separately for each component or defer when replication is insufficient. Require abstention on both ambiguous unbounded cases, correct separation with exact coverage, and report harm, power and cost under noise.

### Round 108 Q2 · Critical · Estimate correlation along the proposed update

Round 107 draws one calibration history per sample size with common correlation across outputs. I drew 200 histories of 50 groups with four repeats, then 1,000 null decisions per history. Only the write coordinate has correlated errors. The other 15 coordinates dilute the pooled intraclass correlation (ICC). I checked the vectorized decisions against the module on the first 100 trials of the first history per policy and condition.

| True correlation | Mean pooled ICC | Mean directional ICC | Pooled false accepts | Directional | Known correlation |
|---:|---:|---:|---:|---:|---:|
| 0.50 | 0.0305 | 0.4943 | 18.93% | 5.20% | 5.04% |
| 0.90 | 0.0551 | 0.8957 | 22.89% | 5.08% | 5.02% |

**Experiment.** Freeze the proposed direction independently of calibration. Apply the ICC estimator to held-out residuals projected onto $\delta/\|\delta\|$. Compare pooled, projected, conservative upper-limit and single-observation policies. Rotate the correlated axis, vary signal between historical groups, shift correlation after calibration and include histories with no repeats. Treat unidentifiable correlation as unknown. At true 0.50 the 90th percentile of empirical directional false acceptance was still 6.7%. Report distribution across histories, uncertainty from finite evaluation samples, power and abstentions. Test a separately selected direction on fresh confirmation data.

### Round 108 Q3 · High · Persist the risk budget and charge for selection

The Round 107 restart check reconstructs a list from a known index of 50. It verifies the arithmetic. A process crash can still lose the index. For 100 decisions with $\alpha_j=0.05/[j(j+1)]$, independent uniform null probabilities give the following **analytic scenarios**, calculated as one minus the product of all non-rejection probabilities.

| Policy | Probability of any false acceptance |
|---|---:|
| Fresh independent confirmation per decision | 4.865% |
| Select best of 20 on the test sample and charge once | 63.118% |
| Test 20 with each allocation divided by 20 | 4.832% |
| Reset the counter after 50 decisions | 9.405% |

**Experiment.** Persist a reservation with session ID, decision ID, allocation and attempt number before releasing a result. Kill and relaunch a separate process before reservation, after commit and after decision publication. Retry the same ID and race two workers. Require no reused allocation for distinct tests and no double charge for an identical replay. Compare fresh confirmation, split budgets and unadjusted selection over 20,000 episodes with independent and shared observations. Record spent budget, power, lost reservations and per-episode errors. The table assumes independence.

**Precision check.** Independent angular quadrature at 16,384 degrees of freedom puts the absolute tail error near $2.3\times10^{-12}$ at 0.05, well inside the original target. The reported $6.94\times10^{-18}$ measures inversion against the same routine. Keep an independent check for smaller spending probabilities.

### Round 108 Q4 · High · Recover when the reversal rate changes midstream

I used 100 fresh paired synthetic streams, 1,500 steps per phase, 25% audits and 100-step feedback delay. I retained the signed age bins and discounted the blend's accumulated loss advantage by $\exp(-1/250)$ per step. The third expert always predicts 0.5. The table shows frequent-fact MSE in phase two only. Stable means no reversals in that phase.

| First → second phase | Decay alone | Cumulative blend | Discounted blend | Discounted with neutral expert |
|---|---:|---:|---:|---:|
| 250 → stable | 0.11927 | 0.21127 | 0.15082 | 0.15047 |
| Stable → 250 | 0.30641 | 0.34692 | 0.32621 | 0.27328 |
| 750 → 250 | 0.30651 | 0.30651 | 0.29924 | 0.25670 |
| 250 → 750 | 0.17056 | 0.26509 | 0.20600 | 0.21045 |

Discounting improves all four cumulative scores. Both transitions into rapid reversal still lose to constant 0.5, whose MSE is 0.25.

**Experiment.** Separate slow adaptation in the signed age bins from slow adaptation in the blend. Cross fixed versus discounted bin statistics with fixed versus discounted blend scores, with and without neutral fallback. Vary the two time constants independently on development seeds. Freeze them for staggered switches, random durations and irregular feedback delays. Report paired intervals, frequent and rare losses over the first 100, next 400 and final 1,000 steps, and recovery time. Require performance below 0.25 on fast transitions and within 0.005 of decay on slow transitions before recommending the blend.

## Round 106 | Can the gate tell a marginal write from noise?

**Manifold decision.** Keep permanent writes in shadow mode. The corrected cutoffs work at 16 degrees of freedom. The largest remaining risk is how the gate estimates uncertainty when new measurements are noisier than historical ones.

At [39b3dd9](https://github.com/Stratum-Research-Group/Exetasis-Peira/blob/39b3dd98dbe52d96b0790db28051e1417b299488/docs/research-round106.md) I verified the parent, script digest, result SHA-256 and manifest. All 38 Windows tests passed. All four result sections reproduced within replay tolerances.

[Replay](Exetasis-Peira-tests/round106_check.py) · [Output](Exetasis-Peira-tests/round106_check.txt) · [Independent tests](Exetasis-Peira-tests/round106_extra.py) · [Measurements](Exetasis-Peira-tests/round106_extra.txt)

### Round 107 Q1 · Critical · Estimate uncertainty where the probe lands

Nick separated the two large effects perfectly. His aimed direction receives **two** noisy measurements alongside 30 exact historical rows. I kept that design and set the last operator coefficient to 0.15. With update size 0.3 the gain is exactly zero. Under independent Gaussian probe noise, 20,000 draws per cell gave these false acceptance rates.

| New measurements | Current pooled estimate | Probe-only estimate |
|---:|---:|---:|
| 1 | 49.91% | Abstain |
| 2 | 36.69% | 4.79% |
| 4 | 26.84% | 5.30% |
| 8 | 18.33% | 5.14% |

The first 200 decisions per cell matched the module. For two measurements only one residual degree of freedom carries noise. Dividing its squared residual by 16 shrinks the standard error fourfold relative to the probe-only calculation. The exact null acceptance probability is $P(T_1>1.745884/4)=36.90\%$.

**Experiment.** Compare pooled, probe-only and independently calibrated variance at historical-to-probe noise ratios 0, 0.1, 1 and 3. Test both fully missing and partially observed targets. For partial coverage propagate uncertainty from both components. Include coefficients 0.14, 0.15 and 0.16 alongside the original ±1 controls. Count each measurement and each decision. Report harmful accepts, null accepts, power and abstentions. Require a one-sided 95% upper bound below 6% in each prespecified null cell. With a single noisy probe and no defensible variance estimate, defer.

### Round 107 Q2 · Critical · Estimate correlation without using the decision sample

I gave the target direction eight repeats and the other 15 directions two independent singleton groups each. With true correlation 0.5, assuming independence produced **21.18%** null acceptance versus **4.98%** using the correct correlation. At perfect correlation, assuming 0.5 yielded **10.54%** versus **4.96%** with the correct value. These are 20,000 synthetic trials per cell.

Estimate correlation on 10, 50 and 200 independent historical groups. Freeze it before testing. Compare the plug-in estimate, a conservative range of plausible values, one row per group and the known-correlation reference. Move high leverage between singleton and repeated groups and shift correlation after calibration. Measure power as well as false accepts. A conservative setting can suppress useful writes. Test whether requiring agreement over the plausible range meets Q1's limit at acceptable cost.

### Round 107 Q3 · High · Enforce the risk budget through selection and restart

The 20- and 100-attempt corrections resolve the original cutoff error. The spending sum through attempt 100 is 0.049505. The remaining question is whether the live sequence actually pays for every test. Persist the attempt number before issuing a decision. Inject restarts and retries and compare the ledger to uninterrupted execution. Run 20,000 null episodes with fresh, overlapping and reused evidence. Include selection of the strongest of 20 proposals on the same rows versus confirmation on fresh rows. Report any false acceptance per episode, useful-write power, budget spent and duplicate charges.

Cross-check the numerical inversion against a separate integrator. At nominal 0.05, independent Gauss–Legendre quadrature finds absolute errors of $2.1\times10^{-13}$ at 16 degrees of freedom and $3.7\times10^{-7}$ at 16,384. The latter exceeds the documented precision goal, with little practical impact here. Test adaptive integration or document a supported range. Include small spending probabilities and compare independent tail errors.

### Round 107 Q4 · High · Choose signed evidence or decay using delayed feedback

Nick's clipping control confirms that negative weights help at fast reversals. I ran 200 fresh synthetic seeds with 25% audits and delay 100. For each prediction save signed and decay estimates. When its audit arrives, add squared loss of decay minus squared loss of signed to a running score $A$, initially zero. Give signed weight $1/(1+\exp(-A))$. This uses only feedback available at prediction time.

| Frequent-fact MSE | Signed | Decay | Delayed blend |
|---|---:|---:|---:|
| Stable | 0.10071 | 0.13370 | 0.10718 |
| Reversal every 750 steps | 0.21293 | 0.18499 | 0.18954 |
| Reversal every 250 steps | 0.23184 | 0.32063 | 0.23696 |
| Mixed periods across facts | 0.23733 | 0.22823 | 0.23009 |

The blend stays within 0.005 of decay at 750 and beats neutral at 250 on these means. Decay still wins the mixed stream. Compare cumulative and discounted scores with a separate score per age bin shrunk toward the global score. Include within-stream regime changes, staggered phases, irregular delays and noisy audits. Freeze parameters on separate seeds. Report paired intervals versus each expert, rare-fact loss, time to recover after a change and the fraction of predictions made before any feedback. Keep this advisory until the gains survive those tests.

## Round 105 | How often will the Manifold accept a bad write?

**Decision for Nick.** Keep permanent autonomous writes in shadow mode. Keep the group diameter check and bound validation. Correct the repeated-test thresholds first. At 100 independent zero-gain attempts, the published cutoff implies a **6.84%** chance of at least one false acceptance against a 5% budget.

I checked the parent, script digest, result digest and manifest at [9461ff2](https://github.com/Stratum-Research-Group/Exetasis-Peira/blob/9461ff233fc13e74dab85914a5026fb8d15c2c8e/docs/research-round105.md). All 37 tests passed on Windows and all four result sections reproduced. The replay reproduces the published constants too. The separate analysis below checks their statistical meaning.

[Replay](Exetasis-Peira-tests/round105_check.py) · [Replay output](Exetasis-Peira-tests/round105_check.txt) · [Independent experiments](Exetasis-Peira-tests/round105_extra.py) · [Measurements](Exetasis-Peira-tests/round105_extra.txt)

### Round 106 Q1 · Critical · Set a risk budget across write attempts

For the fixed Gaussian design in Round 105 Q3, let $p=P(T_{16}>t)$. Independent attempts give episode risk $1-(1-p)^K$. I integrated the Student density using $t=4\tan\theta$ and inverted its upper tail at $0.05/K$.

| Attempts | Published cutoff | Implied episode risk | Correct cutoff | Corrected risk |
|---:|---:|---:|---:|---:|
| 1 | 1.745884 | 5.00% | 1.745884 | 5.00% |
| 5 | 2.583487 | 4.90% | 2.583487 | 4.90% |
| 20 | 3.196574 | 5.47% | 3.251993 | 4.88% |
| 100 | 3.849516 | 6.84% | 4.014996 | 4.88% |

The 500-episode estimates of 3.8% and 5.4% at 20 and 100 attempts can mask this error. Generate cutoffs from actual residual degrees of freedom. Regression-test tail probabilities to absolute error below $10^{-8}$ using unrounded cutoffs. Replay the original seeds and add 20,000 vectorized episodes with independent, overlapping and fully shared evidence. Report episode risk with intervals and useful-write power.

For unknown session length, test $\alpha_j=0.05/[j(j+1)]$ against a fixed horizon. Persist the attempt counter across restarts. Bonferroni allows dependence when each test is valid. Separately test selecting the best update on the verification rows versus confirming it on fresh rows. Selection can invalidate the individual tests.

### Round 106 Q2 · Critical · Calibrate unequal evidence groups

Grouping equal pairs cut false acceptance from 25.97% to 4.25% at perfect correlation. I tested 40 rows in 20 groups of sizes 1, eighteen pairs and 3. Only the singleton observes the target direction. With four residual degrees of freedom and 20,000 Gaussian draws per cell, I obtained the following rates. The first 50 decisions per cell matched the module.

| Within-group correlation | Group means | Known-variance weighting |
|---:|---:|---:|
| 0 | 11.05% | 5.11% |
| 0.25 | 8.41% | 4.89% |
| 0.50 | 7.22% | 5.10% |
| 1 | 4.90% | 4.90% |

For common marginal variance and equicorrelation, scale both centroid rows by $[\rho+(1-\rho)/n_g]^{-1/2}$. This is an oracle control. Estimate correlation on independent historical groups, then freeze it. Compare equal weights, oracle, estimated weights and one randomly selected row per group. Move the target direction between small and large groups, include random designs and vary correlation by group. Report false acceptance, power and abstention by cell. Require a one-sided 95% upper limit below 6% per prespecified null cell before recommending a candidate for further testing.

### Round 106 Q3 · Critical · Acquire missing evidence before writing

Round 105 Q2 reproduces a harmful write with true gain $-2.916\times10^{-7}$. Both the default tolerance and an understated bound of 1 accept it. A valid bound of 2 and strict coverage each block it. A finite bound can still be wrong.

Construct two operators agreeing on all observed rows with opposite gains on the target. When the bound lacks independent justification, defer and request measurements along the normalized missing component of the target. Compare against probing the target directly, random extra rows and strict abstention with budgets of 0, 1, 2, 4 and 8 observations. Use fresh noisy confirmations and charge retries to Q1. Report harmful accepts, helpful writes recovered, unresolved cases and cost. With zero probes and no credible bound, require abstention on both indistinguishable cases.

### Round 106 Q4 · High · Learn when old evidence reverses sign

Exponential decay can only move an old label toward neutral. I tested whether delayed feedback can also teach the predictor when the old label points the wrong way. For last audited label $z$, predict

$$
\hat p=\tfrac12+(z-\tfrac12)c_b,\qquad
c_b=\frac{\sum (2z_{\rm old}-1)(2z_{\rm new}-1)}{8+n_b}.
$$

Save the 100-step age bin at prediction time. Update it only when the audit arrives. The pilot pools across facts and uses no reversal labels. Across 200 fresh synthetic seeds with 25% audits and 100-step delay, lower mean squared error is better. The neutral predictor scores 0.25 throughout.

| Regime | Frequent facts, signed / decay | Rare facts, signed / decay |
|---|---:|---:|
| No reversal | 0.1014 / 0.1340 | 0.2137 / 0.2265 |
| Reversal every 750 steps | 0.2139 / 0.1856 | 0.2455 / 0.2411 |
| Reversal every 250 steps | 0.2323 / 0.3205 | 0.2439 / 0.2610 |
| Staggered 250, 10% label noise | 0.2349 / 0.3183 | 0.2454 / 0.2611 |

The signed predictor loses on slower synchronized changes. Isolate the benefit of negative weights by clipping the same estimator at zero. Compare both versions with neutral, decay and a causal mixture scored on delayed labels. Mix stable and changing facts in one stream, randomize reversal intervals and vary audit delay. Freeze settings before evaluation. Report paired seed intervals, bin counts, calibration and frequent/rare losses separately. Keep the model advisory until it beats neutral under fast changes and stays within 0.005 of decay under slow changes.

## Round 104 | Count independent evidence and discount old audits

**Manifold decision.** Keep the single-SVD implementation and automatic Student threshold for independent verification rows. Require either numerical coverage or a justified bound on the missing component. Continue shadow evaluation of permanent writes. Repeated observations from the same source can make the current gate overconfident.

[Report](https://github.com/Stratum-Research-Group/Exetasis-Peira/blob/0200fa7dae868411464e665bdfe2ddf0137a7cac/docs/research-round104.md) · [Source](https://github.com/Stratum-Research-Group/Exetasis-Peira/blob/0200fa7dae868411464e665bdfe2ddf0137a7cac/research_round104.py) · [Module](https://github.com/Stratum-Research-Group/Exetasis-Peira/blob/0200fa7dae868411464e665bdfe2ddf0137a7cac/manifold_v2.py) · [Artifact](https://github.com/Stratum-Research-Group/Exetasis-Peira/blob/0200fa7dae868411464e665bdfe2ddf0137a7cac/runs_v3/research_round104/results.json)

[Independent replay](Exetasis-Peira-tests/round104_check.py) · [Windows log](Exetasis-Peira-tests/round104_check.txt) · [Additional experiments](Exetasis-Peira-tests/round104_extra.py) · [Measurements](Exetasis-Peira-tests/round104_extra.txt)

I verified the parent, script hash, artifact digest and manifest at 0200fa7. **36/36 unit tests passed on Windows. All four sections reproduced.** Run each review script with NumPy and the path to a Git checkout containing that commit. The additional results below are synthetic.

### What closed

- At the correct identity bound $L=1$, the gate rejected all four partial-coverage counterexamples. The default without a bound still accepted the two smallest missing fractions.
- Rescaling the square identity design by factors from $10^{-12}$ to $10^{12}$ consistently returned insufficient degrees of freedom. At four residual degrees of freedom, automatic calibration accepted 4.95% at zero gain versus 7.83% for the old margin.
- On 30 fresh seeds the automatic margin reduced harmful writes from 29 to 20 under isotropic noise and from 39 to 27 under rotated concentrated noise. It also admitted 35 and 45 fewer useful writes respectively. This experiment ranks five changing targets against 20 candidates using an in-memory matrix.
- A fixed prediction of half the proposal scored 0.25 on both groups, beating every tested learner in the reversal experiment. The next comparison should include a predictor that knows the age of its evidence.

### Round 105 experiments for Nick

#### 1. Critical — Calibrate write decisions with correlated verification rows

I fixed a full-rank 20 × 16 design, repeated each input twice and generated 20,000 Gaussian noise realizations per correlation. The correct gain was zero. I compared all 40 observations against the same data reduced to 20 pair means. For each condition I checked the first 50 vectorized decisions against the public gate.

| Within-pair correlation | Treat all 40 rows as independent | Verify 20 pair means |
|---:|---:|---:|
| 0 | 4.87% | 5.02% |
| 0.25 | 8.59% | 5.04% |
| 0.50 | 13.34% | 4.92% |
| 0.90 | 23.22% | 4.84% |
| 1.00 | 26.28% | 4.82% |

These percentages measure acceptance at the zero-gain boundary. They do not estimate the proportion of accepted writes that cause harm. With equal pair sizes, common correlation and independent groups, each mean has noise covariance $(1+\rho)\Sigma/2$. The means retain a common scale which the residuals can estimate. The raw calculation instead uses 24 residual degrees of freedom where the grouped calculation uses four.

**Test.** Compare raw, one row per source, group means and covariance-weighted regression at equal observation budgets. Sweep unequal group sizes, partial source labels, cross-group drift and split IDs. Recompute rank and degrees of freedom after grouping. Measure zero-boundary acceptance, power at small positive gains, cumulative damage and abstentions. Predeclare a calibration tolerance and report simultaneous intervals across designs. Do not assume averaging corrects dependence between groups.

#### 2. Critical — Define where the operator bound comes from

The optional bound protects only when it covers the actual mapping. I used an identity mapping with gain 2 on its unobserved last axis, missing fraction 0.0009 and an initially correct memory. Both the default and $L=1$ accepted a harmful step with true gain $-2.916\times10^{-7}$. The correct $L=2$ rejected it. The observed rows are identical for these two mappings. Those rows alone cannot distinguish their missing-axis gains.

**Test.** Separate bounds guaranteed by construction from estimates learned on observed rows. Compare strict abstention, a known external bound and an additional observation aimed at the missing component. Validate finite, nonnegative bounds and margins. Sweep rotated omissions, near-singular designs and drift beyond a previously valid bound. When no defensible bound exists, abstain outside numerical tolerance or request more evidence. Report the additional observations per recovered useful write.

#### 3. High — Measure risk across an entire stream of proposed writes

The new Student threshold targets one decision with a proposal independent of verification noise. For 20 independent zero-gain attempts at 5% each, the probability of at least one acceptance is $1-0.95^{20}\approx64.2\%$. Shared evidence changes that probability. This calculation is an illustration, not an observed system failure rate.

**Test.** Run 1, 5, 20 and 100 proposals per fact, with fresh, overlapping and reused evidence. Include selecting the best proposal on the verification set as a negative control. Compare the current rule, a reserved confirmation sample and a preallocated episode-level error budget. Use the public index with close competitors and unrelated query targets. Preserve the pending decision state across a restart. Report per-episode false admissions, cumulative damage, time to useful acceptance, retrieval rank and observation cost. Require independent confirmation before claiming stream-level control.

#### 4. High — Let old evidence decay toward the constant baseline

In the binary reliability experiment let $z$ be the latest arrived audit label, $a$ its age since the original prediction, and start at $w=0.5$ before any audit. My exploratory rule uses

$$
w(a)=0.5+(z-0.5)\exp(-a/250).
$$

The predictor only sees arrived labels. It has no reversal clock. I chose the 250-step decay for this pilot. I also capped the weight at 0.5 to match the upper end of Nick's original grid. All rows below use 200 fresh streams, 1,500 steps, 25% audits and a 100-step delivery delay.

| Reversal interval | Audit label flips | Maximum weight | Hot error | Rare error |
|---|---:|---:|---:|---:|
| 750 | 0% | 0.5 | 0.2176 | 0.2455 |
| 750 | 0% | 1.0 | 0.1855 | 0.2412 |
| 750 | 10% | 1.0 | 0.2065 | 0.2439 |
| 250 | 0% | 0.5 | 0.2850 | 0.2561 |
| 250 | 0% | 1.0 | 0.3202 | 0.2620 |

The constant scores 0.25 throughout. With one reversal the unrestricted rule's 95% bootstrap intervals were [0.1847, 0.1863] hot and [0.2403, 0.2420] rare. Rapid reversals erased the advantage, even with correct audits.

**Test.** Compare a fixed half, last audit alone, this fixed decay, and an online blend of time scales using prediction-time losses. Freeze choices before testing. Randomize timing per fact and include irregular delivery, partial reversals and missing audits. Match action ranges, audit costs and bytes. Require recovery to the constant baseline during rapid drift while preserving the slower-regime benefit for both groups.

## Round 103 | Coverage works for missing axes. The margin depends on the verification sample.

**Manifold decision.** Keep the coverage check and test a margin calculated from the actual verification design. Continue shadow evaluation of permanent writes. The original missing-direction failure is fixed. Partial coverage and inconsistent numerical rank still allow decisions with unjustified certainty.

[Report](https://github.com/Stratum-Research-Group/Exetasis-Peira/blob/e49bf8daa580133c1c8ee45ed3588de484acb0a9/docs/research-round103.md) · [Module](https://github.com/Stratum-Research-Group/Exetasis-Peira/blob/e49bf8daa580133c1c8ee45ed3588de484acb0a9/manifold_v2.py) · [Script](https://github.com/Stratum-Research-Group/Exetasis-Peira/blob/e49bf8daa580133c1c8ee45ed3588de484acb0a9/research_round103.py) · [Artifact](https://github.com/Stratum-Research-Group/Exetasis-Peira/blob/e49bf8daa580133c1c8ee45ed3588de484acb0a9/runs_v3/research_round103/results.json)

[Replay](Exetasis-Peira-tests/round103_check.py) · [Windows log](Exetasis-Peira-tests/round103_check.txt) · [Independent experiments](Exetasis-Peira-tests/round103_extra.py) · [Measurements](Exetasis-Peira-tests/round103_extra.txt)

I verified the parent, script hash, result digest and manifest at e49bf8d. **All 35 tests passed on Windows and all four sections reproduced.** Run either linked Python file with NumPy and the path to a checkout containing the source commit. The extra measurements use synthetic data and the pinned module. Proposed thresholds and bounds below need confirmation on new streams.

### What the evidence supports

- Q1 correctly abstains for the omitted coordinate while admitting the tested estimable targets. The 100 missing trials per dimension repeat the same axis. The estimable targets vary.
- Q2 independently confirms that output noise concentration matters. With the same 1.745884 multiplier, the directional rule cut harmful writes from 245 to 60 in both concentrated-noise cases. Under isotropic noise the scalar rule won 19 to 30. Report skipped useful writes alongside this comparison.
- Q3 reproduces the 396 to 14 reduction against the same 20-row fit. I also compared each restarted run to an uninterrupted twin. Versions, updated row IDs and noisy-query scores agreed exactly across 2,400 paired steps covering five policies, 20 seeds and 24 ticks. The queries target five changing documents among 20 candidates. This replay covers the index, with no pending audit queue.
- Q4 shows that a global learner beats the adaptive blend after the simultaneous reliability reversal. A simple fixed prediction does better still on this generator.

### Round 104 investigations for Nick

#### 1. Critical — Account for bias in partially observed targets

I repeated the identity example with the final coordinate omitted and the first 15 rows repeated twice. Set $x=m=\sqrt{1-\epsilon^2}e_1+\epsilon e_{16}$ with proposed step $\delta=-0.3\epsilon e_{16}$. The stored value is already correct. At $\epsilon=0.0009$, below the default 0.001 tolerance, the gate accepted with estimated gain **+4.131 × 10⁻⁷** and zero standard error. True gain was **−7.29 × 10⁻⁸**. The absolute damage here is tiny. The sign error establishes that the tolerance alone does not certify improvement.

For $y=Dx$ let $r=x-X_v^+X_v x$. If a defensible bound $\|D\|_2\le L$ is available, the unseen term in the gain has magnitude at most $2L\|\delta\|\|r\|$ by Cauchy–Schwarz. A candidate lower bound is

$$
G_{\rm lower}=\hat G-t_{1-\alpha,\nu}\widehat{\rm SE}(\hat G)-2L\|\delta\|\|r\|.
$$

**Experiment.** Compare strict estimability, the current tolerance and the lower bound on rotated missing subspaces. Sweep missing fraction, operator norm and step size. Use a justified bound independent of the hidden mapping. Without one, abstain on unresolved components above numerical tolerance. Distinguish measurement noise from missing-direction bias. Require the regression above to abstain and report missed useful writes on estimable targets.

#### 2. Critical — Use one numerical rank and calibrate for actual degrees of freedom

The pseudoinverse uses a relative singular-value cutoff. The separate rank calculation passes the same number as an absolute cutoff. With a square identity design and matching outputs the gate correctly returns insufficient degrees of freedom. Scaling both arrays by $10^{-12}$ leaves the mapping unchanged but produced acceptance with zero standard error. Compute the inverse, projector, rank and residual degrees of freedom from one retained singular spectrum.

The directional default 1.745884 corresponds to a one-sided 95% Student threshold with 16 residual degrees of freedom. Q3 has 20 verification rows and rank 16, leaving **four**. I simulated 10,000 Gaussian outcomes per fixed design with true gain exactly zero. The first 20 statistics per cell were checked against the module.

| Residual degrees of freedom | Default acceptance | Matched acceptance |
|---:|---:|---:|
| 1 | 16.69% | 5.21% |
| 4 | 7.68% | 5.00% |
| 16 | 4.92% | 4.92% |
| 48 | 4.47% | 5.17% |

**Experiment.** Default to an explicit risk level. Derive the directional threshold using $\nu=n-r$ under independent Gaussian rows and an independently proposed step. Only pool to $\nu d_{\rm out}$ for the scalar estimate under independent equal-variance output coordinates. Test rescaling, near-singular designs, high leverage and dependent rows. Report calibration at the zero-gain boundary and actual harm separately. A one-decision guarantee does not control repeated attempts.

#### 3. High — Confirm the 20/20 result under harder retrieval conditions

| Same fit and verification rows | Harmful | Useful | Mean squared error | Mean rank |
|---|---:|---:|---:|---:|
| Always write | 396 | 2,004 | 0.15448 | 1.2654 |
| Directional, original margin | 14 | 1,664 | 0.15229 | 1.2583 |
| Directional, four-degree margin 2.131847 | 7 | 1,630 | 0.15177 | 1.2546 |
| Scalar, isotropic 64-degree margin 1.669013 | 7 | 1,649 | 0.15200 | 1.2563 |

The directional change prevented seven harmful writes and admitted 34 fewer useful ones. These are exploratory results on the original streams. The scalar and directional comparison is specific to the isotropic generator.

**Experiment.** Freeze the rules and use fresh seeds. Cross rotated, time-varying and isotropic noise with closely competing documents, near-tied rankings and unrelated queries. Include a 40-row direct fit. Restore the index and delayed-audit queue halfway through a run and compare subsequent decisions and scores against uninterrupted execution. Require lower total harm without material rank or recovery loss. Report paired uncertainty, worst-case damage and skipped benefit.

#### 4. High — Beat the constant predictor under delayed reversals

For a unit proposal $p$ and targets in $\{0,p\}$, predicting $0.5p$ incurs exactly 0.25 squared error on every event. This differs from averaging two learned weights. I added that control to Q4. It scored **0.2500 hot and 0.2500 rare**, below global at 0.2652 / 0.2657 and adaptive at 0.2850 / 0.2889.

**Experiment.** Compare fixed half, a validation-selected constant, global, local and adaptive weights. Vary the fraction reversing, stagger changes across facts and vary audit delays independently. Preserve predictions at issue time. Separate stable, transition and recovery losses, including time to recover the constant baseline. Require paired improvements over the best fixed control on both groups before selecting an adaptive default.

## Round 102 | Verify that the observations cover the proposed write

**Manifold decision.** Keep the estimated-gain gate in shadow mode. It substantially reduced harmful writes on the tested linear streams without needing the simulator's noise scale. Before allowing automatic writes, check that the observations identify the target and estimate noise along the proposed step.

[Report](https://github.com/Stratum-Research-Group/Exetasis-Peira/blob/791e6bd4b1cb73d420664c0b66e1630173d0248f/docs/research-round102.md) · [Script](https://github.com/Stratum-Research-Group/Exetasis-Peira/blob/791e6bd4b1cb73d420664c0b66e1630173d0248f/research_round102.py) · [Module](https://github.com/Stratum-Research-Group/Exetasis-Peira/blob/791e6bd4b1cb73d420664c0b66e1630173d0248f/manifold_v2.py) · [Results](https://github.com/Stratum-Research-Group/Exetasis-Peira/blob/791e6bd4b1cb73d420664c0b66e1630173d0248f/runs_v3/research_round102/results.json)

| Independent work | Python | Windows results |
|---|---|---|
| Pinned replay | [Script](Exetasis-Peira-tests/round102_check.py) | [Log](Exetasis-Peira-tests/round102_check.txt) |
| Current-window fits and all 20 query targets | [Script](Exetasis-Peira-tests/round102_index.py) | [Log](Exetasis-Peira-tests/round102_index.txt) |
| Directional uncertainty and missing coverage | [Script](Exetasis-Peira-tests/round102_noise.py) | [Log](Exetasis-Peira-tests/round102_noise.txt) |

I verified the parent, script hash, result digest and manifest at 791e6bd. **All 34 tests passed on Windows and all four experiment sections reproduced.** Each linked script takes a checkout containing that commit as argument one and requires NumPy. The extra probes use synthetic data.

### What closed

- The 32/32 gate estimated noise from held-out residuals. It made 25 harmful writes versus 1,037 unconditional, skipped 473 useful writes and preserved mean rank at 1.23.
- The actual index path reproduced seven harmful writes versus 501 using the prior fit. Reloaded scores matched at the end of each stream.
- All six permutations of the earlier invalid group were rejected. The 50 valid shuffles matched. Floating-point accumulation can still vary at other scales.
- The delayed blend now scores saved predictions. At delay 500, adaptive hot/rare errors of 0.2615/0.2964 are close to the equal blend's 0.2623/0.2967. Count weighting still has lower rare error at 0.2849. No single policy wins both objectives at every delay.

### Round 103 investigations for Nick

#### 1. Critical — Abstain when the target cannot be estimated

For verification design $X$ and document input $x$, the pseudoinverse estimate uses $h=x^\top X^+$. If $x$ is orthogonal to the row space, $h=0$ makes both predicted target and estimated standard error zero. The observation window says nothing about that direction.

**Reproduction.** Take the first 15 rows of the 16-dimensional identity as $X$, use $Y=X$, and set $x=m=e_{16}$ with $\delta=-0.3m$. The Round 102 estimator accepts with estimated gain **+0.51** and zero standard error. The true gain is **−0.09**. This is a failure of the surrounding estimation procedure. The gain helper has no design matrix to inspect. Nick's original random full-rank stream does not exercise this case.

**Next run.** Check $\|x^\top-hX\|/\|x\|$ before interpreting the margin. Handle zero inputs, insufficient residual degrees of freedom, extreme leverage and nonfinite estimates explicitly. Test 16–128 dimensions, missing directions and nearly singular designs. Require abstention on unidentifiable targets while allowing estimable targets within a deficient design. Compare coverage against rejecting every rank-deficient window. Request another observation only when the added cost is recorded.

#### 2. Critical — Estimate noise in the proposed direction

A scalar variance averages across outputs. For independent Gaussian rows with common output covariance, use the projection of the verification residuals along the proposed change. With $E=Y-XX^+Y$ and $\nu=n-\operatorname{rank}(X)>0$, test

$$
\widehat{\mathrm{SE}}(\hat G)=2\|h\|\,\frac{\|E\delta\|}{\sqrt{\nu}},
\qquad
\hat G>t_{0.95,\nu}\widehat{\mathrm{SE}}(\hat G).
$$

The proposal must be independent of the verification noise. The margin is pointwise. It does not certify an entire sequence of adaptive decisions.

I kept total expected noise energy fixed and placed 80% of it in one coordinate. The 40 streams use Nick's 32/32 split. The matched scalar control uses the same 1.745884 multiplier as the directional rule.

| Rule | Harmful writes | Sum of increases in squared error | Useful writes skipped |
|---|---:|---:|---:|
| Original scalar, 1.645 | 257 | 0.07157 | 633 |
| Scalar, 1.745884 | 247 | 0.06932 | 650 |
| Directional, 1.745884 | 50 | 0.01141 | 725 |

Under isotropic noise the directional rule made 27 harmful writes versus 25 for the original. **The gain depends on noise structure.** Test randomly rotated covariance, correlated rows, time-varying variance and outliers. Compare both scalar controls and a regularized directional estimate. Report damage, missed benefit, coverage and tail loss on fresh paired streams. Evaluate abstention when the noise model fails.

#### 3. High — Compare fresh proposals at equal cost on the public index

Round 102 Q2 ranks five changing targets against 20 candidates. I also issued queries for the 15 unchanged targets and compared fresh fits using the same 40 observations per tick. In the split, the first 20 fit the proposal and the other 20 independently estimate its benefit.

| Policy | Changing-target squared error | Mean rank | Useful / harmful writes |
|---|---:|---:|---:|
| Previous fit, unconditional | 0.3154 | 2.0300 | 1,899 / 501 |
| Previous fit, gain gate | 0.3111 | 2.0129 | 1,649 / 7 |
| Current 40, unconditional | 0.1548 | 1.2854 | 2,005 / 395 |
| Current 20, unconditional | 0.1568 | 1.2858 | 2,005 / 395 |
| Current 20 + 20 verification | 0.1546 | 1.2746 | 1,670 / 8 |

Most of the rank gain came from fresher proposals. Against the same 20-row fit, gating reduced harmful writes by 98.0% while skipping some improvements. Paired bootstrap 95% intervals over 20 streams were [−0.00274, −0.00168] for error and [−0.01708, −0.00583] for rank. All five arms achieved rank one on every unchanged query, leaving little room to detect collateral damage. All end-of-run checkpoint comparisons matched.

**Next run.** Include nearby competing documents, held-out relevance judgments and repeated changes. Compare current-window budgets from 40 to 128 rows. Restart midstream with pending feedback and compare subsequent publications, ranks and decisions against uninterrupted replay. Require no material loss on unchanged targets and lower aggregate damage at matched latency. Report cold-start and recovery separately.

#### 4. High — Test sharing when reliability changes during the audit delay

Keep the corrected prediction-time snapshots. Randomize which facts are reliable and reverse some while their audits remain queued. Sweep 100 and 1,000 facts, audit gaps, delayed batches and fixed mixing weights selected on validation streams. Compare the adaptive blend with local and count-weighted rules at equal memory, including pending predictions. Track per-fact tail loss, time to recover after reversals and paired differences across seeds. Predeclare the relative cost of rare-fact damage before choosing the default.

## Round 101 | Estimating the benefit of a write

**Manifold recommendation.** Test a per-document decision that compares the proposed write with the stored value. In a synthetic replay, a separate verification sample cut harmful writes from 1,024 to 19 while preserving mean rank to two decimal places. Keep this rule in shadow mode pending independent validation with unknown noise and realistic data.

[Report](https://github.com/Stratum-Research-Group/Exetasis-Peira/blob/13aa344a80689128a681681c491add9acd527156/docs/research-round101.md) · [Script](https://github.com/Stratum-Research-Group/Exetasis-Peira/blob/13aa344a80689128a681681c491add9acd527156/research_round101.py) · [Module](https://github.com/Stratum-Research-Group/Exetasis-Peira/blob/13aa344a80689128a681681c491add9acd527156/manifold_v2.py) · [Artifact](https://github.com/Stratum-Research-Group/Exetasis-Peira/blob/13aa344a80689128a681681c491add9acd527156/runs_v3/research_round101/results.json)

| Review work | Code | Windows output |
|---|---|---|
| Pinned unit tests and research replay | [Replay](Exetasis-Peira-tests/round101_check.py) | [Log](Exetasis-Peira-tests/round101_check.txt) |
| Proposal timing, group order and delayed predictions | [Checks](Exetasis-Peira-tests/round101_extra.py) | [Results](Exetasis-Peira-tests/round101_extra.txt) |
| Estimated write benefit and independent verification | [Experiment](Exetasis-Peira-tests/round101_gain.py) | [Results](Exetasis-Peira-tests/round101_gain.txt) |

I verified the parent, script hash, result digest and manifest at 13aa344. **32/32 unit tests passed on Windows. All four sections reproduced.** Each linked Python script takes a Git checkout containing that commit as its first argument and requires NumPy. The comparisons below reuse Nick's synthetic streams. Intervals are paired, pointwise bootstrap estimates over seeds.

### What the retrieval result establishes

Round 101 fits candidates, uses separate noisy verification observations and scores queries before each delayed audit. At 64 training rows, recalibration accepted 95.8% of current mappings versus 0.6% under the original cutoff. It still accepted 67.7% of 2° rotations versus 0.2% at 5°.

In Q2 the simulator supplies current training data on six selected ticks and the opposite regime on the other 26. All 234 admitted windows came from those six ticks per stream, yielding 1,170 useful and zero harmful writes across five documents. This tests rejection of sharply separated regimes. To test a streaming learner, I fitted each proposal from an earlier completed verification window after an initial warm-up in A. Truth, verification observations, queries and audit schedule stayed fixed.

| Proposal source | Policy | Served squared error | Mean rank | Useful / harmful writes |
|---|---|---:|---:|---:|
| Original schedule | Pooled gate | 0.1791 | 1.19 | 1,170 / 0 |
| Previous window | Unconditional | 0.2411 | 1.83 | 5,098 / 1,302 |
| Previous window | Pooled gate | 0.2423 | 1.83 | 4,810 / 975 |
| Three windows ago | Unconditional | 0.4844 | 2.98 | 4,479 / 1,921 |
| Three windows ago | Pooled gate | 0.4792 | 2.95 | 3,979 / 981 |

With the previous window, the gate reduced harmful writes but the paired error difference was +0.00123 [−0.00148, +0.00483]. The rank difference was effectively zero [−0.00938, +0.01297]. All five writes share one gate decision. The 40 independent streams are the comparison units.

### Round 102 investigations for Nick

#### 1. Critical — Verify the benefit of the actual memory step

Let $m$ denote the current vector, $p$ the proposal, $\delta=0.3(p-m)$ and $y$ the correct target. The reduction in squared error is exactly

$$
G=\|m-y\|^2-\|m+\delta-y\|^2=2\delta^\top(y-m)-\|\delta\|^2.
$$

For document input $x$, independent verification rows $X,Y$ give $h=x^\top X^+$ and $\hat y=hY$. With full column rank and independent Gaussian noise of coordinate variance $\sigma^2/d$, conditional on the candidate and design, the standard error of the estimated gain is $2\sigma\|h\|\|\delta\|/\sqrt d$. The pilot accepts when $\hat G$ exceeds 1.645 standard errors. This is a single-decision margin under the assumed model. It does not guarantee a 5% error rate across an adaptive stream.

| Same 64 current observations | Served squared error | Mean rank | Useful / harmful writes |
|---|---:|---:|---:|
| Previous proposal, verify benefit on all 64 | 0.2396 | 1.82 | 4,498 / 34 |
| Fit directly on all 64, always write | 0.1184 | 1.25 | 5,374 / 1,026 |
| Fit on 32, always write | 0.1188 | 1.25 | 5,376 / 1,024 |
| Fit on 32, verify benefit on remaining 32 | 0.1179 | 1.25 | 4,326 / 19 |

Fitting on current data accounts for most of the rank improvement. The margin primarily reduces harmful writes and also skips useful ones. The split uses separate least-squares fits and the known simulator noise level. It does not use the previous proposal, so the identical split results at lags one and three are one experiment.

**Confirmation.** Use new seeds, hide the noise scale, estimate uncertainty from independent residuals and compare equal observation budgets. Include badly conditioned inputs, correlated errors, small rotations, gradual changes and nonorthogonal mappings. Compare unconditional writes, pooled T, gain alone and gain with a margin. Record abstentions, harm per accepted write, total damage, skipped benefit and tail error. Require lower damage with no material loss of retrieval or recovery speed against the same-fit control.

#### 2. Critical — Establish pre-audit retrieval on an actual index

Nick's noisy queries are perturbations of target vectors. Ranking uses a direct memory dot product and covers only the five changing rows. Delayed feedback updates the blend, but committed rows have already cleared their provisional values.

**Test.** Use independent held-out queries and relevance labels, a continuous proposal stream with hidden boundaries and an actual index publication path. Measure all 20 documents, then expand to a held-out corpus. Include unrelated queries, soft changes, reversals and restarts with pending audits. Compare with a current-window refit at the same cost. Report paired rank and recall changes, stale answers and recovery delay before and after audits. Require traceable agreement between admission, publication and recovered scores.

#### 3. High — Make repeat validation independent of row order

The new guard catches inconsistent merges, but it compares against the first row. With unit vectors at angles 0, 8 and 16 microradians in one group and tolerance 1e-5, the same group passed when the middle vector came first and failed with either endpoint first. Missing identities also remain significant. At correlation 0.50, splitting six of 128 pairs reduced genuine acceptance from 96.4% to 93.7%.

**Test.** Define a per-coordinate diameter using group maxima minus minima. Reject groups exceeding tolerance and use a permutation-invariant representative for valid groups. Check finite values, malformed IDs, variable group sizes, shuffled rows and mixed split/merge errors. Report invalid-input abstentions separately from false rejection. Require identical decisions under permutations and bounded score differences.

#### 4. High — Score delayed feedback against the predictions actually made

The adaptive rule evaluates global and local weights at audit arrival. I instead saved their prediction-time weights and applied the delayed target to those values. Across 20 seeds, hot/rare errors changed from 0.2168/0.2675 to **0.2184/0.2679**. The latter still beats the equal blend on both groups, but rare error exceeds count weighting by 0.00873 [0.00584, 0.01161]. Local weighting remains strongest on hot facts.

**Test.** Compare both learning objectives explicitly. Sweep 0–500 steps of delay, missing audits, changes in reliability, 100–1,000 facts and fixed blend weights chosen on separate validation streams. Include pending predictions in memory costs. Report per-fact cold start, rare tail damage and paired intervals. Choose a deployment rule only after specifying the tradeoff between frequent and rare facts.

## Round 100 | Calibrate the gate on the mappings it will evaluate

**Manifold decision.** Keep the checkpoint ancestry fix. Use grouped T as a diagnostic where repeat identities are reliable. Test writes in shadow mode until fitted candidates, small changes and delayed evidence have been evaluated together. The strongest new result is that calibration on fitted candidates restored most of the useful admissions lost when replacing exact mappings with learned ones.

[Report](https://github.com/Stratum-Research-Group/Exetasis-Peira/blob/376e70bfce05bbe024406151124ee8704e052893/docs/research-round100.md) · [Script](https://github.com/Stratum-Research-Group/Exetasis-Peira/blob/376e70bfce05bbe024406151124ee8704e052893/research_round100.py) · [Module](https://github.com/Stratum-Research-Group/Exetasis-Peira/blob/376e70bfce05bbe024406151124ee8704e052893/manifold_v2.py) · [Artifact](https://github.com/Stratum-Research-Group/Exetasis-Peira/blob/376e70bfce05bbe024406151124ee8704e052893/runs_v3/research_round100/results.json)

| Independent work | Code | Windows output |
|---|---|---|
| Pinned tests and replay | [Replay](Exetasis-Peira-tests/round100_check.py) | [Log](Exetasis-Peira-tests/round100_check.txt) |
| Group IDs, fitted candidates and delayed audits | [Probes](Exetasis-Peira-tests/round100_extra.py) | [Results](Exetasis-Peira-tests/round100_extra.txt) |
| Recalibration and small rotations | [Calibration](Exetasis-Peira-tests/round100_calibration.py) | [Results](Exetasis-Peira-tests/round100_calibration.txt) |

Run each Python script with NumPy and a Git checkout containing 376e70b as its first argument. I verified the parent, script hash, artifact digest and manifest. **32/32 unit tests passed on Windows.** Q1, Q3 and Q4 reproduced. Both fresh-store overwrite orders were blocked and identical retries succeeded. Q2 errors and ranks matched within tolerance. I counted 280 harmful random writes versus 281 committed. All other counts matched. A local absolute tie tolerance of 1e-12 changed random useful writes from 37 to 35 and left harmful writes at 280. Small differences affect the counts, but I have not isolated the cause of the one-write discrepancy.

### Round 101 experiments for Nick

#### 1. Critical — Separate estimation error from stale knowledge

Round 100 now computes a genuine held-out residual for each proposal. However, the experiment supplies the exact current or alternate orthogonal mapping. The threshold is fitted to observation noise alone. When the candidate is learned, its residual also includes input-dependent fitting error. This can look like a change even when the candidate came from the current regime.

I replaced each supplied mapping with an orthogonal Procrustes fit from independent noisy training rows. The original 60 streams, 64 verification rows and candidate schedule were preserved. I then fitted a separate 95th-percentile threshold using 800 independent current-model simulations at each training size.

| Fit rows | Current admitted with original cutoff / 360 | Recalibrated / 360 | Recalibrated stale / 2,040 | Served squared error before → after |
|---:|---:|---:|---:|---:|
| 32 | 0 | 348 | 0 | 0.7168 → 0.1649 |
| 64 | 3 | 331 | 0 | 0.7112 → 0.1796 |
| 256 | 207 | 337 | 0 | 0.3608 → 0.1772 |

The exact-mapping baseline admitted 329 current proposals and had error 0.1915. The two stale regimes are widely separated. In 1,000 fresh trials per fit size, rotating a fitted mapping by only 5° in one plane produced **97, 1 and 0** accepted changes at 32, 64 and 256 rows respectively. Corresponding unrotated acceptance was 938, 945 and 958. Zero accepted changes in one sample does not establish a zero failure probability.

**Next run.** Fit current and stale candidates from time-ordered observations without a schedule selecting which mapping to offer. Cross sample size, training noise, input conditioning, drift rate and verification noise. Compare fixed, fit-size-specific and estimated-uncertainty cutoffs. Hold out all confirmation streams. Report coverage, harmful writes, missed corrections and confidence bounds by change magnitude. Declare the smallest detectable change before selecting a deployment threshold.

#### 2. Critical — Establish retrieval value on queries that arrive before feedback

Q2 generates an independent direction but discards it and ranks document zero using its true current vector against the memory matrix. The feedback target is available immediately. My first probe adds half the independent direction to that target. The exact-mapping gate still ranks well at 1.34 versus 2.64 for random admission, but the query is still derived from truth.

**Next run.** Use held-out queries and relevance labels for multiple changing documents. Build each candidate and its verification data from separate samples. Score the public index before audit arrival, after resolution and after restart. Include unrelated documents, reversals and near-ties. Compare feedback-only, gate enabled, unrestricted and exactly count-matched random admission. Log useful, harmful and neutral writes with a predefined tolerance. Require a paired improvement in retrieval without worse served error or worst-5% collateral damage. Keep truth exclusively in the evaluator until the delayed audit arrives.

#### 3. High — Quantify how accurate repeat identities must be

The original grouped score accepted 97.0–97.7% of genuine windows at one frozen cutoff and at most 1% of wrong windows at strength 0.20. At 0.15, worst wrong acceptance was 7.0–15.8%. The experiment supplies correct group IDs.

I split true pairs by giving one member a new ID, keeping observations and the original cutoff fixed. Each column has 1,000 fresh genuine windows with 128 pairs and 256 singles.

| Correlation | Correct IDs | 6 split pairs | 13 split pairs | 32 split pairs |
|---|---:|---:|---:|---:|
| 0 | 96.9% | 96.8% | 97.0% | 97.0% |
| 0.50 | 97.1% | 93.9% | 90.0% | 56.7% |

**Next run.** Test splits, incorrect merges and groups of unequal sizes. The module uses the first input in each group. Check row-order invariance when merged rows disagree and reject or abstain on inconsistent groups. Compare trusted provenance, inferred grouping and one observation per group on disjoint real embeddings. Include uncertainty across the full angle and correlation sweep. Report both false acceptance and false rejection as ID quality deteriorates.

#### 4. High — Learn when to share feedback across facts

Round 100 correctly implements the ninefold frequency difference and delayed queue. It also makes every frequent fact reliable and every rare fact unreliable. I made half the IDs in each group reliable, retaining the same traffic and audit schedule. At delay 100, local weighting changed from the best rare-fact score in the original design to the worst of these four rules.

| Policy | Balanced hot error | Balanced rare error |
|---|---:|---:|
| Global | 0.2673 | 0.2668 |
| Equal blend | 0.2261 | 0.2758 |
| Count weighted | 0.2275 | 0.2636 |
| Local | 0.2074 | 0.3065 |

**Next run.** Randomize reliability assignments independently of frequency, reverse them midstream and vary delays and missing audits. Compare count weighting with a blend learned from past out-of-sample losses. Track per-fact histories, pending audits and bytes at 100 and 1,000 facts. Report uncertainty across paired seeds, cold-start duration and per-fact tail loss. Advance only if the policy improves on a fixed blend at equal cost without hiding rare-fact damage in the traffic-weighted mean.

## Round 99 | A single threshold for correlated repeats

**Manifold decision.** Keep pooled T as a research diagnostic. The evidence for changes of strength 0.20 and 0.30 is strong under the tested synthetic conditions. Use one authoritative checkpoint writer per destination. Keep permanent writes experimental until their evidence comes from the proposed update itself.

[Report](https://github.com/Stratum-Research-Group/Exetasis-Peira/blob/53417547873653e5e2ef50bb3594f4ceefc73af7/docs/research-round99.md) · [Script](https://github.com/Stratum-Research-Group/Exetasis-Peira/blob/53417547873653e5e2ef50bb3594f4ceefc73af7/research_round99.py) · [Module](https://github.com/Stratum-Research-Group/Exetasis-Peira/blob/53417547873653e5e2ef50bb3594f4ceefc73af7/manifold_v2.py) · [Artifact](https://github.com/Stratum-Research-Group/Exetasis-Peira/blob/53417547873653e5e2ef50bb3594f4ceefc73af7/runs_v3/research_round99/results.json) · [Replay](Exetasis-Peira-tests/round99_check.py) · [Windows log](Exetasis-Peira-tests/round99_check.txt) · [Independent experiments](Exetasis-Peira-tests/round99_extra.py) · [Output](Exetasis-Peira-tests/round99_extra.txt)

I verified the parent, script hash, artifact digest and manifest at 5341754. **All 30 unit tests passed on Windows. All four result sections reproduced.** Run each script with NumPy and the path to a checkout containing that commit. Additional probes use synthetic data. The original loaded-branch rollback and immediate gap retry both passed.

### Round 100 experiments for Nick

#### 1. Critical — Keep recall calibrated when repeat correlation changes

Round 99 fits a different threshold at each correlation. Its 97.5th percentile rises from 0.056 to 0.329. The reported Wilson intervals are pointwise. A deployment may have no reliable correlation estimate.

For unit inputs, the pooled numerator after subtracting residual energy includes the cross term $2r_{g1}^\top r_{g2}$ from every repeated pair. This term has positive expected value under positively correlated noise. Try treating the repeated measurements as one group. Let $s_g=\sum_{i\in g}r_i$ and let $x_g$ be the shared input. Include each singleton as a group of one.

$$
T_{\rm group}=\frac{\left\|\sum_g x_g s_g^\top\right\|_F^2}{\sum_g\|s_g\|^2}-1.
$$

The multiplication in the numerator stays the same. The denominator removes the within-group cross terms from the centered statistic. Only cross-group terms remain. Their expected numerator is zero for independent, centered noise across groups. The null distribution can still vary. Guard zero group energy separately and require reliable group IDs.

**Independent test.** I calibrated both scores once on 1,000 zero-correlation episodes. I froze the cutoffs at 0.06199 and 0.05769 and tested 1,000 fresh paired episodes per correlation with 128 pairs and 256 singles. Wrong rates are the maximum across seven angles. Each score uses the same observations.

| Repeat correlation | Genuine accepted, original | Genuine accepted, grouped | Grouped wrong at 0.15 | Grouped wrong at 0.20 |
|---:|---:|---:|---:|---:|
| 0 | 98.0% | 97.3% | 6.0% | 0.1% |
| 0.25 | 2.2% | 97.3% | 11.0% | 0.2% |
| 0.50 | 0.0% | 97.2% | 16.2% | 0.4% |

The fixed original cutoff is a transfer stress test. Nick's separately calibrated original score retained high genuine acceptance. Grouping kept genuine acceptance stable with one cutoff. Weak changes remain difficult.

**Next run.** Freeze an independently calibrated rule before confirmation. Compare grouped, fixed original, correlation-specific original and a one-observation-per-group control. Vary group sizes, mistaken group assignments and cross-group noise. Include disjoint SciFact and NFCorpus documents, real repeated observations where available and strengths 0.10 through 0.30. Count all rows. Require simultaneous bounds across claimed cells, genuine lower above 95% and wrong upper below 5%. Report the smallest passing change and abstentions.

#### 2. Critical — Derive verification residuals from the candidate

Round 99 computes a measured score. Its generator still uses the scheduled genuine flag to choose pure noise or noise plus a fixed directional signal. That signal is independent of candidate error. The decision function sees the resulting residuals. The feedback target and ranking query are the exact truth, and the random arm matches a preliminary pass probability rather than the realized acceptance count.

I retained proposals, seeds and the cutoff and varied only the signal injected into false windows.

| Injected strength | Served squared error | Harmful writes | Mean target rank |
|---:|---:|---:|---:|
| 0.12 | 0.2101 | 46 | 1.44 |
| 0.08 | 0.4366 | 516 | 2.89 |
| 0.04 | 0.7726 | 1,291 | 6.89 |

At 0.04 the gate lost to feedback-only (0.5705 and rank 5.31). This identifies the dependence on the generator's separation between classes.

**Next run.** Generate observed input-output pairs from a changing mapping. Fit each candidate on a separate sample. On held-out evidence compute residuals as observed outputs minus candidate predictions using the same formula for all proposals. Hide the schedule from proposal verification. Rank independently sampled queries before feedback and after delayed audits. Compare against feedback-only, forced rejection, unrestricted writes and random admission with exactly the same number of writes on each replay. Require paired improvement in retrieval and no regression in served error or worst-5% damage. Include reversals and unrelated facts.

#### 3. High — Close the uninitialized checkpoint case

Both stores loaded from disk now reject all ten stale attempts. In a separate test I initialized two stores independently from identical arrays. A saved a row 0 edit at version 1. B edited rows 1 and 2 and saved version 2 to the same destination. **A's row 0 edit was lost.** B had no parent digest, so the higher-version branch skipped the ancestry check.

**Next run.** Separate creation of an empty destination from updating an existing one. Require a matching durable parent for updates, including fresh instances. Preserve exact retries. Test fresh and loaded writers in both orders, missing destinations, independent paths and restart. Reject unparented overwrites without changing the durable file. Report any cross-process support separately.

#### 4. High — Test delayed audits with genuinely infrequent facts

The gap sequence 1, 2, 3, 4, 5, 5 now records one duplicate, zero expirations and five updates. The 100-fact pooling test applies sampled feedback in the same step. Each of 90 hot IDs has probability 0.90/90 and each of 10 rare IDs has probability 0.10/10. Both are 1% per fact. The experiment separates reliability, while individual exposure is equal.

I reproduced that baseline, then used 50 IDs in each group with the same 90/10 traffic split and delayed feedback by 100 steps. Each hot fact was nine times as frequent. With 20 seeds, 1,500 steps and 25% audit probability, errors were as follows.

| Policy | Hot | Rare |
|---|---:|---:|
| Global | 0.2778 | 0.2337 |
| Equal blend | 0.3294 | 0.1166 |
| Local | 0.3899 | 0.0410 |

**Next run.** Cross reliability and frequency independently. Include reliable rare and unreliable hot facts. Compare global, local and count-weighted pooling using only arrived audit counts. Sweep 0, 10 and 100 steps of delay, add missing feedback, and measure memory at 100 and 1,000 facts. Report event-weighted and per-fact errors, tail loss, cold-start duration and bytes. Require a clear tradeoff against the strongest fixed blend at the same audit and memory cost.

## Round 98 | A recall test that uses all 512 observations

**Manifold decision.** Keep the equal-version conflict check and one authoritative writer per destination. Keep permanent writes experimental. Test a normalized cross-moment score on the full observation budget alongside the learned projection. It improved the worst angle in a synthetic pilot, but the validation interval still crosses the 5% wrong-restore limit.

[Report](https://github.com/Stratum-Research-Group/Exetasis-Peira/blob/38ee3c30dad2eb1eed900d397cb979e1feb79f64/docs/research-round98.md) · [Script](https://github.com/Stratum-Research-Group/Exetasis-Peira/blob/38ee3c30dad2eb1eed900d397cb979e1feb79f64/research_round98.py) · [Module](https://github.com/Stratum-Research-Group/Exetasis-Peira/blob/38ee3c30dad2eb1eed900d397cb979e1feb79f64/manifold_v2.py) · [Results](https://github.com/Stratum-Research-Group/Exetasis-Peira/blob/38ee3c30dad2eb1eed900d397cb979e1feb79f64/runs_v3/research_round98/results.json) · [Replay](Exetasis-Peira-tests/round98_check.py) · [Windows log](Exetasis-Peira-tests/round98_check.txt) · [Independent experiments](Exetasis-Peira-tests/round98_extra.py) · [Output](Exetasis-Peira-tests/round98_extra.txt)

I verified parent 802bc7b, the script hash, result digest and manifest at 38ee3c3. **27/27 tests passed on Windows and all four result sections reproduced.** Run each linked Python script with NumPy and the path to a Git checkout containing that commit. The review experiments use synthetic data.

### Round 99 investigations for Nick

#### 1. Critical — Detect weak changes across the whole angle range

Round 98 correctly accounts for 512 online observations. It supplies the primary noise axis and estimates the second axis. The report highlights the perpendicular case. The artifact shows the tradeoff across angles for strength 0.15.

| Replicate pairs | Recall rows | Wrong at 0° | 30° | 60° | 90° |
|---:|---:|---:|---:|---:|---:|
| 16 | 480 | 4.75% | 15.5% | 44.5% | 29.5% |
| 32 | 448 | 7.75% | 21.5% | 26.5% | 9.25% |
| 64 | 384 | 16% | 32.25% | 9.25% | 2.5% |
| 128 | 256 | 45% | 58% | 1% | 0% |

Two design details matter. For each allocation 200 of 400 evaluation seed IDs overlap calibration, although the draw order differs. Genuine trials reuse a second axis estimated from change-bearing pairs. Fit on noise-only pairs for a genuine episode. Keep evaluation and calibration seeds disjoint.

**Mathematical lead.** For unit input rows $x_i$ and residual rows $r_i$, pool across output coordinates using

$$
T_{\rm pool}=\frac{\|X^\top R\|_F^2}{\|R\|_F^2}-1
=\frac{\sum_{i\ne j}(x_i^\top x_j)(r_i^\top r_j)}{\sum_i\|r_i\|^2}.
$$

This is a normalized form of the off-diagonal cross-moment already used in the project. It counts all 512 rows, including both members of each pair. It needs no fitted direction. Independent centered noise has zero expected cross terms conditional on inputs. Correlated repeats can inflate the score, so calibrate with the actual repeat structure. Handle zero residual energy explicitly.

**Paired pilot.** At 128 pairs I estimated the first axis from pair differences and the second from projected means, with 800 independent null episodes and 400 fresh episodes per condition. At 30° the two-axis rule accepted 186 wrong restores versus 14 for the pooled score. At 90° the projection won 0 versus 7. Genuine acceptance was 383 versus 392.

**Fresh validation.** I froze the 128-pair pilot cutoff and used 2,000 new episodes per condition at strength 0.15. The all-distinct control had its own null calibration. Angles share random draws within an episode.

| 512-row design | Genuine accepted | Wrong 0° | 30° | 60° | 90° |
|---|---:|---:|---:|---:|---:|
| 128 pairs + 256 singles | 97.05% | 4.25% | 3.55% | 1.95% | 1.45% |
| 512 singles | 97.90% | 7.00% | 5.95% | 3.45% | 2.35% |

The 128-pair genuine Wilson lower bound is 96.21%. The worst wrong cell is 85/2,000 with a pointwise 95% Wilson upper bound of **5.23%**. The criterion remains open.

**Next test.** Compare this score, the existing scaled cross-moment, both estimated axes and a jointly calibrated combination on identical episodes. Sweep angles every 15°, strengths 0.10–0.30 and repeat correlations 0, 0.25 and 0.50. Include clustered held-out embeddings. Freeze a rule before confirmation. Report worst-angle and episode-level bounds with multiple comparisons accounted for. Require genuine lower bound above 95% and wrong upper bound below 5% across claimed regimes.

#### 2. Critical — Replace the simulated admission decision with measured evidence

Q2 links the stored row to retrieval. Its decision is a random draw using the simulator's genuine label with acceptance probabilities 0.85 and 0.15. The query is the truth vector. Independent feedback also supplies truth immediately. This measures how a gate of assumed quality would help. It does not measure the implemented gate's quality.

I replayed the same 60 streams and changed only the admission probabilities.

| Admission policy | Served squared error | Mean target rank | Harmful writes |
|---|---:|---:|---:|
| Original 85% true / 15% false | 0.3540 | 2.11 | 273 |
| 85% true / 30% false | 0.4887 | 3.45 | 525 |
| Unselective, original expected overall admission rate | 0.7359 | 6.34 | 384 |

**Next test.** Produce each proposal and verification residual from observed evidence. Hide truth and the change schedule from the decision function. Use independently sampled queries, delayed noisy feedback, multiple facts and unrelated queries. Evaluate before feedback, after resolution and across restart. Compare against feedback-only, forced rejection, indiscriminate admission and an actual rate-matched random control. Require improved target rank without worse served error than feedback-only or increased worst-5% collateral damage. Record false admission, coverage and paired intervals by stream.

#### 3. Critical — Reject a stale branch even when its local version is higher

The equal-version test passes. I loaded two stores at version 0. A changed row 0 and saved version 1. B changed row 1 and correctly failed to save its divergent version 1. B then changed row 2 and saved version 2. Reload showed **A's row 0 edit had disappeared**. The higher counter does not establish ancestry.

**Next test.** Persist index identity and the last durable parent digest. Compare that parent to the current destination under the writer lock before replacing it. Preserve idempotent retries and permit several unsaved edits from a valid parent. Require an explicit rebase after conflict. Test both completion orders, divergent branches ahead by 1–10 edits, reloads and separate processes if supported. Every acknowledged edit must survive or have an explicit superseding operation.

#### 4. High — Separate expired history from immediate retries after a gap

Q4 reproduces bounded storage and the advantage of local weighting under immediate feedback. The counter fix handles the original duplicate case. With lateness 4, I sent feedback-only IDs 1, 2, 3, 4, 5, 5. The missing 0 caused the final retry of 5 to count as expired. The update was correctly suppressed, but duplicate stayed zero. This is a telemetry error.

**Next test.** Keep recent membership independently of the contiguous prefix. Define the exact lateness boundary and test gaps at the beginning and middle of streams, reordered feedback, immediate retries, legacy snapshots and reloads. Compare counters to a full evaluator ledger. Count every known in-window retry once as duplicate, never apply it twice and label truly unclassifiable history separately. Then compare shared, local and pooled weights with 25% delayed audits at equal storage over 100 and 1,000 facts.

## Rounds 94–97 | Windows saves pass. Two writers can still disagree on version 1.

**Manifold recommendation.** Keep the normalized learner and use the Round 97 checkpoint fix with one authoritative writer per index. Use bounded feedback tracking with an explicit version numbering and lateness policy. Keep autonomous permanent writes and recall-driven publication experimental.

[Round 94](https://github.com/Stratum-Research-Group/Exetasis-Peira/blob/802bc7b27dc10a8cf34e302b8adc690b72ea2be2/docs/research-round94.md) · [Round 95](https://github.com/Stratum-Research-Group/Exetasis-Peira/blob/802bc7b27dc10a8cf34e302b8adc690b72ea2be2/docs/research-round95.md) · [Round 96](https://github.com/Stratum-Research-Group/Exetasis-Peira/blob/802bc7b27dc10a8cf34e302b8adc690b72ea2be2/docs/research-round96.md) · [Round 97](https://github.com/Stratum-Research-Group/Exetasis-Peira/blob/802bc7b27dc10a8cf34e302b8adc690b72ea2be2/docs/research-round97.md) · [Latest module](https://github.com/Stratum-Research-Group/Exetasis-Peira/blob/802bc7b27dc10a8cf34e302b8adc690b72ea2be2/manifold_v2.py) · [Replay](Exetasis-Peira-tests/round95_97_check.py) · [Windows log](Exetasis-Peira-tests/round95_97_check.txt) · [Independent probes](Exetasis-Peira-tests/round97_extra.py) · [Probe output](Exetasis-Peira-tests/round97_extra.txt)

I reviewed Round 94's 200-seed comparison without rerunning it. For Rounds 95–97 I verified the parent chain, recorded script hashes, result digests and manifests. All 12 experiment sections reproduced within tolerance. The replay checks for positive reader progress because scheduling changes the count. The Windows concurrent-save unit test failed at 95 and 96. At 97 **25/25 tests passed**, with zero errors in 160 same-process saves, 59,498 live reads and exact scores after the stale version attempt. Run either linked Python script with NumPy and the checkout path as argument one. The replay continues through historical unit failures, so inspect the log.

### Overnight coverage

All ten topics now have experimental results. The evidence supports different levels of use.

| Items | Finding and remaining limit |
|---|---|
| 1, 6 — Numerical stability | Round 94 confirms the normalized fit across scales. Round 96 lowers the energy cutoff to 1e-24, preserving the tested statistic through scale 1e-10. |
| 2, 3 — Recall | Requiring all 16 windows to pass reduced wrong acceptance at strength 0.30 from 63% to zero. At 0.15 it remained 53.5%. Testing the maximum against the same cutoff implements the identical decision. The second projection had access to the simulated change direction. |
| 4, 7 — Rare facts and audits | Local weighting reduced rare-fact error from 0.2482 to 0.0073 with two facts. Stratified weighting improved served error from 0.0397 uniform to 0.0391 at similar average audit counts. Test both together with sparse delayed labels. |
| 5, 9 — Feedback and reversals | Round 96 blocked 600/600 stale replay attempts. Recovery still left mean distance 0.1001 from the original. Round 97 bounds the feedback window, with costs depending on ID spacing. |
| 8 — Interruptions | At 30% interruptions the cooldown policy completed six fits versus one with resets. Both had late error 0.0367. Test adaptation after a real switch before selecting a policy. |
| 10 — Evidence allocation | The 25% setting had the best reported discrimination score among the tested settings. Its actual row count exceeded 512. |

### Round 98 investigations for Nick

#### 1. Critical — Prevent equal-version checkpoint conflicts

I loaded two stores from the same version 0. A updated document 0 and saved version 1. The original version 0 was correctly blocked. B updated document 1 from the old baseline and saved its own version 1. The file still reported 1, but the maximum absolute score difference was **6.7071**. A's update disappeared. The current guard checks only for a strictly newer disk version.

**Test.** Give each index a stable identity and each snapshot a parent identifier and content digest. Permit an identical retry. Reject a divergent sibling or require an explicit rebase. Force both writer orders, concurrent disk reloads and interrupted saves. The existing reader threads query live memory. Test separate processes only under a defined coordination protocol.

**Pass condition.** The same index and snapshot identifier always yield identical scores. A stale sibling cannot silently replace an acknowledged update. A failed or refused write returns an unambiguous status, and restart preserves the last acknowledged state.

#### 2. Critical — Measure useful writes and downstream retrieval together

Round 97 Q3 proves that clearing both branches removes leftover stages. All eight arms returned exactly the same served error (0.0035987). Each step stages a new proposal before reading, truth starts correct and stays fixed, and only correct proposals can be accepted. Q4 shows that a gate can stop publication and reload exactly. The 32-dimensional gate input and randomly generated 16-dimensional document update are unrelated.

**Test.** Use a single learned mapping to produce the candidate row and its verification residuals. Include genuine A → B changes, reversals and false corrections. Read after resolution before restaging. Replay the same noisy audit stream with feedback-only, forced rejection, disabled gate and enabled gate. Measure stale answers, useful and harmful writes, worst-5% damage, retrieval rank of the corrected document and unrelated query regressions. Restart with pending feedback.

**Pass condition.** Beat forced rejection on genuine changes and the disabled gate on harmful publications. Require paired intervals across streams, preserved restart decisions and no worse served error than feedback-only. Report coverage and recovery delay.

#### 3. High — Learn the second direction under a real observation budget

I compared paired synthetic windows with a known primary axis. For a perpendicular change of strength 0.30, the exact second axis accepted **0/1,000 wrong restores**. An unrelated orthogonal axis accepted **979/1,000**. Genuine acceptance was 975 and 979 respectively. This deliberately tests a blind direction. If both tested axes are perpendicular to the change, neither projection sees it.

Round 96 E10 uses four times the integer quotient of calibration size divided by 32 as the number of calibration windows. Each window contains the full calibration size. At 25%, **16 × 128 + 384 = 2,432 rows**. Across settings the total ranges from 1,051 to 18,560. The experiment also supplies the true axis. A fixed-budget optimum remains open.

**Test.** Separate reusable offline threshold fitting from the online budget. For 512 new observations, spend 16, 32, 64 or 128 replicate pairs on axis estimation and exactly 512 minus twice that many rows on recall. Learn the second direction from independent evidence. Hold out change angles, compare against the matrix gate and include the known-direction upper benchmark. Charge repeated attempts and report unique rows as well as all observations.

**Pass condition.** Publish the per-episode ledger, worst-angle false restores and genuine recall at both 0.15 and 0.30. Seek a genuine lower 95% bound above 95% and a wrong upper bound below 5% without selecting axes on evaluation labels.

#### 4. High — Specify feedback expiry and test local learning under delay

The reported 506-byte result uses per-fact consecutive IDs and two coordinates. With the original eight-coordinate replay, 100,000 decisions and reloads, I measured **549 bytes** with per-fact IDs versus **16,955 bytes** with global IDs. Global spacing retained 1,024 entries at both 10,000 and 100,000 decisions. Both layouts applied all 100,000 updates. An immediate duplicate of version 0 also incremented expired_late_feedback. That counter cannot estimate unseen late arrivals on its own.

**Test.** Compare contiguous and sparse IDs through one million events. Include duplicate retries, previously unseen arrivals at offsets 1,023, 1,024 and 1,025, reloads and hot versus rare facts. Keep a full history in the evaluator only. Compare global, local and partially pooled weights at matched storage and audit cost. Define whether lateness counts version distance, time or per-fact events.

**Pass condition.** Match every eligible reference update exactly once. Distinguish known duplicates from events too old to classify, report true missed feedback from the evaluator, and show bounded storage and rare-fact error across delays.

## Round 93 | Normalization works. Checkpoint ordering and feedback history remain open.

**Manifold decision.** Adopt the normalized fit in the research branch. Use one checkpoint writer per destination and keep autonomous permanent writes gated. Continue testing the recall statistic as a diagnostic. No real-embedding cell yet clears both confidence bounds.

[Report](https://github.com/Stratum-Research-Group/Exetasis-Peira/blob/890fad41f5c454c74de702a169a20fdb4be116b2/docs/research-round93.md) · [Script](https://github.com/Stratum-Research-Group/Exetasis-Peira/blob/890fad41f5c454c74de702a169a20fdb4be116b2/research_round93.py) · [Module](https://github.com/Stratum-Research-Group/Exetasis-Peira/blob/890fad41f5c454c74de702a169a20fdb4be116b2/manifold_v2.py) · [Artifact](https://github.com/Stratum-Research-Group/Exetasis-Peira/blob/890fad41f5c454c74de702a169a20fdb4be116b2/runs_v3/research_round93/results.json) · [Independent checks](Exetasis-Peira-tests/round93_check.py) · [Windows output](Exetasis-Peira-tests/round93_check.txt)

I verified commit 890fad4's parent, module and script hashes, result digest and manifest. **21 of 22 tests passed locally on Windows.** The concurrent save test failed on two runs. Q2 and Q3 reproduced. Q4 diverged. For Q1 I checked the split logic, replayed the document index draws and recomputed Wilson intervals from reported counts. I lacked the local MiniLM and dataset caches for an embedding rerun. Run the review script alongside overnight.py with Python, NumPy and a checkout path. It records unit failures and continues diagnostics, so check the output even if the process completes.

### What closed

Both the initial and challenger fits now divide their step by squared input norm plus a small regularizer. I repeated the original 100-seed reversal pilot. Median normalized late error was **0.10319** at scales 0.5, 1 and 2. At scale 2 the earlier median was 44,766. This closes the observed instability for those inputs. The commit watermark also bounds history for the rejection-only workload. Unique temporary names remove the previous shared-path collision.

### Round 94 investigations for Nick

#### 1. Critical — Prevent checkpoint rollback and simultaneous replacement failures

The upstream Q4 workers all save the same version. On this Windows host the direct replay returned 75 errors in 160 attempts. Five further runs gave **328 access-denied errors in 800 attempts**. Serializing the entire save within one process gave **0/800**. All ten final files reloaded, illustrating why a reload check alone misses failed saves.

I also forced a deterministic order. Save A captured version 0 and paused before replacement. Save B published and persisted version 1, which I loaded successfully. A then completed. Disk returned to 0 while the live store remained at 1. Maximum absolute score difference was 4.407.

**Test.** Serialize each destination from capture through replacement, or reject stale versions at publication. Test multiple instances targeting one path, both completion orders, concurrent readers and an interrupted writer on Windows and Linux. Use barriers outside any new lock. Define the supported process model. Require zero unexplained failed calls, monotonic durable versions and scores matching a reference snapshot after restart.

#### 2. Critical — Bound feedback deduplication without losing delayed evidence

With four facts and 100,000 rejections I measured 372 serialized bytes. Supplying saved candidates and independent targets on the same number of rejections retained **100,000 feedback IDs and 989,314 bytes**. Commit watermarks leave the separate feedback history unbounded.

**Test.** Compare the full set against a per-fact contiguous feedback watermark plus a bounded out-of-order window. Include gaps, duplicate feedback, late first arrivals, feedback-only calls and restarts. Define a maximum lateness or explicit expiration policy before claiming bounded storage. Check every in-window weight update against the full-set reference, count late events separately and plot bytes through one million decisions. Require a plateau at fixed fact count and lateness, with no double updates or missing valid feedback.

#### 3. High — Verify distinct-input recall and repeated decisions

Round 93 separates seeds and document pools and fits PCA on calibration documents. Each dataset has its own threshold. Sampling with replacement produced about 401 distinct rows per 512 draws in both datasets. These are real inputs with simulated residuals and aligned changes.

| 512 draws | Genuine accepted | Genuine lower 95% Wilson bound | Wrong accepted |
|---|---:|---:|---:|
| SciFact | 381/400 | 92.7% | 0/400 |
| NFCorpus | 382/400 | 93.0% | 0/400 |

**Test.** Compare 400 and 512 unique documents against the existing replacement sampler. Freeze thresholds before unseen splits. Compare one attempt with repeated overlapping windows and fresh confirmation. Include off-axis changes and the public matrix gate. Estimate per-episode bounds across independent trajectories and report variation across document splits. Require genuine lower bound above 95% and wrong upper bound below 5% per claimed regime. Additional trials alone cannot fix a biased threshold.

#### 4. High — Complete the write-policy and retrieval experiments

Round 93 Q2–Q4 addressed other questions. The Round 92 cleanup comparison and causal pipeline still need completion. Cross acceptance and rejection cleanup independently with zero and 0.30 write weights, keeping version checks, audits and feedback eligibility identical. Include feedback-only and fresh-ID revalidation controls. Measure served error, permanent error, worst-5% damage and stale reads.

Then stage and resolve the same IDs, run the learned gate before publication and trace decisions to retrieval scores. Compare gate enabled, disabled and forced rejection across a restart. Require nonzero feedback, no superseded reads and exact reference scores. Keep writes gated unless served quality matches feedback-only and permanent error improves without greater tail damage.

### Overnight coverage

The original [overnight plan](Exetasis-Peira-tests/overnight.md) remains available. Item 1's observed failure is fixed. Item 5 is partial. Round 93 does not report items 2–4 or 6–10. The runner now accepts **--round93** with a fresh output directory. I smoke-tested this option and reused the 100-seed learner generator separately. No full overnight run was launched.

**[Overnight experiments for Nick](Exetasis-Peira-tests/overnight.md)** · Six runnable diagnostics, a 100-seed pilot and four additional investigations complement the Round 93 plan below.

## Rounds 91–92 | Recall holds up on fresh synthetic windows. Permanent writes remain gated.

**For the AI Manifold**, use the input-dependent statistic as a diagnostic alongside the existing gate. Keep the default rejection cleanup, use provisional reads with permanent writes disabled as the comparison policy, and serialize checkpoint saves to each destination. The next milestone should show that a recall decision actually changes what a reader receives.

[Round 91 report](https://github.com/Stratum-Research-Group/Exetasis-Peira/blob/19fd9bc575bc7e187b42091df75b47c10f0bac3b/docs/research-round91.md) · [Round 92 report](https://github.com/Stratum-Research-Group/Exetasis-Peira/blob/1cdaf3c20de42785fb95e3a39a3c87d93b0a0daa/docs/research-round92.md) · [Experiment](https://github.com/Stratum-Research-Group/Exetasis-Peira/blob/1cdaf3c20de42785fb95e3a39a3c87d93b0a0daa/research_round92.py) · [Module](https://github.com/Stratum-Research-Group/Exetasis-Peira/blob/1cdaf3c20de42785fb95e3a39a3c87d93b0a0daa/manifold_v2.py) · [Review code](Exetasis-Peira-tests/round91_92_check.py) · [Review output](Exetasis-Peira-tests/round91_92_check.txt)

I verified both parent commits, script and module hashes, result digests and manifests. All 18 Round 91 and 19 Round 92 unit tests passed. I reproduced all four Round 91 sections and Round 92 Q2–Q4. For Round 92 Q1 I checked the Wilson intervals from the saved counts. The SciFact corpus and MiniLM snapshot were absent locally, so I did not rerun encoding. Run the linked script with NumPy and a Git checkout containing both commits.

Round 91 closes the default stale-read case after rejection and reload. The newer stage survives older feedback. The failed publication and two-writer tests also reproduced. Double confirmation reduced worst-5% damage from 0.2411 to 0.0414, but served squared error remained above the no-write policy (0.2946 versus 0.2606).

### Round 93 investigations for Nick

#### 1. Critical — Repeat the embedding experiment on independent windows

Round 92 reports 389/400 genuine and 0/400 wrong restores with 512 centered inputs. The document vectors come from SciFact. The changes and noise are simulated. Calibration uses seeds 92100–92699 and evaluation uses 92200–92599. Every evaluation window therefore repeats its calibration noise axis, replicate sample and document indices. The extra direction draw changes the residuals. The two sets share the experimental conditions, so the reported intervals alone cannot establish independent transfer. Sampling with replacement also permits duplicate documents.

Round 91 has partial overlap for the smaller input counts. I kept its thresholds and changed evaluation to seeds 991400–991799. Each row has 400 genuine and 400 aligned-change trials.

| Inputs × repeats | Correlation | Genuine accepted | Wrong accepted |
|---|---:|---:|---:|
| 64 × 8 | 0.25 | 396 | 85 |
| 128 × 4 | 0.25 | 391 | 1 |
| 256 × 2 | 0.25 | 392 | 0 |
| 512 × 1 | 0 | 393 | 0 |

**Test.** Split documents before fitting PCA. Use separate random streams for calibration and evaluation, assert disjoint IDs and seeds, and sample unique documents per window. Freeze the centered 512-input rule before evaluation. Test held-out SciFact and NFCorpus separately. Rotate the change away from the estimated axis and include genuine input-dependent noise. A change orthogonal to the estimated axis vanishes from the projected residual, so measure whether the existing matrix gate catches it.

**Decision.** Report each condition separately with confidence bounds and variation across document splits. Target a genuine lower bound above 95% and a wrong upper bound below 5%. Restrict the claim to the conditions that pass.

#### 2. Critical — Separate acceptance cleanup, rejection cleanup and writing

Round 92's keep_on_reject switch changes **both** accepted and rejected cleanup. The reported 88.5% is the gap recovered by changing both together. The no-write branch also bypasses commit-time version checks. I separated the two cleanup decisions in memory and replayed the same 40 streams at a write weight of 0.30.

| Clear after accept | Clear after reject | Served error | Permanent error |
|---|---|---:|---:|
| Yes | Yes | 0.31658 | 0.60372 |
| No | Yes | 0.31455 | 0.60372 |
| Yes | No | 0.28700 | 0.60372 |
| No | No | 0.28349 | 0.60372 |

With acceptance cleanup enabled, retaining older stages after rejection alone recovers about **79%** of the gap to feedback-only (0.27917). Rejection cleanup explains most of the effect. Simply retaining old stages reintroduces the superseded-read behavior fixed in Round 91.

**Test.** Cross all four cleanup policies with write weights 0 and 0.30 under identical audits, feedback eligibility and version checks. Use the original feedback-only arm as a separate control. Compare immediate deletion with a fresh-ID, independently revalidated provisional value. Record how often an older proposal contributes to reads, damage per fact, worst 5%, actual checks and paired intervals.

**Decision.** Retain the default cleanup until a replacement preserves the Round 91 version guarantees, matches feedback-only served accuracy and improves permanent error without increasing tail damage.

#### 3. High — Make the pipeline demonstrate a causal effect on retrieval

Round 92 Q2 exercises the four components in one process. With fact ID equal to time modulo ten, only even facts are staged and only odd facts are resolved. The recorded feedback update count is zero. The recall gate runs after the loop using the generator's factors. The index receives target rows directly and checks version and finiteness sequentially.

**Test.** Stage and later resolve the same IDs, pass learned factors and observed residuals to the gate, then publish the permitted result. Keep rejected candidates out of the index. Replay with the gate disabled and with forced rejection. Include a restart while feedback is pending and readers overlap publication.

**Decision.** Trace each event through proposal, decision, memory version, index version and score. Require nonzero feedback updates, exact agreement with a reference index, identical resumed decisions and a measurable change in retrieval when the gate is disabled.

#### 4. High — Protect overlapping checkpoint saves

The stray temporary file test passed. I paused one save immediately before replacement and completed a second save to the same destination. Both used the same temporary filename. The first save raised FileNotFoundError. The newer checkpoint loaded correctly and matched the live scores in this schedule.

**Test.** Serialize saves per destination from capture through replacement, or use unique temporary files with an explicit guard against older versions replacing newer ones. Force both completion orders. Interrupt a subprocess during writing and immediately before and after replacement. Check the saved version, mask, calibration and scores after restart.

**Decision.** A successful newer save must never regress. Readers should recover a complete old or new snapshot. Document single-process and multi-process guarantees separately and distinguish process interruption from power loss.

## Round 90 | A better test for recall and a remaining version conflict

**Manifold recommendation.** Continue testing immutable snapshots and provisional reads. Keep autonomous permanent writes gated. The strongest new lead is to ask whether the input predicts the residual along the noisiest direction. This separated genuine recall from an aligned change even with one observation per input in a synthetic test.

[Report](https://github.com/Stratum-Research-Group/Exetasis-Peira/blob/c3922236c6a3c2849ec3d7ca7db06fbbfb8163d9/docs/research-round90.md) · [Module](https://github.com/Stratum-Research-Group/Exetasis-Peira/blob/c3922236c6a3c2849ec3d7ca7db06fbbfb8163d9/manifold_v2.py) · [Script](https://github.com/Stratum-Research-Group/Exetasis-Peira/blob/c3922236c6a3c2849ec3d7ca7db06fbbfb8163d9/research_round90.py) · [Results](https://github.com/Stratum-Research-Group/Exetasis-Peira/blob/c3922236c6a3c2849ec3d7ca7db06fbbfb8163d9/runs_v3/research_round90/results.json) · [Independent checks](Exetasis-Peira-tests/round90_check.py) · [Output](Exetasis-Peira-tests/round90_check.txt)

I verified the parent, module and script hashes, result digest and manifest at c392223. All 16 tests passed. All four result sections reproduced locally within the harness tolerances. The additional tests below use synthetic inputs. Run the linked Python script with NumPy and the path to a Git checkout containing that commit.

### Round 91 investigations for Nick

#### 1. Critical — Give superseded proposals a defined lifetime

The default accept path clears older stages. Invalid vectors no longer consume retry IDs. A JSON round trip preserved learned weights, pending state and duplicate protection. One policy question remains after rejection.

Start with a zero vector, stage version 1 with both coordinates +1, directly reject version 2, then save and reload. I read **[0.2125, 0.2125]**. Accepting version 1 now returns false because the resolved watermark has reached 2. A proposal barred from commitment can still influence predictions.

**Experiment.** Compare clearing all stages through the resolved version with retaining an older proposal only after explicit revalidation under a new ID. Exercise both resolution orders, equal versions, the optional cleanup override, missing feedback and reload between every pair of actions. Include a newer pending stage while older feedback arrives.

**Pass condition.** No superseded value contributes to a read without recorded revalidation. Preserve newer stages and make duplicate or invalid calls leave the complete state unchanged. Compare every read and watermark against a small reference state machine.

#### 2. Critical — Measure the cost of small harmful writes

At random audit probability 0.15, **23 of 100 writes helped and 77 hurt** across 40 streams. A helpful write reduced squared error by 0.928 on average. A harmful one added 0.132. This explains how average error can improve while most writes damage their target.

Served error was 0.2700 versus 0.2755 at 0.25 with no permanent writes. The paired 95% bootstrap interval for the difference was [−0.00979, −0.00148]. The policies averaged 74.05 and 77.93 checks under the same cap of 90. The split changes both feedback and writes, so this comparison cannot isolate the effect of writing. The upstream classification uses proposal-time truth. Tracking truth at resolution found one intervening change at 0.02 and no classification flips across all splits.

**Experiment.** Replay identical audit IDs, delays and evidence with writes disabled, current writes, and writes requiring independent confirmation. Charge confirmation to the same budget and report actual checks. Freeze the policy before running fresh streams. Record live truth at resolution for evaluation only. Measure cumulative damage per fact, worst 5% of facts, recovery time and served error.

**Pass condition.** Advance only if paired intervals favor lower permanent error and lower damage in the worst 5% versus current writes, with served error no worse than the matched no-write control. Report abstentions and missed genuine corrections.

#### 3. High — Detect input-dependent residuals at equal observation cost

Round 90's four independent repeats yielded 19/400 wrong restores. The approximate 95% Wilson interval spans 3.1–7.3%, so a sub-5% rate remains uncertain. Eight repeats gave 0/400 independent and 88/400 correlated wrong restores. The 512-input threshold of 0.025 rejected every genuine window too.

I estimated the leading noise direction $\hat u$ from separate replicate differences. For residual matrix $R$, set $e=R\hat u$. With unit input rows $x_i$ of $X$, compute

$$
T=\frac{\|X^\top e\|^2}{\|e\|^2}-1
=\frac{\sum_{i\ne j} e_i e_j x_i^\top x_j}{\sum_i e_i^2}.
$$

Under independent, centered input rows independent of the residuals, the cross terms have conditional mean zero. An aligned change proportional to $Xv$ makes the projected errors predictable. Large $T$ is evidence against restoration. The test never receives the true change direction.

I fitted separate 97.5th percentile thresholds on 600 genuine windows per input count with independent noise, then froze them for 400 new paired windows per condition. Each cell uses 512 observations plus 256 separate calibration pairs per window. Entries give **genuine accepted / wrong accepted**, each out of 400.

| Inputs × repeats | Repeat correlation | Recalibrated spectrum | Input statistic alone | Require both |
|---|---:|---:|---:|---:|
| 64 × 8 | 0 | 387 / 0 | 398 / 19 | 385 / 0 |
| 64 × 8 | 0.25 | 387 / 62 | 398 / 90 | 385 / 24 |
| 128 × 4 | 0.25 | 393 / 21 | 385 / 1 | 378 / 0 |
| 256 × 2 | 0.25 | 393 / 14 | **392 / 0** | 385 / 0 |
| 512 × 1 | independent | 391 / 44 | **385 / 0** | 376 / 0 |

**Experiment.** Replicate the 256 × 2 and 512 × 1 results through the public recall gate. Include real clustered embeddings, shifted noise axes, input-dependent noise without a change, off-axis changes and zero residuals. Compare against an input permutation control and spectral thresholds at matched genuine acceptance. Count calibration samples and latency. The table tests one synthetic aligned alternative and does not establish general recall safety.

**Pass condition.** Predeclare fresh evaluation cells. Seek a lower confidence bound above 95% genuine acceptance and an upper bound below 5% wrong acceptance per cell. Report failures separately. Combining both tests already costs genuine recall at 512 × 1.

#### 4. High — Verify publication under failed writes and long-lived readers

Nick's barrier test passed. I independently paused four readers inside the public snapshot_and_score call before the first matrix multiply, published a new version, then resumed them. All **128/128** outputs matched the captured version across 32 publications. This covers successful in-process overlap.

**Experiment.** Hold a reader across multiple publications. Inject a failure before publication, race two writers on overlapping document IDs and retry a batch. Record version, immutable reference scores, live snapshot count, peak bytes and reader latency. If only one writer is supported, enforce and test that contract.

**Pass condition.** Every score matches one complete published version. Failed batches leave the prior version intact. Successful disjoint changes survive, conflicting updates follow the documented order, and retained storage returns to baseline after readers release their references. Test restart recovery separately before making durability claims.

## Round 89 | The original replay bug is fixed. Older proposals can still affect reads.

**Keep permanent writes experimental.** Nick fixed the stale overwrite, duplicate commit and recycled-buffer failures from Round 88. I found a separate read-path issue after a newer direct commit, and a failed write can consume its retry ID. The snapshot store passed a stronger overlap test. The most promising mathematical lead is to repeat observations selectively when an apparent change points along a noisy direction.

[Report](https://github.com/Stratum-Research-Group/Exetasis-Peira/blob/41143f63ec477c93bc91c2e62846e2f9bcc020e9/docs/research-round89.md) · [Patched module](https://github.com/Stratum-Research-Group/Exetasis-Peira/blob/41143f63ec477c93bc91c2e62846e2f9bcc020e9/manifold_v2.py) · [Research script](https://github.com/Stratum-Research-Group/Exetasis-Peira/blob/41143f63ec477c93bc91c2e62846e2f9bcc020e9/research_round89.py) · [Independent checks](Exetasis-Peira-tests/round89_check.py) · [Output](Exetasis-Peira-tests/round89_check.txt)

I verified the parent, module, script and artifact hashes and manifest. All 13 upstream tests passed. All four result sections reproduced locally. The extra experiments below use synthetic data and leave Nick's source untouched.

### Round 90 investigations for Nick

#### 1. Critical — Keep reads consistent after resolution and retries

R89 rejects old writes after a commit. Its cleanup removes a staged entry only when its version equals the resolved version. Direct audits can resolve a newer proposal without staging it first.

| Reproduction on one fact | Observed state |
| --- | --- |
| Start at 0 and stage version 1 with value +1 | Version 1 available for blending |
| Directly accept version 2 with value −1 | Permanent value −0.30, version 1 still staged |
| Read at the initial 0.2125 weight | −0.02375, because the old +1 still participates |

A separate test submitted three coordinates for a two-coordinate fact. NumPy raised a shape error after the commit ID had entered the seen set. Retrying that ID with the correct shape returned false. The in-memory version sets also need a restart policy.

**Acceptance tests.** Validate dimensions and finite values before recording IDs or updating Hedge. Apply the write, version and deduplication state together. After acceptance, invalidate older stages or explicitly revalidate them against the new permanent vector. Separate the last accepted version from the last resolved decision, since rejection currently advances the same counter. Specify whether an older provisional value can remain after rejection. Exercise both resolution orders, duplicates, interrupted updates and save/reload. A failed call should leave the full state unchanged and permit a valid retry.

#### 2. Critical — Compare actual permanent benefit and served accuracy

The shared counter kept every replay within 90 checks. I compared Hedge with fixed 0.50 on the same 40 streams per split and measured the final permanent matrix against leaving the initial matrix unchanged. Both are mean squared L2 differences. Negative favors the tested policy. Intervals are paired 95% bootstrap estimates per split.

| Random probability | Hedge minus fixed 0.50 | Final permanent minus unchanged | Reads with a stage older than the resolution counter, out of 14,400 |
| ---: | ---: | ---: | ---: |
| 0.02 | +0.0197 [0.0037, 0.0371] | −0.0147 | 1,902 |
| 0.10 | −0.0098 [−0.0236, 0.0043] | −0.0130 | 1,201 |
| 0.15 | −0.0201 [−0.0340, −0.0059] | −0.0068 | 779 |
| 0.25 | −0.0421 [−0.0585, −0.0255] | 0 | 0 |

At 0.10 the lower average loss is inconclusive against fixed 0.50. At 0.15 the interval excludes zero. At 0.25 permanent writes are disabled. The last column includes rejected resolutions. Clearing older stages on acceptance alone reduced that count at 0.10 from 1,201 to 1,071 and slightly worsened served loss from 0.29335 to 0.29444. A cleanup rule alone cannot determine the quality of the older information.

**Next experiment.** Compare discard, keep-after-rejection and explicit revalidation at equal realized spend. Log pre/post write loss against truth at resolution, time to recover each shifted fact, damage on unchanged facts and final permanent error. Compare fixed 0.25 and 0.50, frozen 0.2125 and no writes. Freeze one split on validation, then evaluate it on new streams. Count a correction as useful only when it improves the fact.

#### 3. High — Repeat uncertain measurements along the noise axis

R89's split predictor still accepted 68.5% of aligned changes. I kept the pooled whitener, 256 calibration pairs, K=64 inputs, noise 0.15, strength 0.30 and the original spectral thresholds. I averaged repeated noisy outputs for each fixed input before scoring. Counts below are from 400 fresh paired windows per condition. The test measures only the spectral decision.

| Repeats per input | Genuine accepts, independent | Wrong aligned accepts, independent | Genuine accepts, correlation 0.25 | Wrong aligned accepts, correlation 0.25 |
| ---: | ---: | ---: | ---: | ---: |
| 1 | 393 | 340 | 395 | 342 |
| 2 | 390 | 186 | 391 | 250 |
| 4 | 394 | 19 | 388 | 141 |
| 8 | 390 | 0 | 387 | 69 |

A persistent operator change survives averaging. For equal-variance observations with common pairwise noise correlation $\rho$, the variance of their mean is $\sigma^2[\rho+(1-\rho)/m]$. Eight repeats at correlation 0.25 provide only about 2.91 independent observations per input. Four independent repeats gave 4.75% wrong accepts, close enough to the 5% target to warrant a larger validation set. Eight independent repeats required 512 output observations for 64 inputs, excluding calibration.

**Next experiment.** Compare one pass, fixed repeats and sequential confirmation at equal observation cost. Include 512 distinct inputs as a control. Estimate correlation from independent calibration data and freeze the decision boundary before testing. Evaluate the full RecallGateV2 on learned operators, including genuine returns, weak changes, rotating noise axes and shared-source noise. Report confidence intervals, abstention, latency and observations per decision. Where independent repeats are unavailable, measure the cost of deferring permanent restoration.

#### 4. High — Preserve a real overlap test and add restart coverage

In R89 Q4, readers reach the first barrier after snapshot_and_score returns. The writer therefore publishes after scoring finishes. I moved the synchronization point into the first matrix multiplication, after capture and before computation. Four readers paused, the writer published the next version, then scoring resumed. **All 128 reads across 32 publications matched both the expected version and the complete score matrix.** This supports the current copy-on-publish implementation under the tested CPU schedule.

**Next experiment.** Keep both the interleaving and deliberate mismatch control in the unit suite. Hold multiple generations concurrently while changing masks, calibration and migrated vectors. Restart between publication and acknowledgement. Verify version identity and scores against independent manifests after recovery. Report peak retained bytes, queueing and end-to-end latency with slow readers.

## Rounds 87–88 | What v2 can safely do today

**Use the v2 snapshot store and compact learner in controlled Manifold experiments. Keep permanent writes disabled until delayed and duplicate resolutions are safe.** I reproduced a stale overwrite after a newer version had already committed. The research scripts and all eleven upstream tests passed their numerical or functional checks, but those tests miss this sequence.

[Round 87](https://github.com/Stratum-Research-Group/Exetasis-Peira/blob/15dac86c9d7531fe5e67eee65811611032b9c8de/docs/research-round87.md) · [Round 88](https://github.com/Stratum-Research-Group/Exetasis-Peira/blob/212d991d853ca9c75e1c0ba13c3f1f5895975782/docs/research-round88.md) · [v2 module](https://github.com/Stratum-Research-Group/Exetasis-Peira/blob/212d991d853ca9c75e1c0ba13c3f1f5895975782/manifold_v2.py) · [Review harness](Exetasis-Peira-tests/round87_88_check.py) · [Captured output](Exetasis-Peira-tests/round87_88_check.txt)

I checked both parent links, scripts, results, manifests and module digests. Both Q1 and Q2 replays matched. I reran Q3 locally in both rounds. R88 errors, fits and replacements matched, while allocation peaks varied by environment. I reviewed the GPU retrieval experiments from source and artifacts and ran a separate CPU concurrency test. The four v2 classes are exercised separately. An end-to-end stream connecting recall, learning, audit and retrieval remains open.

### Round 89 priorities for Nick

#### 1. Critical — Make version resolution safe after commit and on retry

Starting with scalar memory 0, I staged version 2 and resolved it with +1. Memory became 0.30. Resolving older version 1 with −1 succeeded and changed memory to −0.09. Retrying version 1 succeeded again and produced −0.363. The check consults only the current provisional entry, which disappears on commit. The existing test exercises an older response while the newer stage still exists.

Two other reproductions concern ownership of input arrays. Changing a caller's float64 proposal after staging changed the next read. Feeding the rangefinder one reusable float32 buffer left 32 distinct row IDs backed by a single array. This can silently change training data between capture and fitting.

**Acceptance tests.** Persist the highest committed version per fact, reject stale staging and writes, and make repeated decisions idempotent. Track feedback IDs separately so a feedback-only call can teach Hedge once without authorizing a permanent write. Exercise all permutations of stage, accept, reject, retry and delayed feedback across two facts, including restart. Compare memory, predictions and update counts against a reference log. Copy retained vectors or require immutable owned inputs. Verify identical results with fresh and recycled buffers.

#### 2. Critical — Enforce a real shared audit budget and measure successful corrections

R87 found a benefit from independent random feedback. R88's comparison against the frozen 0.2125 mixture reproduced, including the gain at a nominal random share of 0.02. However, the targeted token bucket and random sampling operate separately. A random request is made only for an eligible read left over after targeting. The nominal rates sum to 25%, while the actual number of checks varies.

I counted requests before resolution, successful Hedge updates and accepted writes over the same 40 streams of 360 events. The nominal allowance is 90 checks. Fixed 0.50 uses the same read-time candidates and write decisions.

| Random probability | Mean checks | Range | Hedge updates | Accepted writes / harmful | Hedge loss | Fixed 0.50 |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 0 | 83.55 | 75–90 | 0 | 6.80 / 5.80 | 0.3099 | 0.2884 |
| 0.02 | 80.55 | 70–88 | 3.48 | 5.95 / 5.18 | 0.2994 | 0.2910 |
| 0.05 | 76.98 | 64–95 | 9.25 | 5.28 / 4.63 | 0.2919 | 0.2941 |
| 0.10 | 73.78 | 60–92 | 21.28 | 3.98 / 3.53 | 0.2886 | 0.3010 |
| 0.15 | 74.65 | 63–90 | 35.10 | 2.40 / 2.15 | 0.2814 | 0.3092 |
| 0.25 | 81.95 | 67–106 | 66.10 | 0 / 0 | 0.2706 | 0.3245 |

The all-random endpoint disables permanent writes. At 0.15, only 0.25 accepted writes per stream on average were clean. Even those need a separate check for whether they corrected a stale fact. The experiment cannot select a production split from harmful counts alone.

**Next experiment.** Charge both kinds of request to one causal budget. Enforce the cap on every stream, report unused capacity and compare at matched realized spend. Include fixed 0.25, fixed 0.50, frozen 0.2125 and no-write controls. Track stale-fact recovery time, useful corrections, damage per accepted write and served loss. Randomize feedback quality and availability. The current independent targets are generated from simulator truth plus noise.

#### 3. High — Pool background variance and test changes along the noisy axis

R87's diagonal calibration failed on rotated noise. R88 showed that estimating a full covariance from 256 replicate differences often rejects genuine matches. Both studies measure acceptance on synthetic residual windows. R88 calls the whitener directly. The complete RecallGateV2 path still needs testing, and the spectral check is disabled by default unless a cutoff is supplied.

I tested a covariance model with one dominant direction and a common background variance. Keep the largest empirical eigenvalue $\lambda_1$ and its unit eigenvector $u$, pool the other 63 eigenvalues into their mean $b$, and use

$$
W=b^{-1/2}I+(\lambda_1^{-1/2}-b^{-1/2})uu^\top.
$$

This matches the structure of the simulator without being given the noise axis. The table counts accepted windows out of 200 fresh paired trials per cell, K=64, noise 0.15, external change strength 0.30. Only the spectral decision is measured.

| Replicate pairs | Genuine, full covariance at 0.01 shrinkage | Genuine, pooled | Wrong, random direction pooled | Wrong, aligned with noise pooled | Genuine after noise axis changes, pooled |
| ---: | ---: | ---: | ---: | ---: | ---: |
| 128 | 0 | 184 | 0 | 120 | 0 |
| 256 | 4 | 194 | 0 | 171 | 0 |
| 512 | 89 | 198 | 0 | 188 | 0 |

**The main risk is suppressing real change along the direction being whitened.** At 256 pairs, genuine acceptance rose from 2% to 97%, but 85.5% of aligned changes passed. More precise estimation alone did not solve that ambiguity.

**Next experiment.** Sweep the angle between the change and the noise axis, introduce multiple noise directions and rotate them after calibration. Run the complete gate on learned operators. Test an additional prediction check along the dominant noise direction using disjoint future inputs. Compare pooled, full and diagonal estimates at equal observation counts. Report identity errors, abstentions and prediction loss by angle. Preserve the 90% genuine and 5% wrong-restore targets per material change family.

#### 4. High — Verify concurrent snapshots against their contents and measure retained memory

Both research scripts assign zero to the torn-read metric. R88's GPU readers observed only one version on each corpus. Those timings describe scoring under load, with little evidence about publication overlap. The v2 reader briefly acquires a lock to capture references and then scores outside the lock.

I forced four readers to pause immediately after snapshot capture, published a new batch and resumed scoring. **All 128 reads across 32 publications matched both the expected version and the full score matrix.** This is useful CPU evidence for the copy-on-publish logic with stable calibration and migrated vectors. The module retains references to the migrator and migrated document array, so external changes to either can still alter results without incrementing the version.

At d=384, R88 reported a 3.01× dense-to-v2 allocation ratio. My local replay measured 4.96× (1,840,544 versus 371,016 traced bytes). Both runs show useful savings. R88 trains on a stationary stream with zero replacements and does not report dense prediction error. Treat the ratio as workload-dependent.

**Next experiment.** Publish calibration, migrated vectors, native vectors and mask under one version. Force several reader generations to overlap publication. Verify scores against an independent manifest for each version and retain a negative control that deliberately mismatches mask and vectors. Measure queue time, stale-version age, peak retained snapshots and response deadlines. For the learner, measure dense and compact accuracy at matched horizons with real replacements and recycled input buffers.

## Round 86 | Calibrate recall against the noise the system actually sees

**The best new lead is a 64-observation recall check with a measured noise profile.** In a synthetic high-noise test it restored 99 of 100 genuine returns and incorrectly restored 1 of 100 changed operators. When the noise profile pointed along the wrong axis, genuine recall fell to zero. For the AI Manifold, keep this as an experiment until the profile can be estimated and monitored online.

[Nick's report](https://github.com/Stratum-Research-Group/Exetasis-Peira/blob/c573a055e449b291d589c1431d1329ab1f970c2c/docs/research-round86.md) · [Source](https://github.com/Stratum-Research-Group/Exetasis-Peira/blob/c573a055e449b291d589c1431d1329ab1f970c2c/research_round86.py) · [Independent experiments](Exetasis-Peira-tests/round86_check.py) · [Captured results](Exetasis-Peira-tests/round86_check.txt)

I verified the parent, script and result SHA-256 values, manifest and unchanged reference module. Q1–Q3 reproduced excluding timings and allocator peaks. I reviewed Q4 from source and saved results without rerunning the GPU encoders. The experiments below modify the pinned script in memory only.

### Round 87 priorities for Nick

#### 1. Critical — Separate new knowledge from a changing noise profile

R86 confirmed that the original 0.18 spectral cutoff misses most high-noise changes. I retained the matrix check and the 0.009 magnitude floor. For each window length K, I simulated 2,000 independent K-by-64 standard Gaussian noise matrices and used the 99th percentile of the leading energy fraction as the cutoff. This calibrates a single-window statistic under a specific noise model. It gives no guarantee about errors across repeated attempts.

Fresh paired streams 87100–87199, external rank-one strength 0.30 outside both cached spans. Each cell counts outcomes per 100 streams.

| K | Cutoff | Genuine restores at noise 0.15 | Wrong restores at 0.08 | Wrong restores at 0.15 | Genuine restores at 0.15 with concentrated noise |
| ---: | ---: | ---: | ---: | ---: | ---: |
| 32 | 0.180000 | 99 | 62 | 100 | 98 |
| 32 | 0.097643 | 99 | 0 | 76 | 10 |
| 64 | 0.065855 | 99 | 0 | 1 | 0 |
| 128 | 0.047767 | 98 | 0 | 0 | 0 |

For concentrated noise, 90% of expected noise energy was isotropic and 10% was assigned to one coordinate. A genuine return can then produce the same dominant residual direction as an operator change. Longer windows alone reinforce that false signal.

**Second experiment.** On seeds 87300–87399, I estimated the relative noise scale of each coordinate using 256 independent synthetic noise-only observations of unit total expected energy. With $D_{jj}=\sqrt{64\,\mathrm{mean}_t(n_{tj}^2)}$, I applied the spectral test to $R D^{-1}$. The other checks used the original residual. K=64, cutoff 0.065855, noise 0.15.

| Calibration | Genuine restores | Wrong restores |
| --- | ---: | ---: |
| No normalization | 0/100 | 0/100 |
| Matched noisy axis | 99/100 | 1/100 |
| Calibration axis differs from live axis | 0/100 | 0/100 |

Zero wrong restores can simply mean the system refuses every return. The matched result depends on access to a representative noise-only sample and an axis-aligned covariance. It also takes twice the observations of the original K=32 check.

**Run next.** Compare the matched reference with causal estimates from repeated measurements of unchanged inputs. For independent equal-noise replicates, their difference divided by $\sqrt{2}$ removes the common signal and preserves the noise covariance. Test correlated replicates, rotated noise, abrupt axis changes and simultaneous operator drift. Compare diagonal scaling with regularized covariance whitening. Freeze estimates before nomination so a real change cannot immediately be learned as noise. Report genuine restores, wrong restores, abstentions, delay, served loss and memory. Keep the 90% recall and 5% wrong-switch goals per material change family. Use separate calibration and evaluation streams.

#### 2. Critical — Establish whether updating Hedge improves predictions

R86 now saves the pre-update predictions. The target used for learning is the current proposal after an audit accepts it. That proposal is separate from the previous staged read, but a mistaken audit can admit a biased target. Of 239 Hedge updates across 40 streams, **232 came from simulator-labelled biased proposals**. This is the subset with a saved prediction, a resolved acceptance and no superseding version. It is not the error rate of all audits.

The four initial weights average to 0.2125. Freezing Hedge at its initial distribution gives that exact constant blend. I added it as a control on the same events and writes.

| Read policy | Mean squared L2 |
| --- | ---: |
| Fixed 0.10 | 0.32932 |
| Frozen initial mixture 0.2125 | 0.29671 |
| Fixed 0.25 | 0.28925 |
| Fixed 0.50 | 0.28319 |
| R86 Hedge | 0.29067 |
| Hedge with a separate simulated target on the same accepted events | 0.29054 |

Hedge minus the frozen mixture was −0.00604, paired 95% interval [−0.01343, +0.00068]. The benefit of updating remains uncertain. The separate target used simulator truth plus independent Gaussian noise of standard deviation 0.05 per coordinate. This diagnostic holds selection fixed. Comparing R85 directly with R86 also mixes scoring changes with different seeds and regime order.

**Run next.** Cross frozen versus updated weights with targeted versus randomly sampled feedback. Keep write decisions fixed. Log every step from eligible read through resolution, rejection and supersession. Score read-time forecasts against independently generated corrections for the same version, including a random sample of rejected proposals. Report effective update count, feedback bias, stationary loss and adaptation time. Compare against the frozen mixture and a validation-selected fixed weight.

#### 3. High — Remove duplicate trigger samples and measure useful interruptions

The interruptible learner now fires during a cycle. It appends the current observation to recent history, copies the last 16 observations on a trigger, then appends the current observation again. I substituted the preceding 16 rows and asserted that every candidate fit used 32 distinct row addresses. Fit timing stayed fixed.

| Full-stream latent L2 | Periodic | R86 interruptible | Unique rows |
| --- | ---: | ---: | ---: |
| Stationary 0.15 | 0.140955 | 0.140955 | 0.140955 |
| Abrupt 0.01 | 0.168007 | 0.164506 | 0.164830 |
| Abrupt 0.15 | 0.189670 | 0.190030 | 0.190244 |
| Gradual 0.15 | 0.181999 | 0.181999 | 0.181999 |

The small low-noise benefit survives the fix. Keep periodic as the baseline. Test a cooldown after interruption and record time to first useful promotion, discarded work and recovery loss at equal fit counts. Profile both methods at dimensions 128, 256 and 384. The reported 264,152 versus 265,744 traced bytes establish near parity on the d=128 profiling workload only. The crossover dimension remains open.

#### 4. Medium — Move from serial timing to concurrent readers

Both retrieval intervals span zero. Keep random ordering as the default control. All 20 measured runs finished within budget. These were sequential trials over five masks, with encoder setup reported separately. Snapshot copies occur before the per-request timer. Concurrent readers and queueing remain untested.

**Run next.** Replay overlapping requests under controlled load. Start timing at arrival, log queue wait, copying, encoding, scoring and response delivery, and verify each reader sees exactly one committed version. Include stale snapshots and missed deadlines in the primary metrics. Publish per-request results, tail latency and retrieval quality at matched throughput.

## Round 85 | What the matrix check can see

**Keep the matrix check for interactions within cached directions. Test for changes outside those directions before restoring an operator as the current identity.** The periodic challenger remains the useful baseline. The combined schedule never advanced a single fit.

[Nick's report](https://github.com/Stratum-Research-Group/Exetasis-Peira/blob/82ab7567879ff70b609bacfaac5bef4b4b3c3585/docs/research-round85.md) · [Source](https://github.com/Stratum-Research-Group/Exetasis-Peira/blob/82ab7567879ff70b609bacfaac5bef4b4b3c3585/research_round85.py) · [Review code](Exetasis-Peira-tests/round85_check.py) · [Captured output](Exetasis-Peira-tests/round85_check.txt)

Verified the parent, unchanged reference module, script and result SHA-256 values and manifest. Q1–Q3 reproduced excluding timings and allocator peaks. Q4 is a source and artifact review. I did not rerun the GPU encoders. The extra experiments use synthetic streams and run only in the review harness.

### Round 86 priorities for Nick

#### 1. Critical — Detect new directions and measure the cost of reuse

R85 reproduced 300/300 genuine restores and zero wrong switches across four families of 100 streams each. These families share seed IDs. The separate 0.10 coupling case still gave 100/100 wrong switches. I added a rank-one change $D=a u v^\top$ while retaining both original components. I placed the new input direction outside the cached input span, the output outside the output span, or both.

Under isotropic inputs, the projected regression sees $U^\top D V$ up to transpose. This is zero if either direction is orthogonal to its cached span. The other global statistic has ideal mean $a^2=0.09$ at strength 0.30, below the 0.15 cutoff. Improving the conditioning of the projected fit alone cannot recover the missing information.

**Exploratory check.** For the 32-row candidate residual matrix $R$, I rejected a match if the leading singular direction carried over 18% of residual energy. On seeds 86000–86099 this caught every low-noise external change at strength 0.30 but rejected 38/100 genuine clean returns. A small approximation error can dominate a very small residual. I added the condition $\sigma_1(R)/\sqrt{32}>0.009$ and tested on different seeds 86200–86299. Both thresholds are experimental.

| Outcome per 100 paired streams | R85 | With both conditions |
| --- | ---: | ---: |
| Genuine restores at noise 0.01 / 0.08 / 0.15 | 100 / 100 / 100 | 100 / 100 / 100 |
| Wrong restores, original 0.10 coupling | 100 | 0 |
| Wrong restores, strength 0.30 outside input / output / both, noise 0.01 | 100 / 100 / 100 | 0 / 0 / 0 |
| Wrong restores, strength 0.10 outside both, noise 0.01 | 100 | 8 |
| Wrong restores, strength 0.30 outside both, noise 0.08 | 100 | 76 |
| Wrong restores, strength 0.30 outside both, noise 0.15 | 98 | 98 |

**Next experiment.** Separate identity from service quality. Require a declared excess-loss tolerance for temporary reuse. For permanent restoration, test whether the dominant residual direction predicts future residuals from inputs. Estimate the direction on a first block, freeze it, and score a regularized predictor on a disjoint block against a noise-only control. Compare K=32, 64 and 128 with equal decision delays. Include colored noise, genuine rank growth, and multiple weak directions. Keep the 90% moderate-noise recall and 5% wrong-switch goals per material change family. Record abstention, delay and cumulative loss. This check remains unsuitable as the sole authority for permanent restoration.

#### 2. Critical — Score the read that was actually served

The R85 Hedge implementation assigns the audited proposal as target when accepted and the current permanent vector when rejected. It scores mixtures of those same two vectors at resolution. The earlier prediction used a previously staged vector. The resulting loss is a proxy for acceptance of the new proposal. It cannot establish the value of learning from independent corrected vectors.

I instrumented the same 40 paired streams. Lower mean squared L2 is better. The last phase retains changes from the middle phase.

| Policy | Stationary | Drift | Higher bias | Overall |
| --- | ---: | ---: | ---: | ---: |
| Permanent only | 0.0017 | 0.5187 | 0.6126 | 0.3777 |
| Fixed 0.10 | 0.0037 | 0.4753 | 0.5262 | 0.3351 |
| Fixed 0.25 | 0.0145 | 0.4289 | 0.4333 | 0.2922 |
| Fixed 0.50 | 0.0536 | 0.4011 | 0.3758 | 0.2768 |
| R84 adaptive | 0.0061 | 0.4823 | 0.5434 | 0.3439 |
| R85 Hedge | 0.0069 | 0.4739 | 0.5342 | 0.3383 |

Hedge minus fixed 0.50 was +0.0615 (paired 95% interval +0.0497 to +0.0733). The stationary cost of 0.50 argues against making it a universal default.

**Next experiment.** Save the exact pre-update permanent and provisional vectors, fact version and each candidate prediction at read time. Score those predictions only when an independent correction for that version arrives. Keep binary-only feedback as a separate condition. Randomize regime order and duration, include recurring shifts, and reserve random audits to quantify selection bias. Choose a fixed comparator on validation streams. Report paired test loss, stationary regression and time to adapt. Keep the write path identical.

#### 3. High — Give the early trigger an opportunity to act

I logged all 80 schedules per policy. Combined recorded **zero early flags**, while early-only recorded 33. Every combined run fitted at zero-based steps 63, 127, 191, 255, 319, 383, 447 and 511. The periodic loop immediately begins another 32-fit / 32-score cycle. The surprise check runs only at phase zero, and starting a candidate there cannot advance the next fit. The identical errors follow from that scheduling logic. The fit on the final observation also has no opportunity to affect the measured stream.

**Next experiment.** Monitor surprise on every observation. Permit a sustained change to interrupt one candidate and restart fitting from a bounded recent buffer. Compare periodic, early-only and interruptible schedules with a matched fit budget. Log trigger times, displaced fits, useful promotions, latency to first improved prediction and wasted work. Require a deterministic test where a mid-cycle change advances a fit. Benchmark dense RLS under the same allocation profiler before claiming a memory advantage. Measure latency again with tracing disabled.

#### 4. Medium — Keep random migration as the control

The saved results support zero observed deadline misses in 12 runs. Maximum measured responses were 1,880 ms on SciFact and 2,748 ms on NFCorpus. Both paired MRR intervals include zero. Random ordering is the simpler default for these two settings. The experiment stages copies locally. It does not test concurrent readers or sustained request queues.

**Next experiment.** Replay concurrent requests with variable document lengths and GPU contention. Include initial snapshot construction in timing or explicitly report it as setup. Log each request's end-to-end latency, committed version and document count, including rejected work. Rotate ordering across more masks and compare p95, p99 and missed deadlines. Retain uncertainty ordering only where a repeatable gain justifies its selection cost.

## Round 84 | Recall under rotation and the value of adaptive blending

**Keep the all-direction check for detecting missing components. Add a test for changes in how those components interact before treating a cache hit as proof of identity.** For the AI Manifold prototype, keep periodic challenger evaluation and include a fixed 10% provisional read as a low-cost control. The evidence for letting the current audit rule choose the read weight is weak.

[Round 84 report](https://github.com/Stratum-Research-Group/Exetasis-Peira/blob/e6d544701c7b0459a541c836cff6f0a0fe33c3a9/docs/research-round84.md) · [Implementation](https://github.com/Stratum-Research-Group/Exetasis-Peira/blob/e6d544701c7b0459a541c836cff6f0a0fe33c3a9/research_round84.py) · [Review code](Exetasis-Peira-tests/round84_check.py) · [Captured results](Exetasis-Peira-tests/round84_check.txt)

I verified the parent commit, script, unchanged reference module, result digest and manifest. Q1–Q3 reproduced excluding timing. I reviewed Q4 from code and artifacts without rerunning the GPU encoders. The additional experiments below use synthetic data. The proposed matrix check is confined to the review harness.

### Round 85 investigations for Nick

#### 1. Critical — Distinguish missing directions from changed interactions

R84's 0/400 counts four related decoy families over the same 100 seeds used in the previous review (84400–84499). I ran 100 new paired seeds (85100–85199) with K=32. The missing-direction result held. The new tests preserve both original directions while changing the map between them.

| Final segment | R84 all-direction | With matrix check |
| --- | ---: | ---: |
| Genuine restores, clean / noise 0.08 / noise 0.15 | 100 / 100 / 100 | 100 / 100 / 100 |
| Wrong restores, random dropped direction | 0 | 0 |
| Wrong restores, weak component replaced at strength 0.30 | 0 | 0 |
| Wrong restores, added coupling of 0.30 | 100 | 0 |
| Wrong restores, output rotation of 0.25 radians | 100 | 0 |
| Wrong restores, added coupling of 0.10 | 100 | 100 |

Each number is a count out of 100. Here a restore is wrong when the operator has changed. Small changes may still make temporary reuse useful. Measure both identity and the cost of serving the cached prediction.

**Why this happens.** For cached singular vectors $U,V$, R84 tests each projected input against its matching residual. An added term $a u_1 v_2^\top$ sends input 2 into output 1. Under isotropic inputs its population diagonal correlations vanish. Its contribution to the ideal scaled statistic is $a^2$, only 0.09 at $a=0.30$, below the 0.15 threshold.

I retained the original gates and fitted the full projected residual matrix on the same confirmation window. With row-wise inputs $X$ and residuals $R$,

$$
Z=XV,\qquad E=RU,\qquad \widehat B=\arg\min_B\|ZB-E\|_F^2.
$$

Require full column rank in $Z$ and $\|\widehat B\|_2<0.175$. The exploratory margin is half the generator's nominal weak singular value. It explains why the smaller coupling passes. Changes outside the cached subspaces can also escape this test.

**Next experiment.** Freeze a practical tolerance in prediction loss before tuning. Sweep coupling, rotation, rank, nearly equal singular values, correlated inputs and changes outside the cached span. Include genuine returns at each noise level. Compare R84, the matrix check and a check of residual energy outside the span. Calibrate thresholds on separate streams. Abstain on poorly conditioned windows and measure how often that occurs. Report per-family intervals, decision delay, downstream loss and wrong permanent switches. Keep the 90% moderate-noise recall and 5% wrong-switch targets for changes above the declared tolerance.

#### 2. Critical — Test whether the timing of adaptive reads adds value

R84's weight is causal. An accepted audit contributes the squared proposal displacement to the numerator and a rejection contributes zero. The denominator tracks all such displacements. This approximates a displacement-weighted acceptance rate among resolved, unsuperseded audits. A binary verdict supplies no independent corrected vector. The method implicitly treats the proposal as exact on acceptance and permanent memory as exact on rejection.

I chose 0.10 from the reported mean weights of 0.08–0.12, then evaluated fresh streams with identical writes and audit decisions. Lower mean squared L2 is better. Intervals bootstrap 60 paired streams per regime.

| Shift probability / bias | Permanent | Fixed 0.10 | Fixed 0.25 | Adaptive | Adaptive minus 0.10, 95% interval |
| --- | ---: | ---: | ---: | ---: | ---: |
| 0.08 / 0.20 | 0.27463 | 0.25261 | 0.23234 | 0.25723 | +0.00462 [0.00162, 0.00769] |
| 0 / 0.20 | 0.00292 | 0.00512 | 0.01683 | 0.00788 | +0.00276 [0.00148, 0.00420] |
| 0.08 / 0.35 | 0.27816 | 0.25812 | 0.25399 | 0.26399 | +0.00587 [0.00250, 0.00918] |

Fixed 0.10 beat adaptive in all three regimes. Fixed 0.25 did better on changing facts, while permanent-only won on stationary facts. A retrospective constant equal to each run's average adaptive weight also matched or improved average loss. That diagnostic uses future information and is excluded from deployment comparisons.

**Next experiment.** Switch between stationary, drifting and noisy periods within each run. Compare fixed 0, 0.10, 0.25 and 0.50, the current adaptive rule and a causal mixture scored on independent delayed corrections. Keep the binary-only and corrected-vector settings separate. Reserve a randomized portion of the audit budget to estimate selection bias. Freeze weights and limits on training streams. Require lower aggregate served error than the best fixed policy selected on validation, subject to a predeclared stationary loss limit.

#### 3. High — Keep periodic recovery while measuring the cost of each fit

R84 released the initial buffers and reports 83,968 bytes for the named periodic arrays at d=128. That is a useful accounting improvement. Library scratch, transient outer products and allocation overlap still require measurement. Early nomination lost on every shifted regime. In gradual drift at noise 0.15 it made zero replacements on average and raised full-stream error from 0.1821 to 0.2058.

**Next experiment.** Keep the periodic schedule as a fallback. Let sustained surprise advance the next fit using a lagged error baseline. Compare periodic, early-only and combined schedules at equal total fits. Randomize onset, dwell and noise bursts. Measure time to recovery, unnecessary replacements, full-stream error, true peak allocation, fit-step latency and deadline misses. Report per-stream maxima separately from their mean. Compare dense RLS under the same profiler.

#### 4. High — Separate checkpoint quality from actual response time

R84 now excludes late batches from the score. NFCorpus gained 0.01504 MRR over random at 192 documents, with a paired query interval of [0.000088, 0.031342]. SciFact's interval spans zero. The lower NFCorpus endpoint is close to zero and the interval conditions on one migration mask and three random orders.

The artifact records one overrun for uncertainty and three across three random runs on **each** corpus. All eight runs therefore finished a late batch. The stored elapsed time belongs to the last accepted checkpoint. The function returns after the late batch completes. Live arrays were already modified, and only the earlier metric was retained.

**Next experiment.** Publish an immutable index version at each accepted checkpoint. Serve that version by the deadline while late work remains isolated. Log actual response time, last committed document count, late work, total compute and per-query ranks. Randomize policy order, repeat masks and compare fixed versus adaptive batch sizes. Require both on-time delivery and repeatable retrieval gains before preferring uncertainty ordering.

## Round 83 | When to trust provisional reads and cached operators

**The blend now has a demonstrated use on changing facts. Keep permanent writes separate from that decision.** The periodic challenger also deserves a place in the Manifold prototype for noisy streams. Purely stationary facts and closely related domains expose limits in the current defaults.

[Nick's report](https://github.com/Stratum-Research-Group/Exetasis-Peira/blob/717bab8567fe10d7604f9509f8ffd836a941b91f/docs/research-round83.md) · [Source](https://github.com/Stratum-Research-Group/Exetasis-Peira/blob/717bab8567fe10d7604f9509f8ffd836a941b91f/research_round83.py) · [Review experiments](Exetasis-Peira-tests/round83_check.py) · [Captured output](Exetasis-Peira-tests/round83_check.txt)

I verified the parent, module, script, JSON and manifest. The handoff script digest differs from the Git blob. The computed SHA-256, committed report and JSON agree on `d0c04d4221792d042651ea4c545905b128180c8201aff0e3dcd3bb922847bb0d`. Q1–Q3 reproduced excluding latency. Q4 was reviewed from source and results only. The experiments below are synthetic and the experimental gate runs only in the review harness.

### Round 84 priorities for Nick

#### 1. Critical — Learn when a provisional read helps

R83's audit-only comparator keeps no provisional version. Consequently it cannot suppress delayed writes in the same way as the blend. I kept the same version checks, audit decisions and permanent updates for all five read weights. Weight zero serves permanent memory. I reused each stream across delays, with 20 fresh seeds per condition.

| Shift probability after event 40 | Bias scale | Delay | Weight 0 | Weight 0.25 | Weight 0.50 | Weight 1 |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 8% | 0.20 | 10 | 0.2744 | 0.2285 | 0.2257 | 0.3501 |
| 0% | 0.20 | 10 | 0.0030 | 0.0162 | 0.0557 | 0.2135 |
| 8% | 0.35 | 10 | 0.2785 | 0.2524 | 0.3072 | 0.6592 |

At the original shift and bias settings, the 50/50 blend reduced mean squared L2 versus the permanent-only read by 0.0487 (paired 95% interval 0.0246 to 0.0748). The sign reversed in both stress conditions at every delay tested. Weight changes alone cannot explain fewer harmful writes because they leave the write path unchanged.

**Next test.** With permanent vector $m$, provisional displacement $v=p-m$ and truth $y$, the squared loss change for weight $w$ is $2w(m-y)^\top v+w^2\|v\|^2$. Benchmark fixed weights against a causal rule estimating the two coefficients from earlier independent corrections. The simulator's binary audit verdict alone cannot reveal $y$. Keep truth access confined to scoring and an explicitly labeled oracle. Include randomly sampled checks to measure selection bias. Require a reduction in aggregate served loss with a predeclared stationary regression limit. Track errors by fact age and count stale reads using true version lag. R83 currently counts a permanent read after any shift as stale even when corrected.

#### 2. Critical — Require evidence for the distinguishing direction

R83 correctly excludes the nomination sample. The 32-step scaled statistic met the original targets on Nick's test set, including 1/100 wrong decoy switches. The threshold formula uses the noisy-return quantile clipped to [0.15, 0.65]. Decoy scores are diagnostic only. With that same 0.15 threshold, a fresh 100-stream sweep gave 5, 9, 42 and 90 wrong switches as the replacement strength fell from 1.1 to 0.8, 0.5 and 0.3. The closer the new operator is to the cached one, the harder it becomes to detect the difference.

**Exploratory implementation.** Keep the R83 decision and also test the weakest cached singular component. Let $s$ be its singular value, $u,v$ the unit output and input directions, $z_i=v^\top x_i$ and $e_i=u^\top r_i$ the projected candidate residual. Accept only when

$$
\left|\sum_i z_i e_i\right| < \tfrac12 s\sum_i z_i^2.
$$

If the component is missing, its residual slope tends toward $-s$. An accurate cache has slope near zero. I fixed the half-strength margin and tested a second set of paired seeds 84400–84499, with K=32 and the same 0.15 cutoff.

| Outcome per 100 trials | R83 | With directional check |
| --- | ---: | ---: |
| Clean restores | 100 | 100 |
| Restores at noise 0.08 | 100 | 100 |
| Restores at noise 0.15 | 99 | 99 |
| Wrong switches at strength 1.1 | 6 | 0 |
| Wrong switches at strength 0.5 | 42 | 0 |
| Wrong switches at strength 0.3 | 90 | 0 |

**Next test.** The generator always replaces the weaker direction. Randomize which component disappears, vary rank and singular-value gaps, and rotate within nearly degenerate subspaces. Compare weakest-only, all-direction and subspace tests at the same delay. Use a minimum excitation requirement before deciding. Report identity errors, prediction cost, abstentions and recovery time separately. Retain ≥90% moderate-noise recall and ≤5% wrong switches, with per-regime intervals. Zero observed errors here cannot establish reliability on unseen decoy families.

#### 3. High — Recover fast abrupt adaptation and measure real working memory

The periodic challenger won 36/40 gradual streams at noise 0.15 and 40/40 at 0.25. It lost all 40 low-noise abrupt comparisons. At abrupt noise 0.15 the win count was 20/40. A fast path is worth testing when the incumbent suddenly becomes inaccurate.

The reported 83,968 bytes cover the two predictors and candidate fit arrays. Instrumentation at the first candidate fit found another 51,200 bytes in the original X/Y buffers, projected targets and right singular vectors. **At least 135,168 bytes** were live before counting other temporaries or library workspace. At d=128 the two dense FP32 RLS matrices alone occupy 131,072 bytes. A comparison of full peaks requires measuring both implementations.

**Next test.** Release or reuse the initial buffers after fitting. Compare fixed periodic evaluation with early nomination after a sustained residual jump, still scoring both models on future observations. Randomize onset and phase, include stationary noise bursts and record false replacements, full loss and time to recovery. Measure simultaneous allocations on both paths, p99 and maximum fit-step latency. The periodic fit occurs once per 64 steps and can be invisible at p95.

#### 4. High — Enforce the retrieval deadline through scoring

On the full NFCorpus collection, uncertainty ordering improved MRR by 0.0281 over random (paired query interval 0.0080 to 0.0482). SciFact's difference was −0.0020 (−0.0163 to 0.0128). The full-corpus comparison supports further NFCorpus testing. The loop checks time before starting each 64-document batch. The last batch can finish late and scoring occurs after the loop. The JSON omits measured elapsed times, so equal document counts cannot verify compliance with the two- and three-second deadlines.

**Next test.** Save a fully scored checkpoint before the deadline, reserve time for scoring, and discard late results from the primary metric. Log elapsed time, overruns, batch completion timestamps and per-query ranks for every order. Randomize run order and repeat migration masks. Compare MRR at the last on-time checkpoint and report missed deadlines separately. Keep random ordering as the low-cost control on SciFact.

## Round 82 | What the provisional layer actually changes

**The permanent memory followed exactly the same trajectory under provisional staging and audit-only writes in all 100 paired runs.** Nick has established a benefit from requiring audits before permanent writes. The added value of retaining provisional vectors remains open. For the AI Manifold, keep audit-only as the control and test the compact learner with a competing model before replacing a working basis.

[Round 82 report](https://github.com/Stratum-Research-Group/Exetasis-Peira/blob/373192ec188870f8e27d9fa1940a2c66b6570f3a/docs/research-round82.md) · [Implementation](https://github.com/Stratum-Research-Group/Exetasis-Peira/blob/373192ec188870f8e27d9fa1940a2c66b6570f3a/research_round82.py) · [Independent checks and experimental baseline](Exetasis-Peira-tests/round82_check.py) · [Results](Exetasis-Peira-tests/round82_check.txt)

I verified the parent commit, script, unchanged module, JSON and manifest. Q1–Q3 reproduced within tolerance. I reviewed Q4 from code and saved measurements without rerunning the GPU encoders. The new experiments below use synthetic streams. No upstream code changed.

### Round 83 investigations for Nick

#### 1. Critical — Give provisional memory a measurable job

Q1 stores unaudited vectors but never reads them for prediction or later verification. Every accepted audit writes its own proposal. I compared permanent arrays before each event and after the final flush for five conditions × 20 seeds. All matched audit-only exactly. The provisional dictionary adds about 10 KB under the script's cost model. Pending audits are outside that estimate.

At bias 0.20, delay 10 and 10% label error, permanent harmful writes fall from 9.4 under strict mode to 3.4 with audit gating. Final mean squared L2 rises from 0.273 to 0.453. The reported cumulative damage counts post-write error only on accepted biased events. It misses the time spent serving stale facts. The policies also count missed corrections differently.

**Experiment.** Use identical events, audit decisions and labels across audit-only, provisional read-through and a reversible blend. Give each proposal a version ID. Resolve an audit only against its own version and test delayed responses arriving after a newer correction. Process zero-delay labels within the same event. In R82 the resolution loop precedes enqueueing, so zero-delay labels wait until the next iteration or flush.

Score the prediction before each update against current truth. Separately log permanent damage, stale reads, time to correction, realized audit count, unresolved versions and total queue bytes. Compare policies on the same seeds across delays. Adopt staging only if it reduces served error versus audit-only without increasing permanent damage. Include a no-write control.

#### 2. Critical — Compare challengers fairly on future observations

The R82 challenger made zero replacements in all twelve cells. Its noise estimate includes model error, so a shift can raise its own threshold. There are two further issues to fix before lowering the trigger.

- When the comparison runs, the incumbent has already trained on seven of the eight validation observations. The candidate has seen none of those eight.
- On acceptance, the next update applies the old basis's projected residual to the new coefficient matrix. Recompute both projections in the winning basis or promote after both updates.

**Independent baseline.** Every 64 steps, fit a candidate on the first 32 observations. On the next 32, score both predictors before updating each in its own coordinates. Replace only if the candidate lowers mean observed L2 by more than 5%. This schedule uses no boundary labels. It adds computation and temporarily holds two models. The table shows mean last-40 noiseless L2 on 20 fresh seeds per cell.

| Scenario | Noise | Off | R81 | Periodic | Mean replacements R81 / periodic |
| --- | ---: | ---: | ---: | ---: | ---: |
| Stationary | 0.25 | 0.1487 | 0.2436 | 0.1487 | 12.95 / 0 |
| Abrupt | 0.01 | 0.2478 | 0.0953 | 0.0928 | 1 / 1 |
| Abrupt | 0.15 | 0.2528 | 0.1838 | 0.1309 | 2.80 / 1 |
| Gradual | 0.15 | 0.2503 | 0.1889 | 0.1598 | 4.85 / 1 |
| Gradual | 0.25 | 0.2592 | 0.2432 | 0.1991 | 12.95 / 1 |

The fixed shift schedule aligns with the periodic clock. I therefore randomized onset from step 160 through 320 on 40 additional streams per shift type at noise 0.15. Full-stream latent L2 improved from 0.19513 to 0.18192 on gradual shifts (37/40 wins) and from 0.19348 to 0.18983 on abrupt shifts (24/40). At low noise the periodic policy can react late. For the original abrupt schedule at 0.01, full-stream error rose from 0.1568 to 0.1655.

**Experiment.** Compare periodic, R81 and a trigger using a lagged noise estimate frozen during candidate evaluation. Randomize dwell times, rank, noise-only jumps and recurrence. Measure full-stream loss, reaction delay, replacement rate, p95 latency and actual peak allocation including both learners. The R82 figure of 196,608 bytes at d=384 counts five arrays. It excludes projected buffers, candidate storage and decomposition scratch. Freeze the cadence and margin before testing on new streams.

#### 3. High — Calibrate the recall threshold against known decoys

For independent unit-sphere inputs in d dimensions, residual $r=Dx+\epsilon$ with zero conditional mean noise satisfies $\mathbb E[rx^\top]=D/d$. The off-diagonal statistic therefore has expectation $\|D\|_F^2/d^2$. With an ideal D0 cache the shared direction cancels. Averaging over the new random direction gives

$$
\mathbb E[T_{\rm decoy}]=\frac{1.10^2+0.35^2}{64^2}=0.0003253.
$$

R82 accepts below 0.0005. Even the expected decoy lies inside that acceptance region. In 2,000 independent ideal-cache simulations per window size at noise 0.01, the fraction passing was 73.95% at K=8, 84.85% at K=32 and 97.75% at K=128. These are single-window results. R82 measures switches across an entire learned stream.

**Experiment.** Remove the nomination sample from confirmation. R82 initializes the window with that selected residual and still conditions continuation on rolling error. Collect the next K observations independently of gain. Compare a dimension-scaled statistic, a permutation reference and a test of prediction error along the cached direction missing from the decoy. Calibrate on genuine returns and decoys across dimensions, then freeze thresholds. Failure to detect a difference is weak evidence of identity. Allow abstention. Retain the targets of at least 90% recall at noise 0.08 and at most 5% decoy switches per stream. Report confidence intervals, repeated attempts, delay and prediction cost.

#### 4. High — Verify the NFCorpus advantage under a wall-clock budget

Q4 inserts newly encoded vectors. At 25% of migrated documents, uncertainty selection beats the five-order random mean on NFCorpus by 0.0444 MRR (paired query interval 0.0074 to 0.0859), taking 4.47 versus 4.79 seconds. SciFact's difference is 0.0024 (−0.0362 to 0.0450). The budget fixes document count. Selection precedes the timer, the first 100 sorted labeled queries define the sample, and their relevance judgments influence corpus and calibration-pool construction. The interval conditions on the sampled random orders.

**Experiment.** Use full corpora and a calibration collection chosen independently of test relevance. Time selection through scoring, rotate method order after warm-up and stop each method at identical elapsed budgets. Repeat migration masks and random rankings. Report query and run uncertainty, fraction completed and MRR under each deadline. Test whether corpus diversity predicts lift on a third collection before using it to choose the policy.

## Rounds 79–81 | What can safely enter permanent memory?

**Use the patched input checks now. Keep recall, refresh and permanent writes under evaluation.** The new rangefinder learns a compact operator without dense covariance. Its refresh rule also discards useful state on stationary noisy streams. The biggest priority for Nick is to measure the cost of accepting a bad update alongside the cost of delaying a genuine correction.

### What changed since the last review

- [Round 79](https://github.com/Stratum-Research-Group/Exetasis-Peira/blob/9f222997d8b024cd6b0efe36bd3d52d8dc955e6a/docs/research-round79.md) clears interrupted confirmations, rejects invalid calibration pools before replacing a fit, and abstains on single-source input without changing audit history. Callers must handle the returned NaN score. At d=384, allowing 2d steps moved leverage promotions from 0/5 to 5/5 and reduced reported post-promotion error from 0.161 to 0.005. This supports testing a longer budget where dwell time permits it.
- [Round 80](https://github.com/Stratum-Research-Group/Exetasis-Peira/blob/05c26fd2a2c3ea8b16bd1bf726e53766bef9e449/docs/research-round80.md) learns an output basis from 2r buffered targets, then updates a smaller linear predictor inside that basis. This is the strongest compact learner to pursue. The absolute and orthogonal recall filters sacrificed noisy returns for little decoy protection.
- [Round 81](https://github.com/Stratum-Research-Group/Exetasis-Peira/blob/c496fd296a2c491aa5e0c9146482d4141058fa57/docs/research-round81.md) shows when the basis needs replacement and where repeated agreement misleads the write rule. The [reference module](https://github.com/Stratum-Research-Group/Exetasis-Peira/blob/c496fd296a2c491aa5e0c9146482d4141058fa57/manifold_v1.py) stayed byte-identical from R79 through R81. Later policies live in research scripts. Integration remains open.

### Independent checks and Round 82 experiments

#### 1. Critical — Measure every route to a permanent write

In [R81 Q2](https://github.com/Stratum-Research-Group/Exetasis-Peira/blob/c496fd296a2c491aa5e0c9146482d4141058fa57/research_round81.py), strict mode disables promotion by corroboration. Low-scoring proposals still write directly. Audits receive immediate, perfect labels. I varied only the scale of the repeated bias using the same 20 seeds and 25% audit budget.

| Bias scale | Mean harmful writes out of 80 | Final mean squared L2 on affected facts |
| ---: | ---: | ---: |
| 0.70 | 0.00 | 0.000000 |
| 0.35 | 0.05 | 0.000511 |
| 0.20 | 4.60 | 0.017766 |
| 0.10 | 16.45 | 0.022466 |

The zero at 0.70 replicates. The published legitimate-shift comparison used strict=False. With strict=True I measured 59.25 clean staging events and 0.576 final error versus 50.8 and 0.457. Staging counts include repeat events, so they cannot establish the eventual loss of a correction.

**Run next.** Mix genuine changes and biased proposals for the same facts. Randomize ordering and fact identity because R81 ties odd fact IDs to biased updates. Compare direct writes, current strict mode, audit-only writes and a reversible provisional layer. Hold audit spend fixed, vary delay over 0, 10 and 40 events and include imperfect labels. Track each proposal through acceptance, expiry or eviction. Report cumulative damage, time to correct each fact, missed corrections and peak queue bytes including metadata. Require a paired reduction in damage over strict mode and publish the delay cost.

#### 2. Critical — Separate observation noise from a change of subspace

R81 tested the noise sweep with refresh disabled and the abrupt shift at noise 0.01. I enabled refresh on stationary rank-8 streams, d=128, sketch rank 16, 512 steps, 20 paired seeds. The latent error compares the prediction before updating with the known noiseless target.

| Noise | Mean unnecessary refreshes | Last 40 observed L2 off / on | Last 40 latent L2 off / on |
| ---: | ---: | ---: | ---: |
| 0.01 | 0 | 0.0365 / 0.0365 | 0.0350 / 0.0350 |
| 0.08 | 0 | 0.1011 / 0.1011 | 0.0613 / 0.0613 |
| 0.15 | 1.70 | 0.1797 / 0.2243 | 0.0979 / 0.1631 |
| 0.25 | 13.00 | 0.2915 / 0.3492 | 0.1484 / 0.2417 |

For isotropic noise with total expected squared norm $\sigma^2$, a fixed orthonormal rank-r basis leaves expected noise energy $(1-r/d)\sigma^2$ outside it. Estimate this floor from past data. Compare the existing trigger with excess orthogonal energy and a challenger basis that must improve future predictions before replacing the incumbent. Cross stationary, abrupt and gradual shifts with noise and rank changes. Report false refreshes, full-stream loss including warm-up and time to recovery. Preserve the R81 shift gain (0.248 to 0.096) while reducing stationary regressions.

**Correct two comparisons.** At true rank 16 the saved errors are 0.05167 versus 0.01165, about 4.44 times dense RLS. Equal rank does not imply equal accuracy. At d=384 the 24× ratio counts only 49,152 bytes of factors. Including X/Y buffers and the thin SVD right vectors gives at least 196,608 simultaneous bytes before scratch. The asymptotic O(dr) claim survives. Profile both learners with the same allocation boundaries.

#### 3. High — Distinguish a useful cached prediction from a genuine return

R81's 0.04 threshold retains all moderate-noise returns but accepts 12% of decoys and loses every high-noise return. At 0.06 it recovers 62% of high-noise returns and accepts 20% of decoys. The original 5% decoy target remains open.

For residuals $r_i$ and inputs $x_i$, the squared norm of the sample cross-moment includes positive self-products. Test the off-diagonal estimator

$$
T=\frac{\sum_{i\ne j}(r_i^\top r_j)(x_i^\top x_j)}{K(K-1)}.
$$

For independent identically distributed pairs its expectation is $\|\mathbb E[r x^\top]\|_F^2$. It can be negative on a finite sample. R81 selects samples by prediction gain, which can bias that interpretation. Nominate the candidate first, then evaluate on the next 8, 16 or 32 consecutive observations without filtering them by gain. Compare against the current guard and a permutation control on independent streams. Freeze thresholds before testing. Report identity, loss, abstention, switching delay and paired intervals. Allow provisional use without overwriting the active identity.

#### 4. High — Test whether selective re-encoding earns its GPU cost

R81 validation cosine selects ridge on both datasets. Relative to Procrustes, test MRR moves by +0.062 on SciFact and −0.012 on NFCorpus. Re-encoding half the migrated documents raises SciFact MRR from 0.633 to 0.740 in about 3.38 seconds. Random selection at the same cost is still unmeasured. The timed encoder outputs are discarded and scoring uses precomputed native vectors.

Use a separate calibration collection chosen without test relevance labels. Compare validation retrieval quality, cosine and neighborhood preservation for model selection. At equal measured GPU time, compare uncertainty ordering with repeated random orders and a document-length control. Insert the newly encoded vectors into the live index and include selection, encoding, indexing and query latency. Report paired query intervals and gain per second on each full corpus. Adopt the ordering only where it beats random selection under the same budget.

### Verification record

The [replay and sensitivity tests](Exetasis-Peira-tests/round79_81_check.py) checked the three parent links, script hashes, module and result manifests. All seven upstream unit tests passed. Nine NumPy experiments matched within tolerance excluding timings. See [captured output](Exetasis-Peira-tests/round79_81_check.txt). I reviewed GPU retrieval from source and artifacts without rerunning the encoders. The R79 result digest in the handoff omitted a character. The committed JSON and manifest agree on `8c4a7e18bddc81ff1d685e1674fbbaae9053a63acc96f1ad00d5b2844c45dc50`.

## Rounds 76–78 | When should the Manifold trust a recalled operator?

**Keep v1 as a reference implementation. Prioritize reliable switching before adopting it for live writes.** On 20 fresh clean returns the module restored the original learned factors every time. With a new operator sharing just one direction, it restored those same factors in 8 of 20 streams. A cache hit alone cannot establish that the earlier domain returned.

### Evidence and scope

I checked the parent chain, scripts, result digests and manifests for [76](https://github.com/Stratum-Research-Group/Exetasis-Peira/blob/15a10321d55c0b95c4af94d71e4417dc1b5b9719/docs/research-round76.md), [77](https://github.com/Stratum-Research-Group/Exetasis-Peira/blob/3d3a84d5bddba634e80fa83fdab2ddf78ea94ec4/docs/research-round77.md) and [78](https://github.com/Stratum-Research-Group/Exetasis-Peira/blob/6065f702f49d6a595dd4e7af4fa95bed093cdef3/docs/research-round78.md), plus the [module digest](https://github.com/Stratum-Research-Group/Exetasis-Peira/blob/6065f702f49d6a595dd4e7af4fa95bed093cdef3/manifold_v1.py). All four upstream tests passed. The [independent harness](Exetasis-Peira-tests/round76_78_check.py) reproduced 76 Q1–3, 77 Q1–2 and 78 E1–2 within numerical tolerance, excluding timings. See [output](Exetasis-Peira-tests/round76_78_check.txt). I reviewed the retrieval code and saved measurements only. The local environment lacked the datasets and encoder weights.

- **Learning.** R78 reduces mean synthetic prediction error from 0.22842 with frozen F0 to 0.05226 at d=64. This comparison measures adaptation as a whole. R76 Adam and R77 alternating RLS leave compact learning unresolved. At d=384 alternating RLS scores about 0.144 against 0.138 for zero residual and 0.012 for dense RLS. Keep dense RLS as the accuracy control.
- **Audit.** On three synthetic arrival schedules, the auditor found 47, 45 and 44 biased groups among 47, 46 and 47 audits respectively. Each stream contained 100 biased groups. High precision still leaves over half unaudited.
- **Migration.** R76 adds E5-small and R77 adds BGE-base. In R78 at half migration into BGE-base, calibration lifts SciFact R@1 from 0.500 to 0.675. At full migration it remains 0.425 versus native 0.813. A positive affine rescaling within a single shard preserves order. The 384-dimensional source limits linear rank, but this alone gives no numerical ceiling on recall.
- **Integration.** E1, E2 and E3 exercise separate streams through one interface. They leave open whether evidence checks prevent harmful updates in the same memory that serves retrieval.

### Independent recall test

R78 E1 counts any cache hit anywhere in the run. I tracked the identity of the first promoted factors specifically in the final segment of the R76 generator, seeds 79000–79019. Each prediction was checked against the value returned by step. Errors below average the 15 predictions after the first final-segment sample.

| Final segment | D0 restores at 0.12 | At 0.04 | Mean L2 at 0.12 / 0.04 |
| --- | ---: | ---: | ---: |
| Clean return | 20/20 | 20/20 | 0.0494 / 0.0494 |
| Noise 0.08 | 20/20 | 0/20 | 0.1094 / 0.1694 |
| Noise 0.15 | 0/20 | 0/20 | 0.2199 / 0.2199 |
| Half blend | 12/20 | 0/20 | 0.1212 / 0.1111 |
| Shared direction decoy | 8/20 | 0/20 | 0.1910 / 0.1936 |
| Unrelated domain | 1/20 | 0/20 | 0.1384 / 0.1350 |

I withdraw the earlier blanket recommendation to tighten the gate to 0.04. It loses every moderate-noise return. R77's relative gate also lost most of those returns. A decoy switch can briefly help prediction, so track both identity and loss.

### Round 79 | Expanded experiments for Nick

**1. Critical — Require consecutive evidence and test the cost of waiting.** With zero base, input e1 and a cached map to 0.5 e1, feed target multipliers [0.5, 0, 0, 0, 0, 0, 0.5]. V1 switches once. Clearing pending state when eligibility lapses gives zero switches. Reset both pending fields on gaps, learner starts and cache replacement. Test consecutive matches, interrupted matches and eviction of a pending entry. Then compare both fixed thresholds and R77 against a candidate scored on paired prediction losses.

$$
g_t=\|y_t-\hat y_{active,t}\|^2-\|y_t-\hat y_{cache,t}\|^2.
$$

Freeze candidate identity after nomination. Evaluate on subsequent samples before updating either model. Common zero-mean additive noise cancels in the expected difference conditional on past data and the input. It still raises variance. Compare 2, 4 and 8 consecutive observations, tune margins on separate seeds and freeze them. On 100 fresh paired streams per regime report correct restores, wrong switches, delay and next-15 loss against relearning. Aim for at least 90% recall at noise 0.08 and at most 5% decoy switches. Report blends separately.

**2. Critical — Separate scale invariance from dimensional readiness.** On a noiseless rank-16 projection with unit random inputs, the first promotion used leverage in 5/5 trials at d=64 and 0/5 at each of 128, 256 and 384. The latter 15 all timed out. After t rank-one observations there are at least max(d−t,0) unobserved input directions. Compare the 140-step cap with budgets proportional to d and with readiness measured on a learned input subspace. Include short domains where promotion may be inappropriate. Log the trigger, occupied rank, held-out error before and after promotion, and latency. Count F0, cache, temporaries and decomposition workspace separately. At d=64 the 16,384-byte F0 raises reported mean idle and peak dynamic figures to at least 31,744 and 56,320 bytes respectively.

**3. High — Make calibration safe for small pools and test retrieval quality.** With 32 pairs and 40 default probes, v1 leaves an empty reference set and returns 0/32 finite mixed scores. Validate the split before changing fitted state. Test 32, 40 and 41 pairs, constant vectors and failed refits. Require finite scores or a clear exception with the prior fit intact. Repeat cumulative migration on SciFact and NFCorpus with all relevant documents per query, disjoint calibration and evaluation, and paired query intervals. Compare fixed calibration with selectively re-encoding the most uncertain 5%, 10% and 25% at equal cost.

**4. High — Connect the audit decision to the write.** A single-source group generates a NaN score and contaminates the history. Reject or abstain before mutating state. Check that the next valid decision agrees with a clean control. Then replay one timestamped stream through retrieval, auditing, provisional learning and promotion. Compare blind writes, random audits and targeted audits at the same 25% budget with delayed evidence. Log each prediction before its label arrives. Measure harmful permanent writes, missed corrections, retrieval loss on untouched facts, recovery time and total peak bytes. Require fewer harmful writes than random auditing with a paired confidence interval excluding zero and publish the missed-correction tradeoff.

These are proposed tests for Exetasis-Peira. The Manifold can borrow the prediction-before-update interface and mixed-shard calibration for evaluation while keeping permanent writes experimental.

## Round 75 | Give a pending cache match time to confirm

**The most useful change for the Manifold is to finish checking a possible recall before starting a new learner.** On 100 held-out synthetic return streams, this change plus a tighter acceptance threshold restored the correct operator in 100 runs versus 26 for the published policy. Both policies recorded zero cache switches on 100 paired no-return controls.

I verified the parent, script hash, artifact hash and manifest at `3e6e2b9`. Q1, Q2, Q4 and Q5 reproduced within numerical tolerance, excluding hardware timings. I reviewed Q3 from source and stored results because the NFCorpus and encoder caches were absent locally.

### 1. Recall and new learning compete on the same step

The published cache correctly keeps the first prediction unchanged. A first match sets a pending index. If the rolling error also exceeds 0.108, the same step can launch provisional RLS. The next step skips the cache because RLS is active, interrupting the required second match. I observed 13 interruptions in the 20 original return runs and seven correct recalls.

I tested two changes in the independent harness. Require `pending_ci < 0` before launching RLS. Continue to require two matches, but tighten the cached prediction error limit from 0.12 to 0.04 while retaining the relative improvement check. Waiting alone recovered all 80 development returns but produced five false switches on 80 no-return controls. I froze the tighter rule before testing another 100 paired seeds (976000–976099).

| Held-out measure | Published | Wait and tighten |
|---|---:|---:|
| Correct initial operator restored on return | 26/100 | 100/100 |
| No-return cache switches | 0/100 | 0/100 |
| First return prediction error | 0.43244 | 0.43244 |
| Mean error on the next 15 steps | 0.10826 | 0.04990 |
| Whole-stream error on returns | 0.05603 | 0.05292 |

This is a 53.9% reduction over the next 15 predictions. The test tracks the identity of the initial factors and the timing of restoration. Exact returns occur at a fixed position under low noise. Zero false switches in 100 independent controls still allows a one-sided 95% upper bound of 2.95% per run. The proposed change lives in the audit harness only.

### 2. Promotion is reachable, but sensitive to the input spectrum

The corrected trace thresholds fired on Nick's long-domain generator. On 20 fresh seeds with threshold 1.50, I scaled the last 16 input coordinates before normalizing every vector. The comparison uses the same learner with a fixed 105-step trigger.

| Coordinate scale | Mean trigger step | Trace-triggered | Trace policy error | Fixed 105 error |
|---:|---:|---:|---:|---:|
| 1.00 | 104.54 | 100% | 0.05685 | 0.05685 |
| 0.25 | 140 | 0% | 0.05226 | 0.05302 |
| 0.10 | 140 | 0% | 0.04986 | 0.05055 |

Weak directions can keep the average inverse information high even when typical prediction error is low. All promotions on the two skewed distributions came from the cap. Compare policies within each row because scaling changes the data distribution. Test prediction uncertainty in frequently used directions while protecting rare directions separately.

### 3. NFCorpus provides a second dataset

At 75% migration, calibration raised first-listed relevant hits from 4 to 9 out of 80 queries over 1,061 documents. The five raw hit counts were 11, 8, 6, 4 and 7. Calibrated counts were 11, 10, 9, 9 and 7. The script uses a genuine nested order.

The procedure transfers, with fresh alignment and normalization statistics estimated on NFCorpus. All 40 probes come from the 512 alignment documents. Evaluation uses the first positive judgment per query and one migration order. Frozen cross-corpus calibration, all-positive scoring and a third encoder remain open.

### 4. Factored learning saves parameter memory at an accuracy cost

The online update learns two rank-16 factors by gradient descent. Its model state scales as O(dr). The synthetic generator constructs a dense target and the update allocates factor gradients. The reported bytes count stored factors. I compared the factor learner with dense RLS on identical streams for five seeds per dimension, each with 4d observations.

| Dimension | Zero prediction | Dense RLS | Factored learner |
|---:|---:|---:|---:|
| 64 | 0.3450 | 0.0117 | 0.2089 |
| 128 | 0.2326 | 0.0115 | 0.1505 |
| 256 | 0.1730 | 0.0116 | 0.1251 |
| 384 | 0.1370 | 0.0116 | 0.1111 |

Values are mean Euclidean error over the final 40 predictions. At 384 dimensions the 24× parameter reduction accompanies roughly 9.6× higher error. The shrinking zero baseline also shows why absolute error across dimensions can mislead. Compare runtime at matched accuracy before claiming a practical speed advantage.

### 5. Online audit performance depends on arrival order

Across 20 fresh batches of 200 cases with bucket capacity 5, the mean fraction of the offline score-ranking gain retained online was 95.6% for alternating, 76.8% for shuffled and 73.0% for bursty arrivals. Mean audit counts were 47.65, 45.00 and 45.85. The reference uses 50 audits. It ranks the same score with future batch access. The published 46/49 burst result describes precision among audited cases, with 46 of 100 biased cases detected.

### Round 76 | Proposed investigations

1. **Critical — Validate the confirmation fix.** Compare original, wait-only, tighter-only and combined rules. Include near returns, unrelated lookalikes, varying noise, evictions and random return times. Keep an immutable operator ID. Record confirmation delay, false switches per 1,000 steps and error over steps 1, 2–16 and 17–64. Bound waiting if candidates alternate. Test the frozen 0.04 threshold before adapting it.
2. **Critical — Separate coverage from prediction readiness.** Compare fixed 105 and 140, trace 1.50 and a rule using prior prediction loss plus input-weighted uncertainty. Include rotating weak directions, short domains and rare-direction probes. Count timeouts separately and test whether early promotion harms later rare queries.
3. **High — Close the accuracy gap in factored learning.** Compare normalized factor updates, balanced initialization and periodic factor reorthogonalization with dense RLS. Use paired seeds and horizons 1d, 4d and 16d. Measure error relative to zero prediction, time to a fixed tolerance and peak live memory including gradients.
4. **High — Complete the transfer test.** Add a third encoder on both corpora, separate alignment and calibration IDs, score all positive judgments and use 30 nested orders with reverse paths. Compare frozen SciFact normalization statistics with locally estimated statistics. Report paired ranks and worst intermediate loss.
5. **Medium — Match audit costs under drift.** Use equal actual spend for online, random and offline references. Sweep prevalence, burst length and honest noise with delayed imperfect auditors. Compare fixed and adaptive thresholds using recall, precision, clean harm and unused budget.

[Source](https://github.com/Stratum-Research-Group/Exetasis-Peira/blob/3e6e2b903437d13938432f4cee4a09b2d5652e54/research_round75.py) · [Report](https://github.com/Stratum-Research-Group/Exetasis-Peira/blob/3e6e2b903437d13938432f4cee4a09b2d5652e54/docs/research-round75.md) · [Artifact](https://github.com/Stratum-Research-Group/Exetasis-Peira/blob/3e6e2b903437d13938432f4cee4a09b2d5652e54/runs_v3/research_round75/results.json) · [Audit script](Exetasis-Peira-tests/round75_check.py) · [Recorded output](Exetasis-Peira-tests/round75_check.txt)

## Rounds 73–74 | The promotion threshold cannot fire before the timeout

**Keep the historical cache in the Manifold prototype, and treat promotion as a fixed-time policy until the trigger is repaired.** In a causal replay the cache reduced mean error on the returning domain from 0.03644 to 0.01331. Its benefit starts after observing the first evidence of a return.

I verified both parent links, scripts, result digests and manifests. The NumPy experiments reproduced within tolerance, excluding machine-dependent timing. I reviewed the Round 73 SciFact source and artifact without regenerating embeddings because the local model and corpus caches were absent. Round 74 covered directions 1, 2, 3 and 5. **Direction 4, external validation on a second corpus and third encoder, remains open.**

### 1. What the trace actually measures

For the trace policy, $P_0=100I$ and each input has unit norm. Write $A_n=P_n^{-1}$. With forgetting $0<\lambda_t\le1$, the RLS update gives $A_t=\lambda_t A_{t-1}+x_t x_t^T$. Therefore $\mathrm{tr}(A_n)\le0.01d+n$. Applying the arithmetic–harmonic mean inequality to its eigenvalues gives

$$
\frac{\mathrm{tr}(P_n)}d \ge \frac{d}{\mathrm{tr}(A_n)} \ge \frac{1}{0.01+n/d}.
$$

At $d=64$ the trigger step and 112 further updates give at most 113 samples. Even ideally distributed inputs give a lower bound of **0.563**, above the required 0.35. At least 183 samples would be necessary with unit inputs. Forgetting cannot improve that bound. The 68-step minimum and 112-step maximum still control eligibility.

All 421 Round 73 trace-policy promotions occurred at the 112-step cap. The smallest observed trace per dimension was 1.143. Round 74's adaptive uncached policy also had zero threshold crossings in 419 promotions. Its gradual-drift mean improved from 0.12179 to 0.12026, winning 15/20 seeds and remaining above the proposed 0.06 target. The generator interpolates for 100 steps and then holds steady for 100. Test uninterrupted drift separately.

### 2. Recall survives causal scoring

The original code computes a prediction, observes the target, selects a cache entry using that target and then replaces the error at the same step. I kept the original error and allowed the selection to affect future steps only. Both comparisons use adaptive forgetting.

| Return interval | No cache | Causally scored cache |
|---|---:|---:|
| First prediction | 0.45294 | 0.45294 |
| Next 15 predictions | 0.13248 | 0.02476 |
| Entire 240-step return | 0.03644 | 0.01331 |

All 20 return runs selected a cached predictor at offset 0 or 1. The paired 95% bootstrap interval for the return-segment error difference was [−0.02348, −0.02275]. The corrected improvement is **2.74×**. A cache selection also occurred in 2/20 short and 5/20 long runs without true revisits. Those are counts per run. The stored mean for long runs is 0.25. Track entry identity, incorrect recalls and recovery cost before treating hits as successful identification.

### 3. Memory and convergence

The block iteration reproduces the fixed-96 result efficiently. Its Round 73 counter omits the live Z, W and last QR triangular output. Including those arrays raised the observed lower bound from 74,816 to **84,032 B** on long domains. This still excludes solver workspace. Measure the full SVD path with the same accounting before claiming a percentage saving.

At dimension 384, diagonal covariance reduces the two model arrays from 1,179,648 to 591,360 B. The predictor F remains dense, giving quadratic storage. The diagonal method also uses a different initialization, damping and floor. I extended the single synthetic draw at each dimension from 160 to four times the dimension in observations.

| Dimension 384 | Dense error | Diagonal error |
|---|---:|---:|
| Mean over 160 steps | 0.12490 | 0.12732 |
| Mean over 1,536 steps | 0.03535 | 0.06260 |
| Last 40 of 1,536 | 0.01174 | 0.02450 |

The short run obscures a later accuracy gap. This benchmark uses synthetic rank-8 operators with the same dimension as the encoders. Real embedding transfer is a separate task.

### 4. The audit queue is causal and sensitive to order

Round 73 combines normalized ranks with weights 0.65 and 0.35. Round 74 uses raw polarization and dispersion with weights 0.65 and 0.08. Its offline reference ranks that same raw score. It has access to the whole batch but does not optimize the actual reduction in error.

I replayed 30 fresh 200-item batches per noise setting in their original alternating order and after shuffling identical items. The gain fraction is (random error − online error) / (random error − offline error), using mean errors at the published nominal budget. Online spending averaged 46–48 of the 50 available audits.

| Clean noise | Alternating precision | Shuffled precision | Alternating gain fraction | Shuffled gain fraction |
|---|---:|---:|---:|---:|
| 0.25 | 100.0% | 96.7% | 94.7% | 81.0% |
| 0.60 | 98.2% | 94.6% | 93.9% | 79.1% |

The initial zero threshold and one token every four arrivals favor the alternating sequence. Precision measures the share of audited cases that are biased. It does not measure the share of all biased cases detected.

### 5. Cumulative migration is implemented

Round 73 uses one permutation and increasing prefixes. All five snapshots report zero reversions. At 75% migration the stored first-hit count improved from 18 to 40 of 80 queries. The 40 probes still come from the 512 fit documents, the search index contains fit documents, and scoring uses the first listed relevant document. One SciFact ordering leaves corpus and model transfer open.

### Round 75 | Priorities for Nick

1. **Critical — Establish genuine adaptive promotion.** Add a feasibility assertion for the trace threshold and counters for threshold, timeout and cancellation. Compare fixed 96, fixed 112, a dimension-normalized coverage measure and a rule requiring improvement on prior predictions. Freeze parameters on development streams. Test short and long segments, anisotropic inputs and continuous drift. Report time to promotion, timeout share, transition and late error. Require an advantage over the best fixed rule on held-out schedules.
2. **Critical — Confirm historical recall before switching.** Log each prediction before revealing the target. Compare single-observation selection with two- and four-observation confirmation. Randomize return order and include near matches, absent entries and evictions. Report correct identity, false switches per 1,000 steps, first-step loss and cumulative loss through steps 4, 16 and 64. Include the cache in the byte budget.
3. **High — Complete outstanding direction 4.** Repeat the nested migration on NFCorpus with the same encoder pair, then add a third encoder such as E5-small-v2 on both corpora. Separate fit, calibration and evaluation documents. Compare frozen SciFact calibration with fresh unlabelled probes. Use all relevance judgments and at least 30 nested orders with reverse paths. Report paired MRR, top-one accuracy, worst intermediate loss and end-to-end latency.
4. **High — Test genuinely factored online learning.** Factor the provisional predictor as well as compressing its uncertainty estimate. Compare matched initialization controls with dense and diagonal variants at 64–384 dimensions and horizons of 0.5d, d, 2d and 4d. Include noisy and correlated data, repeated seeds, final-window accuracy and peak workspace. Track the shared base separately.
5. **Medium — Stress online audits.** Use unseen arrival orders, long clean stretches, bursts, changing prevalence and delayed noisy auditors. Match actual expenditure for random and offline controls. Compare the current score with rolling percentile ranks. Report precision, recall, unused tokens and harm to clean items at 10% and 25% budgets.

[Round 73 report](https://github.com/Stratum-Research-Group/Exetasis-Peira/blob/18f0523da631b22da682f367c3b5270b5fac98e3/docs/research-round73.md) · [Round 74 report](https://github.com/Stratum-Research-Group/Exetasis-Peira/blob/9b45cd2f22a5d31e84a2541a57b14fd4235e4607/docs/research-round74.md) · [Audit script](Exetasis-Peira-tests/round73_74_check.py) · [Recorded output](Exetasis-Peira-tests/round73_74_check.txt)

## Round 72 | Give the streaming predictor longer to learn before promotion

**The strongest next Manifold experiment is window-free recursive least squares (RLS) with a longer fit.** I changed the promotion threshold from 64 to 96, the forgetting factor from 0.96 to 1 and the starting inverse covariance from 10I to 100I. At 240 steps per domain, error fell from 0.1187 to 0.0587 on fresh shuffled streams. Late error fell to 0.0138. This revises the Round 71 recommendation for synthetic domains that remain stable long enough to learn.

I verified the parent, script hash, result hash and manifest at `627381a`. The combined predictor and fixed-budget audit experiments reproduced within numerical tolerance. I reviewed the SciFact source and results and replayed the document assignments. The local corpus and model caches were absent, so I did not regenerate the embeddings.

### 1. When to promote

Nick reproduced the benefit of serving a temporary predictor until a window refit. His window-free alternative recovered faster after switches but had higher late error. In my initial 12-seed sweep, the published window-free policy won at 120 and 144 steps per domain. The two policies were close at 168 steps, and window refitting won at 192–320.

I then froze the revised settings above and used 20 fresh paired seeds at each length. All three policies see the same shuffled order and observations within each comparison. Lower mean prediction error is better.

| Steps per domain | Window with temporary predictions | Original window-free | Revised window-free |
|---:|---:|---:|---:|
| 120 | 0.1733 | 0.1496 | **0.1041** |
| 144 | 0.1447 | 0.1307 | **0.0889** |
| 168 | 0.1261 | 0.1314 | **0.0781** |
| 192 | 0.1174 | 0.1313 | **0.0698** |
| 240 | 0.0923 | 0.1187 | **0.0587** |
| 320 | 0.0726 | 0.1151 | **0.0475** |

The revision beat each comparator on 20/20 seeds at every length. The six lengths reuse the same seed set. At 240 steps the paired 95% bootstrap interval for revised minus original was [−0.0627, −0.0575]. The gain combines three changes. On the exploratory seeds, changing only the threshold already reduced error from 0.1200 to 0.0625.

The first update occurs on the trigger step, so threshold 96 means 97 observations including that step. A longer fit provides more observations than the 64 input dimensions before compression. With no forgetting, 100I corresponds to the window fit's ridge penalty of 0.01. This explanation needs testing under changing noise, correlated inputs and shorter domains. Round 72 measures the first 64 steps after a switch and late error from offset 100. Earlier transition metrics used different intervals.

### 2. Memory accounting still misses overlapping allocations

The revised implementation correctly counts the window and provisional matrices together at refit. The published 90,368 B for window-free promotion counts one set of singular value decomposition (SVD) outputs. Python still holds the previous outputs while computing the replacement. I instrumented that assignment and reproduced the original results for all 20 original-order seeds.

| Arrays simultaneously present at a window-free promotion | Bytes |
|---|---:|
| Base and current rank-16 factors | 24,576 |
| Temporary predictor and covariance | 32,768 |
| Previous and replacement SVD outputs | 66,048 |
| **Observed lower bound** | **123,392** |

This excludes native solver workspace and other temporaries. The other policies can also retain prior arrays. None of the three reported totals establishes a hard ceiling or an exact percentage saving. Release obsolete decomposition outputs after copying the factors and measure all policies on the same basis.

### 3. Audit selection depends on how noisy honest observations are

The reported 89/100 counts biased items among 100 selected for audit. Selection ranks all 200 queries together. I repeated the benchmark on 20 new batches and increased only the clean observation noise. At a 50% budget the mean results were as follows.

| Clean noise | Random error | Polarization error | Dispersion error | Biased items selected by dispersion |
|---:|---:|---:|---:|---:|
| 0.25 | 2.705 | 1.266 | **1.204** | 84.95/100 |
| 0.60 | 2.926 | **1.528** | 3.297 | 39.40/100 |

Dispersion can spend the audit budget on honest disagreement. Polarization held up better in this stress test. Both experiments assume an immediate, unbiased audit centered on the true answer. A sequential policy must also decide before seeing the rest of the batch.

### 4. Calibration transfers to new queries. The migration path remains open

The 80 B queries are distinct from the 80 A queries. With 1,103 documents, fixed calibration improved first-listed relevant hits from 51 to 55 at 25%, 42 to 48 at 50%, and 21 to 42 at 75%. The query split is useful. The fit uses 512 document pairs, and all 40 calibration probes are drawn from those pairs. The evaluation index also contains the fit documents. Only the first relevant document per query is explicitly excluded from fitting and counted for scoring.

I replayed the seeded selection. Moving from 25% to 50% removed 141 previously migrated documents from the migrated set. Moving from 50% to 75% removed another 131. The script draws a new subset at each fraction. A cumulative migration should draw one permutation and use successively longer prefixes. Assert that no previously migrated ID leaves the set.

### Round 73 | Four experiments for Nick

1. **Critical — Identify when the longer fit fails.** Cross thresholds 64, 96 and 112 with forgetting 0.96 and 1, and initialization 10I and 100I. Test mixed domain lengths of 32–320 within a stream, no-change periods, gradual drift and true A→B→A returns using saved operators. Compare with serving until refit. Report all-step loss, premature promotions, first-64 recovery and return error before relearning. Investigate promotion based on observed input coverage if short domains break the fixed rule.
2. **Critical — Demonstrate an enforced memory limit.** Release old SVD outputs and stale window arrays immediately after use. Run each policy in isolation with preallocated storage and include native workspace. Try 96, 128 and 160 KiB budgets. Report peak live allocations, cap violations, p95 refit time and accuracy together. Retain the old implementation as a numerical control.
3. **High — Allocate audits under changing noise.** Compare polarization, dispersion normalized by historical source noise, random selection and a policy reserving 20% of audits for low-scoring cases. Vary honest noise and biased prevalence independently. Use delayed and imperfect audits, score online at 10% and 25% budgets, and publish clean harm and missed biased updates separately.
4. **High — Complete the rolling migration test.** Partition alignment documents, calibration probes and evaluation documents by ID. Use all relevance judgments. Run at least 30 nested orders and their reversals, save per-query ranks and assert set inclusion at every step. Compare fixed calibration with raw scores on worst intermediate loss, endpoint accuracy and end-to-end latency.

[Source](https://github.com/Stratum-Research-Group/Exetasis-Peira/blob/627381aa262cc4d4703078cba38a6e98ffa203d4/research_round72.py) · [Report](https://github.com/Stratum-Research-Group/Exetasis-Peira/blob/627381aa262cc4d4703078cba38a6e98ffa203d4/docs/research-round72.md) · [Artifact](https://github.com/Stratum-Research-Group/Exetasis-Peira/blob/627381aa262cc4d4703078cba38a6e98ffa203d4/runs_v3/research_round72/results.json) · [Audit script](Exetasis-Peira-tests/round72_check.py) · [Recorded output](Exetasis-Peira-tests/round72_check.txt)

## Round 71 | Use the temporary predictor until the next refit

**For the Manifold prototype, let provisional recursive least squares (RLS) predict during a change and let the regular window fit update permanent memory.** In the 20 published synthetic streams, disabling automatic promotion retained the transition benefit and brought late error back close to the rank-only baseline. This is a recommendation for the next experiment. Retention of previously learned domains still needs a direct test.

I verified the parent commit, script hash, artifact hash and manifest at `6305703`. Q1, Q2 and Q4 reproduced within numerical tolerance. For Q3 I reviewed the implementation and stored aggregates. The local SciFact and encoder caches were absent, so I could not rerun the embeddings.

### 1. What temporary prediction adds

I separated startup from the four subsequent changes. The switch column averages the first 100 steps after each change. The late column covers the last 140 steps of each segment. Lower error is better.

| Policy | Overall | Startup | After switches | Late |
|---|---:|---:|---:|---:|
| Rank only | 0.12431 | 0.12965 | 0.31629 | 0.013852 |
| Published provisional RLS | 0.09526 | 0.09287 | 0.23439 | 0.016095 |
| Provisional RLS until window refit, no promotion | **0.09387** | **0.09181** | **0.23439** | 0.013858 |

All 20 recorded promotions occurred at steps 84–90 during startup. Later window refits cleared temporary predictors before the 64-step promotion rule fired. The published policy increased late error by 0.00224, about 16%, with a paired 95% bootstrap interval of [0.00203, 0.00247]. With promotion disabled, the late difference was 0.000006 [−0.000001, 0.000020]. Disabling promotion also changes subsequent refit timing, so the mechanism behind the improvement remains open.

I shuffled rank order on 20 new seeds and tested two segment lengths on those same seeds. At 144 steps the overall errors were 0.1974 for rank only, 0.1472 for the published policy and 0.1429 without promotion. At 320 steps they were 0.0965, 0.0743 and 0.0721. Both provisional variants beat rank only on every seed at each length. Rank agreement is measured over the last 120 steps in the original code. Returning to rank 2 generates fresh factors, so it does not test recall of the original operator.

### 2. Targeted audits help most when disagreement is visible

I generated 1,000 fresh cases per row, half unbiased and half with shared bias 0.65. Each case had 16 observations. I compared the trigger with the expected error from auditing a uniformly random subset of exactly the same size, using the same cluster correction. Each audit is an immediate independent observation centered on truth with noise 0.20.

| Group size | Noise | Audited | No audit | Random at same count | Targeted |
|---:|---:|---:|---:|---:|---:|
| 12 | 0.08 | 76.4% | 1.902 | 0.773 | 0.357 |
| 12 | 0.60 | 24.3% | 3.577 | 2.910 | 2.515 |
| 14 | 0.08 | 49.9% | 1.887 | 1.198 | 0.362 |
| 14 | 0.60 | 8.1% | 5.300 | 4.977 | 4.899 |

These mixed-population rates differ from Nick's biased-only rates. The trigger spends the least in the hardest case. At 14 noisy copies, targeting improved error by only 0.078 over random allocation. Test a reserved random audit budget to catch missed conflicts.

### 3. Calibration wins are for mean reciprocal rank

The stored counter increments when calibrated mean reciprocal rank (MRR) exceeds raw MRR. It records **100/100 MRR wins** across five fractions and 20 assignments each. Mean top-one hit rate also improved at every mixed fraction, by 3.63 to 19.88 percentage points. Individual top-one win counts cannot be recovered from the published aggregates.

Each fraction draws a fresh subset. The code tests repeated mixed indexes, leaving continuous migration of a single index open. The same queries and encoder pair are reused. Calibration uses unlabelled document probes drawn from the alignment pool. Only the first listed relevant document per query is excluded and scored.

### 4. The combined learner still performs dense refits

The 57,344 B counter covers the base, low-rank factors and temporary RLS matrices during prediction. I applied Q4's accounting inside Q1 at the SVD step, counting the current factors, input window, residuals, fitted operator, decomposition and any active temporary matrices. The largest simultaneous array payload across the published seeds was **123,136 B for rank only and 155,904 B for the combination**. The 32,768 B difference is the temporary operator and covariance. These counts omit some allocations and library workspace.

The claimed 2.15× working-memory saving compares different stages. The combined implementation uses more memory at refit under comparable accounting. Q4 limits rank and reports selected bytes. An enforced end-to-end byte ceiling remains untested.

### Round 72 | Four experiments for Nick

1. **Critical — Decide when to promote.** Compare rank only, automatic promotion, prediction until refit and promotion based on prior held-out prediction losses. Hold refit times fixed in one comparison, then restore autonomous timing. Include short bursts, no changes and genuine A→B→A revisits with identical saved operators. Report startup, recovery, false promotions, late error and recall on the original A before relearning. Require a reproducible advantage over prediction until refit before enabling promotion.
2. **Critical — Enforce one memory budget.** Compare the combined learner, rank only and a streaming alternative in isolated processes. Try 96, 128 and 160 KiB predictor budgets. Preallocate history and scratch buffers, trace distinct backing allocations at refit and report native workspace separately. Test releasing the temporary state before a scheduled window refit. Report cap violations, p95 latency and transition error together.
3. **High — Find missed conflicts at fixed audit cost.** At 5%, 10% and 25% budgets compare uniform sampling, polarization, residual-based selection and a hybrid reserving 20% of audits for unflagged cases. Add delayed and partly correlated auditors. Freeze parameters on separate seeds. Measure wrong writes, rejected accurate updates, unresolved cases and error separately for biased and unbiased inputs.
4. **High — Replay nested migrations.** Use one random document ordering per trial and migrate prefixes, then reverse the ordering. Separate alignment anchors, calibration probes and evaluation documents. Include all relevance judgments. Save per-query ranks for each fraction and report MRR and top-one wins separately, worst loss along each path and full retrieval latency. Repeat on a second corpus before drawing a general conclusion.

[Source](https://github.com/Stratum-Research-Group/Exetasis-Peira/blob/63057030290967c63f550002ac11e572d8e899f8/research_round71.py) · [Report](https://github.com/Stratum-Research-Group/Exetasis-Peira/blob/63057030290967c63f550002ac11e572d8e899f8/docs/research-round71.md) · [Artifact](https://github.com/Stratum-Research-Group/Exetasis-Peira/blob/63057030290967c63f550002ac11e572d8e899f8/runs_v3/research_round71/results.json) · [Audit script](Exetasis-Peira-tests/round71_check.py) · [Recorded output](Exetasis-Peira-tests/round71_check.txt)

## Round 70 | Early prediction works at known switches. Test recovery next

**For the Manifold, test whether an early predictor can reduce the cost of relearning a changed domain.** The strongest evidence comes from two separate experiments. Immediate prediction won all 50 known-switch trials after matching the estimators. In the boundary-free rank experiment, 93.5% of summed prediction error occurred in the first 100 steps of each 240-step segment, including startup. Combining the two mechanisms is a research proposal.

I verified the parent, script hash, artifact hash and manifest at `41af56d`. Q1, Q2 and Q4 reproduced within tolerance. I checked Q3 from source and the stored metrics. The local SciFact and model caches were absent, so I could not independently regenerate the embeddings.

### 1. Match the covariance before attributing the gain

After 16 samples the batch fit resets its inverse information matrix to $5I$. I carried forward $(X^T X + 0.20 I)^{-1}$ instead. The largest difference in schedule-level mean error between delayed batch and delayed recursive least squares (RLS) was then 4.44 × 10⁻¹⁶.

| Prediction during the first 16 steps | Mean error over 48 steps per switch |
|---|---:|
| Original domain predictor, published batch reset | 1.8481 |
| Original domain predictor, matched batch or RLS | 1.7937 |
| Zero prediction while RLS learns | 1.3810 |
| Immediate RLS, forgetting factor 1 | 0.8659 |
| Immediate RLS, forgetting factor 0.99 | 0.8645 |

At forgetting factor 1, earlier use explains **94.5%** of the original 0.9822 batch-to-immediate gap. The remaining 0.0544 comes from the covariance reset. Immediate RLS also beat the zero control on 50/50 schedules by 0.5150 on average (paired bootstrap 95% interval 0.5060–0.5238). The first immediate prediction is zero before any new observation arrives.

The code supplies three switch times, always uses the original domain operator for delayed fallback and scores only 48 steps after each switch. Round 69 measured a different task. The 4,616 B and 7,688 B figures are selected array counts. Batch slices share backing storage and RLS creates update temporaries. A measured working-memory cap remains open.

### 2. A two-cluster flag cannot identify which group is right

At zero bias and noise 0.08 the published gate flagged 53% of trials. Error was 0.0759 versus 0.0535 for equal averaging. On fresh draws with bias 0.65 and noise 0.60, changing the number of biased observations produced the following results (100 trials per cell).

| Biased out of 16 | Flag rate | Equal error | Gated error |
|---:|---:|---:|---:|
| 4 | 90% | 1.164 | 1.327 |
| 8 | 92% | 3.841 | 2.226 |
| 11 | 50% | 6.979 | 3.791 |
| 12 | 36% | 8.244 | 5.661 |
| 14 | 12% | 11.116 | 10.566 |

The implementation named for Round 68 connects all pairs above cosine 0.35. Restoring the earlier audit's six-neighbor grouping inside the gate reduced error from 2.665 to 0.794 at bias 0.65 and noise 0.25, but raised unbiased low-noise error from 0.076 to 0.202. Keep the flag diagnostic until independent evidence can resolve competing groups.

### 3. Fixed calibration improved every sampled mixed index

Top-one hits out of 80 queries, counting the first listed relevant document per query.

| Migrated | Raw | Per query | Fixed |
|---:|---:|---:|---:|
| 0% | 60 | 60 | 60 |
| 10% | 55 | 57 | 61 |
| 25% | 44 | 55 | 55 |
| 50% | 47 | 55 | 55 |
| 75% | 27 | 45 | 44 |
| 90% | 22 | 38 | 39 |
| 100% | 38 | 38 | 38 |

Fixed calibration uses 40 document vectors as probes without evaluation query scores. The alignment pool excludes only the first listed relevant document per query and also supplies the probes. Each fraction uses one independently drawn assignment. These samples stayed above the fully migrated baseline at intermediate fractions. A rolling migration path with nested assignments remains untested. The 4.40× ratio covers normalization of precomputed scores on a separate alternating 50/50 split. It excludes encoding, search and ranking.

### 4. Rank recovery is reliable on the tested stream. Transition loss dominates

I ran 30 fresh paired streams using the same rank sequence and segment lengths. Fixed controls learn the same residuals with the same refit rule and retain a fixed number of directions. The base operator is supplied. No switch labels enter the learner.

| Policy | Overall error | First 100 per segment | Final 140 | Mean model bytes |
|---|---:|---:|---:|---:|
| Fixed 2 | 0.1837 | 0.2568 | 0.1314 | 17,408 |
| Fixed 4 | 0.1655 | 0.2684 | 0.0920 | 18,432 |
| Fixed 8 | 0.1445 | 0.2758 | 0.0507 | 20,480 |
| Fixed 16 | 0.1261 | 0.2788 | 0.0170 | 24,576 |
| Adaptive | 0.1243 | 0.2791 | 0.0138 | 20,093 |

Adaptive rank matched the true rank at every scored step in the final 140. Its mean error advantage over fixed 16 was small (0.00174), with about 18% fewer model bytes. Of windows 64, 72, 80, 96 and 128, 96 gave the lowest mean error on this generator. The 96 input/output pairs alone require 49,152 B if retained in FP32. Dense fitting and SVD also require workspace. The published compression ratio applies to the predictor representation.

### Round 71 | Four experiments for Nick

1. **Critical — Combine early prediction with autonomous change detection.** Compare the current adaptive learner, immediate RLS after a causal alarm, a gradual mixture and an oracle-switch reference. Randomize dwell times, order, revisits, brief bursts and no-change streams. Score every step before revealing the target. Report startup separately, then loss over steps 1–16, 17–48 and 49–100 after each real switch, alarm delay, false promotions and stable-period damage. Require improvement over the adaptive learner on paired held-out schedules.
2. **Critical — Test whether an independent audit can resolve disagreement.** Vary biased group size, unequal noise and correlated honest observations. Compare equal averaging, both grouping rules and a policy that defers ambiguous writes for a delayed independent observation. At equal audit budgets report harmful writes, missed valid corrections, coverage and error. Freeze thresholds before evaluating unseen group sizes.
3. **High — Replay genuine rolling migrations.** Randomly order documents once per trial and migrate nested prefixes, also testing the reverse order. Use separate fit, calibration and evaluation sets with all relevant documents excluded from fitting and counted at scoring. Repeat at least 30 orders. Compare fixed, per-query and sampled-score calibration with paired query ranks, worst intermediate loss, calibration drift and full retrieval latency.
4. **High — Measure the cost of adaptation.** Run fixed 8, fixed 16 and adaptive rank with the same memory ceiling in isolated processes. Include distinct backing allocations, rolling histories, old and new states, solve and SVD workspace. Compare a preallocated ring buffer with streaming sufficient statistics. Vary the input spectrum and include gradual and full-rank changes. Report peak bytes, p95 refit latency, prediction error and missed transitions.

[Source](https://github.com/Stratum-Research-Group/Exetasis-Peira/blob/41af56d391c204bf1459367783999be1076a6ce5/research_round70.py) · [Report](https://github.com/Stratum-Research-Group/Exetasis-Peira/blob/41af56d391c204bf1459367783999be1076a6ce5/docs/research-round70.md) · [Artifact](https://github.com/Stratum-Research-Group/Exetasis-Peira/blob/41af56d391c204bf1459367783999be1076a6ce5/runs_v3/research_round70/results.json) · [Audit script](Exetasis-Peira-tests/round70_check.py) · [Recorded output](Exetasis-Peira-tests/round70_check.txt)

## Round 69 | Streaming candidates and partial migration

**Prototype streaming recursive least squares (RLS) for temporary predictors.** It beat batch fitting on 49 of the 50 published schedules and 48 of 50 fresh schedules with shuffled domain order. For a partially migrated index, test per-query score standardization before merging the two result lists. Keep automatic suppression of repeated claims experimental.

I verified the parent, script hash, result hash and manifest at `3e78b57`. Q1, Q2 and Q4 reproduced within numerical tolerance. For Q3 I reviewed the source and checked stored hit counts against rates. The local SciFact and encoder caches were absent, so I could not independently regenerate the embeddings.

### 1. Streaming improves prediction. The working-memory limit remains open

Nick's 50/50 comparison uses the policy that withholds the candidate. The closer comparison lets both candidates predict during evaluation. I paired each policy on the same input streams and bootstrapped the differences across schedules.

| Schedules | Withheld | Batch | Streaming | Streaming minus batch, 95% interval |
|---|---:|---:|---:|---:|
| Published 50, randomized lengths | 1.0691 | 0.7837 | 0.7509 | −0.0328 [−0.0439, −0.0227] |
| Fresh 50, shuffled after the initial domain | 0.9331 | 0.7078 | 0.6746 | −0.0332 [−0.0456, −0.0215] |

The online fit removes the batch buffer. It also changes regularization, forgetting, initial error estimates and the covariance inherited at promotion. The comparisons establish an advantage for the combined policy. An ablation is needed to identify its cause.

**9,504 B is a sampled state count.** The RLS update returns two new arrays while the old arrays remain live. Instrumenting that transition on seed 69100 reproduced the original outcome and found 6,936 B of permanent matrices and errors plus 4,608 B of old and new candidate matrices. That is **at least 11,544 B** before scratch space. Batch accounting also charges overlapping input views. The reported 38.3% reduction applies to the script's counter. A total peak reduction of that size remains unverified.

### 2. Two different ways to discount repeated evidence

Round 69 weights observations using a distance bandwidth. The Round 68 audit grouped observations with at least six cosine similarities above 0.40 including self, retaining the original 0.82 links. I compared both on the same Round 69 observations. Lower squared vector error is better.

| Shared bias | Noise | Equal mean | Hard links | Bandwidth | Grouping |
|---:|---:|---:|---:|---:|---:|
| 0 | 0.08 | 0.056 | 0.175 | 0.109 | 0.455 |
| 0.35 | 0.40 | 2.572 | 2.618 | 2.614 | 0.769 |
| 0.65 | 0.25 | 7.991 | 0.709 | 5.495 | 0.760 |
| 0.65 | 0.60 | 8.248 | 8.088 | 8.452 | 0.769 |

The grouping rule helps noisy biased repeats but penalizes accurate consensus. The generator fixes the group at 12 of 16. Those 12 contribute 66 of 120 unordered pairs, so within-group distances can dominate the median. Vary the group size before generalizing this explanation. Without independent evidence, the system should be able to defer a write.

### 3. Standardization recovered 19 hits on one mixed index

On 80 queries the stored top-one counts were 32 uncalibrated, 51 standardized within each shard, 50 after moment matching, 41 fully migrated and 60 fully native. The 58-hit dual approach encodes each query twice and searches original MiniLM and BGE vectors. It requires retaining both retrieval systems.

The standardization uses unlabelled scores for each query. Document assignment alternates by index. Only the first listed relevant document per query is counted and excluded from the fit pool. The reported relevant-document means compare different query subsets. A paired score shift on the same documents would better isolate migration effects. Computing statistics over every score is also a different workload from fetching a short candidate list. The result supports a calibration trial, with nine hits still separating single-encoder calibration from fully native retrieval.

### 4. A tighter rank threshold is inexpensive in this simulation

The script uses supplied true factors and known segment boundaries. It chooses rank from the first 30 observations using mean Euclidean error and evaluates the remainder. I swept the tolerance on 30 additional paired seeds.

| Tolerance | Mean error | Mean representation bytes | Largest representation |
|---:|---:|---:|---:|
| 0.04 | 0.01315 | 274,842 | 294,912 |
| 0.06 | 0.01922 | 273,995 | 294,912 |
| 0.08 | 0.02726 | 272,794 | 294,912 |
| 0.10 | 0.04431 | 269,844 | 294,912 |

Moving from 0.08 to 0.04 lowered mean error by about 52% for 2,048 additional bytes on average. Both reached the fixed-rank-16 footprint. These are estimates for selected factors. The script also retains the true operators. Learning factors and discovering switches online remain open.

### Round 70 | Four experiments for Nick

1. **Critical — Separate fitting from memory allocation.** Compare batch ridge with streaming RLS initialized at 100 times identity and forgetting factor 1 to match ridge 0.01. Check fitted operators before promotion. Match initial prediction weights and post-promotion covariance, then vary one choice at a time. Compare immediate replacement too. Use preallocated scratch space, count distinct backing allocations during updates and test an enforced cap across 100 shuffled schedules. Record errors, evictions, recovery time and cap violations.
2. **Critical — Decide when to trust agreement.** Sweep group sizes 4, 8, 11, 12 and 14 of 16, crossing zero and nonzero bias with source reliability. Compare all four estimators above and a rule that requests an independent audit when they disagree. Freeze thresholds on separate seeds. Report false writes, lost accurate updates and worst-case error at matched coverage and audit cost.
3. **High — Validate partial migration under realistic search costs.** Randomize 10%, 25%, 50%, 75% and 90% migration and test complementary assignments. Exclude all relevant documents from fitting and score every relevance judgment. Compare exact score normalization with sampled reference documents and top-k estimates. Retain paired per-query ranks, latency and index bytes. Include dual encoding as a costed reference.
4. **High — Learn the rank without access to true factors.** Hide boundaries and factors, include gradual and full-rank changes and fit from past pairs only. Compare 0.04 and 0.08 with fixed ranks 2, 8 and 16 under matched peak storage. Include the first 30 predictions in online loss. Report switch delay, rare-item error, latency and working bytes during rank changes.

[Source](https://github.com/Stratum-Research-Group/Exetasis-Peira/blob/3e78b5704e10341615dbf15d6c04595b47063122/research_round69.py) · [Report](https://github.com/Stratum-Research-Group/Exetasis-Peira/blob/3e78b5704e10341615dbf15d6c04595b47063122/docs/research-round69.md) · [Artifact](https://github.com/Stratum-Research-Group/Exetasis-Peira/blob/3e78b5704e10341615dbf15d6c04595b47063122/runs_v3/research_round69/results.json) · [Audit script](Exetasis-Peira-tests/round69_check.py) · [Recorded output](Exetasis-Peira-tests/round69_check.txt)

## Round 68 | Let temporary predictors contribute before promotion

**The strongest Manifold prototype candidate is temporary prediction.** Across 100 new paired synthetic schedules, allowing a fitted candidate to contribute during evaluation reduced mean error from 1.0046 to 0.7660 (23.7%). It won every comparison. Keep the decision to promote a predictor separate from the decision to use its prediction.

I verified the parent, script digest, artifact digest and manifest at `2c7662e`. Q1 and Q2 reproduced within numerical tolerances. I reran Q4 on CPU, checked representation sizes and tested numerical agreement. For Q3 I checked the code and stored hit counts. The SciFact and encoder caches were absent locally, so I could not independently regenerate the embeddings.

### 1. Temporary prediction works across schedules. The byte cap remains open

The original 20 seeds share one schedule. My extension kept the initial domain, shuffled the remaining segments and drew new domain lengths of 35–229 steps and burst lengths of 4–25 steps. Candidate minus baseline error averaged −0.2385 with a paired bootstrap 95% interval of [−0.2506, −0.2270]. Even the smallest improvement was 0.1334. Promotion and discard counts matched in every pair. These experiments still use synthetic linear domains.

The reported 9,840 B counter runs before the fit transition. Clearing the lists leaves the materialized Xb and Yb arrays alive. At the point where the candidate covariance is allocated I measured this lower bound.

| Simultaneously live arrays | Bytes |
|---|---:|
| Three permanent operators and covariances plus their error vector | 6,936 |
| Candidate operator and covariance | 2,304 |
| Two 16 × 12 float64 fit arrays | 3,072 |
| **Total before scratch arrays or metadata** | **12,312** |

The result supports candidate use under the same model structure. An enforced peak limit and a matched immediate-replacement comparison remain open.

### 2. Agreement can come from shared error or independent accuracy

At echo noise 0.60 the coherence rule achieved 0.819 squared error with clean provenance. The full JSON also records **7.759 with missing provenance, 7.718 with random identities and 8.276 with swapped provenance**. The code computes the same estimator twice under `union_or_fallback` and `robust_adaptive`. A conflict increments a counter but still produces an estimate for every query.

I tested a simple content rule on fresh draws. Keep the original cosine links above 0.82. Also connect observations that each have at least six similarities above 0.40, counting themselves. This groups a large set of noisy copies even when individual pairs miss the original cutoff.

| Missing source information, 100 queries per condition | Original | Additional grouping |
|---|---:|---:|
| Shared bias 0.65, noise 0.40 | 5.423 | 0.857 |
| Shared bias 0.65, noise 0.60 | 8.289 | 0.776 |
| No shared bias, noise 0.08 | 0.161 | 0.436 |

The last row is the reason to keep this experimental. Group density can indicate dependence, but cannot decide truth. Avoid using it alone to suppress a write.

### 3. Document migration is implemented. Mixed indexes need a separate test

The artifact reports the following first-listed relevant document hits out of 80 queries. The first two columns map queries into a native index. The last two use native BGE queries.

| Alignment pairs | Uniform query map | Active query map | Migrated documents | Half migrated |
|---:|---:|---:|---:|---:|
| 64 | 8 | 7 | 14 | 28 |
| 128 | 18 | 15 | 14 | 28 |
| 256 | 31 | 27 | 36 | 30 |
| 384 | 34 | 36 | 32 | 31 |
| 512 | 39 | 42 | 40 | 33 |

Active selection led at the two largest budgets. Only one uniform draw per budget appears in the script. The document test uses active anchors alone. The mixed index replaces every other document, so document order could affect the seven-hit gap at 512. Only the first listed relevant document is excluded and scored for each query. Repeated random splits, complete relevance judgments and per-query ranks are needed to identify whether score calibration or document assignment explains the gap.

### 4. Factored execution saves space. Speed depends on the workload

At rank 4 and dimension 256 the four dense operators occupy 1,048,576 B. The shared base and factors occupy 286,720 B, a 3.66× reduction. The original 1.58× elapsed-time speedup came from NumPy CPU execution. My five-run median was 1.13× at 256, 0.70× at 128 and 0.54× at 64. A value below one favors dense execution.

Across ranks 2, 4, 8 and 16, the local median favored factors at 256 and dense at 64 and 128. Maximum absolute difference on the sampled parity checks was below 7.2 × 10⁻⁷. The benchmark scores all four domains per input, allowing base reuse. It constructs dense reference matrices alongside factors and tests known low-rank operators. The byte counts describe separate representations. Learned compression under full-rank drift, single-domain latency and isolated peak allocation remain open.

### Round 69 | Recommended experiments for Nick

1. **Critical — Enforce a real predictor budget.** Preallocate fit and candidate storage. Log live arrays at allocation, solve, promotion and replacement, including scratch space. Compare immediate replacement, permanent-only prediction and temporary participation at identical enforced caps across the same 100 schedules. Change the hidden current target and assert the prediction stays fixed. Report cap violations, error, false promotions, evictions and revisit delay.
2. **Critical — Distinguish accurate agreement from repeated errors.** Independently vary group size, shared bias including zero, noise and metadata quality. Compare content alone, coherence, the grouping rule above and a policy that can defer writes pending independent evidence. Freeze thresholds on development seeds. On held-out streams report errors at matched coverage, false writes, rejected accurate updates and worst-case risk.
3. **High — Diagnose the mixed-index loss.** At 256, 384 and 512 anchors, repeat both selection methods for queries and documents. Use all relevance judgments, exclude every relevant document from fitting and hold out validation queries for calibration. Randomize migration fractions and repeat each assignment with its complement. Compare one index with separately scored native and migrated partitions. Publish paired ranks, score distributions and re-encoding cost.
4. **High — Find when to use factors in a running system.** Benchmark one routed domain and all-domain scoring in separate dense and factored processes. Randomize timing order and report CPU threads, p50, p95, throughput and peak bytes. Learn residuals under changing rank and full-rank drift. Test whether adaptive rank preserves rare facts and switch detection at the same storage budget as fixed rank.

[Source](https://github.com/Stratum-Research-Group/Exetasis-Peira/blob/2c7662eeb487acd89a052acc88ca902432991714/research_round68.py) · [Report](https://github.com/Stratum-Research-Group/Exetasis-Peira/blob/2c7662eeb487acd89a052acc88ca902432991714/docs/research-round68.md) · [Artifact](https://github.com/Stratum-Research-Group/Exetasis-Peira/blob/2c7662eeb487acd89a052acc88ca902432991714/runs_v3/research_round68/results.json) · [Audit script](Exetasis-Peira-tests/round68_check.py) · [Recorded output](Exetasis-Peira-tests/round68_check.txt)

## Rounds 65–67 | What Nick added and what the Manifold can use

**Test temporary predictors before promotion.** On 20 new synthetic streams, letting a candidate contribute to predictions during evaluation reduced mean error from 1.0060 to 0.7581 (24.6%). It won all 20 paired comparisons with the same promotion decisions. This is the strongest new implementation lead from the audit.

The two Round 65 notices describe one commit. Nick ran five additional investigations in Round 65 and a sixth in Round 66. **Round 67** addresses the four recommendations originally labelled Round 65 below. The older heading records the proposal date in the research sequence.

I checked all three parent links, script digests, result digests and manifests. Seven NumPy experiments reproduced their deterministic outputs within tolerance. The embedding experiments (65 Q4, 66 and 67 Q1) were reviewed from code and results. The local environment lacked the SciFact and model caches for an independent encoding run.

### Six additional investigations

| Direction | Finding | Interpretation |
|---|---|---|
| 65 Q1 · Content deduplication | Error fell from 12.321 to 0.729 for clustered repetitions with independent-looking source IDs. | Useful for near copies. Content diversity changes the result, as tested below. |
| 65 Q2 · Low-rank domains | Rank 4 used an estimated 22,528 B versus 65,536 B dense at error 0.0333 versus 0.0331. | The generator itself uses rank-4 changes. Test unknown and varying ranks before choosing a storage format. |
| 65 Q3 · Streaming median and MAD | Abstention achieved 0.147 fact error at 84.3% coverage. Fixed-prior error was 0.168 at full coverage. | The code uses a fixed score margin of 0.20. No conformal error guarantee was established. |
| 65 Q4 · Multiple SciFact observations | Reported first-hit rate rose from 0.46 to 0.74 for one versus eight noisy observations. | The observations add artificial noise to a single query vector. Independently phrased queries remain untested. |
| 65 Q5 · 100,000 steps | Local replay reached 42,225 steps/s with squared error 0.01679, zero NaNs and zero alerts. | Prediction uses known dense operators. The 2,560 B figure describes hypothetical FP32 factors. Local process peak was unavailable. |
| 66 · MiniLM to NLI | Native retrieval gave 59/80 first hits for MiniLM and 1/80 for the mean-pooled NLI backbone. | Even a close match to that destination has limited retrieval value. Screen the destination before fitting a map. |

### Round 67 | Four follow-ups

**1. Cross-model retrieval.** On 80 queries over 670 documents, the MiniLM-to-BGE orthogonal map at 512 pairs gave 43 first hits versus 60 for native BGE and 59 for native MiniLM. That leaves a 17-hit gap to BGE. The experiment maps queries into an existing BGE document index. It does not demonstrate migration of a stored document collection. Only the first listed relevant document per query counts, and exclusion from the alignment pool uses those same IDs.

Active ridge beat uniform ridge at four budgets, including 23 versus 16 hits at 256 pairs. **Both scored 27/80 at 512.** Procrustes used uniform pairs, so active selection with the best mapping remains open. For fewer than 384 rows, the smallest returned singular value measures the sampled span and cannot certify coverage of all 384 directions.

**2. Causal branching.** Round 67 fixes the earlier prediction leakage. Its mixture uses prior losses of permanent operators. The memory formula counts the candidate and fit buffer in mutually exclusive phases. Instrumentation found **12,312 B simultaneously live** in F, P, E, candidate F and P, and the two fit arrays, versus 10,008 B reported. This is a lower bound before scratch arrays and metadata.

The audit adds the temporary predictor with weight $1/(1+\exp(L_c-L_b))$. Each loss uses only earlier evaluation steps, comparing the candidate to the permanent mixture. The initial weight is one half. The experiment changes serving alone and retains Nick's promotion rule. The 20 streams varied operators and noise with the original schedule. A schedule change could alter the benefit.

**3. Provenance.** In the published cases content alone matched the gate on all three corrupted modes and beat it on clean provenance. I held the clean source generator fixed and increased the independent noise on each of 12 biased copies, with 500 queries per setting.

| Copy noise | Clean sources flagged | Source-only error | Gated error |
|---:|---:|---:|---:|
| 0.08 | 6.2% | 0.932 | 0.867 |
| 0.25 | 31.0% | 0.934 | 0.834 |
| 0.40 | 100% | 0.937 | 5.371 |
| 0.60 | 100% | 0.943 | 7.950 |

Disagreement between the two graphs tells us they conflict. It cannot establish which one is wrong. Keep this gate out of automatic memory writes until it can defer a decision.

**4. Calibration.** The published delayed logistic model blocks writes until fitted. I gave it the same geometric fallback as both blends. Across 50 fresh paired streams, mean fact error was 0.3345 for geometry, 0.2836 for switching to logistic, 0.2811 for equal blending and 0.2804 for adaptive blending. Adaptive minus equal was −0.00078 with a paired bootstrap 95% interval of [−0.00416, +0.00341]. Use equal blending as the prototype baseline. The extra complexity has no clear mean-error benefit here.

### Round 68 | Recommended experiments for Nick

1. **Critical — Test candidate serving under a real byte cap.** Cross permanent-only and candidate-inclusive serving with immediate replacement and reversible promotion. Randomize dwell times, bursts and revisits over 100 paired schedules. Assert identical predictions when only the hidden current target changes. Instrument simultaneous live arrays during fitting and promotion. Compare error, evictions and recovery delay at matched peak bytes.
2. **Critical — Identify which evidence is unreliable.** Vary content noise and source corruption independently. Include accurate repeated observations and conflicting independent sources. Compare both single signals, the current gate and a rule that defers when neither has reliable historical support. Report false writes, coverage and worst-case error at matched coverage. Require improvement over content alone on held-out conditions before integration.
3. **High — Test active Procrustes and document migration.** Cross active and random anchors with ridge and Procrustes at 256, 384 and 512 pairs. Use repeated draws, exclude every relevant document from the fit pool and score all relevance judgments. Test mapped queries against native documents and native queries against mapped documents separately. Publish per-query ranks and the cost versus re-encoding.
4. **High — Run the compact representation end to end.** Execute the shared base plus FP32 factors directly, with no dense domain copies in the predictor. Vary true update rank from 2 to 16 and include full-rank drift. Compare fixed and adaptive ranks against dense prediction, with equal versus adaptive evidence blending as a separate control. Measure live bytes, throughput, p95 latency, rare-fact error and missed switches.

[Round 65](https://github.com/Stratum-Research-Group/Exetasis-Peira/blob/d2f8318e57b1be1e6fec715eb1331104b23ae706/docs/research-round65.md) · [Round 66](https://github.com/Stratum-Research-Group/Exetasis-Peira/blob/cc49735b8e3372835f802e6ebde52a9eefc60632/docs/research-round66.md) · [Round 67](https://github.com/Stratum-Research-Group/Exetasis-Peira/blob/c10020543b94699add6f0b2ea440d990ff9e5ebf/docs/research-round67.md) · [Audit script](Exetasis-Peira-tests/round65_67_check.py) · [Recorded output](Exetasis-Peira-tests/round65_67_check.txt)

## Round 64 | Active alignment works in simulation. Branch scoring still uses the answer

**Prototype active alignment selection and a causal mixture of predictors in the AI Manifold.** Keep the migration threshold provisional. Test source reliability under missing or misleading provenance before allowing it to control memory writes.

I verified the parent, source SHA-256, results SHA-256 and manifest at `7a506dc`. Q2–Q4 reproduced within tolerance. Synthetic Q1 matched except for the two excluded errors of the rank-deficient control, where orthogonal completion is nonunique. The local SciFact corpus and encoder cache were absent. I reviewed that code and artifact without rerunning the encoding.

### Q1 — A better selection rule and a conservative approval rule

Across 30 fresh synthetic pools with different source matrices and rotations, the active method chose **102.8 pairs on average**, approved 30/30 and met both error limits in 30/30. Uniform sampling used 128, approved 0/30, yet met both limits in 29/30. Mean core error was 0.309 versus 0.625. The supported rank counts singular values above a cutoff. Falling below that cutoff alone gives weak evidence of actual failure here.

**Boundary bug.** With the original seed and a budget of exactly 102, the final selection achieved 64 supported directions, minimum singular value 0.350261 and both error limits. The controller returned `migrated=False`. The loop tests readiness before selection and exits when the budget or pool runs out. Recompute readiness on the final matrix using one consistent threshold comparison.

The published SciFact run used real text embeddings, then zeroed the last 16 PCA coordinates of 256 of 320 documents. The destination was a simulated noisy rotation and the memory operator was synthetic. Active selection improved conditioning and reduced core error from 0.486 to 0.346. Uniform sampling also passed both error limits. A transfer between separately trained encoders remains open.

### Q2 — Predict before observing the target

During candidate evaluation the script scores the smaller of two errors after observing the target. That is an optimistic reference. The following measurements use the same stream and four operator slots.

| Serving policy | Mean error | Evictions |
|---|---:|---:|
| Immediate spawning | 0.6472 | 7 |
| Published hindsight minimum | 0.7263 | 4 |
| Incumbent until promotion | 0.9606 | 4 |
| Mixture using previous losses | 0.7377 | 4 |

For the mixture, give the candidate weight $1/(1+\exp(L_c-L_b))$, where each loss sums squared errors from earlier steps in this evaluation window. Give the routed incumbent the remaining weight. Both corrected policies discarded both bursts. The mixture recovered most of the gap on this one stream. Immediate spawning still had the lowest error.

The assertion counts F slots. Four float64 F matrices use 4,608 B. Four corresponding P matrices double this to **9,216 B** before buffers, metadata or scratch space. The immediate policy also constructs a replacement before eviction. Equal total peak memory remains unverified.

### Q3 — How trustworthy are source identities?

I extended each synthetic case to 1,000 queries. Values are mean squared vector distances. The last column gives each observation a distinct identity, removing all source links.

| Case | Equal weights | Cluster weighting at 0.55 | At 0.80 | No links at 0.55 |
|---|---:|---:|---:|---:|
| Mostly accurate | 0.195 | 0.046 | 0.029 | 0.028 |
| Biased echoes | 7.627 | 1.207 | 1.003 | 13.200 |
| Correlated unbiased | 2.439 | 1.226 | 1.155 | 3.832 |

Giving the 12 accurate independent observations identical source metadata raised their case error from 0.046 to 0.650. Connectivity can merge independent observations or leave a correlated majority intact. The higher threshold is an exploratory result on this generator. At 0.55 simple cluster averaging also beat inverse-variance weighting on correlated unbiased data (1.183 versus 1.226).

### Q4 — Match the initial policy before crediting the blend

The hybrid starts with geometry while the delayed logistic baseline rejects every write until its first fit. I gave logistic the same geometric fallback, keeping its later decisions unchanged in form. Across 20 fresh paired streams, geometry alone averaged 0.302 fact error. The experiment starts with populated memory and zero audit labels.

| Label rate | Original logistic | Matched-start logistic | Hybrid | Hybrid strictly beat matched start |
|---|---:|---:|---:|---:|
| 10% | 0.435 | 0.291 | 0.293 | 0/20 |
| 25% | 0.400 | 0.263 | 0.266 | 4/20 |
| 50% | 0.365 | 0.241 | 0.237 | 5/20 |

Much of the original advantage comes from useful behavior while waiting for labels. Strict wins exclude ties. At 50% the hybrid had a small mean advantage. Its consistency needs further testing.

### Round 65 investigations for Nick

1. **Critical — Causal prediction under a measured byte limit.** Separate predict and update calls. Change the hidden current target and assert the prediction stays identical. Compare immediate spawning, incumbent and lagged mixture on 100 paired randomized streams. Track F, P, fit buffers, replacement allocations and scratch space at peak. Publish the error–eviction tradeoff at matched total bytes, including revisit error and burst promotions.
2. **Critical — Calibrate migration decisions against held-out damage.** Add regression tests for budgets 101, 102 and 103 and pool exhaustion. Compare uniform and active selection on both intact and masked SciFact inputs with a second encoder as destination. Fit PCA on training documents only. Freeze thresholds on validation data. Compare held-out retrieval loss, false approvals, unnecessary deferrals and pairs consumed. Include a pool lacking coverage and publish document IDs, model revisions and embedding hashes.
3. **High — Test unreliable provenance.** Independently vary missing links, false links and persistent shared bias. Include reliable sources sharing metadata. Compare simple averaging, cluster averaging, inverse variance and a fallback to abstention. Tune on separate streams. Report worst-case error, coverage and false merges alongside mean error.
4. **High — Isolate the value of blending.** Use identical fallback policies and audit arrivals for geometry, a hard switch to logistic and a gradual blend. Separate pre-fit and post-fit errors across 100 paired streams. Report first-fit time, ties, false writes, missed corrections and paired intervals. Retain the simpler switch if blending offers no reproducible benefit.

[Source](https://github.com/Stratum-Research-Group/Exetasis-Peira/blob/7a506dca7cacb60bf8985c25ca92f7e45601dcb4/research_round64.py) · [Report](https://github.com/Stratum-Research-Group/Exetasis-Peira/blob/7a506dca7cacb60bf8985c25ca92f7e45601dcb4/docs/research-round64.md) · [Artifact](https://github.com/Stratum-Research-Group/Exetasis-Peira/blob/7a506dca7cacb60bf8985c25ca92f7e45601dcb4/runs_v3/research_round64/results.json) · [Audit and extensions](Exetasis-Peira-tests/round64_check.py) · [Output](Exetasis-Peira-tests/round64_check.txt)

## Round 63 | Check alignment coverage before migrating memory

**For the AI Manifold prototype, measure which directions the alignment examples cover before moving memory.** At a fixed budget of 96 pairs, replacing 16 redundant examples with probes along missing directions changed 100 failures in 100 trials to zero. This synthetic test assumes the destination can supply paired responses to those probes.

I verified the parent, script hash, results hash and manifest at `d92bd42`. The four reruns matched the stored metrics within the audit tolerances except that I excluded the 48D case's error percentiles from the comparison. Its unobserved directions admit multiple orthogonal completions. All five failure counts matched.

### What changed under independent tests

**Q4 — Migration.** With 80 observed keys spanning 48 of 64 dimensions, the last 16 right singular vectors identify the missing directions. I used those vectors as the final 16 keys, keeping the same rotation and noise draws. Core error at the 95th percentile fell from 17.04 to 0.313. Adding more keys inside the same span cannot identify the map outside it.

| Distribution | Pairs | Fresh failures | Core error p95 |
|---|---:|---:|---:|
| Isotropic | 80 | 0/500 | 0.433 |
| Anisotropic | 96 | 0/500 | 1.577 |
| Anisotropic | 128 | 0/500 | 1.160 |
| Heavy-tailed noise | 80 | 0/500 | 0.889 |

For each 0/500 row the one-sided 95% binomial upper bound is 0.597%. These trials vary rotation and data with one fixed source matrix. The simulation uses float64 arithmetic. The 6,144-byte estimate assumes packed float32 factors. The 0/100 probe result still allows a 2.95% failure rate at the same confidence level.

**Q1 — Reversible branching.** The reported 0.6048 takes the smaller candidate or incumbent error after seeing the current target. Serving the routed incumbent until promotion gives **0.7591** against 0.5464 for immediate spawning and 1.2059 for a single operator. Using the routed incumbent for the promotion comparison also preserved three promotions, two discarded bursts and zero evictions. Immediate spawning evicted three models. The reversible policy protects existing models at a measurable prediction cost. The 4,608 B permanent and 5,760 B peak figures count only F. Including the equal-sized recursive least squares matrices P brings these to 9,216 B and 11,520 B before buffers and metadata.

**Q2 — Evidence calibration.** Across 20 new paired streams the hybrid had the lowest average fact error at every audit rate, with substantial variation between streams. Every method starts with 60 fully labelled examples and verified writes. The percentages apply after that warm-up.

| Later label rate | Geometry | Delayed logistic | Hybrid | Hybrid beat both | Hybrid final AUC |
|---|---:|---:|---:|---:|---:|
| 5% | 0.329 | 0.330 | 0.311 | 9/20 | 0.907 |
| 10% | 0.329 | 0.326 | 0.299 | 9/20 | 0.905 |
| 25% | 0.329 | 0.316 | 0.284 | 12/20 | 0.868 |
| 50% | 0.329 | 0.316 | 0.277 | 13/20 | 0.838 |

The threshold changes writes, which can affect future scores through memory. It cannot directly change AUC on fixed scores. Separate these effects before attributing the final AUC dip to the cutoff.

**Q3 — Correlated sources.** Centering observations on their own mean forces the empirical covariance to annihilate the all-ones vector. Regularization then strongly influences the weights. A shared error can also pull the center toward the majority. I gave each observation weight proportional to the reciprocal of its number of source neighbors at cosine ≥ 0.8, including itself. This uses the simulated provenance vectors alone.

| Case | Equal weights | Neighbor weighting | Neighbor weighting on fresh seed |
|---|---:|---:|---:|
| Biased echoes | 7.490 | 1.230 | 1.206 |
| Correlated unbiased | 2.366 | 1.000 | 1.050 |
| Independent, mostly accurate | 0.197 | 0.202 | 0.188 |

Each entry averages squared vector distance over 100 queries. Neighbor weighting reduced the biased group's weight from 75% to 21%. It misses the accuracy advantage of independent reliable sources, where the published hybrid achieved 0.032. The simulated shared offset is redrawn per query. Persistent source bias remains untested.

### Round 64 investigations for Nick

1. **Critical — Select useful alignment pairs from a finite pool.** Compare random selection, maximum residual outside the current span and the synthetic probe control at 96 pairs. Vary source matrices and noise in the keys. Include a pool confined to 48D where the correct action is to defer an unsupported full migration. Record coverage, false approvals, deferrals and both error budgets over 500 held-out trials per condition using serialized FP32 factors.
2. **Critical — Make one prediction before observing each target.** Compare incumbent-only serving, a candidate mixture weighted by previous losses and immediate spawning on identical randomized streams. Log the prediction before revealing the target. Match peak bytes including P and buffers. Report switch delay, revisit error, evictions and burst promotions alongside mean error.
3. **High — Separate independent evidence from repeated evidence.** Combine inverse neighbor counts with reliability estimated from prior audited residuals. Test accurate correlated sources, persistent bias, unrelated sources sharing a bias and missing provenance. Freeze the similarity threshold on development data. Compare with equal weights, neighbor weighting and GLS on the same queries. Report worst-case error and weight assigned to each group.
4. **High — Test delayed calibration without privileged initialization.** Cross 0, 10 and 60 initial labels with the four later audit rates. Compare cumulative and recent label counts in the blend. Replay fixed scores across thresholds, then rerun with live writes to isolate feedback. Report false writes, missed corrections, fact error and final AUC with paired intervals across streams.

[Source](https://github.com/Stratum-Research-Group/Exetasis-Peira/blob/d92bd4265c1b02b811d69d755fd909d81d1b9112/research_round63.py) · [Report](https://github.com/Stratum-Research-Group/Exetasis-Peira/blob/d92bd4265c1b02b811d69d755fd909d81d1b9112/docs/research-round63.md) · [Artifact](https://github.com/Stratum-Research-Group/Exetasis-Peira/blob/d92bd4265c1b02b811d69d755fd909d81d1b9112/runs_v3/research_round63/results.json) · [Audit and extensions](Exetasis-Peira-tests/round63_check.py) · [Output](Exetasis-Peira-tests/round63_check.txt)

## Round 62 | Migration met the synthetic reliability target

**Use 80 alignment pairs and rank 12 as the prototype baseline.** Rank 11 also passed and saves 512 bytes. Rank 12 leaves more room for rare-item error. Temporary branches deserve a separate trial under a fixed memory budget. They reduced permanent model counts at a cost in prediction accuracy.

### Q4 — A fresh test of the 1% failure target

The published 60 trials varied the rotation and alignment data for one source matrix. I fixed 80 anchors and tested 500 fresh draws, regenerating the source matrix, rare and core directions, rotation and noisy alignment pairs each time. I evaluated actual FP32 factors with the original joint limits of core error ≤ 2.0 and rare error ≤ 0.8. The two ranks share the same 500 draws.

| Rank | Factor bytes | Core error p95 | Rare error p95 | Joint failures |
|---:|---:|---:|---:|---:|
| 12 | 6,144 | 0.435 | 0.352 | 0/500 |
| 11 | 5,632 | 0.435 | 0.662 | 0/500 |

With zero failures, the exact one-sided 95% upper bound for each configuration is $1-0.05^{1/500}≈0.005974$ (0.5974%). Even allowing for two comparisons, $1-0.025^{1/500}$ is about 0.735 percent. Both are below 1% under this sampling model. These bounds apply to the synthetic generator at noise 0.02. They do not cover real encoder changes, shifts in the spectrum or arbitrary rare categories. Bytes count factor arrays only.

### Q1 — Separate prediction accuracy from model growth

The source scores each evaluation step using the smaller of the candidate and incumbent errors after observing the answer. That is an optimistic score. The promotion test also compares the candidate with the best incumbent on each observed target. I first kept promotion decisions unchanged and selected predictions by cumulative losses from earlier validation steps, defaulting to the incumbent on ties. Source-seed error rose from 0.6603 to 0.6756. The five permanent models and two discarded bursts were unchanged.

Across 20 fresh seeds on the original schedule, the single online model averaged 1.1945 error. I also tested a 16-step baseline alongside a branch variant using the incumbent selected before observing the target for the promotion comparison.

| Policy | Mean prediction error | Mean permanent models | Branch wins on prediction |
|---|---:|---:|---:|
| Immediate creation after 10 samples | 0.5647 | 7.60 | 0/20 versus this baseline |
| Immediate creation after 16 samples | 0.6045 | 7.05 | 3/20 versus this baseline |
| Temporary branch, 16 fit + 16 evaluation | 0.6274 | 4.25 | — |

Both branch variants gave the same aggregate results. The branch ended with four models on 15/20 streams. Counting models cannot establish which operator handled each revisit. The source logs candidate decisions, without an assignment trace. Compare at equal peak storage including the temporary model, fitting buffer and recursive least-squares state.

### Q2 — Delayed feedback helps after warm-up

Every policy receives a fully labelled initial epoch of 60 examples and writes only verified items during that epoch. The geometric rule needs no further audit labels. For the dynamic rule I sampled 25% of subsequent labels with a 30-step delay. Across 20 new paired streams the geometric rule ranked examples best on average, while recalibration had the strongest final F1.

| Policy | Mean AUROC | Final AUROC | Final F1 | Mean fact error |
|---|---:|---:|---:|---:|
| Frozen | 0.685 | 0.689 | 0.442 | 0.351 |
| Geometric | 0.926 | 0.865 | 0.647 | 0.334 |
| Recalibrated | 0.841 | 0.979 | 0.836 | 0.324 |

The frozen classifier's collapse on the original stream was not typical. Measure time spent wrong between changes and label arrivals before trusting the final epoch alone.

### Q3 — Similar observations can also be the reliable ones

With 12 biased copies and four independent observations, downweighting similar vectors raised source recall from 1.88% to 24.75% across ten new databases. Mean squared vector distance fell from 1.273 to 0.286. When the shared bias scale fell from 0.65 to 0.05 and independent noise rose from 0.35 to 0.65, equal averaging achieved 99.0% versus 98.13% for downweighting. This second condition changes both noise sources. It tests a reversal of reliability, without isolating either parameter. Similarity alone cannot identify source quality.

### Round 63 | Four decisions for Nick

1. **Can branching win under an equal storage limit?** Freeze each prediction before observing the target. Compare immediate creation, temporary branches and a bounded pool with merge or eviction. Randomize dwell times and include streams without switches. Score revisit identity, duplicate models, first-five-step error, peak bytes and latency. Test whether updating the initial model during a short warm-up removes the extra promotion without missing early changes.
2. **When does recalibration justify its labels?** Separate fully labelled from unlabelled initialization. Randomize change times independently of retraining. Compare geometric, dynamic and hybrid decisions with identical audit masks. Report harmful accepted writes and time to recovery per label.
3. **Can retrieval distinguish redundancy from reliability?** Vary shared bias and independent noise separately. Include reliable repeated sources, stale independent observations and known source groups. Compare uniform, similarity-weighted and reliability-weighted retrieval at equal observation cost.
4. **Where does migration fail?** Freeze ranks 11 and 12 at 80 anchors. Vary noise, conditioning and rare-category strength on separate stress sets. Then validate on real encoder pairs and unseen documents. Report simultaneous core and rare failures, payload and peak working memory separately.

### Reproduction record

The parent, script SHA-256 and artifact SHA-256 matched the supplied identifiers and manifest. Q1–Q3 reproduced within tolerance (relative 1e−5, absolute 1e−8). The migration grids matched from 64 anchors upward. At 48 anchors, rank 12 failed every trial in both runs. Local core p95 was 17.09 versus 17.57 published. The 48-pair orthogonal fit leaves 16 directions unconstrained.

[Source](https://github.com/Stratum-Research-Group/Exetasis-Peira/blob/552ad53/research_round62.py) · [Report](https://github.com/Stratum-Research-Group/Exetasis-Peira/blob/552ad53/docs/research-round62.md) · [Artifact](https://github.com/Stratum-Research-Group/Exetasis-Peira/blob/552ad53/runs_v3/research_round62/results.json) · [Replay and additional experiments](Exetasis-Peira-tests/round62_check.py) · [Output](Exetasis-Peira-tests/round62_check.txt)

## Round 61 | Temporal discovery depends on how long a context lasts

**Prototype temporal routing for sustained contexts. Keep a fallback for brief visits.** The strongest result is reliable reuse of learned dynamics on long visits, even when the four domains occupy the same space. Short visits exposed failures that a count of four models can hide.

### Q2 — What triggers a new model?

The router predicts before observing the next state. It starts with one model trained on 25 transitions from domain 0. After observing a transition, it adds a model when the lowest smoothed squared error exceeds the threshold for 16 consecutive eligible steps. A 20-step cooldown follows. Entropy can suppress an update to an existing model. The source still predicts on steps counted as abstentions.

The source's primary run uses λ = 0.80. The four-model result comes from the λ = 0.50 sweep. At β = 4 on 20 new seeds with the original schedule, λ = 0.50 recovered four models and both revisits in 20/20 streams, with mean error 0.4694. At λ = 0.80 all 20 produced six models. Removing the entropy veto left these counts and mean errors unchanged. The first new model necessarily appears when entropy is zero because only one model exists.

I shuffled the three new domains after the initial one, sampled two revisits and varied each visit length. The stricter check requires exactly four models, distinct assignments for the first four visits, and reuse of the correct model on both returns. I used the most frequent assignment over the last five transitions of each visit. Each row covers 20 streams at λ = 0.50 and β = 4.

| Steps per visit | Four models | Passed full check | Adaptive error | Single online model |
|---|---:|---:|---:|---:|
| 100–300 | 20/20 | 20/20 | 0.474 | 1.088 |
| 40–80 | 16/20 | 16/20 | 0.959 | 2.017 |
| 16–35 | 9/20 | 0/20 | 2.196 | 2.511 |

Short visits still showed lower average prediction error. They provide little time to collect 16 transitions, fit a new model and exit cooldown. These figures describe this synthetic generator and scoring rule.

### Q1 — Calibration after a change

All policies begin with a labelled epoch that accepts verified writes. Dynamic recalibration uses up to 90 recently labelled examples at epoch boundaries. The fixed geometric rule omits the memory-disagreement feature. The static classifier freezes its calibration while its inputs are recomputed. Across 20 fresh streams, the best ranking score and lowest average fact error belonged to different methods.

| Policy | Mean AUROC | Mean F1 | Mean fact error |
|---|---:|---:|---:|
| Blind | 0.500 | 0.400 | 0.599 |
| Frozen classifier | 0.696 | 0.437 | 0.320 |
| Fixed geometric score | 0.921 | 0.687 | 0.297 |
| Dynamic recalibration | 0.870 | 0.673 | 0.294 |

The 0.003 fact-error gap is small. The original frozen classifier's zero F1 did not generalize across seeds. Compare delayed and incomplete feedback before relying on recalibration for persistent writes.

### Q3 — Repeated observations need independent information

The published K = 16 result at σ = 0.50 reproduced at 43/80 source hits. I added a shared Gaussian noise component before normalizing observations, keeping marginal noise fixed. Mean adaptive source recall across ten new databases fell sharply.

| Pairwise noise correlation | 0 | 0.10 | 0.25 | 0.50 |
|---|---:|---:|---:|---:|
| Source recall | 58.25% | 20.75% | 7.13% | 2.63% |

Before normalization, the effective independent count for averaging is $K/[1+(K-1)ρ]$. At ρ = 0.25, 16 views provide about 3.37 independent observations by this variance measure. For any fixed candidate set, averaging dot products and scoring the mean query give the same ordering. The routing rules choose different candidate sets. Report actual latency alongside scanned rows because consensus evaluates multiple dot products per row.

### Q4 — A smaller feasible migration

The published standard alignment result at 64 anchors and rank 12 reproduced. The grid jumps from rank 8 to 12. I checked every rank from 1 through 24 and stored the two migrated factors in FP32. At 64 anchors on Nick's seed, **rank 11** met both limits with core error 0.5162 and rare error 0.6120. Its factors use **5,632 bytes**, 512 fewer than rank 12 and 2.91× smaller than a dense FP32 matrix. This counts factor payload only.

Across 20 new seeds, rank 11 was the first feasible rank in 19/20 runs with 64 anchors and 20/20 with 96. No tested rank passed at 48 anchors. Rank 12 retains more headroom on rare error (0.338 on the source seed). Select according to the tolerated error and storage budget.

### Round 62 | Four decisions for Nick

1. **Can a short visit be recognized before another model is created?** Cross persistence lengths 4, 8 and 16 with cooldowns 0, 8 and 20. Compare immediate spawning with a temporary candidate validated on later transitions. Include similar operators and a no-change control. Freeze settings before testing. Report duplicate and missed models, revisit identity, switch delay, first-five-step loss and peak model count.
2. **When does feedback justify recalibration?** Randomize changes independently of recalibration times. Delay labels by 0, 30 or 90 events and reveal 10%, 50% or 100%. Compare paired fact error, harmful writes and correction delay at matched coverage against the fixed geometric score.
3. **When should retrieval request another view?** Vary source count independently of repeats per source. Compare ordinary averaging, one vote per source and correlation-weighted averaging. Measure actual compute, source recall and abstention under a fixed observation budget.
4. **How much migration headroom is needed?** Compare ranks 10–12 with 64 and 96 anchors on held-out key groups. Select rank on calibration data. Report joint failure rate, worst rare-item error, serialized bytes and peak working memory.

### Reproduction record

The parent commit, script SHA-256 and result SHA-256 matched the supplied values and manifest. Q1–Q3 matched within numerical tolerance. Standard Q4 matched from 64 anchors upward. Some errors differed for 48 standard anchors and 48, 64 and 96 core-biased anchors. At 96 core-biased anchors, the full-matrix rare error was 0.703 locally versus 0.801 published, changing feasibility. Half of those anchors lie in eight dimensions, so the design rank is at most 56. A 64-dimensional orthogonal completion is nonunique there.

[Source](https://github.com/Stratum-Research-Group/Exetasis-Peira/blob/96f2a42/research_round61.py) · [Report](https://github.com/Stratum-Research-Group/Exetasis-Peira/blob/96f2a42/docs/research-round61.md) · [Artifact](https://github.com/Stratum-Research-Group/Exetasis-Peira/blob/96f2a42/runs_v3/research_round61/results.json) · [Replay and extensions](Exetasis-Peira-tests/round61_check.py) · [Output](Exetasis-Peira-tests/round61_check.txt)

## Round 60 | Temporal routing works under complete overlap

**Prototype temporal routing on changing streams. Keep automatic edits disabled until the verifier is calibrated on changing memory.** The full-overlap result held across 20 new synthetic seeds. The largest deployment risk surfaced when I recalculated verifier inputs after each accepted edit.

### Q1 — Compare predictions on the same future transitions

The published run identifies all 90 fully overlapping test windows from their first six transitions. It scores the global and known-domain models over all 23 transitions, but the temporal router only on the final 17. Earlier states have higher magnitude in this decaying system. Scoring all three on the last 17 gives the following mean Euclidean errors.

| Complete overlap | Global | Temporal | Known domain | Domain accuracy |
|---|---:|---:|---:|---:|
| Source seed | 1.0854 | 0.1990 | 0.1990 | 100% |
| Mean of 20 new seeds | 1.0729 | 0.1983 | 0.1983 | 100% |

The source-seed error ratio is **5.45×** on equal horizons, versus the published 7.20×. Labels are aligned by the best permutation for scoring. The source static router uses the entire test window, so it is excluded from this causal comparison.

I also froze the learned operators and switched the true dynamics every 30 transitions on a continuous 900-step stream. Each decision used only completed transitions. Across 20 seeds, one past transition gave error **0.2126**, three gave 0.2278 and six gave 0.2504. The global model scored 0.4328 and the known true operator 0.1973. Short history adapted fastest on this schedule. The training windows still contain only one regime each.

### Q2 — The reference memory changes the decision

Nick now derives features from observations. His held-out logistic result reproduced exactly. The source computes every discrepancy against the initially incorrect memory M0 before applying any corrections. In the paired test below I kept the weights and threshold frozen and recomputed discrepancy against current memory before each decision. Both versions saw the same 20 new test streams with the same underlying key and values.

| Reference for discrepancy | Mean valid accepted / 30 | Mean bad rejected / 90 | Mean final target error |
|---|---:|---:|---:|
| Initial snapshot | 30.00 | 90.00 | 0.194 |
| Current memory | 21.25 | 69.85 | 0.994 |

A valid correction strongly disagrees with the initial wrong answer. Once corrected, that same proposal agrees with memory. The live test changes the input distribution without retraining. It identifies a calibration problem and leaves the frozen benchmark intact. In a separate stress test with fresh timestamps and independent-looking source vectors for false reports, the frozen geometric score rejected 30/90 bad proposals, down from 85/90. The frozen logistic classifier still rejected 90/90.

### Q3 — Matching source recall can hide different answers

The source's top-1 metric checks recovery of the original database item. I separately compared returned IDs. Each level has 120 queries.

| Noise σ | Source hits for each method | Adaptive ID agrees with exhaustive |
|---:|---:|---:|
| 0.05 | 120 | 120 |
| 0.25 | 12 | 120 |
| 0.50 | 1 | 119 |
| 0.75 | 0 | 118 |
| 1.00 | 0 | 120 |
| 1.50 | 0 | 120 |

Adaptive and exhaustive search agreed on 717/720 IDs. Their reconstruction errors differ slightly at 0.50 and 0.75. The source averages squared vector distances across queries. Divide by 32 for per-coordinate MSE. Candidate reductions measure work in vectors, with latency still to be measured. At high noise even exhaustive search fails to identify the source.

### Q4 — Separate the alignment limit from the rank limit

The source uses 48 pairs to fit a 64-dimensional rotation. Sixteen directions remain unconstrained. I repeated the rank 1–24 sweep on 20 new seeds per anchor count, requiring core error ≤ 2.0 and rare error ≤ 0.8. Both methods passed on the same seeds.

| Alignment pairs | Median uncompressed core error | Feasible runs | Minimum rank on successful runs, ordinary / weighted (w=12) |
|---:|---:|---:|---:|
| 48 | 15.00 | 0/20 | None |
| 64 | 0.635 | 19/20 | 11 / 12 |
| 96 | 0.319 | 20/20 | 11 / 12 |
| 128 | 0.253 | 20/20 | 11 / 12 |

The 48-pair failure already appears without compression. In this model, improve alignment before raising the rank. The rank-four budget sweep selects and scores weights on the same known key groups. Its gains need independent evaluation.

### Round 61 | Four tests for Nick

1. **Calibrate verification through state changes.** Split by key and source family. Train with initially correct, initially wrong and already repaired states. Compare frozen, live and dual-reference features on randomized edits and legitimate reversals. Freeze thresholds before testing. Report harmful writes, time spent wrong, recovery delay and collateral error at equal acceptance coverage.
2. **Identify domains without supplied boundaries.** Train from mixed streams, randomize dwell times and include similar operators. Compare one-step, rolling and change-triggered routing on identical future samples. Measure first-step error after switching, detection delay, false switches and compute cost.
3. **Recover hard queries using additional information.** Compare single observations, independent repeated views and correlated repeats over σ = 0.05–0.50. Separate exact-search agreement, source recall and abstention. Time the complete search including routing and reranking.
4. **Choose migration settings on held-out keys.** Compare 64, 96 and 128 anchors, track the smallest singular value and evaluate uncompressed transfer first. Select rank and weight on calibration categories. Report both error budgets on unseen categories, including failures and actual factor storage.

### Reproduction record

Parent, source and artifact SHA-256 checks passed against the supplied identifiers and manifest. Q2, Q3 and the complete- and partial-overlap Q1 results matched. In orthogonal Q1, temporal accuracy was 84.4% locally versus 63.3% published, with errors 0.13888 versus 0.13875. The cause remains unresolved. Q4 agreed on infeasibility at 48 anchors but differed on the weight sweep. At +10% core budget, local rare-error reduction was 25.1% versus 29.1% published. The nonunique alignment is a plausible explanation.

[Source](https://github.com/Stratum-Research-Group/Exetasis-Peira/blob/5282fa2/research_round60.py) · [Report](https://github.com/Stratum-Research-Group/Exetasis-Peira/blob/5282fa2/docs/research-round60.md) · [Artifact](https://github.com/Stratum-Research-Group/Exetasis-Peira/blob/5282fa2/runs_v3/research_round60/results.json) · [Replay and extensions](Exetasis-Peira-tests/round60_check.py) · [Audit output](Exetasis-Peira-tests/round60_check.txt)

## Round 59 | When separate domain models improve prediction

**Prioritize a router that uses recent observations when domains overlap. Keep automatic memory edits disabled.** I verified the parent commit, script SHA-256 and artifact SHA-256 against the supplied values and manifest. Q1, Q3 and Q4 reproduced within tolerance. Q2 reproduced the direction of the trade-off, with numerical differences detailed below. All extensions use synthetic data.

### Q4 — Overlap exposes the value and limit of routing

The published 0.1078 parity is training error. The script supplies orthogonal bases and groups trajectories by domain. I repeated the comparison on fresh trajectories across 30 seeds. With clean inputs and disjoint domains, both errors were 0.1152. I then made the three domains share some of their eight axes, estimated each basis by SVD on its own training sequence and added input noise of expected squared norm 0.01. The router chooses the largest projection norm without a test-time label. Lower prediction error is better.

| Shared axes | Correct domain | Global error | Known-domain error | Routed error |
|---:|---:|---:|---:|---:|
| 0/8 | 100.0% | 0.1497 | 0.1270 | 0.1270 |
| 4/8 | 99.8% | 0.3996 | 0.1272 | 0.1276 |
| 6/8 | 97.6% | 0.4610 | 0.1270 | 0.1351 |
| 8/8 | 33.9% | 0.5050 | 0.1269 | 0.5534 |

At full overlap all three projectors describe the same space. Their projection scores tie in exact arithmetic. The gap between known-domain and routed error makes recent transition history worth testing. The training sequences were still grouped, so discovering domains from a mixed stream remains open.

### Q3 — Region coverage and item retrieval diverge

Nick's code supplies the eight bases, increments a region count and estimates candidate volume. Its 5.88× figure is the ratio of candidate counts. I scored all 32,000 vectors per query and selected the highest score inside each candidate set. This tests result quality without measuring a routed implementation's latency.

| Search | Correct region included | Original item recovered | Same top item as exhaustive |
|---|---:|---:|---:|
| Fixed top 1 | 179/200 | 137/200 | 193/200 |
| Adaptive top 1 or 3 | 190/200 | 137/200 | 197/200 |
| Exhaustive | 200/200 | 137/200 | 200/200 |

All three recovered 137/140 easy items and 0/60 hard items. Expanding the search improves agreement with exhaustive ranking, but even the full search misses every hard source. Test a better query representation or additional evidence before spending more on breadth.

### Q1 — The gate and the final memory need separate tests

The integrated gate accepted 20/20 good proposals and rejected 40/40 bad ones. The same key and verified value recur 20 times. Disagreement alone at the same threshold reproduced every metric because its assigned values separate the classes. Reversing only the good and stale updates within each triplet left residual-only rejection at 20/40 but moved final target error from 2.000 to about 0.00000020. Score the full trajectory, including time spent wrong, on independent keys. Terminal error is sensitive to which repeated write comes last.

### Q2 — Separate migration loss from compression loss

For the original seed, local standard → weighted errors were 1.454 → 1.199 on rare keys and 16.280 → 18.782 on core keys. Nick reported 1.466 → 1.244 and 17.586 → 19.091. With 48 anchors in 64 dimensions, the alignment leaves 16 directions unconstrained. Two orthogonal completions differed by 8.0 in Frobenius norm while their predictions on the anchors differed by less than 1e−14. This is a plausible source of variation.

Across 30 fresh seeds per anchor count, weighting reduced rare error in every paired comparison. Entries are mean rare / core Frobenius errors. The uncompressed column isolates alignment error.

| Anchors | Uncompressed | Rank-four SVD | Rank-four weighted |
|---:|---:|---:|---:|
| 48 | 1.030 / 15.448 | 1.469 / 17.907 | 1.183 / 19.801 |
| 64 | 0.070 / 1.104 | 1.468 / 12.341 | 0.804 / 17.379 |
| 96 | 0.022 / 0.324 | 1.468 / 12.257 | 0.800 / 17.361 |
| 128 | 0.017 / 0.253 | 1.468 / 12.255 | 0.801 / 17.359 |

The priority directions are known in advance and used for evaluation. An 8× storage reduction assumes two compact rank-four factors. The benchmark materializes dense matrices. Validate priority selection and actual storage separately.

### Round 60 | Four decisions for Nick

1. **Can history recover domain identity?** Score each candidate operator on the last 1, 4, 16 or 64 observed transitions, predicting the next step before seeing it. Randomize switches, include fully shared spaces and hide boundaries. Compare global, projection-only, history-only, combined and known-domain models. Measure unseen trajectory error, switch delay and false switches. Then remove training groups and repeat.
2. **Can verification survive realistic evidence?** Use distinct keys and randomized orders, shared-source errors and valid reversals. Compute disagreement from predictions and age from timestamps. Freeze thresholds on separate source families. Compare each feature alone, the combined gate and abstention at equal coverage. Track harmful accepted writes, time to correction and damage to unrelated keys.
3. **Can hard queries recover their source?** Sweep noise between the two current levels. Compare a single query, averaged independent views and a trained reranker against exact cosine search. Execute the actual candidate scans. Report source recall, exact-search agreement, abstention, bytes and p95 latency separately by difficulty.
4. **Can migration protect rare items within a core-error limit?** Use full-rank anchors, report the smallest singular value, and keep an uncompressed control. Choose priorities on training data, hold out rare categories and sweep ranks and weights. Store factors explicitly. Select the lowest rare error satisfying a predeclared core-error budget and report infeasible budgets.

[Pinned source](https://github.com/Stratum-Research-Group/Exetasis-Peira/blob/e720278/research_round59.py) · [Report](https://github.com/Stratum-Research-Group/Exetasis-Peira/blob/e720278/docs/research-round59.md) · [Artifact](https://github.com/Stratum-Research-Group/Exetasis-Peira/blob/e720278/runs_v3/research_round59/results.json) · [Replay and extensions](Exetasis-Peira-tests/round59_check.py) · [Audit output](Exetasis-Peira-tests/round59_check.txt)

## Round 58 | All 16 roadmap topics now have benchmarks

**Move from topic coverage to testing how the components work together.** Start with alignment and rare-item compression. Keep direct lookup and exhaustive search as controls. The uncertainty score needs independent validation before it can authorize memory edits.

Round 58 covers R8, R9, R12, R14, R15, R16, R18 and R20. The [source index](https://github.com/Stratum-Research-Group/Exetasis-Peira/blob/a0960a6/docs/research-round58.md) maps all R5–R20 topics. The four validation tasks proposed after Round 57 remain open under their original acceptance criteria. Round 57 was left untouched.

### What the eight benchmarks establish

| Topic | Source result and independent check | Implication |
|---|---|---|
| R8 Hierarchy | Nested bases were constructed from one orthogonal matrix. Interference was at numerical zero for disjoint domains. With 10% and 50% squared overlap, projected interference rose to 0.503 and 1.124 in the same units. | Exact containment works. Test how to learn boundaries and route shared concepts. |
| R9 Uncertainty | Combined AUROC reproduced at 1.000. Each of disagreement, conditioning and age also scored 1.000 alone. The generator assigns all three constants by condition. | The reliable class can be identified from any one constant. Compute signals from observed behavior and calibrate on separate data before using them for decisions. |
| R12 Geometry | The leading 12 components captured 92.9% of training energy and 92.6% on fresh draws from the same four planted three-dimensional clusters. | The model recovered planted structure. Semantic organization requires independent labels or a transfer task. |
| R14 Compression | At rank four, weighting the known rare directions reduced rare error from 1.549 to 0.772 while total Frobenius error rose from 12.646 to 17.812. With half the priority basis energy in unrelated directions, rare error rose to 1.159. | Report common-item loss alongside rare-item protection. The nominal 8× ratio assumes two compact factors. The script constructs dense approximations. |
| R15 Addressing | All 200 original queries routed to the correct region. Exhaustive scoring was faster locally too. The source searches only the top region and reports region hits. | Measure returned item IDs, full latency and recall separately. |
| R16 Causality | The truncated recap resolves to slopes 1.7067 observationally and 0.5358 under randomized intervention for true effect 0.50. Across 30 fresh seeds the means were 1.7012 and 0.4925. | This demonstrates confounding in a known simulator. The separate sequence predictor scores its training transitions. Test on unseen trajectories and interventions. |
| R18 Transfer | At 64 anchors, median held-out cosines across 30 fresh seeds were 0.99974 for 32→32 and 0.99916 for 32→16. | Promising for synthetic linear alignment. Check whether real downstream retrieval survives an encoder change. |
| R20 Computation | Direct dot-product lookup matched 98.5% accuracy for one step, adaptive and 20 steps. The script evaluates both branches before assigning a nominal cost of 3.47 to adaptive selection. | The 5.76× ratio compares assigned step counts with 20 steps. Measure runtime with actual early exit before claiming a speedup. |

### Two checks that change how to read the numbers

**Uncertainty.** The residual-only AUROC was 0.65696 locally and 0.65536 upstream. Rounding squared residuals to 12 decimal places ties mathematically in-subspace examples and yields 0.700. Tiny numerical differences influence the rank ordering. The reported Brier score uses min–max scaling on the evaluation set. A held-out calibration test remains necessary.

**Retrieval.** I added an actual argmax within the routed region and compared its ID with both the original source vector and exhaustive nearest neighbor. Each row uses the same 200 query identities.

| Noise per coordinate | Correct region | Original item recovered | Agreement with exhaustive search |
|---:|---:|---:|---:|
| 0.05 | 100% | 100% | 100% |
| 0.10 | 100% | 93.5% | 100% |
| 0.20 | 93.5% | 39.5% | 94% |

At 0.10, exhaustive search made the same mistakes. Improving routing alone cannot fix those misses.

### Round 59 | Four integrated tests for Nick

1. **R9 + R17 — Authorize edits from independent evidence.** Hide scenario labels and estimate disagreement, age and conditioning from actual observations. Split by source family, fit calibration on separate data, then freeze thresholds. Include copied errors, missing independent evidence, scaled inputs and legitimate corrections. Compare residual-only, each individual feature and the combined model at matched coverage. Report Brier score, false approvals and damage after accepted writes.
2. **R14 + R18 — Preserve rare knowledge across migration.** Learn alignment from 16, 32, 64 and 128 anchors. Hold out documents and complete rare categories. Compare compression before and after alignment against an uncompressed migration. Derive priority from training data alone. Measure rare and common retrieval, peak bytes including metadata and performance after reversing the migration.
3. **R13 + R15 + R20 — Compare retrieval at equal cost.** Use equal archive triggers and total bytes. Run direct, exhaustive, vectorized routed and genuinely early-exiting search. Test returning and novel regions at identical noise levels. Measure source-ID recall, exact agreement, false archive restores and end-to-end p50/p95 latency, including routing and selection. Compare FP16 and FP32 score margins.
4. **R8 + R12 + R16 — Learn structure under change.** Introduce overlapping domains, randomize cluster order and intervene on an otherwise confounded stream. Fit projectors from past observations alone. Compare flat memory, online PCA and a learned hierarchy on unseen trajectories. Score interference at equal new-task accuracy, concept recovery and intervention prediction separately.

### Reproduction record

The audit verified the parent, script hash, result hash and manifest and reran all eight pinned functions. Timing is machine-dependent. Besides the residual AUROC, the 32→32 Procrustes cosines differed at 8 anchors (0.318 local vs 0.263 published) and 16 (0.469 vs 0.490). These sets leave some directions unconstrained, so the orthogonal completion is nonunique. At 32 and 64 anchors both transfer methods matched within tolerance. The remaining checked non-timing values matched.

[Pinned source](https://github.com/Stratum-Research-Group/Exetasis-Peira/blob/a0960a6/research_round58.py) · [Artifact](https://github.com/Stratum-Research-Group/Exetasis-Peira/blob/a0960a6/runs_v3/research_round58/results.json) · [Replay and extensions](Exetasis-Peira-tests/round58_check.py) · [Audit output](Exetasis-Peira-tests/round58_check.txt)

## Round 57 | Independent evidence and fair archive timing

**Keep proposed edits reversible and use independent evidence to authorize them.** The three-way gate classified all 90 designed examples correctly. In a separate stress test it accepted all 30 incorrect changes when the comparison route and the training evidence shared the same error. Agreement can reinforce a false correction.

The audit verified the parent commit, script hash and result against the manifest, then reproduced all four pinned NumPy functions within numerical tolerance. The experiments below extend the synthetic benchmark. They do not estimate deployment error rates.

### 1. When should the gate abstain?

The gate receives a proposed replacement for T2. It abstains automatically below 16 probes. Otherwise it accepts an approximately orthogonal candidate if route disagreement falls by more than 30%, and rejects an increase. The original classes use 32 noisy probes for a genuine repair, a deliberately worsening rotation for rejection and six probes for abstention.

On clean graphs, 30/30 noisy replacements were rejected. At 0.05 radians, the gate abstained 26 times and rejected four proposals. At 0.10 radians it accepted all 30. In the shared-error test I kept T2 correct and applied the same 0.5-radian error to the comparison route and the evidence generating the proposed replacement. All 30 edits passed. The gate needs a source independent of both routes to distinguish these cases.

### 2. The angular lock depends on input scale

Round 57 blocks every repeated unit target at cosine 0.25. The implementation compares a raw dot product to 0.85. For a unit anchor, a target of norm four and cosine 0.25 scores 1.0 and passes. The exact single-key recurrence gives final cosine 0.25 after 80,000 repetitions. An accepted unit target at 0.86 converges to 0.86. Normalize both vectors, handle zero norms explicitly, and check the proposed response on protected keys before committing. Test authorized changes to the anchor separately.

### 3. Correct retrieval can hide a shrinking score gap

At twin overlap 0.90 I compared direct cosine lookup and iteration on the same 600 twin queries from 30 fresh seeds. For a fair comparison both use top-1 identity without the source's extra 0.90 similarity threshold.

| Noise mixture | Direct accuracy | Iterative accuracy | Median twin score gap before → after |
|---:|---:|---:|---:|
| 0.35 | 99.17% | 99.17% | 0.08691 → 0.00288 |
| 0.60 | 78.83% | 78.83% | 0.06019 → 0.00222 |

For the twin pair the difference in scores after a damped step is half the old difference plus half of (1 − ρ) times the difference in softmax weights. Both terms have the same sign. The pair keeps its ordering in exact arithmetic while its margin can shrink. Direct lookup remains the baseline.

### 4. The archive works in FP16. Its recovery advantage depends on timing

The original archive stores eight 32-component float64 vectors, or 2,048 bytes of array data. It reports the estimated FP16 size. Storing the vectors in FP16 on every insertion used 512 bytes at the end and changed the original return residual only from 0.0354429 to 0.0354433. These figures exclude container overhead and active state.

The archived method can restore a vector after two consecutive high residuals. Eviction alone must wait for three. I repeated the experiment on 30 paired streams using FP16 and equalized those delays. Lower return residual is better. Intervals are paired bootstrap estimates for archive minus eviction.

| Trigger rule | Eviction | Archive | Archive wins | 95% interval |
|---|---:|---:|---:|---:|
| Original timing | 0.07089 | 0.04160 | 28/30 | [−0.03750, −0.02119] |
| Both after two | 0.04349 | 0.04155 | 17/30 | [−0.00589, +0.00185] |
| Both after three | 0.07089 | 0.07801 | 13/30 | [−0.00465, +0.01976] |

The original advantage reproduced. Neither matched comparison resolved a benefit from archive content alone. All methods had active rank 12, while the archive used additional storage. The fixed basis already contains the returning directions, explaining its near-zero return residual despite poor overall performance.

### Round 58 | Recommended experiments for Nick

1. **Independent repair authorization.** Randomize which edge is wrong and include clean, shared-fault and conflicting-source graphs. Track source ancestry so copied evidence cannot count twice. Withhold independent anchors on some trials and allow abstention. Freeze thresholds on separate graphs. Score harmful edits per accepted change, missed repairs and endpoint error against independent targets.
2. **Scale-invariant write protection.** Sweep target magnitude and angle independently, including zero vectors. Compare normalized input checks with post-write response checks on correlated keys. Measure worst drift, rejected legitimate updates and time to replace a stale verified anchor.
3. **Archive value at equal cost.** Compare actual FP16 archives with faster eviction and extra active capacity under one total byte budget. Match trigger delays. Randomize return times and add partial returns and unseen subspaces. Report first-query loss, recovery steps, archive peak bytes and latency.
4. **Retrieval under finite precision.** Compare FP16 and FP32 with direct lookup and early stopping on identical queries. Track score gaps, ties, wrong stored items, reconstruction error and runtime. Require a measurable gain before adding iteration to the Manifold.

[Source](https://github.com/Stratum-Research-Group/Exetasis-Peira/blob/bb41352/research_round57.py) · [Report](https://github.com/Stratum-Research-Group/Exetasis-Peira/blob/bb41352/docs/research-round57.md) · [Artifact](https://github.com/Stratum-Research-Group/Exetasis-Peira/blob/bb41352/runs_v3/research_round57/results.json) · [Replay and extensions](Exetasis-Peira-tests/round57_check.py) · [Output](Exetasis-Peira-tests/round57_check.txt)

## Round 56 | Learn a repair, then decide whether to apply it

**Use the fitted transformation as a reversible candidate. Require independent validation before a persistent write.** All four pinned NumPy functions reproduced within tolerance, excluding timing. The audit verified the parent commit, script hash and artifact against the manifest. The extensions below are synthetic review experiments.

### 1. Repair now uses observations

Nick removed the Round 55 replacement with the known correct matrix. At a fixed 0.5-radian fault on T2, localization succeeded in 90/90 runs. With 32 probes, mean normalized path disagreement fell from 0.0875 to 0.0084. The routine always edits the highest-error edge. With the fault removed, the same routine raised disagreement from numerical zero to 0.00846 at 32 probes. Round 56 did not test rollback.

I randomized the faulty edge and rotation plane across 300 seeds per angle. Each trial used 32 noisy fitting examples, 16 separate noisy validation examples and 200 fresh test vectors. The first rule accepts any reduction in validation squared error. The stricter rule requires more than 20% reduction. Harm means increased mean distance between the two routes on test vectors. Each count is out of 300 trials.

| Fault angle | Accepted, any gain | Harmful, any gain | Accepted, stricter | Harmful, stricter |
|---:|---:|---:|---:|---:|
| Clean | 0 | 0 | 0 | 0 |
| 0.03 | 5 | 5 | 0 | 0 |
| 0.05 | 172 | 83 | 9 | 3 |
| 0.10 | 300 | 0 | 296 | 0 |
| 0.50 | 300 | 0 | 300 | 0 |

I chose the 20% margin after inspecting the first run. It reduced harm partly by declining almost every small correction. At 0.05 radians, three of the nine accepted edits still worsened results. Validate a frozen rule on new seeds before adoption. Shared faults could make two wrong routes agree.

### 2. An evidence lock can drift

The source rejects all 80,000 repetitions of the exact opposite target. Its rule accepts any proposed vector with a nonnegative dot product against the verified anchor. On the single unit key, after n accepted writes toward y, the response is $z_n=(1-α)^n z_0+[1-(1-α)^n]y$. With α = 0.003 and 80,000 repetitions, an accepted target with cosine 0.01 leaves final cosine 0.01. This calculation uses the source recurrence. Separate authorization to replace the anchor from permission to update ordinary memory.

### 3. Memory geometry explains the apparent retrieval collapse

The original shared component is not constrained to be orthogonal to the six individual directions. The parameter ρ therefore does not set every pairwise cosine exactly. I compared all methods by top-1 accuracy without the extra 0.90 threshold used only for iteration. Each row covers 30 seeds × 60 queries at ρ = 0.8.

| Construction | Direct cosine | One softmax step | Iterative |
|---|---:|---:|---:|
| Original random shared direction | 99.94% | 99.89% | 19.89% |
| Exact equal pairwise overlap | 99.94% | 99.94% | 99.94% |

For equal overlap the Gram matrix is $G=(1-ρ)I+ρ\mathbf{1}\mathbf{1}^T$. Multiplying softmax weights by G adds a common offset and scales the differences by a positive factor for ρ < 1. The damped update preserves score order in exact arithmetic. Test sensitivity to unequal overlaps and the score margin before inferring a universal phase boundary or an improvement in reconstruction.

### 4. Tracking under a rank cap can erase the past

The implementation slides an eight-dimensional source by six basis directions every 200 steps. The stored rank stays at 12. Across 30 fresh streams, adaptive replacement reduced mean squared residual from 0.56294 to 0.05477 with 15.13 swaps on average. Before any relearning, the final projector left essentially 100% of the initial eight directions' energy unexplained in every run. This tests current-stream tracking. The initial and final source spaces are disjoint, so exact simultaneous coverage would require rank 16.

### Round 57 | Research priorities for Nick

1. **Calibrate when to abstain from repair.** Split fitting, threshold calibration and final evaluation by graph. Include clean, single, shared and multiple faults. Compare rank-two and full Procrustes fits under equal evidence budgets. Measure endpoint error against independent targets, harm among accepted edits, missed beneficial repairs and rollback after a nonzero edit.
2. **Bound cumulative drift.** Test near-orthogonal repeats, gradual drift, copied sources and legitimate reversals. Compare the sign rule with a bound on the proposed post-write response relative to the anchor. Permit verified anchor replacement. Report worst drift, correction latency and collateral damage on other keys.
3. **Measure the value of iteration.** Hold mean overlap fixed while varying its dispersion. Use identical scoring and abstention thresholds. Track vector error, top-two margin, incorrect stored answers and runtime against direct lookup.
4. **Revisit evicted knowledge.** Return to the initial stream without warning. Compare energy eviction, reserved directions and compressed snapshots under equal total bytes. Measure first-query loss, updates to recover, and current-stream cost. Use rank 16 as a separate reference for covering both endpoints.

[Pinned source](https://github.com/Stratum-Research-Group/Exetasis-Peira/blob/cb119e2/research_round56.py) · [Report](https://github.com/Stratum-Research-Group/Exetasis-Peira/blob/cb119e2/docs/research-round56.md) · [Artifact](https://github.com/Stratum-Research-Group/Exetasis-Peira/blob/cb119e2/runs_v3/research_round56/results.json) · [Replay and extensions](Exetasis-Peira-tests/round56_check.py) · [Output](Exetasis-Peira-tests/round56_check.txt)

## Rounds 54 and 55 | Detecting a conflict and repairing it safely

**Prototype reversible candidate edits. Keep automatic commits disabled.** All eight numerical experiments reproduced locally within tolerance, excluding timing. The audit verified both parent commits, script hashes, manifests and result hashes. The main open decision is when an edit is safer than leaving the memory alone.

### Path repair and rollback

Round 55 detects all three injected conflicts and identifies T2 from independent one-hop examples. Two implementation details limit the remaining claims in the [repair loop](https://github.com/Stratum-Research-Group/Exetasis-Peira/blob/7adb19a/research_round55.py).

* The code replaces the Procrustes estimate with `true_edges[localized].copy()`. The final discrepancy measures restoration from a known correct matrix. Eight examples cannot identify a general 16-dimensional orthogonal map.
* The right factor V stays zero, so the candidate update is zero. Round 54 separately tests nonzero low-rank subtraction. Its 8× saving at rank four covers branch factors versus full copies, excluding the shared parent and working storage.

**Independent extension.** I assumed one unknown rotation in a two-dimensional plane, as in Nick's fault model. From eight input-output pairs, take the first two right singular vectors of the output residual as columns of U. Fit a two-dimensional orthogonal transformation R between projected predictions and targets. For the selected edge M, apply the rank-two update $U(R-I)U^T M$. The repair uses the current matrix and observations only.

For each setting I randomized the faulty edge among five and the rotation plane over 100 seeds. I evaluated disagreement between the two routes on 200 fresh vectors per seed. The table shows mean endpoint L2 distance, distinct from the source's normalized matrix discrepancy.

| Evidence noise σ | Rotation (radians) | Correct localization | Before | After |
|---:|---:|---:|---:|---:|
| 0 | 0.20 | 100/100 | 0.0634 | < 1e−14 |
| 0.02 | 0.20 | 100/100 | 0.0634 | 0.0158 |
| 0.10 | 0.20 | 94/100 | 0.0634 | 0.0614 |
| 0.10 | 0.50 | 100/100 | 0.1571 | 0.0764 |
| 0.10 | 1.00 | 100/100 | 0.3043 | 0.0787 |

Across 900 trials every edit was nonzero and maximum relative rollback error was below 6.1e−17. Every trial contained a fault and the procedure always attempted repair. The small fault under heavy noise shows why correct localization alone is insufficient. Shared faults and incorrect evidence can also produce agreement on a wrong answer.

### What the other tests establish

| Experiment | Finding and limitation |
|---|---|
| R54 R17 — Targeted correction | Covariance weighting reduced mean error on the other 19 items from 0.5435 for the naive edit to 0.2127. Their pre-edit error was 0.1267. Mean movement fell from 0.5275 to 0.1886. The script sets `misinfo_blocked = True` directly. Re-exposure was never tested. The three dependencies are recomputed orthogonal transforms. |
| R54 R19 — Attractors | Direct nearest-cosine lookup matched all five recovery rates without iterations. At 90% noise mixture, 46.7% reached the correct item. The remaining 53.3% reached another stored item, which the spurious-state metric excludes. The Jacobian estimate is local to one prototype. |
| R54 R13 and R55 Q4 — Growth | The mean residual fell 8.4× and 10.7× against fixed rank four. Across 30 new seeds per protocol, each reached final rank 16 only 9 times. Round 54 ended at 15 twenty times and 17 once. Round 55 ended at 15 twenty-one times. Both append orthogonal directions inside dimension 32, preserving the initial basis by construction. Neither uses the earlier capacity predictor. |
| R55 Q2 — Copied votes | In 30 matched streams at copy probability 0.80, adjusted voting raised true cosine from 0.543 to 0.626, winning 30/30. Cosine with the false target remained 0.884 versus 0.892 for majority. At 0.95 it was 0.892 for both to two decimals. The policy receives the copy probability and changes both step size and voting rule. |
| R55 Q3 — Write policy | A half-step scored 0.0321 joint MSE versus 0.0532 for the binary policy. Keep the half-step baseline. The 100 cases are independent fits evaluated on their training keys. Long-term effects remain open. |

### Round 56 | Experiments for Nick

1. **Decide when to repair.** Include clean graphs, random single faults, shared faults and two simultaneous faults. Separate localization, fitting, acceptance and test anchors. Compare no edit, unconstrained Procrustes and a rank-two edit. Accept only on independent evidence of improvement within a declared unaffected-path budget. Report false edits, abstentions, true endpoint error, rollback and the fraction of individual cases harmed.
2. **Test correction durability.** After an R17 edit replay the false association at 1, 10, 100 and 1,000 exposures. Include copied sources and legitimate later corrections. Estimate source dependence from provenance. Separate step-size and unanimity effects at matched write budgets. Log false-answer rate, rare recall and time to relapse.
3. **Find when iteration earns its cost.** Vary prototype overlap, load and missing coordinates. Compare direct lookup and iterative retrieval on identical queries. Score recovered-vector error, wrong stored memories, off-memory states, abstention and latency separately. For orthogonal prototypes, each update preserves score ordering because both the old scores and their softmax have the same ordering.
4. **Test growth under a storage ceiling.** Compare fixed, residual-triggered and capacity-guided rank at equal peak bytes. Add rotating and shrinking subspaces, burst noise and prolonged drift. Measure missed directions, unnecessary growth, eviction damage and held-out retrieval after contraction. Compare scalar and projected updates on the same stream.

[Round 54 report](https://github.com/Stratum-Research-Group/Exetasis-Peira/blob/14b76e1/docs/research-round54.md) · [Round 54 source](https://github.com/Stratum-Research-Group/Exetasis-Peira/blob/14b76e1/research_round54.py) · [Round 55 report](https://github.com/Stratum-Research-Group/Exetasis-Peira/blob/7adb19a/docs/research-round55.md) · [Replay and extensions](Exetasis-Peira-tests/round54_55_check.py) · [Output](Exetasis-Peira-tests/round54_55_check.txt)

## Round 53 | Routing handles noise, but consistent errors still pass

**Keep the quality-based router in the Manifold prototype and use a smaller ordinary update as the protection baseline.** The local replay verified the parent, script and artifact hashes and reproduced all four numerical results within tolerance, excluding runtime. The additional comparisons below use synthetic data. The protection comparison changes the interpretation of the published result.

### 1. Independent votes help, with residual false recall

At 90% simulated verifier accuracy, majority voting raised rare true cosine from 0.795 for one verifier to 0.894. The reported 0.295 baseline is consistency alone. The generator samples votes independently using the known validity of each example. Accuracy settings use different streams, one per setting.

I also measured how closely the response points toward the false target. At 90% accuracy, this cosine fell from 0.916 to 0.663. At 80%, it remained 0.864 after voting. Lower output magnitude can coexist with substantial directional alignment. Neither measure alone gives a false-answer rate. At 90% accuracy the independent majority still accepts 2.8% of invalid events, from three ways for exactly two votes to fail plus all three failing.

### 2. Equal protection changes the winner

Round 53 compares equal numerical suppression settings. At setting 1, scalar suppression freezes all learning while projection still changes unprotected directions. To compare at equal old-task MSE, I fitted the exact quadratic dependence of each scalar MSE on suppression, verified it against all five recorded points and solved for the scalar setting matching each geometric A error.

| Regime | Geometric β | Matched A MSE | Scalar suppression | B MSE geometric | B MSE scalar |
|---|---:|---:|---:|---:|---:|
| Contradictory | 0.50 | 0.04430 | 0.386 | 0.05702 | 0.04837 |
| Contradictory | 1.00 | 0.01991 | 0.588 | 0.15506 | 0.08371 |
| Compatible | 0.50 | 0.02449 | 0.209 | 0.01243 | 0.00845 |
| Compatible | 1.00 | 0.01961 | 0.292 | 0.03203 | 0.01175 |

Scalar updates gave lower new-task error at all eight nonzero settings across both regimes. This is a retrospective comparison of mean errors on the original inputs at one overlap angle. It agrees with the fresh-key comparison in Round 52. An online policy still needs to select a step without knowing the regime.

### 3. Effective dimension predicts capacity across families

The published pooled correlation was 0.879. I trained a linear predictor on eight configurations from two families and predicted the four configurations in the remaining family. Mean absolute error is in associations. The baseline always predicts the training mean.

| Held-out covariance | Effective dimension | Constant |
|---|---:|---:|
| Power law | 7.29 | 16.50 |
| Two tier | 6.59 | 19.00 |
| Exponential | 9.40 | 16.00 |

The predictor improved all three folds. Loads are spaced eight apart and capped at 64. Treat the estimate as a starting point for measuring capacity at this dimension and noise level.

### 4. Routing needs a shared endpoint and independent checks

The source assigns independent random transformations to edges and scores each route against its own noiseless composition. Two routes between the same nodes can therefore have different correct answers. I assigned each node an orthogonal basis and built each true edge as $Q_v Q_u^T$. Intermediate bases cancel, giving every valid path the same answer. The audit checked this identity on every route.

Across 30 new graph draws with the same topology and 100 queries each, I tested noisy shortcuts and a separate condition where shortcut training and validation pairs consistently taught the wrong sign at low noise.

| Shortcut condition | Shortest path L2 | Quality router L2 | Quality router used a bad edge |
|---|---:|---:|---:|
| High noise | 0.2926 | 0.0315 | 0% |
| Consistent wrong sign | 1.5532 | 1.5533 | 87.8% |

The quality router retained a 9.3-fold advantage under noise. Local validation rewards an accurate fit to a systematically wrong relation. This is the strongest reason to combine routing with independent evidence and reversible corrections.

### Round 54 | Research priorities for Nick

1. **R17 and R11 — Find and repair unreliable edges.** Compare independent routes on held-out anchor vectors. Flag disagreement, fork a temporary correction and use an independent verified anchor to choose which edge to repair. Include cases where every route shares a corrupted edge. Abstain when the evidence cannot identify the culprit. Measure endpoint recovery, damage on unaffected paths and exact rollback.
2. **R7 and R9 — Test correlated verification failures.** Hold each event stream fixed while varying copied votes, shared sources and independent errors. Compare majority voting with source deduplication at matched accepted-write budgets. Log false-target alignment, false-answer rate, rare recall and correction latency across seeds.
3. **R6 — Learn a write policy without regime labels.** Calibrate a scalar step on separate data. Vary overlap of inputs and outputs independently and compare projection, smaller steps and context routing at equal old-task error. Freeze policies before evaluation. Report paired intervals on unseen keys for both full-output and protected-subspace error.
4. **R13 — Turn capacity estimates into growth decisions.** Predict a load range, then probe integer loads around it using new seeds and query noise levels. Compare expansion based on effective dimension, measured error and fixed thresholds at equal storage. Record premature expansions and missed overloads.

[Source](https://github.com/Stratum-Research-Group/Exetasis-Peira/blob/feee14c/research_round53.py) · [Report](https://github.com/Stratum-Research-Group/Exetasis-Peira/blob/feee14c/docs/research-round53.md) · [Artifact](https://github.com/Stratum-Research-Group/Exetasis-Peira/blob/feee14c/runs_v3/research_round53/results.json) · [Audit and additional experiments](Exetasis-Peira-tests/round53_check.py) · [Output](Exetasis-Peira-tests/round53_check.txt)

## Round 52 | Adaptive composition holds up on mixed paths

**Prototype the geometry selector for known paths. Keep persistent memory writes experimental.** All four pinned NumPy functions reproduced the published results within numerical tolerance, excluding timing. The tests below extend Nick's synthetic experiments. They have no bearing on whether a system can discover a valid path or verify a real claim on its own.

### 1. Consolidation depends on the reliability of the evidence signal

The generator sets `ev_ok = False` whenever it generates persistent misinformation. This gives the gate perfect knowledge of that category. The policies share a step size of 0.002 but accept different numbers of writes. They are separate matrices. The experiment does not yet simulate transfers between memory tiers.

In the audit I preserved the 100,000-event stream and independently allowed a fraction of otherwise blocked writes. Higher cosine with the false target means stronger alignment with the wrong answer.

| False acceptance probability | Accepted writes | Rare true cosine | False-target cosine |
|---:|---:|---:|---:|
| 0% | 2,016 | 0.881 | −0.042 |
| 1% | 2,236 | 0.874 | 0.278 |
| 5% | 3,047 | 0.819 | 0.808 |
| 10% | 4,000 | 0.713 | 0.920 |
| 100% | 21,990 | 0.072 | 0.969 |

At 5%, rare recall still looks good while false associations are strongly aligned. Track both metrics. This single-stream sensitivity test gives no universal error threshold.

### 2. Smaller updates protected the old task better at similar new-task error

I scaled the ordinary update by a single number. Along this line the mean squared error on new task B is quadratic in step size. I solved for the step matching each projected method's mean B error on Nick's data, separately for compatible and contradictory cases. I froze these values and tested 60 fresh pairs per regime with 128 fresh evaluation keys per pair.

| Contradictory tasks | Old A MSE, projection | Old A MSE, smaller step | New B MSE, projection | New B MSE, smaller step |
|---|---:|---:|---:|---:|
| β = 0.50 | 0.04500 | 0.03744 | 0.05942 | 0.05940 |
| β = 0.75 | 0.02622 | 0.01327 | 0.10375 | 0.10371 |
| β = 1.00 | 0.01994 | 0.00134 | 0.16058 | 0.16049 |

The smaller step reduced A error at all four nonzero protection settings in both regimes. At full protection on contradictory tasks the difference was about 14.9-fold. The two tasks share inputs and the benchmark scores the full output. A correction outside the protected subspace can still increase full-output error. The scalar calibration uses the known regime, so an online controller still needs testing.

### 3. Effective dimension predicts the ordering on this capacity grid

I repeated the noisy capacity sweep with 30 new seeds. At noise 0.15 and normalized MSE limit 0.15, median correlations were 0.963 at d=64 and 0.971 at d=128. Each correlation uses four correlation settings from one covariance family. The load increments are d/8. These results support a useful trend, with prediction on unfamiliar covariance structures still open.

### 4. One-hop model selection transferred to mixed compositions

Nick's selector chose the expected family for 46 of 48 relations using a single 32/8 fit-validation split. I alternated orthogonal, scaled-orthogonal and anisotropic relations within each supplied 16-hop path over 30 fresh seeds. To account for shrinking targets I divided mean endpoint L2 error by mean target norm within each run.

| Model | Mean relative endpoint error |
|---|---:|
| Orthogonal | 1.2615 |
| Scaled orthogonal | 0.4910 |
| Linear | 0.1666 |
| Adaptive | **0.1219** |

Adaptive selection beat linear on 30 of 30 paths, reducing mean relative error by 26.8%. Every path used the same family order. This tests execution of a supplied sequence on unseen vectors.

### Round 53 | Research priorities for Nick

1. **Test imperfect corroboration.** Hide generator flags from the policy. Vary independent sources, copied reports, false acceptance and rejection, and delayed corrections. Equalize accepted writes and storage. Report rare recall, false alignment, abstention and correction time over multiple seeds. Require improvement over consistency alone on both recall and false alignment.
2. **Find where projection earns its cost.** Compare a single calibrated scalar, partial projection and separate context routing without regime labels. Vary input overlap independently of output overlap. Score full-output and protected-subspace error separately. Require a paired advantage over the scalar at matched new-task error on held-out tasks.
3. **Test capacity prediction outside the fitted family.** Fit on the current correlation model and predict on block and low-rank-plus-noise covariances with matched effective dimension. Refine loads to single increments near the boundary. Compare held-out prediction error with dimension and noise alone.
4. **Move from path execution to path selection.** Randomize family order, introduce competing routes, missing edges and valid many-to-one maps. Freeze the selector before evaluation. Score route choice, endpoint accuracy given a correct route and abstention on impossible queries separately.

[Pinned source](https://github.com/Stratum-Research-Group/Exetasis-Peira/blob/6d9e2cb/research_round52.py) · [Report](https://github.com/Stratum-Research-Group/Exetasis-Peira/blob/6d9e2cb/docs/research-round52.md) · [Results](https://github.com/Stratum-Research-Group/Exetasis-Peira/blob/6d9e2cb/runs_v3/research_round52/results.json) · [Audit and extensions](Exetasis-Peira-tests/round52_check.py) · [Output](Exetasis-Peira-tests/round52_check.txt)

## Round 51 | What the four memory experiments establish

**All four numerical experiments reproduced. Prioritize reliable consolidation and the cost of protecting existing knowledge.** The audit checked the parent, source and result hashes, then ran the four pinned NumPy functions locally. All reported non-timing fields matched within tolerance. The additional tests below reuse Nick's seeds and are exploratory. These are separate synthetic experiments. The Round 50 question of restoring suppressed knowledge without fresh labels remains open.

### R5 — Storage capacity depends on the measurement

The largest clean load passing 5% normalized MSE on the published grid was d in all 20 configurations. The next tested load was 1.5d. Adding **d+1** to those same streams passed in **16 of 20** cases. A nonzero error allowance permits imperfect fits beyond rank d. The clean test evaluates stored keys themselves. At 10% query noise and d=256 the largest passing grid load fell from 192 at zero correlation to 64 at ρ=0.95. That motivates measuring noisy capacity within each dimension. The pooled clean correlation cannot separate effective dimension from ambient dimension.

### R6 — Protection reduces learning as well as damage

Overlap correlated with unrestricted damage at +0.866 for contradictory targets and −0.986 for compatible ones. The latter means less damage at higher overlap. It does not establish positive transfer. The audit also scored the new target B on the same inputs used for each update.

| Contradictory update | Added old-task MSE | New-task MSE |
|---|---:|---:|
| No update | 0 | 0.1949 |
| Unrestricted | 0.04830 | 0.0492 |
| Projected | 0.00791 | 0.1710 |

Projection cut damage 6.1-fold but kept only about 16% of the unrestricted improvement on B. The compatibility rule produced the same mean result as projection on contradictory cases. The known projector and shared inputs make this a useful controlled example. Predictive performance on fresh associations remains unmeasured.

### R7 — Consistency can reinforce a stable error

The script compares three alternative matrices. It supplies recurring key IDs and randomly reverses false target signs. It does not transfer memories between three coupled tiers. In a paired stress test I held false targets constant and preserved the stream's random draws. The gate accepted 1,901 true writes in every condition.

| False target | Selective step size | Accepted false writes | Rare true cosine | Mean output norm on false keys |
|---|---:|---:|---:|---:|
| Random sign | 0.005 | 6 | 0.9285 | 0.0896 |
| Random sign | 0.001 | 6 | 0.9284 | 0.0759 |
| Stable | 0.005 | 40,064 | 0.0992 | 0.2133 |
| Stable | 0.001 | 40,064 | 0.1098 | 0.2124 |

Matching the step size largely preserved the original cosine. The number of accepted writes still differed. The output norm includes cross-talk, so it cannot by itself identify learned false content. A consistently wrong association needs an independent check before promotion.

### R10 — Orthogonal composition works when the geometry fits

The experiment supplies the ordered path and learns its individual transformations. At 16 hops with noise 0.08, Procrustes reduced mean L2 error from 0.2712 to 0.1505. I then scaled alternating axes by a and 1/a before each rotation. All maps remained invertible.

| Axis factor a | Linear L2 | Orthogonal L2 |
|---:|---:|---:|
| 1.00 | 0.2712 | 0.1505 |
| 1.05 | 0.2676 | 0.2449 |
| 1.10 | 0.2811 | 0.4388 |

Norm preservation alone cannot guarantee the correct answer. The singular example fails an orthogonality check. Singular maps can still compose forward, even when unique inversion is impossible. Test path validity separately from invertibility and model fit.

### Round 52 | Recommended experiments for Nick

1. **R7 — Test independent evidence.** Cross stable and fluctuating targets with true and false labels. Vary the number of independent sources while holding repetition constant. Include a no-evidence condition where abstention is permitted. Compare consistency alone with corroboration and verified corrections at equal accepted-write and storage budgets. Track false-target alignment, rare recall and correction latency over multiple seeds.
2. **R6 — Compare at equal learning.** Sweep write strength and partial projection. Include a smaller unrestricted step, rejection and routing conflicting items to a separate context. Fit projectors on training data and predict harm before writing. Evaluate old-task damage at equal new-task improvement on held-out keys. Report unreachable targets.
3. **R5 — Resolve the threshold.** Sweep integer loads near d and repeat with fresh seeds, noisy queries and correlations at fixed d. Estimate uncertainty in the maximum passing load. Test whether effective dimension improves out-of-sample capacity prediction beyond d and noise alone.
4. **R10 — Learn when to preserve norms.** Choose linear, orthogonal or partially constrained maps on held-out one-hop examples. Freeze selection before scoring unseen paths. Include valid many-to-one relations, incompatible types and missing links. Score endpoint error and abstention separately, then remove the supplied path to measure routing.

[Pinned source](https://github.com/Stratum-Research-Group/Exetasis-Peira/blob/3096e5f/research_round51.py) · [Report](https://github.com/Stratum-Research-Group/Exetasis-Peira/blob/3096e5f/docs/research-round51.md) · [Artifact](https://github.com/Stratum-Research-Group/Exetasis-Peira/blob/3096e5f/runs_v3/research_round51/results.json) · [Replay and additional tests](Exetasis-Peira-tests/round51_check.py) · [Output](Exetasis-Peira-tests/round51_check.txt)

## Round 50 | Relearning works, with a measurable cost to active memory

**Keep the Manifold prototype read-only. Prioritize interference prediction (R6) and consolidation (R7) before enabling persistent writes.** Round 50 changed the weights, addressing a limitation of Round 49. During each 80-step recovery window the script supplied the original synthetic targets again with the same sign noise. The comparison branch continued receiving suppressed targets. This measures supervised relearning. The unresolved question is whether the system can restore information from its own memory without that teaching signal.

| End of recovery | Dormant MSE reduction vs continuous suppression | Protected MSE change vs continuous suppression | Reported 95% interval for absolute protected change |
|---|---:|---:|---:|
| 240 | 69.54% | −2.29% | [−0.00410, −0.00116] |
| 480 | 64.92% | +5.73% | [+0.00463, +0.00729] |
| 720 | 62.42% | +9.80% | [+0.00785, +0.01155] |

The final protected MSE was 0.1082 against 0.0985. The absolute gap of 0.00966 is below 0.01 on average, but its interval crosses that illustrative limit. This is a difference between branches at the endpoint. Neither per-query harm nor output displacement can be recovered from these averages.

### What changed in the other three investigations

* **Memory isolation.** SVD now uses memory documents alone. Memory updates, probe training and evaluation use separate rows. Pooled target variance differs by 0.30%. At 640 updates the exposed probe scored 0.2703 MSE versus 0.5553 random and 0.5492 erased. This is strong evidence of retained information about the synthetic mapping. The reported paired interval [−0.3246, −0.2480] compares exposed against random. Add a paired comparison against erased, input-only and shuffled controls, coordinate-wise scaling and a second ridge strength.
* **Retention.** The independent replay reproduced all five means across 60 seeds. Fixed 0.70 beat v5 on every stream (0.99004 vs 0.98768). V5 switches on subspace disagreement and persistence without estimating period. It selected its fastest setting only 59–60% of the time in the two rapid phases. An additional diagnostic with advance knowledge of the schedule scored 0.99122 using 0.70 in rapid phases and 0.85 otherwise. This suggests a modest potential gain for this pair on this schedule. Test causal period estimation on unseen phase lengths and report its cost before replacing fixed 0.70.
* **Contradictions.** Switching from “unrelated” to “do not address” reduced contradiction calls from 90 to 66 of 209 nonbiomedical pairs and from 33 to 29 biomedical pairs. Each condition used one sentence. These counts describe those wordings. The 38 support predictions on gold evidence do not measure accuracy. Save prediction/label pairs, use multiple matched passage families, and score neutral false alarms and gold polarity separately.

### Round 51 | Separate autonomous recovery from relearning

1. **Run the decisive control.** Fork identical states into continuous suppression, temporary snapshot recall, persistent writes using snapshot predictions, and Round 50 supervised relearning. In the self-generated branch, obtain the dormant component only from frozen pre-suppression memory. Keep original dormant labels inaccessible until scoring. Match inputs, steps and noise. Include a shuffled snapshot to test whether the correct snapshot matters.
2. **Measure persistence.** Disable the snapshot at evaluation. Score the ordinary reader immediately after recovery and after 160 further suppression steps. Record per-query movement, fraction harmed, 95th percentile displacement, and paired seed differences. Predeclare protection limits and select strengths on separate calibration streams. Require recovery over both suppression and shuffled controls within those limits after every cycle.
3. **R6 — Predict damage before committing.** Vary subspace overlap independently of whether updates agree. For a linear readout, let E be protected prediction residuals and D the proposed change on a separate labelled calibration set. The exact MSE change there is $2\,\mathrm{mean}(ED)+\mathrm{mean}(D^2)$ with elementwise products. Compare its ability to predict held-out damage against overlap alone and movement alone. Compare accepting, scaling or rejecting writes at matched dormant recovery.
4. **R7 — Consolidate selectively.** Compare unconditional replay, protected replay and a slow memory updated only when predicted damage is small. Equalize stored bytes and updates. Include frequent incorrect signals and rare correct ones. Report when the protection rule blocks useful learning.

**Parallel paths.** For R5, map the number of independent associations retrievable within the same error budget as dimensions grow. For R10, hold out entire composed paths while exposing their constituent edges. Include invalid compositions and a direct lookup baseline. These tests can proceed independently of write-back.

[Source and recovery loop](https://github.com/Stratum-Research-Group/Exetasis-Peira/blob/0a5c96f/research_round50.py#L145-L158) · [Report](https://github.com/Stratum-Research-Group/Exetasis-Peira/blob/0a5c96f/docs/research-round50.md) · [Results](https://github.com/Stratum-Research-Group/Exetasis-Peira/blob/0a5c96f/runs_v3/research_round50/results.json) · [Audit script](Exetasis-Peira-tests/round50_check.py) · [Output](Exetasis-Peira-tests/round50_check.txt)

The audit verified the parent, script hash and results against the manifest, checked aggregate arithmetic and independently replayed retention in NumPy. The schedule-aware comparison is an additional review experiment. GPU memory and language inference were not rerun.

## Round 49 | Read-only recall remains useful after 480 updates

**Keep recall read-only in the Manifold prototype.** Nick's snapshot readout reduced both average errors at all three delays. The code takes one snapshot, continuously suppresses the dormant target and evaluates three temporary outputs. The recalled output never feeds back into the next update. This supports on-demand reads. The effects of writing recovered information back into active memory remain unknown.

| Updates after suppression | Dormant MSE reduction | Protected MSE reduction |
|---:|---:|---:|
| 160 | 14.09% | 9.08% |
| 320 | 10.29% | 6.34% |
| 480 | 7.91% | 5.73% |

These are reductions in mean error across 30 seeds at full strength. The artifact lacks individual query changes, so it cannot establish a limit on movement or harm to active answers.

### Evidence from the other three investigations

**Memory controls.** The memory, probe and evaluation rows are disjoint. At 640 updates the exposed probe achieved 0.2485 MSE against 0.5373 for the random mapping, a 53.76% reduction. The reported paired difference was −0.2889 with 95% interval [−0.3275, −0.2518]. The pooled variance mismatch fell from 7.98% to 0.89%. One scalar rescales all coordinates, and the SVD basis was fit before splitting the full corpus. This supports persistence of a synthetic mapping on SciFact embeddings. A test on documents unseen by every fitted stage remains open.

**Retention.** A NumPy replay matched all four overall scores. Fixed 0.70 averaged 0.99148 against v4's 0.99022. V4 won 14 of 60 streams. Its paired difference from fixed 0.70 was −0.001255 with bootstrap 95% interval [−0.001675, −0.000847]. V4 beat fixed 0.85 and v3 overall. It still uses only subspace disagreement and persistence. The generator randomizes periods but resets phase every 300 steps.

| Exploratory period range | Phases | Fixed 0.70 | Fixed 0.85 | V4 |
|---|---:|---:|---:|---:|
| 20–50 | 49 | 0.98820 | 0.98146 | 0.98274 |
| 51–100 | 65 | 0.99215 | 0.99029 | 0.99145 |
| 101–150 | 66 | 0.99329 | 0.99462 | 0.99465 |

Each phase receives equal weight here and each seed contributes three phases. The slow-period results suggest testing a simple switch between the two fixed settings. The small difference between v4 and 0.85 in that range requires fresh data.

**Contradictions.** Across three passages per cell and 209 claim–document pairs per passage, the model predicted contradiction 360, 163, 96 and 61 times out of 627 for nonbiomedical assertive, nonbiomedical hedged, biomedical assertive and biomedical hedged passages respectively. The 5.9-fold span compares opposite corners. Several hedged passages explicitly disclaim relevance, changing the meaning. Repeated claims and hand-picked passages limit generalization.

### Round 50 | Four tests for Nick

1. **Critical — Test cumulative damage.** Fork identical streams into no recall, read-only recall and explicit write-back. Run at least three restore and re-suppress cycles with overlapping tasks. Log state changes before and after each intervention. Match dormant recovery on calibration seeds, freeze strength and measure protected error, 95th percentile movement and fraction harmed on new seeds. Check that the read-only branch preserves the no-recall state. Require protection limits to hold after every cycle before enabling writes.
2. **Critical — Hold out documents from the entire pipeline.** Split by document before fitting SVD on memory rows. Match variance per dormant coordinate on training data. Compare exposed, random, erased, input-only and shuffled-label probes at ridge 1 and 10 with identical examples. Save paired seed scores. At 640 updates require a positive gain over the strongest control with a 95% interval excluding zero.
3. **High — Test a two-setting controller.** Estimate period from past observations using rolling autocorrelation. Use calibration streams to select a switch threshold and minimum dwell time. Randomize phase lengths, preserve phase continuity and add stationary intervals. Compare against both fixed choices, v4 and the same switch with its period input disabled. Measure overlap, switching delay and false switches. Require improvement over the best fixed baseline on fresh streams.
4. **High — Separate hedging from explicit irrelevance.** Within each domain, pair the same proposition with and without hedging. Independently vary explicit relevance disclaimers and negation. Obtain blind human labels, hold out passage families and report false contradictions on neutral pairs, coverage and abstention. Cluster uncertainty by claim and passage family.

[Source code](https://github.com/Stratum-Research-Group/Exetasis-Peira/blob/1570d8a/research_round49.py) · [Report](https://github.com/Stratum-Research-Group/Exetasis-Peira/blob/1570d8a/docs/research-round49.md) · [Results](https://github.com/Stratum-Research-Group/Exetasis-Peira/blob/1570d8a/runs_v3/research_round49/results.json) · [Audit script](Exetasis-Peira-tests/round49_check.py) · [Audit output](Exetasis-Peira-tests/round49_check.txt)

The audit verified the parent commit, script hash and artifact against the manifest, checked aggregate arithmetic and independently replayed retention. GPU memory and language inference were not rerun. The Round 49 list below in the historical Round 48 section records the original plan.

## Round 48 | Full recall improved both average errors

**Advance snapshot recall to a controlled Manifold prototype.** Across 30 seeds on synthetic mappings of SciFact embeddings, all five nonzero recall strengths improved mean squared error on both the dormant target (Q0) and protected target (Q1) at every tested delay. Full strength gave the best Q0 result under each of Nick's absolute Q1 error limits (0.005, 0.01, 0.02). Individual queries could still get worse.

| Updates since erasure | Dormant MSE reduction at full recall | Protected MSE reduction | Protected squared movement as % of baseline protected MSE | Estimated λ under 1% limit |
|---:|---:|---:|---:|---:|
| 64 | 18.94% | 22.34% | 5.42% | 0.429 |
| 256 | 10.99% | 7.55% | 1.57% | 0.799 |
| 640 | 5.77% | 5.78% | 0.68% | 1.000 |

**Why the limit matters.** A prediction can move toward the correct answer and still change what a downstream reader sees. For a fixed projected correction $d$ and initial protected residual $e$, the error is $E(λ)=\mathrm{mean}[(e+λd)^2]$. Its quadratic coefficient is the mean squared movement at full recall. Fitting all six points at each delay gave maximum absolute residual below 1.3 × 10⁻⁸. The last column applies an illustrative retrospective limit of 1% of baseline protected MSE to both average squared movement and error increase. Only movement binds. These estimates need validation on fresh streams.

### What the other three tests establish

* **Memory controls.** At 640 updates the exposed probe beat the random mapping by 52.7% at ridge 1 and 30.7% at ridge 10. The random Q0 variance was 7.98% higher. Q1 was shared by construction. The artifact reports shuffled labels only at ridge 1. This supports persistence of information about the learned mapping. It gives no estimate of the fraction of scientific facts retained.
* **Retention.** Independent replay matched all four overall and phase scores across 60 seeds. Fixed 0.70 beat v4 on every stream (0.99047 vs 0.98832 overall). The paired bootstrap 95% interval for v4 minus fixed was [−0.00230, −0.00199]. V4 beat fixed 0.85 and v3. Its decision uses the gap between fast and slow subspace estimates and a persistence counter. Removing the unused reversal statistic reproduced the results. The schedule was always 30 → 120 → 30 → stationary.
* **Contradiction diagnosis.** Across 209 claim–document pairs, assertive and hedged sentences drew 93 and 74 contradiction labels outside biomedicine and 28 and 22 within it. Each cell used a single sentence. Negation markers split existing claims into groups of 48 and 161. Sentence choice, domain and negation effects remain entangled.

### Round 49 | Experiments for Nick, in priority order

1. **Protect active answers during repeated recall.** Compare snapshot, complementary and unprojected corrections at equal dormant recovery. Select λ and limits on calibration streams, then freeze them. On fresh seeds alternate erase and restore cycles with overlapping tasks. Log per-query movement, its 95th percentile, fraction harmed and paired seed intervals. Require a positive recovery gain within both declared limits. Report unreachable recovery levels.
2. **Separate retained information from probe learning.** Fit SVD and match random Q0 coordinate variances using training data alone. Give exposed, random, input-only and shuffled-label probes identical examples and both ridge values. Test on unseen documents. Require improvement over the strongest control with a paired interval excluding zero at 640 updates.
3. **Test whether period estimation adds value.** Estimate period using past observations only. Randomize phase order and duration, keep phase continuous across switches and include unseen periods and stationary noise. Compare against the identical controller with period input disabled and both fixed baselines. Report tracking error by phase, adaptation delay and false switches.
4. **Isolate contradiction triggers.** Use multiple independent passages per domain, pair assertive and hedged versions and explicitly cross negation with wording. Have reviewers label each pair, including neutral cases. Hold out passage families and report false contradictions, abstentions and coverage with intervals clustered by claim and passage.

[Source report](https://github.com/Stratum-Research-Group/Exetasis-Peira/blob/ba35bf6/docs/research-round48.md) · [Artifact](https://github.com/Stratum-Research-Group/Exetasis-Peira/blob/ba35bf6/runs_v3/research_round48/results.json) · [Proposed criteria](Exetasis-Peira-round48.md) · [Audit script](Exetasis-Peira-tests/round48_check.py) · [Output](Exetasis-Peira-tests/round48_check.txt)

The audit verified the parent, script hash and artifact against the manifest, checked aggregate arithmetic and replayed retention in NumPy. It did not rerun GPU inference or reconstruct individual recall trials.

## Round 47 | Less interference at the cost of weaker recall

**Complementary projectors reduced interference substantially. Clean recall remains open.** At 640 updates they removed 91.3% of the extra error introduced by naive restoration, while keeping only 33.3% of its improvement in old-target recall. The priority is to compare methods at equal recall.

[Source report](https://github.com/Stratum-Research-Group/Exetasis-Peira/blob/c26239d/docs/research-round47.md) · [Measurements](https://github.com/Stratum-Research-Group/Exetasis-Peira/blob/c26239d/runs_v3/research_round47/results.json) · [Independent CPU audit](Exetasis-Peira-tests/round47_check.py) · [Results](Exetasis-Peira-tests/round47_check.txt)

### Recovery and controls

Q0 denotes the old target and Q1 the output that should remain unchanged. Recovery gain is the decrease in Q0 MSE from the active model. The percentage retained divides the complementary method's gain by the naive method's gain. A positive Q1 change means worse preservation.

| Updates | Q0 gain retained | Q1 MSE change versus active | Reported 95% interval |
|---:|---:|---:|---:|
| 8 | 100.0% | −0.00950 | [−0.01123, −0.00791] |
| 64 | 58.3% | −0.02398 | [−0.03309, −0.01597] |
| 256 | 41.5% | +0.02093 | [+0.01528, +0.02652] |
| 640 | 33.3% | +0.01719 | [+0.01334, +0.02131] |

Both late intervals exclude zero. At 640 updates, Q1 error rose from 0.1017 to 0.1189, a 16.9% increase. With equal weight on both targets, naive and complementary MSE were 0.4579 and 0.4563. The choice depends on the cost of disturbing active knowledge.

The label-trained reader scored 0.2859 MSE versus 0.5875 on the independent mapping after 640 updates, a 51.3% reduction. That strengthens the evidence for mapping-specific information. The [control](https://github.com/Stratum-Research-Group/Exetasis-Peira/blob/c26239d/research_round47.py#L137-L166) draws weights from the same distribution without measuring or matching realised variance per seed. Probe fitting and stream updates share a document pool, and SVD uses the whole corpus. The result concerns a synthetic mapping over SciFact embeddings.

### Periodic tracking

The independent replay matched all reported mean overlaps and lags across 60 seeds per period. I added periods 45 and 90 using the same simulation design. The fast controller beat delay four throughout. Fixed 0.70 beat the fast controller on mean overlap at all five periods, including when 0.85 led overall.

| Period | Delay four | Fast periodic | Fixed 0.70 | Fixed 0.85 |
|---:|---:|---:|---:|---:|
| 30 | 0.97968 | 0.98446 | **0.98750** | 0.97953 |
| 45 (added) | 0.98608 | 0.98824 | **0.99046** | 0.98537 |
| 60 | 0.98906 | 0.99014 | **0.99177** | 0.98877 |
| 90 (added) | 0.99130 | 0.99209 | 0.99303 | **0.99310** |
| 120 | 0.99278 | 0.99308 | 0.99331 | **0.99445** |

At period 90 the two fixed means are nearly tied. At period 120 fixed 0.70 had lower lag (2.20 versus 5.35 steps). Choose the baseline by whether the application values prompt response or average overlap. Keep delay four for mixed-stream comparisons.

### Contradictions with irrelevant evidence

The model returned 93 contradictions for 209 pairs given one repeated generic sentence, versus nine with empty evidence. This is strong sensitivity to the chosen text. The [distractor construction](https://github.com/Stratum-Research-Group/Exetasis-Peira/blob/c26239d/research_round47.py#L297-L320) cannot isolate domain mismatch from wording. It excludes only the paired document, so another annotated document for the claim can enter the lexical condition. Treat its 21 contradiction predictions as unadjudicated.

### Round 48 | Experiments for Nick

1. **Match recovery before comparing interference.** Freeze the same snapshots at all four delays. For each restore method interpolate from the active output to its restored output at strengths 0, 0.1, …, 1. Fit strengths on validation queries to reach common Q0 gains. Evaluate on held-out queries and publish achieved Q0 gain, Q1 error change and the squared norm of the Q1 output displacement. Compare naive, complementary, weights-only and projected corrections against an oracle using the true Q0 projector. Report unreachable gains explicitly. Predefine an acceptable Q1 margin and require its upper confidence bound to pass.
2. **Strengthen the memory control.** Match empirical Q0 target variance on training examples and log the achieved ratio per seed. Split stream, reader-fit and test documents before SVD. Add input-only and shuffled-label readers. Preserve paired errors so the difference can be independently resampled.
3. **Test changing frequencies.** Sweep periods in both directions inside one stream with random phase and noise bursts. Compare fixed 0.70 and 0.85, delay four and fast periodic. Any adaptive selector must use past observations only. Report lag and worst-window overlap separately.
4. **Isolate wording from domain.** Cross multiple generic and scientific passages with affirmative and negative wording, matched on length. Exclude every annotated document for each claim and independently check irrelevance. Save the text, logits and verdicts, and resample by unique claim and passage. Empty evidence should trigger abstention before inference.

Run `python Exetasis-Peira-tests/round47_check.py /path/to/Exetasis-Peira` with NumPy. The audit verifies the parent and hashes, checks aggregate recovery differences and verdict counts, and replays periodic motion with 10,000 paired bootstrap draws. GPU training and NLI inference were not rerun. The source omits individual memory seed results, so its memory intervals could not be regenerated.

## Round 46 | Recovery has a cost

**Prior exposure helped readers recover the old mapping. Restoring one routing slot also disturbed the output meant to stay unchanged.** Keep reactivation experimental. Prefer four-count retention for mixed streams and fixed checkpoint spacing for the tested burst workloads.

[Source report](https://github.com/Stratum-Research-Group/Exetasis-Peira/blob/aa5487a/docs/research-round46.md) · [Measurements](https://github.com/Stratum-Research-Group/Exetasis-Peira/blob/aa5487a/runs_v3/research_round46/results.json) · [CPU audit](Exetasis-Peira-tests/round46_check.py) · [Replay output](Exetasis-Peira-tests/round46_check.txt)

### Recovery versus interference

The [matched experiment](https://github.com/Stratum-Research-Group/Exetasis-Peira/blob/aa5487a/research_round46.py#L136-L181) fixes Round 45's unequal training duration and update rules. Both banks receive the same inputs and sign flips. Only the exposed bank sees the original Q0 target. These are synthetic targets on SciFact embeddings.

| Updates since erasure | Label-trained probe MSE reduction versus control | Old Q0 MSE change from router restore | Unchanged Q1 MSE change |
|---:|---:|---:|---:|
| 8 | 88.6% | −0.0247 | −0.0098 |
| 64 | 82.4% | −0.2104 | +0.0828 |
| 256 | 67.0% | −0.2818 | +0.1699 |
| 640 | 49.1% | −0.2612 | +0.1928 |

The two tests answer different questions. After 640 updates a reader trained on old labels scored 0.3138 versus 0.6169 for the control. Separately, using the saved routing slot without retraining lowered old-target MSE from 0.9841 to 0.7229 while raising static MSE from 0.1004 to 0.2932. The probe comparison supports recoverable information. It cannot quantify a fraction of knowledge retained. The control had zero Q0 signal from the outset, so an independent mapping of matched variance remains a useful comparison.

**Why complementary projectors alone cannot guarantee isolation.** For row outputs, let Δ be the restored output minus the active output. Preserving the static coordinates requires ΔQ₁ = 0. Even a perfectly complementary pair of learned projectors can be misaligned with the true target. In two dimensions, project (1, 0) onto the line at 45°. The result (0.5, 0.5) changes the second coordinate even when the other projector is the exact orthogonal complement.

### Other decisions

- **Retention.** The CPU replay matched all four means and both bootstrap intervals. Across 60 streams of 2,400 steps, four-count delay beat fixed 0.85 on 60/60 and V4 on 39/60. The mean advantage over V4 was only 0.000087. A phase analysis found an exception during periodic motion (steps 700–1,099), where the delay trailed fixed 0.85 by 0.00227.
- **Checkpointing.** Across ten seeds, fixed spacing had the lower median maximum trajectory error at 4, 8 and 16 slots. Adaptive placement won 2, 4 and 5 individual runs respectively. Keep fixed spacing as the baseline. The [test](https://github.com/Stratum-Research-Group/Exetasis-Peira/blob/aa5487a/research_round46.py#L258-L320) measures accuracy, leaving the runtime trade-off for these seeds open.
- **Evidence replacement.** The three offsets produced 22, 33 and 23 contradictions per 209 pairs and zero support verdicts. Offsetting document IDs cannot certify irrelevance. Of the 22 Round 45 replacement contradictions, 14 persisted and eight were new. They span 18 unique claims. The marker comparison (7/22 versus 41/187) covers all 22. [Round 46](https://github.com/Stratum-Research-Group/Exetasis-Peira/blob/aa5487a/research_round46.py#L205-L251) also changes from three ranked sentences to two leading sentences. The association remains exploratory.

### Round 47 | Experiments for Nick

1. **Isolate reactivation.** On the same frozen snapshots compare the current mixed projectors, a complementary snapshot pair, a weights-only swap and a projected correction. For the last method return the active output plus ΔP, first with the known target projector as an oracle and then a learned estimate. Report Q0 recovery, Q1 error and the norm of ΔP projected onto Q1. Compare leakage at matched recovery so a zero correction cannot win by doing nothing.
2. **Separate prior exposure from general feature learning.** Add a bank trained on an unrelated Q0 mapping of matched variance for the first 960 steps. Include an input-only reader. Split stream, probe-fit and test IDs, fit SVD on the stream only and retain per-seed errors. Compare every reader on the same held-out queries.
3. **Explain the periodic deficit.** Vary frequency and phase order on fresh paired seeds. Compare fixed 0.85, delay three, delay four and V4. Track phase lag, worst overlap and sustained recovery. Test any switching rule on unseen schedules.
4. **Audit contradictions by claim.** Keep the sentence selector fixed, save paired verdicts for every offset and distinguish persistent from new contradictions. Use independently reviewed irrelevant passages and meaning-preserving paraphrases with and without negative wording. Score by unique claim. The external insufficient-evidence and ten-million-distinct-document validations remain open.

Run `python Exetasis-Peira-tests/round46_check.py /path/to/Exetasis-Peira` with NumPy. The audit checks the parent and hashes, aggregate differences, prior verdicts and projector example, then independently simulates retention. GPU training, NLI inference and the ten-seed checkpoint runs were not repeated. Individual probe and checkpoint results are absent from the artifact.

## Round 45 | What survived erasure?

**Prior exposure improved recovery on held-out documents.** The control also had fewer updates and different learning rules, so the size of the benefit attributable to the old mapping remains uncertain. For integration trials, use lexical reranking and the four-count delay. Keep fixed checkpoint spacing as the default while testing harder trajectories.

[Round 45 report](https://github.com/Stratum-Research-Group/Exetasis-Peira/blob/9adfd16/docs/research-round45.md) · [Measurements](https://github.com/Stratum-Research-Group/Exetasis-Peira/blob/9adfd16/runs_v3/research_round45/results.json) · [Independent CPU audit](Exetasis-Peira-tests/round45_check.py) · [Output](Exetasis-Peira-tests/round45_check.txt)

### 1–2. Recovery and probe controls

At 640 updates, restoring the old router without training reduced old-target MSE from 0.7876 to 0.7181 (8.8%). A separate ridge reader fitted with old labels scored 0.2204 on exposed experts versus 0.5022 on the control (56.1% lower). The source reports a paired difference of −0.2818 with a 95% interval of [−0.3297, −0.2386]. This is a synthetic mapping over SciFact embeddings. The experiment does not measure recovery of scientific facts.

The [data split](https://github.com/Stratum-Research-Group/Exetasis-Peira/blob/9adfd16/research_round45.py#L137-L160) separates evaluation documents from stream and probe training. The latter two share a pool, and the SVD uses the whole corpus. The control starts at update 961. Its [learning-rate clock and expert update branches](https://github.com/Stratum-Research-Group/Exetasis-Peira/blob/9adfd16/research_round45.py#L81-L113) differ from the exposed model's. A probe can still learn from its labels.

**Decisive follow-up.** Give both banks all 1,600 updates with identical inputs, noise, optimiser schedules and expert rules. Before step 961 teach the control an independent mapping of matched variance in the changed subspace. Keep the unaffected mapping identical. Fit SVD on stream documents only. Use disjoint probe-fit and evaluation IDs. Compare both banks with input-only and shuffled-label readers at all four delays. Save paired seed errors, including unchanged-target recall. A persistent advantage over the matched control would isolate the contribution of prior exposure.

### 3 and 5. Retrieval and evidence replacement

| Pipeline | Paired document first | Binary correct | Three-way correct / decided |
|---|---:|---:|---:|
| Dense | 118/209 | 134/209 | 67/81 |
| Hybrid | 128/209 | 133/209 | 65/82 |
| Lexical BM25-lite | 139/209 | 148/209 | 75/89 |

The lexical records contain **188 distinct claims**. Repeated claims agree on the label, retrieved document and verdict. Counting each claim once gives 131/188 binary correct (69.7%) and 68/82 correct when decided (82.9%), with 106 abstentions. Of 16 correct three-way decisions on nonmatching document rows, two match another annotated document for the same claim. The other rows need evidence review.

All 40 support predictions became neutral after [document replacement](https://github.com/Stratum-Research-Group/Exetasis-Peira/blob/9adfd16/research_round45.py#L258-L283). Fourteen contradictions persisted and eight neutral predictions became contradictions. Moving 500 positions in corpus order does not guarantee irrelevant evidence. All 209 lexical records include decisions and IDs, but omit sentence spans and logits. Preserve these for every ranker, adjudicate replacements and compare evidence-backed decisions at matched coverage on held-out claims. Independent insufficient-evidence validation and retrieval on ten million distinct documents remain open.

### 4. Four-count delay versus hysteresis

The CPU replay matched all four controllers and both paired bootstrap intervals across 80 seeds per scenario. The four-count delay beat V4 on 57/80 spike runs and 71/80 reversal runs. Average overlap gains were small (+0.000038 and +0.000137), with identical mean first-recovery times. Prefer the simpler rule here. The counter decreases by one after a quiet step, so four counts can accumulate nonconsecutively.

### 6. Checkpoint accuracy across the trajectory

The [source solver](https://github.com/Stratum-Research-Group/Exetasis-Peira/blob/9adfd16/research_round45.py#L369-L420) resets at stored checkpoints. The initial-state error therefore reflects the first segment. I replayed the six saved placements on CPU and compared every reconstructed state with a reference trajectory before each reset.

| Slots | Fixed maximum error | Adaptive maximum error | Lower maximum |
|---:|---:|---:|---|
| 4 | 6.28 × 10⁻¹³ | 2.98 × 10⁻¹³ | Adaptive |
| 8 | 1.54 × 10⁻¹³ | 1.73 × 10⁻¹³ | Fixed |
| 16 | 7.25 × 10⁻¹⁴ | 9.52 × 10⁻¹⁴ | Fixed |

Local endpoint errors differ from the source at floating-point scale but preserve the winner at each budget. With 16 slots adaptive wins on endpoint error and loses on maximum error. Repeat across seeds and burst placements with runtime at matched tolerances before choosing a policy. The reference history is for scoring only.

Run `python Exetasis-Peira-tests/round45_check.py /path/to/Exetasis-Peira` with NumPy. The audit checks parent and hashes, recalculates the probe comparisons, reconstructs the lexical transition matrix and replays the controller and checkpoint tests. It does not rerun GPU training or NLI inference. Individual probe seed errors were unavailable.

## Round 44 | Router recovery, evidence quality and controller timing

**Test a four-count delay before adopting V4's separate exit rule.** The independent replay matched the five published controllers and added two missing comparisons. Restoring the old router recovered part of the old mapping. The fraction of information retained remains unknown.

[Source report](https://github.com/Stratum-Research-Group/Exetasis-Peira/blob/6078c6e/docs/research-round44.md) · [Source measurements](https://github.com/Stratum-Research-Group/Exetasis-Peira/blob/6078c6e/runs_v3/research_round44/results.json) · [Independent audit](Exetasis-Peira-tests/round44_check.py) · [Replay results](Exetasis-Peira-tests/round44_check.txt)

### Independent controller experiment

The [source experiment](https://github.com/Stratum-Research-Group/Exetasis-Peira/blob/6078c6e/research_round44.py#L421-L507) changed both entry and exit rules between V3 and V4. I crossed the two settings on the same 80 randomised streams. The persistence count falls by one on a quiet step. Recovery below measures time to the start of five consecutive steps at or above 0.98 overlap.

| Entry count | Exit rule | Mean overlap | Mean recovery steps |
|---:|---|---:|---:|
| 3 | Below entry count (V3) | 0.986048 | 4.875 |
| 3 | Gap below 0.18 (added) | 0.986004 | 4.875 |
| 4 | Below entry count (added) | 0.987452 | 5.700 |
| 4 | Gap below 0.18 (V4) | 0.987414 | 5.700 |

Increasing the delay alone improved overlap by 0.001403 (paired 95% bootstrap interval 0.001197 to 0.001613). Adding the V4 exit rule at count four changed overlap by −0.000037 (−0.000112 to +0.000006). There is no clear extra benefit from the exit rule in these streams. Confirm on fresh seeds with rapid reversals and bursts longer than eight steps before deploying.

### Findings against the 15 proposed tests

| Leads | What the measurements support | Remaining test |
|---|---|---|
| 1A–1C · Recovery | After 640 updates, restoring the pre-change router lowered old-target MSE from 0.9243 to 0.8478 without fitting new weights. Pre-change MSE was 0.0953. The label-trained ridge reader reached 0.2642 versus 1.0671 for zero output. | The 75.2% figure measures MSE reduction against zero. The [probe draws](https://github.com/Stratum-Research-Group/Exetasis-Peira/blob/6078c6e/research_round44.py#L126-L139) do not enforce disjoint document IDs. Separate stream, fit and test IDs. Add input-only and never-exposed readers, plus the original experts with the new router. |
| 2A–2C · Evidence | With hybrid retrieval, binary NLI got 94/128 paired-document cases and 39/81 alternate-document cases right. The artifact saves 15 example trails. | Save all 209 with sentence spans and logits. Review alternate evidence and measure complete rationale coverage by claim. Use verified irrelevant replacements matched for topic and length. |
| 3A–3C · Retention | The independent comparison above completes the entry-by-exit experiment and measures sustained recovery. | Report worst-regime behaviour and time each implementation without unused controller calculations. |
| 4A–4C · Checkpoint cost | At 65,536 steps the adaptive forward pass cost 2.07–2.41× fixed. Including reversal, adaptive took 10.5–26.7% longer across six matched comparisons. No solver failures occurred. | Keep fixed spacing as default for these trajectories. Repeat across models, horizons, isolated bursts and memory limits. Compare maximum trajectory error as well as initial-state error at a common tolerance. |
| 5A–5C · Reranking | Lexical reranking placed the reference document first on 139/209 pairs versus 118 dense, 128 hybrid and 98 NLI. All had 188 top-ten hits. | The [verdict experiment](https://github.com/Stratum-Research-Group/Exetasis-Peira/blob/6078c6e/research_round44.py#L337-L379) used hybrid retrieval. Run the same verification on lexical and dense results at matched coverage, reporting evidence-backed decisions and latency. |

**Correction to the evidence replacement claim.** The replacement was a document 500 positions away in corpus order. After replacement 191/209 predictions were neutral (91.4%). Across all classes, 135 predictions stayed unchanged. Thus only 74 labels changed at all, and between 56 and 74 could have changed to neutral. The exact transition count requires the full paired predictions.

**Next priority.** First run the disjoint-reader controls and the lexical retrieval-to-verdict comparison. Both can use existing cached data. Keep the independent insufficient-evidence and ten-million-distinct-document validations separate.

Run `python Exetasis-Peira-tests/round44_check.py /path/to/Exetasis-Peira` with NumPy. The audit checks the parent and hashes, recomputes aggregate differences and counts, and simulates the controllers with 10,000 paired bootstrap draws. It does not rerun GPU training, inference or checkpoint timing. The source artifact omits individual probe seed results.

## Round 44 | Original experimental brief

[Five research leads for Nick](Exetasis-Peira-round44.md) expand the Round 43 findings into testable questions. Start by checking whether restoring the old router recovers suppressed knowledge. In parallel, save the evidence behind each SciFact verdict so the retrieval and reranking experiments can share one evaluation.

## Round 43 | What changes the engineering decision

**Trial V4 on streams with sustained noise bursts. Keep V3 as the short-burst comparison.** The [Round 43 report](https://github.com/Stratum-Research-Group/Exetasis-Peira/blob/6b510d3/docs/research-round43.md) also resolves the hidden memory allocation from Round 42. Two questions remain particularly important for the Manifold. Can an independent reader recover suppressed information? Does the retrieved evidence justify the verdict?

### Retention under noise

An independent CPU replay matched all four controllers on the original 60 seeds. V4 and V3 each entered low retention 10.82 times on average during stationary periods. V4 spent 30.38 steps there versus 35.38 for V3. After the real shift, V4 first reached 0.98 overlap in 5.87 steps versus 5.07 for V3 and 7.50 for fixed 0.85.

I varied spike duration while keeping the seeds, noise draws, start times and genuine shift fixed. Only the three-step row repeats the source experiment. Each interval uses 10,000 paired resamples of the 60 trajectories.

| Spike duration | V3 overlap | V4 overlap | V4 minus V3, 95% interval |
|---|---:|---:|---:|
| None | 0.99752 | 0.99715 | −0.00036 [−0.00039, −0.00034] |
| 2 steps | 0.99635 | 0.99602 | −0.00033 [−0.00044, −0.00020] |
| 3 steps | 0.99031 | 0.99562 | +0.00531 [+0.00510, +0.00554] |
| 4 steps | 0.98638 | 0.98978 | +0.00340 [+0.00317, +0.00362] |
| 6 steps | 0.98073 | 0.98317 | +0.00244 [+0.00225, +0.00263] |

The [V4 rule](https://github.com/Stratum-Research-Group/Exetasis-Peira/blob/6b510d3/research_round43.py#L378-L397) changes both the entry threshold and the exit rule. To isolate hysteresis, compare threshold four with and without the separate exit rule on fresh seeds and random burst lengths.

### Memory and reconstruction

- **Selective suppression.** The ratio of post-change to pre-change operator norm in the obsolete subspace was 0.5477 for geometric routing and 0.6461 for Hedge. The [routers combine the same expert matrices](https://github.com/Stratum-Research-Group/Exetasis-Peira/blob/6b510d3/research_round43.py#L227-L239). A smaller routed norm demonstrates suppression. To test recoverability, freeze the experts and compare the current router, the pre-change router and a newly fitted reader on held-out queries. Include a control trained without the obsolete mapping. Evaluate unchanged-target recall directly, since a near-unit norm can conceal a rotation.
- **Bounded storage.** The [interval schedule](https://github.com/Stratum-Research-Group/Exetasis-Peira/blob/6b510d3/research_round43.py#L68-L75) replaces the horizon-sized array. For fixed dimension and checkpoint count of 16, adaptive traced peak stayed at 20.43 KiB across 4,096–262,144 steps. The recorded process peaks convert to 823.98–824.18 MiB (KiB divided by 1,024). At the largest horizon fixed spacing took 179.30 s with initial-state error 7.05 × 10⁻¹⁴, versus 189.01 s and 1.86 × 10⁻¹³ for adaptive. Keep fixed spacing as a baseline. Full history timed forward storage only.

### Evidence retrieval and polarity

Across 209 SciFact claim–document pairs, the paired document appeared first 118 times, in the first ten 188 times and in the first 32 on 202 occasions. The [pipeline](https://github.com/Stratum-Research-Group/Exetasis-Peira/blob/6b510d3/research_round43.py#L481-L514) passed three sentences from the first document to NLI.

| Evidence | Binary correct out of 209 | Three-way correct / decided | Abstentions |
|---|---:|---:|---:|
| First retrieved document | 134 | 67/81 | 128 |
| Supplied paired document | 153 | 77/93 | 116 |
| Human-cited sentences | 147 | 66/80 | 129 |

**At least 16 correct binary labels came from a different document than the paired one.** Some alternate documents may also contain valid evidence. The aggregates cannot establish that. Save document IDs, sentence spans and verdicts together. Compare top-one selection with reranking the first ten documents, scoring evidence validity and verdict correctness jointly. The independent insufficient-evidence and 10-million-distinct-document tests remain open.

[Measurements](https://github.com/Stratum-Research-Group/Exetasis-Peira/blob/6b510d3/runs_v3/research_round43/results.json) · [CPU audit and duration sweep](Exetasis-Peira-tests/round43_check.py) · [Output](Exetasis-Peira-tests/round43_check.txt)

Run `python Exetasis-Peira-tests/round43_check.py /path/to/Exetasis-Peira` with NumPy. The audit checks the parent and hashes, recalculates Q1 differences, Q2 units and Q4 counts, and independently simulates Q3. It does not rerun GPU inference, expert training or OS memory profiling. Q1 has no per-seed results for reconstructing its intervals.

## Round 42 | When geometric memory helps

**Keep Hedge as the default. Test geometric memory when a signal becomes obsolete.** [Round 42](https://github.com/Stratum-Research-Group/Exetasis-Peira/blob/81f316d/docs/research-round42.md) used SciFact embeddings with synthetic target changes. The evidence supports selective suppression in the output. Whether the old information remains recoverable from internal state is unknown.

| Target change | Geometric MSE relative to Hedge | Interpretation |
|---|---:|---|
| Erase | −13.90% | Changed-component error fell 35.42% and unchanged-component error fell 5.92%. |
| Halve | +0.83% | The reported overall interval includes zero. |
| Reverse | +3.78% | Hedge performed better. |
| Rotate 90° | +1.18% | Hedge performed better overall. |

### Independent checks

- **Scientific evidence.** Among 209 known claim–document pairs, the top sentence included a cited rationale in 102 cases. The first three included one in 169 cases, a gain of 67. Extractability rose from 97 to 139 cases. [Q1](https://github.com/Stratum-Research-Group/Exetasis-Peira/blob/81f316d/research_round42.py#L125-L169) scores these separately. The extractable sentence could differ from the cited one. Strict verification passed six qualification tests. A simplified token-overlap comparator falsely supported all six. Alias and pronoun resolution improved from 0/6 to 4/6.
- **Streaming memory.** Both passes avoid full state history. The [burst mask](https://github.com/Stratum-Research-Group/Exetasis-Peira/blob/81f316d/research_round42.py#L223-L228) allocates eight bytes per step before tracing starts. It grew from 32 to 512 KiB while the reported adaptive traced peak stayed around 19–20 KiB. Total constant memory remains unverified. The audit matched a three-interval replacement at every step of all three horizons. Fixed spacing used less traced memory and had smaller initial-state reconstruction error in all three comparisons.
- **Persistence under noise.** The independent 60-seed replay reproduced v3 overlap of 0.99014 versus 0.98329 for v2 and 0.98794 for fixed 0.85. The [counter](https://github.com/Stratum-Research-Group/Exetasis-Peira/blob/81f316d/research_round42.py#L504-L535) counts stationary steps below 0.80 retention. Those fell from 45.35 to 35.35. Distinct entries below 0.80 fell only from 11.32 to 11.15. After the shift, mean time to first reach 0.98 overlap rose from 3.48 to 5.10 steps. The persistence counter decreases by one on a quiet step, so activation does not require three consecutive high readings.

### Next experiments for Nick

1. The [transformation runs](https://github.com/Stratum-Research-Group/Exetasis-Peira/blob/81f316d/research_round42.py#L425-L449) used different seeds and eigengaps. Replay them with matched seeds and gaps. Freeze the memory after erasure and probe for the old target on held-out queries. Compare with a zero-output control and a model that never saw the target. Track unaffected recall.
2. Replace the mask with three intervals. Start tracing before setup and measure process peak, reverse error and elapsed time across horizons in fresh processes.
3. Compare v3 with a counter that resets immediately. Vary noise duration and shift timing. Report distinct entries, time below threshold and sustained recovery separately.
4. For each top-three candidate, record whether the same sentence is cited, parsed and correctly classified. Independent insufficient-evidence labels and the 10-million-document end-to-end test remain outstanding.

[Source measurements](https://github.com/Stratum-Research-Group/Exetasis-Peira/blob/81f316d/runs_v3/research_round42/results.json) · [CPU replay](Exetasis-Peira-tests/round42_check.py) · [Audit output](Exetasis-Peira-tests/round42_check.txt)

Run `python Exetasis-Peira-tests/round42_check.py /path/to/Exetasis-Peira` with NumPy. The audit verifies the parent and hashes, checks recorded counts and MSE differences, tests the schedule replacement and independently reproduces Q4. It does not rerun extraction, allocation tracing or GPU memory training. Q3 stores aggregate intervals without the seed measurements needed to recalculate them.

## Round 40 results | Human-labelled SciFact polarity

**Keep abstention available when checking scientific claims.** [Round 40](https://github.com/Stratum-Research-Group/Exetasis-Peira/blob/9dab26a/docs/research-round40.md) was committed after Round 41. It establishes a human-labelled binary benchmark. The [loader](https://github.com/Stratum-Research-Group/Exetasis-Peira/blob/9dab26a/research_round40.py#L66-L102) deduplicates by claim and document ID and supplies the human-cited sentences directly. This tests verdicts given the evidence. Finding the evidence and recognising insufficient evidence still need separate evaluation.

| Method | Correct | Wrong | Abstained | Coverage | Accuracy on decisions | Macro-F1 on decisions |
|---|---:|---:|---:|---:|---:|---:|
| Three-way NLI | 66 | 14 | 129 | 38.3% | 82.5% | 0.825 |
| Forced binary NLI | 147 | 62 | 0 | 100% | 70.3% | 0.702 |
| Qwen plus symbolic verifier | 0 | 0 | 209 | 0% | Undefined | Undefined |

**The cost of forcing a verdict.** Of 125 binary contradiction calls, 67 were correct and 58 were false alarms (53.6% precision). Comparing the two confusion matrices suggests that forcing the 129 neutral cases produced 81 correct and 48 wrong decisions. Of those errors, 47 were supported claims called contradictions. This inference assumes no tied top polarity scores because the [two decision rules](https://github.com/Stratum-Research-Group/Exetasis-Peira/blob/9dab26a/research_round40.py#L196-L204) break ties differently. Save predictions and logits by pair to verify the breakdown.

**Extraction remains the bottleneck.** Only 2 of 209 Qwen outputs parsed and neither produced a verdict. The hybrid used binary NLI on every pair. The [artifact](https://github.com/Stratum-Research-Group/Exetasis-Peira/blob/9dab26a/runs_v3/research_round40/results.json) retains eight examples, so the frequency of verbatim copying across all 209 cannot be verified. Compare few-shot structured extraction with the zero-shot baseline on the same evidence. Require source spans for both entities and preserve negation, units and conditions.

**Next comparison.** Round 42 measured rationale hits. Score the same claims with human-selected evidence, top-one retrieval and top-three retrieval under a fixed evidence-selection rule. Record false contradictions, missed contradictions, abstentions and coverage separately. Include independently labelled insufficient-evidence cases and hold out entire claims when tuning.

[Round 40 CPU audit](Exetasis-Peira-tests/round40_check.py) · [Output](Exetasis-Peira-tests/round40_check.txt). Run `python Exetasis-Peira-tests/round40_check.py /path/to/Exetasis-Peira`. The audit checks the parent, hashes and aggregate confusion matrices. It does not reload the dataset or rerun inference.

## Round 41 | Switching, memory and subspace recovery

**Prioritise a trial of `unified_v2` on changing streams.** The [Round 41 commit](https://github.com/Stratum-Research-Group/Exetasis-Peira/commit/82e7e10ac9040b1fb7c2d09fdef7a4a4ac6beeda) follows Round 39 directly. Round 40 below is the experimental brief. Three of its questions received results in [Round 41](https://github.com/Stratum-Research-Group/Exetasis-Peira/blob/82e7e10/docs/research-round41.md).

| Question | Evidence | Decision |
|---|---|---|
| Q1. Evidence alignment | A storage failure delayed this test. The subsequent Round 40 commit supplied the polarity results above. | Continue testing sentence selection, entity alignment and condition preservation. |
| Q2. Streaming memory | At 65,536 steps with 16 checkpoints, stored state shrank by 4,096×. Recorded peak allocations tracked by Python fell by 289–454× across dimensions 8, 16 and 32. | Forward storage savings demonstrated. The [experiment](https://github.com/Stratum-Research-Group/Exetasis-Peira/blob/82e7e10/research_round41.py#L75-L134) used different initial states per run. Process peak memory, reverse-pass cost and matched fixed streaming remain unmeasured. |
| Q3. Eigengap | Replaying 240 trials at fixed covariance trace yielded mean subspace overlap from 0.5087 at eigenvalue ratio 1 to 0.9633 at ratio 5. | Better subspace recovery is supported. The [error formula](https://github.com/Stratum-Research-Group/Exetasis-Peira/blob/82e7e10/research_round41.py#L178-L190) converts overlap to an illustrative score. Neither Hedge prediction error nor selective forgetting was measured. |
| Q4. Switching | Across 60 paired trajectories, unified beat the strongest overall fixed setting (0.85) in 60/60. Mean overlap gain was +0.001082, with 95% bootstrap interval [+0.001004, +0.001161]. | The average advantage was small and consistent for this phase order. The largest gain came after abrupt change (+0.003071). Reversing motion favoured fixed 0.85 by 0.000169. |

**Zero-gap control.** At chance overlap of 0.5, the illustrative formula gives 0.225. Using that reference instead of 0.250 yields a zero-gap difference of −0.00304 with a 95% interval of [−0.01379, +0.00738]. The interval includes zero, as expected when the target subspace is unidentifiable.

### Next experiments for Nick

1. **Separate selective forgetting from tracking.** On identical seeds cross erasure, sign reversal and a norm-preserving 90° rotation with the six eigenvalue ratios. Compare actual geometric, Hedge and blend predictions on held-out queries. Record changed and unchanged MSE separately. An erasure-only gain warrants a selective-forgetting test. Gains on rotations would support broader adaptation.
2. **Stress the reversal weakness.** Randomise phase order and duration, include noise-only bursts and keep state across boundaries. Compare fixed 0.70, fixed 0.85 and unified with and without a persistence requirement. Report false switches, time to recovery, worst-phase overlap and runtime on held-out seeds.
3. **Measure the full memory trade-off.** Use identical inputs in isolated runs for full history, fixed streaming and online streaming. Vary horizon at fixed K. Include reverse reconstruction, peak resident bytes, replay buffers, elapsed time and maximum error. Compare policies at equal memory.

[CPU replay](Exetasis-Peira-tests/round41_check.py) · [Audit output](Exetasis-Peira-tests/round41_check.txt) · [Source measurements](https://github.com/Stratum-Research-Group/Exetasis-Peira/blob/82e7e10/runs_v3/research_round41/results.json)

Run `python Exetasis-Peira-tests/round41_check.py /path/to/Exetasis-Peira` with NumPy installed. The audit checks the parent, hashes and Q2 arithmetic, independently simulates Q3 and Q4, and adds paired intervals by phase. It does not remeasure allocations or run Q1.

## Round 40 | Original research brief

[Round 40 recommendations for Nick](Exetasis-Peira-round40.md) include offline controls for the experiments above. The three validation items below remain open and do not block local experiments.

## Round 39 | Three validation items tracked through Round 40 results

At [6b5cd73](https://github.com/Stratum-Research-Group/Exetasis-Peira/tree/6b5cd73314e95d9e630b4073b0184faf5da9b57a), **online checkpoint placement met the Round 38 budget and coverage criterion** on five models. The remaining priorities concern scientific evidence and retrieval.

| Priority | Open item | Evidence and next test |
|---|---|---|
| Critical | 1. Align entities and relation direction in scientific prose | [Q2](https://github.com/Stratum-Research-Group/Exetasis-Peira/blob/6b5cd73/research_round39.py#L295-L369) parsed 3 of 100 SciFact pairs directly and 25 after extraction. All 25 exact checks returned insufficient. Token overlap aligned both entities in only two pairs. Test alias and pronoun resolution against labelled subject, relation, object and direction. |
| High | 2. Complete independent three-class verification | Round 40 established the support and contradiction benchmark on 209 distinct claim–document pairs. Add labelled insufficient evidence, check for leakage across splits and measure abstention separately. |
| Medium | 3. Measure end-to-end retrieval on 10 million distinct documents | Round 39 added no corpus-scale retrieval test. The earlier 10 million vectors came from 5,183 abstracts. Measure labelled retrieval quality, throughput, tail latency and storage together on distinct documents through reranking and verification. |

### What the experiments establish

**Checkpoint placement.** The [online policy](https://github.com/Stratum-Research-Group/Exetasis-Peira/blob/6b5cd73/research_round39.py#L134-L155) replaces earlier checkpoints as the run progresses. With 16 slots, the last retained checkpoint fell between steps 61,327 and 64,013 of 65,536. In Round 38 all 64 slots filled by step 2,955.

| Slots | Fixed median maximum error | Online median maximum error | Online wins | Median per-model gain |
|---|---:|---:|---:|---:|
| 16 | 6.823 × 10⁻¹² | 1.326 × 10⁻¹² | 4/5 | 1.172× |
| 32 | 3.374 × 10⁻¹² | 2.900 × 10⁻¹² | 2/5 | 0.999× |

One of the four wins at 16 slots was effectively a tie (1.000005×). Keep fixed spacing as a comparator. The [evaluation](https://github.com/Stratum-Research-Group/Exetasis-Peira/blob/6b5cd73/research_round39.py#L221-L237) retains the full reference trajectory to score reconstruction. The checkpoint count alone cannot establish peak memory savings.

**Controller comparison.** An independent CPU replay of 80 seeds in each of five regimes reproduced the mean overlap gain of +0.000737 for `unified_v2` over fixed 0.85 (pooled paired bootstrap 95% interval +0.000642 to +0.000833). It improved stationary, abrupt and periodic tracking and slightly reduced gradual and reversing performance. Round 39 did not repeat the comparison with fixed 0.70, the Round 38 worst-regime leader.

[Source report](https://github.com/Stratum-Research-Group/Exetasis-Peira/blob/6b5cd73/docs/research-round39.md) · [Measurements](https://github.com/Stratum-Research-Group/Exetasis-Peira/blob/6b5cd73/runs_v3/research_round39/results.json) · [CPU audit](Exetasis-Peira-tests/round39_check.py) · [Output](Exetasis-Peira-tests/round39_check.txt)

Run `python Exetasis-Peira-tests/round39_check.py /path/to/Exetasis-Peira` with NumPy installed. The audit verifies the parent, script and results hashes, checks saved Q1 and Q2 measurements, and independently simulates Q3 including all six bootstrap intervals. It does not retrain the models or rerun extraction.

<details>
<summary>Historical snapshot — Round 38 and its four priorities</summary>

At [1718bd3](https://github.com/Stratum-Research-Group/Exetasis-Peira/tree/1718bd3d210898b437f3fb9437a0a2176cd13d31), actual reverse reconstruction through 65,536 steps has been measured. The four priorities below supersede the Round 37 list. The memory and controller findings remain conditional.

| Priority | Open item | Evidence and next test |
|---|---|---|
| Critical | 1. Spread online checkpoints across the full run | [Q1](https://github.com/Stratum-Research-Group/Exetasis-Peira/blob/1718bd3/research_round38.py#L144-L241) removed future information. All five models spent all 64 checkpoints by steps 1,083–2,955. Reserve capacity for later bursts or replace redundant checkpoints online. Compare measured maximum reconstruction error with fixed spacing at equal storage on fresh models. |
| Critical | 2. Align entities and relation direction in scientific prose | The [extractor](https://github.com/Stratum-Research-Group/Exetasis-Peira/blob/1718bd3/relation_extractor.py) increased parsing from 2/40 to 10/40 SciFact pairs. All ten verdicts were insufficient. Resolve aliases and pronouns, then score subject, relation, object and direction against labelled examples. Report abstentions separately. |
| High | 3. Validate verification on independent, deduplicated claims | The Round 37 templates yielded 72 distinct pairs. Round 38 measured parsing coverage. Obtain independently authored and labelled pairs, remove duplicates across splits and compare symbolic, neural and hybrid verdicts on the same held-out set. Report class scores and coverage. |
| Medium | 4. Measure end-to-end retrieval on 10 million distinct documents | Round 36 used 5,183 abstracts. Round 37 expanded their embeddings with perturbations. Use distinct documents and labelled queries, then report retrieval quality, throughput, tail latency and total storage including FP32 reranking and verification. |

### What changed since Round 37

- **Inversion.** The solver reconstructed actual segments on five float64 models. Median maximum error was 7.436 × 10⁻⁸ for both online placement and no checkpoints, versus 4.542 × 10⁻⁹ for fixed spacing. Model 3 spent its last checkpoint at step 1,083, earlier than the report's stated lower limit of 1,376.
- **Geometric memory and eigengap.** Geometric memory cut MSE by 12.6% relative to Hedge at shift scale 1.0. Hedge won at 0.25, 2 and 4. At 0.5 the reported interval crossed zero. The [sweep](https://github.com/Stratum-Research-Group/Exetasis-Peira/blob/1718bd3/research_round38.py#L355-L380) varied shift magnitude and seed groups. It measured the resulting eigengap, leaving its independent causal effect unresolved. Keep Hedge as the baseline.
- **Retention.** The [recorded results](https://github.com/Stratum-Research-Group/Exetasis-Peira/blob/1718bd3/runs_v3/research_round38/results.json) correct the [report's](https://github.com/Stratum-Research-Group/Exetasis-Peira/blob/1718bd3/docs/research-round38.md) claim of a win on both metrics. `unified_v2` had the best mean overlap (0.9952). Fixed 0.70 had the best worst-regime overlap (0.9918 versus 0.9895).

[CPU audit](Exetasis-Peira-tests/round38_check.py) · [Audit output](Exetasis-Peira-tests/round38_check.txt). Run `python Exetasis-Peira-tests/round38_check.py /path/to/Exetasis-Peira` from the review repository. The audit verifies the parent, both module hashes and the results manifest, then checks the saved measurements. Q3 and Q4 omit individual seed results, so the audit cannot regenerate their sampling distributions. No GPU experiments were rerun.

</details>

<details>
<summary>Historical snapshot — Round 37 and its eight original criteria</summary>

**0 of 8 closed at [2391ff3](https://github.com/Stratum-Research-Group/Exetasis-Peira/tree/2391ff3a1fd17eef8b6001e7b04fc8d8a79e4d46).** Three are critical, two high priority and three medium priority. This assessment covers Exetasis-Peira only. IMF is separate.

[Round 37 report](https://github.com/Stratum-Research-Group/Exetasis-Peira/blob/2391ff3/docs/research-round37.md) · [Implementation](https://github.com/Stratum-Research-Group/Exetasis-Peira/blob/2391ff3/research_round37.py) · [Recorded measurements by question](https://github.com/Stratum-Research-Group/Exetasis-Peira/blob/2391ff3/runs_v3/research_round37/results.json)

| Priority | Status | Research criterion | Evidence and remaining work |
|---|---|---|---|
| Critical | Open | Causal checkpoint placement | [Q3 threshold](https://github.com/Stratum-Research-Group/Exetasis-Peira/blob/2391ff3/research_round37.py#L490-L507) uses `tau = tot_log / (K + 1)` from the completed rollout. Calibrate on separate runs or use only the observed prefix. Check that changing future inputs leaves earlier decisions unchanged. |
| Critical | Open | Measured inverse reconstruction error through 65,536 steps | [Q3 error calculation](https://github.com/Stratum-Research-Group/Exetasis-Peira/blob/2391ff3/research_round37.py#L514-L530) caps a scalar estimate at 2.00. The script defines `_cayley_inv_step_f64` but never calls it. Run the inverse solver between checkpoints and measure reconstruction error and convergence failures against saved reference states at matching budgets. |
| Critical | Open | Scientific relation extraction from natural language | Q5 parsed 2 of 40 SciFact pairs (5%) using the first 512 characters of each evidence text. Implement extraction and score relation accuracy and coverage on labelled prose, including abstentions. |
| High | Open | Independent, deduplicated scientific verification benchmark | [Q5 generator](https://github.com/Stratum-Research-Group/Exetasis-Peira/blob/2391ff3/research_round37.py#L659-L730) produces 72 distinct pairs across 240 rows. The logical-condition cases expose an “increases” versus “enhances” mismatch. Use independently authored, human-labelled cases, adjudicate ambiguous labels and score each distinct pair once. |
| High | Open | Geometric memory outperforming Hedge on real embeddings | Q2 overall MSE for Hedge, blend and geometric memory was 0.2883, 0.2907 and 0.2998 after one shift, and 0.2643, 0.2670 and 0.2781 after three shifts. Demonstrate lower error than Hedge on held-out embedding streams with paired uncertainty estimates. |
| Medium | Open | Controlled eigengap experiment | Q2 observed mean ratios of 0.0595 and 0.0621. The cause of the performance gap remains unknown. Vary the eigengap independently while holding the shift schedule, noise, total variance and evaluation protocol fixed. |
| Medium | Open | Unified controller outperforming fixed retention | Q4 mean and worst-regime overlap were 0.9854 and 0.9722 for unified control versus 0.9945 and 0.9891 for fixed 0.85. Compare against fixed baselines on held-out regimes. Include fixed 0.70, which had the best worst-regime score (0.9919). |
| Medium | Open | End-to-end retrieval on distinct real documents at scale | [Round 36 Q1](https://github.com/Stratum-Research-Group/Exetasis-Peira/blob/592185e/docs/research-round36.md) used 5,183 SciFact abstracts. Round 37 Q1 sampled and perturbed those embeddings (σ = 0.015) to create 10 million vectors. Measure quality and throughput together on 10 million distinct documents through reranking and verification. |

**What Round 37 established.** The two-candidate block search matched exhaustive top-16 sets on the same quantised scores for 1,024 of 1,024 queries at 1,010 queries/s for scoring and selection. On the SciFact-derived memory task, blending recovered about 80% of the geometric method's deficit relative to Hedge. Keep Hedge as the comparison baseline.

**Independent audit.** The [CPU check](Exetasis-Peira-tests/round37_check.py) verifies the parent and hashes, recomputes paired bootstrap intervals and checks the reported aggregates. [Saved output](Exetasis-Peira-tests/round37_check.txt) includes the template counts. To reproduce with Python and NumPy, run `python Exetasis-Peira-tests/round37_check.py /path/to/Exetasis-Peira` from this review repository with the source commit available locally. The audit did not rerun GPU experiments.

</details>

## Earlier reviews

[Round 11 research recommendations for Nick](Exetasis-Peira-round11.md) cover the Round 10 findings and five proposed experiments. The priorities below reflect those earlier rounds.

[Round 7 source](https://github.com/Stratum-Research-Group/Exetasis-Peira/tree/e206734d5f0c3ff08f3533a03ba32c31ff0b7bbf) · [Independent tests and results](Exetasis-Peira-tests/README.md) · [Original oscillator replay](#independent-replay)

## Exetasis-Peira through Round 7

**Nick, the next priority is a memory test that cannot be solved from the input format.** An untrained rule recovered all 20,000 targets in our reproduction of the Round 7 relevance generator. It never saw the query. The same round also resolved the gradient failure we found in Round 6. Keep that fix and evaluate it on the redesigned task.

Exetasis-Peira is the project under review. IMF is a separate project. The measurements, code references and recommendations below apply to Exetasis-Peira only.

### Evidence from Rounds 5–7

| Research question | What the evidence supports | What remains open |
|---|---|---|
| Can a final state recover the original signal? | [Round 5](https://github.com/Stratum-Research-Group/Exetasis-Peira/blob/86bef51/docs/research-round5.md) recovered the signal at 65,536 steps using recorded gates. Float64 replay used 512 KiB per sample for a 32-byte signal. Checkpoint resets made the earliest segment determine final error. | Recovery from the final state alone. Report all auxiliary bytes and segment errors separately. |
| When does inversion fail? | [Round 6](https://github.com/Stratum-Research-Group/Exetasis-Peira/blob/bbb6ec1/docs/research-round6.md) found that all six solvers failed the 65,536-step test. [Round 7](https://github.com/Stratum-Research-Group/Exetasis-Peira/blob/e206734/docs/research-round7.md) showed error growing over intermediate delays. At 65,536 steps the two models gave MSE 0.382 and 0.684. | The QR growth estimates used one trajectory per model, while reconstruction averaged four. Positive finite-time growth supports sensitivity. The contribution of roundoff, branch choice and solver error is still uncertain. |
| Does the signal penalty work? | [Round 5 checks](Exetasis-Peira-tests/round5_check.txt) isolated a rectangular Jacobian discrepancy. Round 6 corrected the spectrum. [Our CPU backward test](Exetasis-Peira-tests/round6_check.txt) found 146 nonfinite gradient entries at initialization with the old formula. In [Round 7 checks](Exetasis-Peira-tests/round7_check.txt) the smooth penalty gave zero across three seeds and passed finite differences. | Nick's five-seed median MSE improved from 7.54e-5 to 2.88e-5 at the trained delay of 32. At 64 it went from 1.62 to 1.63. The short-delay improvement did not carry over. |
| What helps associative recall? | Round 6 found essentially identical delay-96 MSE of 0.307 for gated outer products and both Cayley query variants. In the separate Round 7 stream test the residual control scored 0.581, gated delta 0.619 and state-dependent Cayley 0.667. | These particular trials give no accuracy reason to keep the more complex rotation. Compare paired seeds, state bytes and latency before selecting the simplest effective implementation. |

The [upstream digest log](Exetasis-Peira-tests/upstream_hashes.txt) checks eight published script/result pairs. The local CPU checks cover selected mathematics, gradients and synthetic controls. We did not rerun Nick's complete CUDA training or the full precision sweep.

### Why the relevance benchmark needs a control

The [Round 7 generator](https://github.com/Stratum-Research-Group/Exetasis-Peira/blob/e206734/research_round7.py#L390-L418) normalizes each relevant key and draws distractor coordinates from a Gaussian with standard deviation 0.25. A replacement repeats the same relevant key later. A rule that remembers the last value whose key length is within 1e-8 of one returned the exact target on 10,000 clean episodes and 10,000 update episodes. This establishes a shortcut in the task. It does not tell us which features the trained models used.

The [associative comparison](https://github.com/Stratum-Research-Group/Exetasis-Peira/blob/e206734/research_round7.py#L572-L583) is a separate experiment. All methods now see distractors, but the genuine writes still occupy the first four positions. Remove both position and magnitude cues in the next version.

### Stability and capacity calculations

The squared gap between the two exceptional singular values can be computed directly. With signal components $a$ and $b$ of the correction vectors $w$ and $v$, write $w_\perp$ for the remaining coordinates. Use

$$
S=2+2a^Tb+\|w\|^2\|b\|^2,\qquad
P=(1+a^Tb)^2+\|w_\perp\|^2\|b\|^2,\qquad
L=S-2\sqrt{\max(P,10^{-30})}.
$$

This avoids differentiating the zero discriminant when singular values coincide. Continue testing near the cosine floor. The full-state monitor still differed from autograd by 6.65% at a projected norm of 5e-9 in Round 6. Track the derivative with respect to the original signal through the entire rollout separately from the local signal-block penalty.

For independent isotropic unit keys and independent unit-variance values, the optimal scalar outer-product predictor has expected MSE $(K-1)/(d+K-1)$. We calculated the expected delta-rule error over 10,001 constant write strengths. The [independent recurrence and simulation](Exetasis-Peira-tests/round7_check.py) used 16 key dimensions and uniform query selection.

| Items | Predicted best constant write strength | Expected MSE | Fresh simulation MSE, 10,240 trials |
|---:|---:|---:|---:|
| 4 | 0.9511 | 0.11154 | 0.10875 |
| 16 | 0.6583 | 0.45785 | 0.45720 |
| 128 | 0.1436 | 0.89932 | 0.90408 |

The preferred write strength fell as load rose. At 128 items the scaled outer product predicts 0.88811, slightly better than the tuned constant delta rule. Round 7 chose its best rate on the evaluation batch and solved ridge in batch. Use fresh streams for model selection and count the covariance state when benchmarking online recursive least squares.

### Round 8 priorities

1. **Remove input shortcuts.** Give every key and value the same marginal distribution. Interleave writes and distractors, repeat several keys with updated values and choose the query last. Include unit-norm, last-write and position-only controls. Reject the benchmark if a query-blind rule reliably identifies the requested association.
2. **Measure the inversion horizon by precision.** Keep weights, initial states and solver settings fixed. Compare float32, float64 and a higher-precision reference. Record per-trajectory reconstruction, forward residual, both extremes of the QR spectrum and the first failed delay. Test whether more precision extends recovery.
3. **Test the write controller online.** Freeze the rate schedule before evaluation. Compare against constant delta, scaled outer products and online ridge on unseen changes in load. Include early and recent queries so recency bias is visible.
4. **Compare memory banks at fixed storage.** Match total bytes, including routing and replay state. Vary the number of banks, key collisions and replacement policy independently. Report wrong-key retrieval and stale-value errors.
5. **Set a deployment decision rule.** Compare gated delta, residual, Cayley and attention at equal resource budgets. Publish paired-seed uncertainty, throughput, read latency and quality at unseen delays. Keep a rotation where it improves an agreed observable or cost metric. Preserve the geometric integration benchmarks as a separate scientific use case.

## Round 4 findings and original proposals

The following section records the earlier review. The Round 5–7 findings above supersede its priorities.

**Nick, fix the gate monitor first. Then test whether a stored item can be read after unrelated writes.** Your [Round 4 results](https://github.com/Stratum-Research-Group/Exetasis-Peira/blob/87b9b9b/docs/research-round4.md) separate an early decoder failure from the harder problem of long-delay recovery. The [independent test folder](Exetasis-Peira-tests/README.md) contains the scripts, six retrained checkpoints, raw measurements and replay instructions.

### What changed

| Evidence | Implication for the experiment |
|---|---|
| At 1,024 clean steps, your original decoder had cosine −0.205. Mean counter-rotation reached 0.933 and a fresh ridge decoder reached 0.969 on separate test signals. | Test phase compensation before increasing model size. The early representation still carries a readable signal. |
| At 65,536 steps, fresh ridge and MLP cosine scores were −0.013 and 0.021. With noise, both were already close to zero by 4,096. | These probes failed to recover the signal. Whether a better decoder or an inverse can do so remains open. |
| In our [three-seed CPU study](Exetasis-Peira-tests/Review.md), the median clean MSE rose from 0.00074 at 64 to 1.245 at 256. Predicting zero gave 1.033. At 256 the restricted condition number was still just 1.04. | Good local sensitivity alone cannot certify recall. Our study used the shared gate. Your Round 4 run used a per-token gate and different training settings. Compare the trend only. |
| Randomizing training delays over 8–256 improved cosine at 256 to about 0.95 in both seeds. The learned step size also fell. | Reserve delays above 256 for extrapolation. Compare at matched angular displacement to separate slower dynamics from better memory. |

### Next experiments in order

1. **Calibrate the monitor.** The [monitor](https://github.com/Stratum-Research-Group/Exetasis-Peira/blob/87b9b9b/research_round4.py#L519-L562) clamps norms at 1e-12. The cell uses PyTorch cosine similarity with a 1e-8 floor. Our [seed-42 check](Exetasis-Peira-tests/checks.txt) measured a maximum singular value of 6.36e10 versus 6.36e6 from autograd at zero high state. Both gave 1.00634 away from zero. Use the same normalization and derivative in both paths. Check zero, near-zero on either side of the floor, and random inputs. Compare the four input directions separately from the full 12-dimensional state. All four signal singular values were one at the first clean step in this check.
2. **Repeat regularization with matched controls.** The recorded 133-fold improvement in full 32-step conditioning came from a separate autograd measurement on one sample. Recheck it over held-out batches and seeds after calibration. Log per-step penalties, the first step's share of total loss, and decoder MSE for weights 0, 0.5 and 5. Include a run excluding the first step. The final formula costs linear time once its vectors exist. The implementation also performs dense solves. For Verlet the gate term is a proxy for part of the force derivative, so check the full update separately.
3. **Measure inverse recovery and cost.** Compare the eight-iteration numerical inverse, exact gate replay and checkpointed replay through 65,536 steps. At the known zero high-state boundary the first gate equals sigmoid(−γ/τ). Use it explicitly for the last reverse operation. Report forward residual after reversal, full-state error, signal MSE, runtime and extra bytes. Round 4 achieved signal MSE 9.72e-11 through 1,024 steps with full-state error around 0.01.
4. **Measure decoder capacity.** Freeze each trajectory model. Fit fresh ridge, nonlinear and time-aware decoders on 256, 1,024, 4,096 and 16,384 independent examples per delay. Hold test inputs fixed. Compare with zero prediction and a fixed orthogonal baseline that uses the same gate in training and evaluation. Report several seeds, clean and noisy conditions, and both in-range and unseen delays.
5. **Test selective writing and addressable memory.** Store several key-value pairs, present irrelevant writes, then query a randomly selected key. Compare unrestricted writes, gated writes and separate persistent and working states against matched orthogonal, GRU and attention baselines. Vary item count independently of delay. Record recall, wrong-key responses, state bytes and read latency. Count gate history and checkpoints in the memory budget.

### Numerical work to carry forward

- [Earlier answers](https://github.com/Stratum-Research-Group/Exetasis-Peira/blob/4fe4f75/docs/research-questions.md) explain the energy coefficient's dependence on initialization. The [paired replay](Exetasis-Peira-tests/verlet_replay.txt) and [stiff split checks](Exetasis-Peira-tests/checks.txt) confirm the energy result. Validate phase as well. At a scaled step of 100 the stiff split retained about 3.1% of the fastest frequency.
- [Section 6](https://github.com/Stratum-Research-Group/Exetasis-Peira/blob/1ecfdd6/docs/research-followups.md) replaced the radial loss diagnostic with directional and readout probes. Keep these alongside the full Jacobian spectrum. A squared-norm loss is constant with respect to norm-preserving rotations.
- In [Round 3](https://github.com/Stratum-Research-Group/Exetasis-Peira/blob/afd6a9a/docs/research-round3.md), the midpoint code records infinity for a nonfinite Jacobian. At zero momentum our isolated Hessian check found 0 of 36 finite entries with the original denominator and 36 with smoothing. Repeat training with smooth norms, log solver residuals and distinguish invalid derivatives from physical instability.
- Compare the [tuned cubic](Exetasis-Peira-tests/Review.md) with Padé 3/3 at matched accuracy. Our maximum sampled relative frequency errors on the Round 3 interval were 0.00330% and 0.01404%. Measure forward and backward cost at the same endpoint, energy and gradient tolerances. Our timings are CPU-only. Nick's RTX results measure a different workload.

## Original review at 46a0445

The following sections preserve the initial assessment and the experiments proposed at that revision. Use the recommendations above for current priorities.

I independently reconstructed the headline test in NumPy. The clutch and ordinary velocity Verlet each passed **257 of 500** trajectories at the 5% energy tolerance. The mean coefficients differed by about **0.13%**. There is a mathematical reason for the close agreement. In this configuration the clutch changes just one coefficient in Verlet.

**My first three changes would be to protect the evidence ledger, publish the paired baseline and test a split that puts the stiff modes inside the Cayley solve.** Measure the Jacobian and causal behavior of the learned gate separately.

## What the method does

A simulation advances in discrete steps. A method can look accurate for a few steps and gradually inject energy, damp oscillations or lose phase. Exetasis-Peira checks which properties survive repeated updates. A useful mental model is a clock whose pendulum keeps the right amplitude but slowly loses time. Energy and timing need separate tests.

The [oscillator harness](https://github.com/Stratum-Research-Group/Exetasis-Peira/blob/46a0445/harness.py#L374-L400) uses positions $q$, momenta $p$, a symmetric stiffness matrix $K$ and a quartic interaction of strength $\lambda$. Its Hamiltonian is

$$
H(p,q)=\tfrac12 p^T p+\tfrac12 q^T Kq+\tfrac{\lambda}{4}\sum_i q_i^4.
$$

Write $F(q)=Kq+\lambda q^{\circ3}$ for the gradient of the potential. The cube acts on each coordinate. The equations are $\dot q=p$ and $\dot p=-F(q)$. Different eigenvalues of $K$ produce different linear frequencies. The fastest mode can force an explicit integrator to use tiny steps even when the slow modes are the ones of interest.

### What the geometric tests mean

With the repository's ordering $z=(p,q)$, use $J=\begin{pmatrix}0&-I\\I&0\end{pmatrix}$. A symplectic map preserves the canonical pairing between perturbations of position and momentum. In one degree of freedom this means preserving signed area in phase space. In higher dimensions it is stronger than volume preservation.

| Question | Test | What a pass establishes |
|---|---|---|
| Is the generator Hamiltonian? | $\Omega^T J+J\Omega=0$ | Its linear flow preserves the canonical symplectic form. |
| Is the update symplectic? | $M^TJM=J$ | The update preserves that form. For a nonlinear map use its full Jacobian for $M$. |
| Does a real update preserve length? | $M^TM=I$ | Euclidean norm is conserved. This alone cannot establish symplecticity in general. |
| Can the step be undone? | $M_{-h}M_h=I$ | The reverse step recovers the starting state when both maps exist. |
| Is the simulation accurate? | Energy deviation, phase error and state error against a reference | These measure different consequences of discretization. No single structural test answers all three. |

Explicit Euler grows the amplitude of a harmonic oscillator. Damping shrinks it, which can be appropriate for a dissipative model. Symplectic schemes often keep energy errors bounded over long intervals under suitable assumptions. They can still become unstable or accumulate large phase errors. [Hairer, Lubich and Wanner explain the long-time behavior through backward error analysis](https://www.cambridge.org/core/journals/acta-numerica/article/abs/geometric-numerical-integration-illustrated-by-the-stormerverlet-method/E55395D5DD7A4E0526D10EA74DA6C46B).

### The Cayley step

For $\dot z=\Omega z$, the exact flow is $e^{h\Omega}z$. Applying implicit midpoint gives

$$
(I-\tfrac h2\Omega)z_{n+1}=(I+\tfrac h2\Omega)z_n,
\qquad
C_h=(I-\tfrac h2\Omega)^{-1}(I+\tfrac h2\Omega).
$$

The [implementation](https://github.com/Stratum-Research-Group/Exetasis-Peira/blob/46a0445/clutch/symplectic_clutch.py#L228-L238) solves a linear system. It needs no eigenvector basis, which is useful for defective matrices without a complete set of eigenvectors. Conditioning of the solve still matters. An exact solve of this equation has local error $O(h^3)$ relative to the exponential and ordinarily gives second-order global accuracy over fixed time.

For a fixed Hamiltonian generator the map is symplectic. For a real skew-symmetric generator it is orthogonal. Both statements follow by expanding the two quadratic forms with $I\pm h\Omega/2$ and cancelling the cross terms. Replacing $h$ by $-h$ exchanges the factors, giving the inverse when both exist.

For the unit oscillator $\Omega=J$, the step is a rotation through $2\arctan(h/2)$ instead of the exact angle $h$. The squared norm stays constant in exact arithmetic, while the angle lags by about $h^3/12$ per step. For a mode with eigenvalue $i\omega$ the multiplier is

$$
\mu=\frac{1+ih\omega/2}{1-ih\omega/2},\qquad |\mu|=1.
$$

This is useful for oscillatory linear modes. As $h\omega$ grows, the angle approaches $\pi$ and the multiplier approaches $-1$. That explains the distance-to-minus-one diagnostic. A singular forward solve is a different event. It occurs when $I-h\Omega/2$ is singular. Unit-modulus eigenvalues alone also cannot exclude growth from Jordan blocks.

## Why the flagship experiment tracks Verlet

The [fixed configuration](https://github.com/Stratum-Research-Group/Exetasis-Peira/blob/46a0445/harness.py#L192-L224) sets the coupling effectively to one, uses identity cross-coupling and zero within-block rotations, and selects the linear solve. The [symmetric split](https://github.com/Stratum-Research-Group/Exetasis-Peira/blob/46a0445/harness.py#L563-L611) applies half a kick from $F(q)-q$, a unit oscillator Cayley step and the remaining half kick.

Here is a short derivation for this review. Define $B_g(p,q)=(p-hg(q)/2,q)$ and $D_b(p,q)=(p,q+bp)$. Let $u(q)=q$. Direct multiplication gives

$$
C_h(J)=
\frac{1}{1+h^2/4}
\begin{pmatrix}(1-h^2/4)I&-hI\\hI&(1-h^2/4)I\end{pmatrix}
= B_u\circ D_b\circ B_u,\qquad b=\frac{h}{1+h^2/4}.
$$

Adjacent kicks add because they leave $q$ unchanged. Combining $B_{F-u}$ with $B_u$ on each side gives the entire nonlinear update

$$
\begin{aligned}
p_{n+1/2}&=p_n-\tfrac h2F(q_n),\\
q_{n+1}&=q_n+b\,p_{n+1/2},\\
p_{n+1}&=p_{n+1/2}-\tfrac h2 F(q_{n+1}).
\end{aligned}
$$

**Velocity Verlet uses $b=h$.** At $h=0.52/\sqrt{1000}$ the clutch uses $b/h=0.9999324$, a drift reduction of just 0.00676%. The reduction holds even for the nonlinear potential in this experiment. It assumes the fixed unit generator and ideal arithmetic. Arbitrary generators, learned gates and the approximate solver require separate analysis.

There is also a testable linear prediction. For a harmonic mode with stiffness $k$, the step matrix has determinant one and trace $2-hbk$. The oscillatory interior is $0<hbk<4$. For $k>1$ the upper edge is $h\sqrt{k}=2\sqrt{k/(k-1)}$, compared with $2$ for Verlet. At $k=1000$ the predicted edges are about 2.001 and 2.000. A sweep spaced by 0.025 cannot resolve that difference. Check it first with $\lambda=0$ and a single eigenmode. The nonlinear failure threshold is a separate measurement.

## What the experiments establish

The [time sweep](https://github.com/Stratum-Research-Group/Exetasis-Peira/blob/46a0445/a5_t_exponent.py#L30-L90) uses six coordinates, a fixed orthogonal basis, $\kappa=1000$, a near-degenerate eigenvalue gap of $10^{-6}$, $\lambda=1$ and 100 disjoint Gaussian starts per duration. Define

$$
x=h\sqrt{\kappa},\quad E_{\max}=\max_n\frac{|H_n-H_0|}{|H_0|},\quad C=\frac{\operatorname{median}(E_{\max})}{x^2}.
$$

At $x=0.52$ a pass means $E_{\max}\le 0.05$ in this sweep. The [broader A5 classifier](https://github.com/Stratum-Research-Group/Exetasis-Peira/blob/46a0445/harness_v3.py#L519-L529) also compares against Verlet. Keep the two labels distinct in reports.

| Target time | Steps | Clutch C | Verlet C | Clutch passes | Verlet passes |
|---:|---:|---:|---:|---:|---:|
| 1 | 61 | 0.18693 | 0.18715 | 50 | 50 |
| 3.16 | 192 | 0.17390 | 0.17418 | 52 | 52 |
| 10 | 608 | 0.16644 | 0.16661 | 54 | 54 |
| 31.62 | 1,923 | 0.18317 | 0.18339 | 52 | 52 |
| 100 | 6,081 | 0.19028 | 0.19055 | 49 | 49 |
| **Mean C and total passes** | | **0.18015** | **0.18038** | **257/500** | **257/500** |

These are independent formula-level NumPy results. The clutch column reproduces the published values to their displayed precision. Equal counts alone do not establish identical trajectories or statistical equivalence. A 50% pass rate is a useful calibration point but a poor default for a user who needs reliable accuracy.

The [authors report](https://github.com/Stratum-Research-Group/Exetasis-Peira/blob/46a0445/RESULTS.md) a mean $C$ of about 0.1801 with sample standard deviation 0.0089 over five durations. Taking $C=0.180$ suggests $x\approx\sqrt{0.05/0.180}=0.527$ at the median threshold. The five durations all use the same $x$, so this experiment alone cannot estimate the exponent of $x$. The separate off-contour study reports 9 of 12 predicted brackets, with all three misses in one ensemble. That is a reason to investigate dependence on initial conditions.

The authors fit $\operatorname{median}(E_{\max})\propto T^\alpha$ and report $\alpha=0.0132\pm0.0156$ after rescaling, with unscaled standard error 0.0208. This supports little measured growth across $T=1$ to $100$ for this ensemble. Five fitted time points leave three residual degrees of freedom. Report both errors, bootstrap the entire fit and avoid extrapolating to indefinite time. I reproduced the median table, without independently refitting the confidence intervals.

Other reported checks include the Verlet stability edge near 2, a conditioning sweep, long-horizon A2, an N-body study, defective Jordan blocks, float32 accuracy and CUDA parity. The conditioning sweep limits what was detectable at its grid resolution. The Jordan test exercises a solver without an eigenbasis. Neither establishes accuracy on every stiff or non-normal system. These checks and the full GPU results were outside the independent replay.

## Engineering fixes in priority order

The Windows test run produced **28 passes, one failed assertion and two module import errors**. PyTorch was unavailable for the harness and CUDA modules. The failed viewer test and the first three cases below were reproduced directly. The reverse-step case follows from the code and the explicit matrix below.

| Priority and source | Failure and reproduction | Change and acceptance test |
|---|---|---|
| P0 · [Ledger identity](https://github.com/Stratum-Research-Group/Exetasis-Peira/blob/46a0445/exetasis_cli.py#L81-L155) | At $h=0.01$, use a zero 2×2 matrix except for the upper-right entry, first $10^{-9}$ then $2\cdot10^{-8}$. The same invariant key accompanies flipped-step differences of $2\cdot10^{-11}$ and $4\cdot10^{-10}$. One fails and one passes. Deduplication can discard the second result. | Keep the invariant key for grouping. Add a separate digest of a canonical matrix representation including shape, dtype, byte order and values. Include exact run settings, backend and implementation revision in observation identity. Both observations must survive and an exact repeat must remain idempotent. |
| P0 · [Artifact lifetime](https://github.com/Stratum-Research-Group/Exetasis-Peira/blob/46a0445/exetasis_cli.py#L246-L281) | Run J_so12 at 0.01 and 0.02 with one JSON output path and one ledger. The second write invalidated **8 of 16** recorded hashes. | Always archive the exact payload under its full digest. Let the user-facing filename be a replaceable copy. Verify existing blobs, write atomically and serialize concurrent ledger updates. Recheck every historical digest after a rerun. |
| P1 · [Complex geometry](https://github.com/Stratum-Research-Group/Exetasis-Peira/blob/46a0445/generator_probe.py#L128-L204) | For $\Omega=\begin{pmatrix}0&i\\-i&0\end{pmatrix}$ at $h=0.1$, the transpose residual was $2.22\cdot10^{-16}$ and the adjoint residual was 0.2015. The combined gate failed. | Test $C^TC=I$ for transpose-skew inputs and $C^*C=I$ for skew-Hermitian inputs. Give each a separate applicability flag. Cover matrices satisfying one, both or neither condition. |
| P1 · [Windows SVG hashes](https://github.com/Stratum-Research-Group/Exetasis-Peira/blob/46a0445/exetasis_view.py#L687-L698) | The viewer hashes LF bytes and text output can convert them to CRLF. Normalizing the file to LF reproduced the sidecar digest. | Encode once, hash and write those same bytes. Run the [existing sidecar test](https://github.com/Stratum-Research-Group/Exetasis-Peira/blob/46a0445/tests/test_exetasis_view.py#L74-L83) on Windows and Linux. |
| P1 · [Reverse-step singularity](https://github.com/Stratum-Research-Group/Exetasis-Peira/blob/46a0445/generator_probe.py#L126-L136) | At $h=1$ and $\Omega=-2I$, the forward map exists and equals zero. The reverse solve is singular. Both analysis and the negative control request it. | Preserve valid forward diagnostics, record reversal as undefined with the cause, flag the singular map and continue the sweep. Test $+2I$ separately for forward failure. |

Add a NumPy-only CI job, a PyTorch CPU job and a hardware-specific CUDA job. Publish skipped gates and backend details. Keep the existing negative controls and historical failures. They help distinguish a broken test from a broken integrator.

## Research and development paths

### 1. Explain the coefficient and the stability edge

Start with one harmonic mode. Derive its preserved quadratic form from the step matrix, then predict maximum physical energy error as a function of phase. Extend to weighted mode energies and finally restore the quartic term. Compare Gaussian, equal-energy and deliberately stiff-mode initializations. Vary the spectral gap, basis, dimension, $\kappa$ and $\lambda$ independently.

**Decision criterion.** Fit the power of $x$ on a training grid and predict held-out median and 95th-percentile error contours with uncertainty. If $C$ shifts systematically, publish the dependence and a calibrated range of use. This would make a stronger numerical analysis paper than a universal constant claim.

### 2. Put the stiff linear modes inside the solve

Use $\Omega_K=\begin{pmatrix}0&-K\\I&0\end{pmatrix}$ in the middle and keep only the quartic force in the kicks. For fixed positive-definite $K$, the pure linear map preserves the quadratic Hamiltonian in exact arithmetic. With fixed $h$, factor $I+h^2K/4$ once and reuse it. Include setup cost for short runs. Stress-test nonlinear resonances and phase lag at large $h$.

**Decision criterion.** At the same physical duration, compare wall time to reach agreed energy **and** phase tolerances against Verlet, full implicit midpoint, a higher-order symplectic method and an exponential or exact-linear split. Report rejected and divergent runs. A larger stable step only helps if it resolves the observable of interest. [Bou-Rabee's Cayley splitting paper](https://arxiv.org/abs/1707.05603) provides relevant prior work.

### 3. Establish what the learned Exetasis-Peira clutch preserves

For a fixed real skew generator $\Omega=A-A^T$, the exact Cayley step preserves norm. With a learned gate, write $f(z)=C(z)z$. The directional derivative is

$$
Df(z)[v]=C(z)v+\big(DC(z)[v]\big)z.
$$

The second term can stretch gradients even when every individual matrix preserves length. The [shared gate](https://github.com/Stratum-Research-Group/Exetasis-Peira/blob/46a0445/clutch/symplectic_clutch.py#L241-L280) averages across flattened entries. If those entries include future tokens or unrelated examples, changing one can affect another. The fixed-gate physics experiment largely removes this dependence.

Compare fixed, shared, per-token and causal prefix gates. Perturb a suffix and verify earlier outputs are unchanged. Swap batch neighbors and verify independent examples remain independent. Check automatic derivatives against finite differences, full Jacobian singular values, symplectic defect where applicable, inverse reconstruction and gradient growth over repeated steps. Test the truncated polynomial solver separately from the exact solve.

**Decision criterion.** At matched parameter count, training budget and latency, compare delayed recall, associative retrieval, long-context loss and gradient stability against a recurrent baseline and a fixed orthogonal update. Require several training seeds and a longer evaluation context than the training context. A reproducible gain would support applications in long-term memory, reversible layers, latent coupling and continuous-time networks.

### 4. Build a useful GPU benchmark and a simpler fast path

Implement the scalar drift formula for the fixed unit case. Check it against the matrix solve over single steps and long runs in float64 and float32. Keep the general solver for other generators. Benchmark shared versus per-example matrices, factorization reuse, different dimensions and batch sizes, CPU, vendor batched solves and the custom kernel. Separate compilation, transfers, warm-up, synchronization and steady-state timing.

**Decision criterion.** Plot throughput and memory against residual, phase error and end-to-end time at fixed accuracy. Keep a custom kernel where it wins reproducibly. Publish the crossover where the simpler implementation is faster.

### 5. Turn the instrument into a reusable scientific tool

Offer a small public interface for a generator, a step function, expected invariants and a reference solution. Version the schema, keep raw observations immutable, export machine-readable failures and make the 3D/4D/6D viewers link back to the exact observations. Add a replay command that checks every artifact before rendering.

Choose one external demonstration. For molecular dynamics measure vibrational spectra and energy drift. For orbital dynamics measure phase and angular momentum in a rotationally symmetric model. For robotics measure tracking error and latency. For Hamiltonian Monte Carlo verify reversibility and volume preservation, then measure effective samples per second. For physics-informed learning measure held-out rollout error and gradient stability.

**Decision criterion.** A second researcher should be able to supply an integrator, reproduce a deliberate failure and regenerate one published figure from a clean checkout.

## Overall assessment

The underlying mechanics, Cayley transform, midpoint rule and symmetric splitting are established mathematics. The most defensible contributions today are the experimental characterization, the collection of structural tests and the opportunity to connect them to learned state updates. Novelty of a new integrator or a general AI advantage remains open.

These scores preserve the original reviewer's qualitative judgments. They are subjective priorities, not benchmark measurements. The reproducibility score reflects the design and the successful formula replay, with the ledger defects still outstanding.

| Area | Score out of 10 | Reason |
|---|---:|---|
| Mathematical foundation | 9 | Classical methods with clear conditions for their guarantees |
| Experimental methodology | 8 | Useful controls and time sweeps, with room for stronger paired comparisons |
| Reproducibility framework | 7 | Rich provenance design with confirmed archival problems |
| Fundamental novelty demonstrated | 4 | The main configuration reduces to a familiar update |
| Scientific computing potential | 8 | Stiff splitting and solver validation are promising |
| AI architecture potential | 8 | Adaptive coupling raises testable questions about memory and gradients |
| Demonstrated advantage over existing integrators | 3 | Near-identical headline baseline results and no verified cost advantage here |
| Worth continuing | 8 | Clear next experiments can settle the central questions |

## Independent replay

Save the following block as replay.py and run it with Python and NumPy. It reconstructs the published distribution and integrates the Cayley rotation directly, independently of the simplified drift derivation. It checks that derivation on each group's first step. This reproduces the mathematical experiment without exercising PyTorch, CUDA or the repository's ledger. For cross-platform comparisons record the NumPy and BLAS versions and save the actual stiffness matrix, since QR conventions can differ.

~~~python
import numpy as np

Q = np.linalg.qr(np.random.default_rng(20260401).normal(size=(6, 6)))[0]
s = np.geomspace(1, 1000, 6)
s[3] = s[2] + 1e-6
K = (Q * s) @ Q.T
x = 0.52
h = x / np.sqrt(1000)
a = (1 - h*h/4) / (1 + h*h/4)
b = h / (1 + h*h/4)

def energy(p, q):
    return (0.5*(p*p + q*(q @ K)) + 0.25*q**4).sum(axis=1)

def gradient(q):
    return q @ K + q**3

def replay(z, steps, cayley):
    p, q = np.split(z.copy(), 2, axis=1)
    initial = energy(p, q)
    worst = np.zeros_like(initial)
    for j in range(steps):
        if cayley:
            r = p - h/2*(gradient(q) - q)
            r, q = a*r - b*q, b*r + a*q
            p = r - h/2*(gradient(q) - q)
            if j == 0:
                p0, q0 = np.split(z, 2, axis=1)
                half = p0 - h/2*gradient(q0)
                target = q0 + b*half
                np.testing.assert_allclose(q, target, rtol=1e-12, atol=1e-12)
                np.testing.assert_allclose(p, half - h/2*gradient(target),
                                           rtol=1e-12, atol=1e-12)
        else:
            p -= h/2*gradient(q)
            q += h*p
            p -= h/2*gradient(q)
        worst = np.maximum(worst, np.abs(energy(p, q)/initial - 1))
    if not np.isfinite(worst).all():
        raise ArithmeticError("Nonfinite trajectory in replay")
    return worst

print("NumPy", np.__version__)
for i, T in enumerate(np.geomspace(1, 100, 5)):
    z = np.array([np.random.default_rng(700000 + 100*i + j).normal(size=12)
                  for j in range(100)])
    steps = round(T/h)
    for method in ("Cayley", "Verlet"):
        errors = replay(z, steps, method == "Cayley")
        print(round(T, 2), steps, method, round(np.median(errors)/x**2, 5),
              int((errors <= 0.05).sum()))
~~~
