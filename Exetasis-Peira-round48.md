# Exetasis-Peira | Round 48 research recommendations

Round 48 has run. See the [audit and Round 49 priorities](Exetasis-Peira.md) for measured outcomes. The displacement limits below are proposed review criteria evaluated retrospectively.

**Can a frozen memory recover an old answer on demand while keeping the current answer within a declared tolerance?** Start with this question. Round 47's complementary projector removed 91.3% of excess static error at 640 updates but retained only 33.3% of the original recovery gain. Comparing both methods at full strength leaves the trade-off unresolved.

[Round 47 source results](https://github.com/Stratum-Research-Group/Exetasis-Peira/blob/c26239d/runs_v3/research_round47/results.json) · [Independent review](Exetasis-Peira.md) · [Numerical check](Exetasis-Peira-tests/round48_lambda_check.py) · [Check output](Exetasis-Peira-tests/round48_lambda_check.txt)

## 1. Critical — Matched-recovery reactivation

### 1A. Measure the entire curve

Freeze the experts, routing weights and projectors after 8, 64, 256 and 640 post-erasure updates. Use row-vector outputs. Let $Q_0$ and $Q_1$ be orthonormal bases for the old and protected output coordinates. Use them to score the experiment. Keep the true bases hidden from the learned restoration methods.

$$
D=(y_{\mathrm{restored}}-y_{\mathrm{active}})P,\qquad
y_\lambda=y_{\mathrm{active}}+\lambda D,\quad 0\leq\lambda\leq1.
$$

Compare these corrections on identical snapshots and queries.

| Method | Correction to interpolate |
|---|---|
| Naive restoration | Mixed snapshot/current output minus active output |
| Complementary restoration | Round 47 complementary output minus active output |
| Weights only | Restore the old mixing weights while keeping current projectors, then subtract active output |
| Learned projection | Project the naive correction through the estimated dormant projector |
| Oracle | Project that same correction through $Q_0Q_0^\top$ to check the achievable isolation |

For the first three rows take $P=I$ because the method already defines its output. Include zero strength as the common baseline. Sweep 0 to 1 in increments of 0.01. Record all points, including those that make recall worse. Confirm each call leaves the frozen state unchanged and that a subsequent ordinary query returns its original answer.

### 1B. Derive the best strength under a protection budget

For each coordinate group $j$, let $t_0$ be the old target in dormant coordinates and $t_1$ the current target in protected coordinates. For each query define

$$
e_j=y_{\mathrm{active}}Q_j-t_j,\qquad d_j=DQ_j.
$$

Average over the same queries and coordinates to form $a_j=\operatorname{mean}(e_j d_j)$ and $b_j=\operatorname{mean}(d_j^2)$, with elementwise products. Expanding the squared error gives

$$
E_j(\lambda)=E_j(0)+2a_j\lambda+b_j\lambda^2.
$$

Maximise old-target recovery $G(\lambda)=E_0(0)-E_0(\lambda)$ subject to both

$$
E_1(\lambda)-E_1(0)\leq\epsilon,\qquad
\operatorname{mean}(((y_\lambda-y_{\mathrm{active}})Q_1)^2)=b_1\lambda^2\leq\eta.
$$

The first limit protects accuracy. The second protects the output itself. A correction can move an answer substantially while improving its average error.

For nonnegative budgets and $b_1>0$, the largest allowed strength is

$$
L=\min\left(1,\sqrt{\eta/b_1},
\frac{\sqrt{a_1^2+b_1\epsilon}-a_1}{b_1}\right).
$$

If $b_1=0$, set $L=1$. For $b_0>0$ choose

$$
\lambda^*=\min\left(L,\max(0,-a_0/b_0)\right).
$$

Choose zero when $b_0=0$. The formula assumes a fixed correction independent of strength. Recompute the curve directly if a gate or normalisation changes with strength.

**Worked synthetic example.** For $a_0=-1$, $b_0=1$, $a_1=0$, $b_1=0.25$, $\epsilon=0.04$ and $\eta=0.01$, the output-displacement limit caps strength at 0.20. Recovery is 0.36 MSE units and protected displacement is 0.01. The linked script checks this example, boundary cases and random coefficient sets. These checks validate the calculation only.

### 1C. Make the comparison fair

As a proposed starting point, set each budget to 1% of the active validation Q1 MSE. Also report 0%, 5% and 10% sensitivity runs. Set absolute tolerances in advance if the baseline is zero. Choose a single strength per method, delay and budget on validation data. Lock it before evaluating held-out queries. The formula uses labelled targets and is a calibration procedure, not a live recall policy.

Plot recovery against both excess Q1 MSE and protected displacement. At common recovery levels compare the smallest disturbance each method achieves. Mark unreachable levels explicitly. For a candidate to pass, require positive held-out recovery and upper paired confidence limits within both budgets. Report per-query tail errors as well. A mean guarantee cannot protect every query.

## 2. Critical — Empirically matched memory controls

**2A. Match the signal.** Train exposed, erased and unrelated-mapping banks on identical inputs, noise draws, update schedules and durations. Before erasure centre and rescale the unrelated Q0 mapping on training examples to match each original coordinate's mean and variance. Preserve Q1. Save achieved variance ratios and covariance discrepancies for each seed. Flag degenerate coordinates.

**2B. Separate recall from relearning.** Split document IDs into stream, reader-fit, validation and final-test pools before fitting SVD on stream documents alone. Compare restored routing without labels, frozen-expert ridge readers, an input-only reader and a shuffled-label control. Give supervised readers identical label budgets and tuning opportunities.

**2C. Interpret recovery.** If only fitted readers recover old answers, report decodability. If restoring saved routing succeeds without new labels and passes both protection limits, report controlled reactivation for the tested mapping. Track how both effects decay with delay.

## 3. High — Frequency-aware autonomous retention

**3A. Test changing periods.** Run streams with periods 30, 45, 60, 90 and 120 in increasing, decreasing and random order. Maintain continuous phase across transitions. Include stationary noise, nonperiodic drift and reversals to expose false detections.

**3B. Compare a causal selector.** Estimate periodicity using only past changes in the estimated projector. Compare fixed 0.70, fixed 0.85, four-count delay, fast periodic and a selector that falls back to four-count delay when periodicity is uncertain. Keep the true schedule hidden. Verify that changing a future suffix leaves earlier decisions unaffected.

**3C. Decide whether switching helps.** Report mean and worst-window overlap, phase lag, detection delay, false switches and execution time. Freeze selector thresholds before testing unseen periods and noise levels. Prefer a simpler fixed policy if switching adds cost without a reliable benefit.

## 4. High — Scientific contradiction diagnosis

**4A. Vary wording independently of topic.** Sample several independently reviewed irrelevant passages per claim from both scientific and general prose. Match lengths, exclude every annotated document for that claim and use meaning-preserving paraphrases with and without negative wording. Include empty evidence as a diagnostic. Retain genuine support and contradiction pairs as positive controls.

**4B. Preserve the evidence trail.** Save unique claim and passage IDs, selected spans, labels, logits, polarity markers and verdicts. Keep the sentence selector fixed. Count newly introduced contradictions separately from persistent ones. Have reviewers assess disputed relevance without seeing predictions.

**4C. Test a relevance check.** Compare raw NLI with an abstaining relevance check at matched coverage. Report false contradictions on irrelevant passages alongside missed genuine contradictions. Resample by claim and passage to account for repeated examples. A lower error count achieved solely by abstaining more is insufficient.

## Deliverables

Publish per-seed and per-claim records, split identifiers, code revision, configuration, result hashes and paired uncertainty intervals. Include the recovery curves, the protected-output tail errors and a table of failed constraints. Report external-data gaps separately so the offline experiments can proceed.
