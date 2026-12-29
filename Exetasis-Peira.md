# Exetasis-Peira | Independent Windows review of Rounds 210 and 211

**Keep shared serving and autonomous permanent writes in shadow mode.** The paused read is fixed. The highest priority is now a successful generation 2 response that reports the wrong revision after an interrupted write.

[Native Windows replay](Exetasis-Peira-tests/round211_windows.py) · [Observed results](Exetasis-Peira-tests/round211_windows.txt)

## Verification

I checked the five parent links, scripts, result manifests including both registration files, and frozen worker hashes at e55261d, 41a83b1, 04f8f4c, 7a41a80 and 182332a. The Round 210 Phase B artifact correctly retains all_ok=false. Round 211 Phase A separately fixes its non-commit issue. Native Windows ran 60/60 manifold tests. I adapted the supplied Phase A race to spawn and supplied the reviewed revision for the temporary checkout. The frozen worker was unchanged. Eight OS processes produced one winner and consistent version 2 digests. Awaiting evidence left both versions at 1.

The Round 209 paused-load schedule now returns the complete prior snapshot during publication, with winner 2. The next call returns winner 3 at generation 2. The reader loads verified bytes. Foreign checkpoint substitution with and without a pin, fractional and Boolean generation inputs, and stale current membership were refused. Revocation removed the winner. Ordinary retries with version 1, automatic version or requested version 2 retained one charge, one publication and version 1.

## Recovery is incomplete

Each row below starts with a fresh version 1 store. I exited the actual v211 staged child with os._exit(73) at a worker hook, ran recover_pending_intent_v210, retried the same explicit version 2 twice and read through query_atomic_snapshot_v210. The uninterrupted control returned IDs [3,2,0] with revisions [1,1,0]. All five reads reported success, version 2 and the same first three IDs.

| Exit point | Helper | Retries | Journal | Returned revisions |
|---|---|---|---|---|
| after_mem_replace | no-op | both OK | 1,2 | 1,1,0 |
| before_ckpt_replace | unrelated_checkpoint_corruption | both OK | 1,2 | 1,1,0 |
| before_ckpt_meta | recovered | both conflict | 1 | 0,1,0 |
| after_idx_save | no-op | both conflict | 1 | 0,1,0 |
| after_journal | no-op | both conflict | 1,2 | 0,1,0 |

All ended with matching checkpoint digests, two charges and no pending checkpoint intent. These checks alone miss incomplete publication. The early equal-version check prevents completion. The reader derives revisions from committed proposals and defaults missing revisions to zero. Verify or finish the corresponding proposal, publication and replay ledger before making this generation readable. A correct journal alone is insufficient at after_journal.

The reported 500 Linux exits exercised a separate fixture writing literal checkpoint bytes. Its first exit precedes any memory mutation. Item 5 reconstructs a Python list. These are useful component checks. Neither runs the complete staged operation above. My five Windows exits reproduce specific schedules and do not estimate failure frequency.

## Other findings and limits

- The inherited validate_response_schema_v208 returned ok for a conflicting inner store, a refusal with IDs, a one-character digest and reversed combined order. These were validator controls. The ordinary reader rejected the foreign store. The SQLite digest comparison is conditional on a nonempty digest in the source.
- Phase B's 64,000 calls use two static stores at generation and membership 1. No writer changes their state. Its memory experiment measures 1,000 sidecar lock lifetimes. Populated cache budgets remain untested there.
- The cached-norm experiment checks whether more than ten candidates can enter the set. Its ten-candidate branch orders in FP32. Replaying that loop on 32 synthetic rows with a 1e-8 second-coordinate difference between rows 2 and 3 produced zero conversions and order 2,3 versus FP64 3,2. This finding applies to the Phase B loop. The separate live reader uses FP64.
- Phase C uses 100 query references for each large kernel benchmark. Its live API test uses 256 four-dimensional facts with fixed permissions. Neither large-corpus authenticated latency nor the GPU experiments were independently reproduced here.
- Phase C computes utility from prior aggregates for p=0,7,8,9. The expansion synthesis references earlier results. Per-query uncertainty across p=0..10 and the requested tie decomposition remain outstanding.
- Webis-Touché 2020 was new to this programme. One normalized query overlapped Quora. The report covers a sampled 50,000-document corpus with judged positives included. For p=9 the reported utility gain is +0.04123, dormant Hit@10 is 45.31% and the maximum one-sided upper loss bound is 10.334%. Both adoption gates failed. Even zero losses in 49 independent trials gives 1−0.05^(1/49) ≈ 5.93%. Reusing queries over five seeds does not create five independent samples. Registration and results first appear in the same commit, so Git alone cannot establish prior timing.

## Round 212 | Fifteen investigations for Nick

### A. Publication and truthful reads

1. Reproduce the five Windows traces through v211 on Linux. Require the uninterrupted values, revisions, ordered IDs, journal, charges, proposal status and ledger after two retries.
2. At before_ckpt_meta, complete the verified pending operation across all stores. Require exactly one v2 journal event, committed fact 3 revision 1 and two total charges.
3. At after_idx_save, reconstruct the missing publication from independently verified durable operation data. Refuse a mismatched operation without mutation.
4. At after_journal, finish proposal and replay bookkeeping without appending again. Recover the original acknowledgement on every identical retry.
5. Before checkpoint replacement, distinguish a verified old checkpoint with a pending successor from unrelated damage. Test both and preserve evidence on refusal.
6. Gate current reads on coherent publication. Pause at each boundary and allow only an intact committed snapshot or an empty documented refusal. Include genuine untouched revision-zero facts.
7. Repeat 100 seeds per actual boundary with a competing writer, process exits and lost acknowledgements. Save per-trial state and independent legal histories. Target zero illegal outcomes in 500 trials.

### B. Serving and numerical correctness

8. Require authoritative SQLite digest and identity fields. Test missing, empty and inconsistent fields plus normal startup. Verify refusal without returned IDs.
9. Validate raw origin, digest, refusal fields, ordered channels and revisions against independent expected responses. Require all four Windows negative controls to fail and clean responses to pass.
10. Repeat 64,000 reads over two stores with all seven nonempty combinations of generation, membership and authorization changes. Record commit intervals, counts and availability separately per transition.
11. Measure populated cache ownership, peak memory, evictions and invalidation across 32, 64, 128 and 256 MiB budgets. Verify no residual allocations after teardown.
12. Separate certainty of top-ten membership from certainty of order. Refine overlapping interior intervals. Repeat the synthetic pair, query 478824, cutoff ties and sparse masks against full FP64 with global-ID ties. Count conversions.

### C. Retrieval and economics

13. Commit a fresh external protocol before evaluation. Target at least 500 baseline hits, audit normalized overlaps and preserve disjoint results. Keep the 5% and 1% decisions separate.
14. Save per-query, per-seed outcomes for p=0..10 across all eight weights. Bootstrap paired changes by query. Split nested-corpus gains and losses into new positives, tie effects and displacement of existing results.
15. Time 1,000 actual authenticated 7+3 calls at each of 57,638 and 100,000 documents with rotating permissions. Independently verify every response and report cold, warm and invalidation p50/p95/p99, throughput and peak memory.

Start with items 1–7. Keep one frozen worker across phases and report experiment completion separately from each adoption decision.
