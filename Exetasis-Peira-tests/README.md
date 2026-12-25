# Exetasis-Peira | Independent test archive

[IMF recommendations](../Exetasis-Peira.md#round-4-recommendations-for-imf) · [Experiment report](Review.md) · [Median results](tables.md) · [72 individual measurements](all.csv)

The immediate question was whether the same decoder can recover a four-coordinate signal after the delay changes. In the clean CPU runs, median cosine fell from 0.9997 at 64 steps to −0.045 at 65,536. The fixed orthogonal control also lost recall despite perfect conditioning. These are independent retrainings with synthetic signals. Nick's per-token Round 4 study used a different configuration.

## Find a test

| Question | Code | Recorded output |
|---|---|---|
| Does the published energy result distinguish the unit clutch from Verlet? | [Paired replay](verlet_replay.py) | [500 starts per method](verlet_replay.txt) |
| Do the ledger, viewer, gate, energy, frequency and Hessian checks reproduce? | [Reconstructed review probes](review_checks.py) | [Windows CPU results](checks.txt) |
| Do the singular-value formula and broadband phase estimates hold? | [SVD and phase checks](math_checks.py) | [Numerical errors](math_checks.txt) |
| Can both Hamiltonian updates train? | [Training pilot](ham.py) | [Checkpoints every ten updates](ham.csv) |
| Does recall survive a changed delay? | [Train](train.py), [PyTorch cell](direct.py), [NumPy recurrence and control](roll.py) | [Direct adaptive](direct.csv), [NumPy comparison](retention.csv) |
| Does the sensitivity calculation match autograd? | [First clean batch, seed 0, step 64](verify.py) | [Four directional singular values](verify.txt) |
| How are the tables assembled? | [Summary](summary.py) | [Combined rows](all.csv), [medians](tables.md) |
| What does matched accuracy cost? | [Forward and backward benchmark](timing.py) | [CPU only](timing.txt) |
| Do upstream results and script hashes agree with the manifests and metadata? | [Git object verification](upstream_hashes.py) | [Five revisions](upstream_hashes.txt) |

The original Windows test discovery at 46a0445 had 28 passes, one SVG assertion failure and two import errors because PyTorch was then unavailable. That historical count is separate from the later CPU tests. The original console log was unavailable. The reconstructed probes write only to a temporary directory for the ledger and viewer. A printed FAIL in the complex gate and mismatched Windows SVG digest document upstream behavior.

## Replay in a disposable copy

Use Python 3.12, NumPy 2.3.5 and PyTorch 2.8.0 CPU. Clone [Exetasis-Peira](https://github.com/Stratum-Research-Group/Exetasis-Peira) with full history at 87b9b9bf6794fb97fd5acf0912a3dd4042858b29. The independent training report references 1ecfdd6. The clutch files were unchanged through Round 4. Use a separate copy of this folder because scripts regenerate files in the current directory. The following PowerShell example starts in that copy with the source clone beside it.

~~~powershell
$env:PYTHONPATH = (Resolve-Path ../Exetasis-Peira).Path
$env:OPENBLAS_NUM_THREADS = "1"
python upstream_hashes.py ../Exetasis-Peira
python review_checks.py
python math_checks.py
python verlet_replay.py
python verify.py
python summary.py
~~~

The six NPZ checkpoints contain numeric cell and decoder parameters and synthetic evaluation arrays. Files adaptive0 through adaptive2 use the batch-mean gate. Files orth0 through orth2 use a fixed gate of 0.5 in the orthogonal recurrence. The saved test array is an adaptive forward check. Use roll.py for the orthogonal evaluation. Load with NumPy and allow_pickle=False.

For a full retraining, run the following sequence. Skip train.py to reuse the supplied weights. The adaptive direct run and the NumPy reconstruction can diverge at long delays under rounding. The combined table uses the actual PyTorch cell for adaptive rows and the NumPy control for orthogonal rows. Sensitivity is the derivative of all final states with respect to the first sample's four signal coordinates. It does not measure the entire batch Jacobian.

~~~powershell
python train.py
python roll.py
python direct.py
python verify.py
python summary.py
python ham.py
python timing.py
~~~

For a separate GPU experiment, timing.py --cuda requires the upstream compiled CUDA library. No GPU measurements are claimed in this folder. The timing file lists dimension, batch size, substeps (zero means matrix exponential), median milliseconds, endpoint error, energy error, gradient error and the combined pass flag.

[MANIFEST.sha256](MANIFEST.sha256) covers this folder except itself. Hash text as LF on every platform. The upstream checker reads raw Git objects to avoid checkout newline differences. Matching digests verify file identity, not experimental validity.
