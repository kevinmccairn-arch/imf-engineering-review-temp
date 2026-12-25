# Arrhetos review for Nick

Reviewed [b7e0029](https://github.com/Stratum-Research-Group/Arrhetos/tree/b7e0029aceadc6a325d83a0f8d8b7909d223a616) · [Reproduce the findings](Arrhetos-review-checks.py)

Nick,

I reproduced the published tuple’s numerical result of **5.513890626853**. The separation between fast screening, high-precision evaluation and independent checking is worth keeping. I’d spend the next development cycle on two questions. Can the verifier reject a plausible but invalid certificate? Can another researcher account for every candidate the search discarded?

The first question has a concrete failing example. The second is the main obstacle to claiming an exhaustive optimum.

## 1. Make the verifier derive the mathematics from the tuple

**Priority 0 · [tools/verify.py](https://github.com/Stratum-Research-Group/Arrhetos/blob/b7e0029aceadc6a325d83a0f8d8b7909d223a616/tools/verify.py#L129-L159)**

I replaced one of the 30 quotients in a copy of the published certificate. The replacement repeats the symbol valued 19 four times in the numerator and the symbol valued 9 four times in the denominator. I recalculated the downstream intervals, integrals, c2 and μ in memory. The verifier accepted **3.085850961882** with all 20 checks passing. This is a deliberately invalid test value. It has no standing as a bound on ζ(3).

The verifier recomputes the arithmetic, but takes the symbol map, quotients and pairings from the same file it checks. A mistake in the generator can therefore survive verification. Checking the list length alone would miss this example.

**First pull request**

1. Require eight positive integers, both relations, positive primed values, finite numeric fields and a declared certificate type. Require μ for a measure certificate. [The current branch](https://github.com/Stratum-Research-Group/Arrhetos/blob/b7e0029aceadc6a325d83a0f8d8b7909d223a616/tools/verify.py#L244-L247) silently skips two checks when μ is missing.
2. Reconstruct the 16 symbol values from the tuple. Independently derive the full level-4 set and admissible pairings from the group generators. Compare normalized multisets so ordering is immaterial and multiplicities are preserved. Reject duplicates and substitutions before integration. Use only the reconstructed data in the calculation.
3. Separate mathematical consistency from the optional benchmark. For example, make `--require-below 5.513891` an explicit CLI option. The valid smaller-box results can then pass consistency checks while failing the benchmark when requested.
4. Turn the examples below into automated tests. Include a valid permutation of the quotient list and invalid changes to a symbol, pairing and quotient. Require a specific diagnostic for each rejection.

| Input | Observed on this revision | Required for a measure certificate |
|---|---|---|
| Published certificate | 20/20, exit 0 | Accept |
| Same file without μ | 18/18, exit 0 | Reject missing μ |
| Substituted quotient with recalculated fields | 20/20, exit 0 | Reject invalid quotient |
| Boxes 8, 12 and 16 | Only the published threshold fails | Accept by default |

## 2. Keep every solver failure available for replay

**Priority 0 · [arrhetos/fast.py](https://github.com/Stratum-Research-Group/Arrhetos/blob/b7e0029aceadc6a325d83a0f8d8b7909d223a616/arrhetos/fast.py#L205-L239) · [tools/census.py](https://github.com/Stratum-Research-Group/Arrhetos/blob/b7e0029aceadc6a325d83a0f8d8b7909d223a616/tools/census.py#L99-L111)**

For `(1,3,2,3,8,7,7,7)`, a cold call to `measure_fast` returned `None`. Retrying with exterior start `(-0.2,-10,-0.05)` yielded the following result.

| Quantity | Value |
|---|---:|
| Exterior point | (−38.0784414, −0.3788298, −0.1025813) |
| Maximum absolute exterior gradient component | 5.25 × 10⁻¹⁵ |
| c₀ | 12.7721450 |
| c₂ | 21.8471712 |

This tuple fails c₀ > c₂. The retry explains why it can be excluded numerically. The original solver failure alone could not establish that. The fast path also reuses the last successful points, so a different ordering or shard boundary can change the starting conditions.

The four box-24 shard files sum to the [reported totals](https://github.com/Stratum-Research-Group/Arrhetos/blob/b7e0029aceadc6a325d83a0f8d8b7909d223a616/out/census_B24.json). Only the summary counts survive for failed solves.

| Box 24 outcome | Representatives |
|---|---:|
| Passed the numerical filter | 412,228 |
| Stationary-point search failed | 8,552 |
| Other filter rejections, by subtraction | 930,662 |
| Total visited | 1,351,442 |

**Second pull request**

- Write unresolved tuples to a replay file with the failed stage, starting points, residuals and shard ID. Distinguish solver failure, nonfinite arithmetic and a nonpositive gap.
- Retry from deterministic alternative starts, then use a high-precision fallback. The Decimal implementation currently shares many starts with the float path. Increasing precision alone may repeat the same failure.
- Rerun box 24 with logging enabled to recover the missing tuple identities. Test the same small box in forward, reverse and sharded order. Compare final classifications by tuple.
- Publish unresolved counts alongside each minimum. For an exhaustive claim, resolve every remaining case or establish a rigorous bound excluding it from contention.

## 3. Make incomplete or duplicated searches detectable

**Priority 1 · [tools/merge.py](https://github.com/Stratum-Research-Group/Arrhetos/blob/b7e0029aceadc6a325d83a0f8d8b7909d223a616/tools/merge.py) · [tools/census.py](https://github.com/Stratum-Research-Group/Arrhetos/blob/b7e0029aceadc6a325d83a0f8d8b7909d223a616/tools/census.py#L124-L143)**

The merger takes the first shard’s box and sums every input. Supplying one file twice doubles its contribution. The output lacks the h ranges needed to detect a missing interval. The checked-in box-24 totals reconcile, but adding totals cannot establish coverage.

Store the inclusive h range, box, source revision, numerical settings and run ID in every shard. Require the merger to check that the ranges cover 1 through B exactly once. Reject mixed configurations. Add tests for a duplicate, a gap, an overlap and a mixed-box merge. For a small B, compare the complete canonical tuple set with a simple brute-force enumerator.

The census rounds μ to 11 decimal places for deduplication and the merger uses 12. Both discard ties. Keep tuple identity and Φ-orbit identity separately from displayed μ. Retain all contenders near the cutoff for high-precision comparison. This also makes it possible to audit the claim that every minimizer belongs to one orbit.

## 4. Give the published claim a clear evidence standard

**Priority 1 · [RESULTS.md](https://github.com/Stratum-Research-Group/Arrhetos/blob/b7e0029aceadc6a325d83a0f8d8b7909d223a616/RESULTS.md#L6-L41)**

Suggested wording for the current release:

> Across the reported boxes through B = 24, no successfully evaluated candidate improved on 5.513890627. The published value first appears in the reported B = 19 run. At B = 24, the stationary-point solver left 8,552 representatives unresolved.

For a rigorous numerical bound, enclose the relevant stationary points with interval Newton or a comparable validated method. Bound the digamma remainder and propagate outward-rounded intervals through c₀, c₁, c₂ and μ. Check that the lower endpoint of c₀ − c₂ is positive before division. For a strict published threshold, compare it with the upper endpoint of μ. A proof of box optimality additionally needs sound exclusions for every discarded competitor and a justification for the symmetry reduction.

## 5. Speed up repeated work after the checks are in place

**Priority 2 · [arrhetos/fast.py](https://github.com/Stratum-Research-Group/Arrhetos/blob/b7e0029aceadc6a325d83a0f8d8b7909d223a616/arrhetos/fast.py#L46-L104)**

The grid is already cached by maximum value. Cache the table of floors on that grid too. For each maximum B, build a row for each possible symbol value from 0 through B. Each tuple then selects 16 rows.

```python
# Once per grid
floor_table = np.floor(np.arange(B + 1)[:, None] * mids[None, :])
# Inside omega_ints
F = floor_table[np.asarray(vals, dtype=np.int64)]
```

On this machine, a B = 24 grid had 180 cells and the float64 table used 36,000 bytes. In a small timing test using a fixed 16-value vector, 20,000 constructions took 65.5 ms versus 24.7 ms for lookup, best of three. That is **about 2.65× for this operation only**. Measure end-to-end throughput before adopting it. Check every cached row against rational cell midpoints, then compare classifications and finalists on the same box. Also skip evaluating digamma at zero when constructing the unused first weight to eliminate the observed divide-by-zero warning.

## Reproduce the review

Use the linked Arrhetos revision with Python 3.10+ and NumPy installed. Run these commands from the Arrhetos root, replacing the last path with the location of the companion script in your review checkout.

```sh
python tests/test_group.py
python tools/gate3.py
python tools/verify.py certs/rv_published.json
python ../imf-engineering-review-temp/Arrhetos-review-checks.py
```

The companion script uses in-memory certificate copies and reports the current behavior. Its own exit status is informational. It does not edit the supplied certificates. The invalid example deliberately reuses verifier arithmetic to isolate the unchecked input assumptions.

I ran the group test, reproduction script, all eight supplied certificates and the companion diagnostics. I checked the box-24 shard totals and timed the floor-table operation. I did not rerun the full census or independently prove the underlying theorem.

**My recommendation** is to merge the verifier tests and replay logging first. Both changes make the next expensive census more useful, even if the winning tuple never changes.
