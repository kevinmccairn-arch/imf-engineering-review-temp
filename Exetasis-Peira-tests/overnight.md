# Exetasis-Peira overnight experiments for Nick

**Round 93 update.** Add `--round93 --out overnight-r93` in place of `--out overnight-nick` to test the normalized learner. The default preserves the Round 92 baseline. To resume an existing Round 92 run made with the original file, keep using the [original script](https://github.com/kevinmccairn-arch/imf-engineering-review-temp/blob/9a2f375/Exetasis-Peira-tests/overnight.py) because resume checks the script digest. The ledger test covers rejected commits only. See the [Round 93 checks](round93_check.txt) for the additional feedback test.

These six diagnostics supplement [Round 93](../Exetasis-Peira.md). They use the Round 92 code at 1cdaf3c, CPU NumPy and generated inputs. No downloads or changes to the source checkout are needed. The [runner](overnight.py) executes the pinned module files from Git. Use a trusted checkout containing that commit, Python 3.10+ and NumPy.

From the review repository root, with both repositories in the same parent directory, run

```sh
python Exetasis-Peira-tests/overnight.py ../Exetasis-Peira --out overnight-nick --seeds 10000 --hours 8
```

Adjust the checkout path as needed. If copying just the script into a working Exetasis-Peira checkout, run `python overnight.py . --out overnight-nick --seeds 10000 --hours 8`. Use one process per output folder. The first limit reached ends the run, with the clock checked between evaluation seeds. It may finish well before morning. Allow room for 10,000 small JSON files. Repeat the same command after interruption. Completed seeds are reused and the time allowance restarts. Use a new folder after changing Python, NumPy or the script.

Read **summary.json** and **fixed.json** first. Keep meta.json, thresholds.json and the per-seed records for paired comparisons. The pilot used 100 trajectories, including a resume after 12. The full run extends those seeds. For a genuinely new confirmation use a disjoint evaluation range in a separate script and folder. The calibration IDs are 0–599 and the default evaluation IDs start at 1000. These are synthetic diagnostics, not deployment estimates.

[100-seed pilot](overnight-pilot.json) · [Deterministic checks](overnight-fixed.json)

## Six experiments already implemented

### 1. Critical — Find the learner's stability boundary

The same rank-eight linear mapping reverses after 192 of 384 steps. Both inputs and targets are scaled together. Median final-64 error divided by scale was **0.103 at unit scale and 44,766 at double scale**. All results were finite. A NaN check misses this failure.

The initial and challenger fits use a fixed 0.9 step. For a repeated row the residual multiplier is $1-0.9\|x\|^2$, whose magnitude exceeds one above $\sqrt{2/0.9}$. That predicts a mechanism to test, not an exact threshold for the whole stream. Sweep 1.3–1.7 in 0.05 increments. Compare fixed steps, explicit unit normalization and a step divided by squared input norm in both fits. Require bounded peak and late errors and report any loss on the unit-scale control. Establish the allowed input range if the API requires normalized vectors.

### 2. Critical — Measure the cost of repeated recall attempts

Each trajectory has sixteen 128-row windows with stride 32. At change strength 0.30 the statistic accepted the wrong model **9/100** times at first look and **71/100** at least once. Among genuine trajectories 26/100 had a rejection somewhere. The runner tests a hypothetical retry policy on T alone. It does not assume the live gate retries.

Compare one decision, two consecutive passes, a maximum retry count and confirmation using fresh evidence. Calibrate on trajectories, count errors once per trajectory and measure time to genuine recall. Seek under 5% wrong restores per episode while retaining over 95% genuine recall. Bootstrap whole trajectories.

### 3. High — Test whether extra projection directions earn their cost

At 90 degrees the wrong model passed **97/100** single-axis checks and **0/100** two-axis checks. At zero degrees the second direction increased wrong passes from 9 to 13. Both rules have their own null threshold. The pilot supplies both axes, including the exact perpendicular direction. This is an optimistic reference.

Estimate one, two, four and eight directions using independent replicates. Include unobserved directions and compare the maximum statistic with the public matrix gate at matched genuine recall. Charge all replicate observations and report worst-angle error, elapsed time and memory.

### 4. High — Check whether frequent facts control rare facts

Two facts receive opposite-quality proposals in a 90/10 stream with immediate feedback after each prediction. Mean rare-fact squared error was **0.2482 shared, 0.0074 local and 0.0452 fixed**. Common-fact error stayed near 0.252 with either learned policy. Local uses separate instances, so this pilot does not equalize storage.

Compare global, local and partially pooled weights at 10, 100 and 1,000 facts with delayed feedback and a 25% audit cap. Reverse which group is reliable midway. Plot rare-fact error against total bytes, including version metadata. Require improvement on rare facts without a material common-fact regression.

### 5. High — Bound version history growth

With four facts and rejected commits only, compact JSON grew from **8,253 bytes at 1,000 decisions to 989,261 bytes at 100,000**. Reload still rejected a duplicate. This measures serialized state only.

Compare full ID sets with per-fact committed watermarks and a bounded exception set for out-of-order feedback. Test unseen late feedback separately from duplicate commits. Replay every decision against the original implementation including reloads. Reject a compact policy on any duplicate update or lost valid feedback. Document any maximum delay it requires.

### 6. Medium — Distinguish weak evidence from a zero residual

Scaling the same residual by one millionth preserved T at 1.890. At one ten-millionth the absolute energy guard returned zero. Exact zero also returned zero. The distinction matters when downstream logic reads a low score as evidence for restoration.

Sweep residual units and noise floors. Compare the current rule, a relative guard and explicit insufficient-evidence abstention. Report acceptance, abstention and error separately. Keep a true exact-match control and require equivalent decisions when only measurement units change.

## Four further experiments for Nick to implement

These are additional research questions. The command above runs items 1–6 only.

| Priority | Question | Design and decision |
|---|---|---|
| Critical | Can biased audit selection teach the wrong blend? | Pair uniform, surprise-only and 10% randomized exploration within a 25% total audit budget. Log selection probabilities before feedback. Evaluate all events with hidden truth on 100 streams. Compare weighted and ordinary updates by rare-fact error and effective sample size. |
| High | Does an interrupted challenger ever finish? | Inject surprise bursts every 8, 16, 32 and 64 steps into a 4,096-step stream. Compare current resets with a protected evaluation interval. Record abandoned fits, longest gap between completed evaluations, false replacements and recovery time over 50 seeds. |
| High | Can the system recover after a genuine correction is reversed? | Generate A → B → A and A → B → C streams with identical early evidence and delayed retractions. Compare rollback, explicit revalidation and relearning. Measure stale answers, collateral damage and steps to recover over 100 paired streams. |
| High | How much real evidence is needed to estimate the noise axis? | Fix 1,024 observations per episode. Spend 16, 32, 64, 128 or 256 pairs on calibration and the remainder on distinct queries. Reuse calibration across 1, 4 or 16 episodes with rotating axes. Report errors and total cost against known-axis and uncalibrated controls. |

For the morning review, retain failures, denominators and seed IDs. Report the pilot and its extension as one sample. Keep the existing Round 93 independent embedding, write policy, integration and checkpoint tests on their own schedule.
