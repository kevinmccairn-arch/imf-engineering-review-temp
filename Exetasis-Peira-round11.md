# Exetasis-Peira | Round 11 research recommendations for Nick

[Project review](Exetasis-Peira.md) · [Round 10 report](https://github.com/Stratum-Research-Group/Exetasis-Peira/blob/603577e64395279652ee1bffff2dc05e644166e1/docs/research-round10.md) · [Implementation](https://github.com/Stratum-Research-Group/Exetasis-Peira/blob/603577e64395279652ee1bffff2dc05e644166e1/research_round10.py) · [Results](https://github.com/Stratum-Research-Group/Exetasis-Peira/blob/603577e64395279652ee1bffff2dc05e644166e1/runs_v3/research_round10/results.json)

Nick, I would start with **Q5 for the mathematics** and **Q1 for the engineering**. Round 10 gives us a way to rank inversion risk and a useful noisy retrieval benchmark. The next questions are how accurately we can predict failure on a new model and when associative memory earns its storage cost. These are proposed experiments for Exetasis-Peira only.

## Q1. When does associative memory beat quantized retrieval?

A normalized 16-dimensional key fits in 16 bytes using signed INT8 coordinates rounded after scaling by 127. With four float64 values, each record takes 48 bytes. An 8 KiB payload holds 170 records, compared with 51 for float64 keys.

In an independent CPU check at 256 associations, the following methods saw the same queries across four seeds and 4,096 episodes per noise level. The INT8 threshold was selected on separate validation data for each noise level. The hybrid used the Round 10 threshold of 0.25. Lower reconstruction MSE is better.

| Query noise | Full-key hybrid | INT8 FIFO with float64 values |
|---:|---:|---:|
| 0.05 | 0.696 | 0.338 |
| 0.10 | 0.847 | 0.341 |
| 0.20 | 0.980 | 0.521 |

Give every method the same tuning budget. Compare full-key float64 FIFO, INT8, packed INT4, product quantization, quadratic memory, mixed features and a quantized-cache hybrid. Sweep 128–16,384 associations and 2, 4, 8 and 16 KiB. Include absent queries and a setting where noise is unknown at inference.

Report MSE, coverage, wrong matches among accepted queries, false acceptance given an absent key, latency and throughput. Count metadata and report shared projections and codebooks separately. Identify where the hybrid first wins on held-out data, if anywhere.

## Q2. Can key statistics predict the best linear fraction?

For unit keys and a normalized even quadratic map, use

$$
\psi_\alpha(k)=[\sqrt{\alpha}\,k,\sqrt{1-\alpha}\,\phi_2(k)].
$$

The antipodal inner product is $1-2\alpha$. At $\alpha=0.5$ opposite keys are orthogonal. Interference from other keys can still move the MSE optimum.

Sweep the full interval from 0 to 1, including 0.3 and 0.5. Hold total feature width fixed. Vary antipodal frequency, covariance, clustering, load and query noise. Shuffle write order and repeat across projection seeds. Compare a mixture chosen from observable key statistics against a fixed mixture and a validation-tuned mixture on unseen distributions.

## Q3. How should the memory budget be split?

Choose cache slots $C$, bits per key coordinate $b$, bank width $D$ and match tolerance $\tau$ jointly. With float64 values and bank weights, the payload constraint in bytes is

$$
C\left(\left\lceil b d_k/8\right\rceil+8d_v\right)+8d_vD\le B.
$$

Include both $C=0$ and $D=0$ explicitly. Round 10 left one bank feature at 51 slots. Record how often the cache actually answers at each noise level. Use shared projection prefixes across widths and repeat with independent projections. Select on validation episodes, lock the policy, then test on fresh streams with changing locality and noise. Report the loss relative to the best fixed policy and the cost of changing allocations.

## Q4. When is covariance adaptation worth its state?

Round 10 reported MSE of 0.9505 for the ambient-dimension schedule and 0.9478 for full recursive least squares (RLS). The latter used 2,560 bytes versus 512 for the basic weight matrix. The online effective-dimension estimator also stores a covariance matrix.

Compare diagonal, block-diagonal, low-rank and full RLS against the scalar schedules at equal total state budgets. Test exact rank-four subspaces separately from the Round 10 case with background variance 0.05. Include abrupt switches, continuous rotation, recurring subspaces and changes in intrinsic dimension. Measure adaptation time, recall on earlier subspaces, update latency and paired uncertainty across seeds.

## Q5. Can the inversion law predict failure on unseen models?

Among 13 observed failures, the Round 10 squared Pearson correlation was **0.9283**. Applying the formula directly gave **0.0640** for $1-\sum(y-\hat y)^2/\sum(y-\bar y)^2$, with mean absolute error of **12,456 steps**. The first statistic measures association. The second tests the predicted horizons against the recorded checkpoints. Seven runs ended without observed failure, and the checkpoints only coarsely locate failures.

Compare the original prediction with a calibrated model

$$
\widehat T=\frac{a\ln(1/\epsilon)+b}{|\lambda_{\min}|}.
$$

1. Train at least 20 models with multiple trajectories each. Split by model before fitting either coefficient. Keep all precisions and trajectories from each model in the same split.
2. Estimate the exponent from a fixed prefix ending before the prediction window. Round 10 used 16,384 steps even for failures seen at 8,192. Report early failures separately.
3. Compare float32, float64 and genuine arbitrary precision. Log inverse-solver residuals and repeat with tighter convergence tolerances to separate solver error from roundoff.
4. Save each checkpoint MSE. Define failure in advance, refine the first crossing of 0.01 and check for later recovery. Use interval censoring for bracketed failures and right censoring for runs that end before failure.
5. Compare both formulas with a precision-only baseline. Report held-out calibration, prediction interval coverage, absolute error for observed events and a censoring-aware score across all runs. Bootstrap by model.

The practical test is whether a new model can be assigned a useful inversion horizon before it fails. Publish per-run records, seeds, split assignments, fitted coefficients and artifact hashes so another reviewer can reproduce that decision.
