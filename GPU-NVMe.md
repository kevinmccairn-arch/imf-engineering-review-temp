# IMF GPU and NVMe engineering review

**Decision** — Prioritize correct incremental decoding for interactive use. Keep frequently used weights resident. Build a measured storage pipeline for startup, switching models and workloads whose active weights exceed memory. Spend time tuning queue polling only if storage still limits the application.

Reviewed [IMF at 98212c3](https://github.com/Stratum-Research-Group/imf/tree/98212c3e74721ef71eede6bd7df7615f55dafb52). This is a source and benchmark-artifact review of the foundation serving path, selected NextGen paths, recurrent kernels, checkpoint loading and storage benchmarks. I recalculated the ratios from the saved JSON. The figures below are IMF's RTX 5060 Ti results or labeled calculations. No new CUDA, SSD throughput or trained-model measurements were made.

## 1. Where the time goes

| Workload | First suspect | First experiment | Success measure |
|---|---|---|---|
| Warm interactive streaming | Replaying the prefix, Python loops and CPU waits | Shared incremental decoder with all required state | Equal logits within precision tolerance, lower p95 inter-token time |
| Long prefill | Sequential state updates and full output projection | Stateful tiled scan and last-position head | Lower time to first token at fixed prompt length |
| Concurrent serving | Per-request work and expert dispatch | Continuous batching with bounded wait and grouped expert operations | More output tokens/s within a latency budget |
| Cold start or switching | Hash pass, tensor copies and model materialization | Read and verify contiguous chunks once, overlap upload | Cold start time and peak host/device memory |
| Model larger than device memory | Repeated expert transfers | Cache by measured reuse and avoid unnecessary reads | Bytes fetched per token, deadline misses and p99 latency |

Follow the [foundation loader](https://github.com/Stratum-Research-Group/imf/blob/98212c3e74721ef71eede6bd7df7615f55dafb52/scripts/serve_openai_compatible_api.py#L321-L390), [streaming loop](https://github.com/Stratum-Research-Group/imf/blob/98212c3e74721ef71eede6bd7df7615f55dafb52/scripts/serve_openai_compatible_api.py#L724-L762), [non-streaming loop](https://github.com/Stratum-Research-Group/imf/blob/98212c3e74721ef71eede6bd7df7615f55dafb52/scripts/serve_openai_compatible_api.py#L1345-L1383) and [NextGen path](https://github.com/Stratum-Research-Group/imf/blob/98212c3e74721ef71eede6bd7df7615f55dafb52/scripts/serve_openai_compatible_api.py#L1195-L1309) separately. The foundation loader builds a resident model. I found no call to the C++ weight streamer in that decoding loop. A faster disk can improve startup while leaving steady-state generation unchanged. The other routes already use some incremental state, so the same improvement cannot be claimed for every endpoint.

## 2. GPU work in priority order

### A. Make streaming incremental without silently changing the model

The foundation stream calls model(curr) for every token, concatenates the new token, trims to 512 positions after the first step, and sleeps for 1 ms after yielding. The [full forward](https://github.com/Stratum-Research-Group/imf/blob/98212c3e74721ef71eede6bd7df7615f55dafb52/imf/joint_recon_predictor.py#L125-L149) also performs reconstruction for every position. The caller discards this output. The [stateful method](https://github.com/Stratum-Research-Group/imf/blob/98212c3e74721ef71eede6bd7df7615f55dafb52/imf/joint_recon_predictor.py#L194-L241) avoids reconstruction but still projects all prefill positions.

For a 256-token prompt and 128 outputs, the current loop processes 40,896 positions. One prefill and 127 incremental calls process 383. The 106.78× ratio counts positions only. Parallelism, fixed per-step work and synchronization determine the speedup. The example stays below the truncation boundary.

**Correctness blocker.** The cached path saves one state matrix per layer. The [Omni block](https://github.com/Stratum-Research-Group/imf/blob/98212c3e74721ef71eede6bd7df7615f55dafb52/imf/omni_block.py#L285-L305) also applies a [sliding geometric mean](https://github.com/Stratum-Research-Group/imf/blob/98212c3e74721ef71eede6bd7df7615f55dafb52/higher_arity_simplex.py#L118-L140) with default width eight. A single-token call has effective width one. For one projected component with seven previous magnitudes of 0.5 and a new magnitude of 1.5, the eight-position result before projection is 0.573601. The single-position result is 1.5. This demonstrates the formula discrepancy, not measured logit error. Short prefixes also use a divisor based on total call length, which can change earlier activations as the prefix grows.

1. Give each request its own state matrices, per-layer convolution ring of normalized log magnitudes, running sum, position and valid count. Reset all fields on cancellation and slot reuse.
2. Match the existing reference for short prefixes by recomputing until the window fills. Define the policy at 512 explicitly. Rebuild from the retained window for strict legacy parity, or expose a separate continuous-state mode with its own quality tests. A cumulative recurrence does not forget the evicted prefix automatically.
3. Use one inference-only generator for both response formats. Project only the final latent for next-token prediction, skip reconstruction and auxiliary training losses, and remove artificial pacing unless the client requests it. Separate token computation from socket writes with bounded queues and cancellation.
4. Compare teacher-forced logits at every position and greedy tokens around lengths 1, 7, 8, 9, 511, 512, 513 and the 4,096-position limit. Include chunked prefill, request interleaving, state resets and identical sampling settings. Fix the temperature-zero fallback in the foundation routes for deterministic comparisons.

### B. Cache invariant geometry before writing kernels

The [SSM](https://github.com/Stratum-Research-Group/imf/blob/98212c3e74721ef71eede6bd7df7615f55dafb52/imf/omni_block.py#L229-L273) calls [get_orthogonal_rotator](https://github.com/Stratum-Research-Group/imf/blob/98212c3e74721ef71eede6bd7df7615f55dafb52/imf/continuous_lie_ssm.py#L55-L87), including a matrix exponential. The [gauge branch](https://github.com/Stratum-Research-Group/imf/blob/98212c3e74721ef71eede6bd7df7615f55dafb52/imf/gauge_polytope_complex.py#L60-L89) constructs the triangle tensor from learned connections every call. Both contain parameter-only work. In frozen inference, precompute the rotator, transpose and triangle tensor per layer. Keep the token-dependent contraction live. Invalidate on model reload, weight edits, precision/device changes and entry into training. Retain FP32 for the reference recurrence and check long-rollout drift.

For 16 layers, 8 heads and head dimension 72, one set of FP32 rotators is 2.53 MiB. A contiguous transpose costs another 2.53 MiB. Sharing those tensors across requests is inexpensive compared with recomputing up to 2,048 batched matrix exponentials across 128 generation steps. Verify the actual call count in a profiler.

### C. Optimize the shape actually served

576 channels / 8 heads gives **72 channels per head**. The [Triton guard](https://github.com/Stratum-Research-Group/imf/blob/98212c3e74721ef71eede6bd7df7615f55dafb52/imf/omni_block.py#L228-L259) accepts 8, 16, 32 or 64, requires no initial state and forbids returning the final state. Both shape and state requirements exclude this path. Changing the guard alone cannot repair it.

Start with batched FP32 matrix operations using cached rotations. Compare a stateful 72-wide tiled implementation, with masked tails, against that baseline for prefill and one-token decode separately. Fuse the skew update and readout if profiling shows memory traffic dominates. Avoid padding 72 to 128 blindly, which more than triples matrix storage. Preserve the two-sided rotation, the skew update and output order. Check maximum error, state drift and throughput over long sequences. Changing head count alters the learned model.

The [packed recurrent benchmark](https://github.com/Stratum-Research-Group/imf/blob/98212c3e74721ef71eede6bd7df7615f55dafb52/scripts/run_triton_packed_step_benchmark.py#L26-L65) times one layer on synthetic inputs. [Recorded times](https://github.com/Stratum-Research-Group/imf/blob/98212c3e74721ef71eede6bd7df7615f55dafb52/benchmark_results/triton_packed_step_serving_benchmark.json) for 16 heads of width 32 show INT4 at 1.506 ms versus FP32 at 1.010 ms for batch 32, then 0.458 versus 1.280 ms at batch 256. Width 128 at batch 256 reports a 17.28× ratio, which warrants a repeat with randomized order and clock monitoring. None measures the foundation model at batch one. Use compressed states only where the memory or throughput gain survives a quality check.

### D. Keep expert routing on the device

[Polytope MoE](https://github.com/Stratum-Research-Group/imf/blob/98212c3e74721ef71eede6bd7df7615f55dafb52/imf/polytope_moe.py#L147-L184) sorts routes, converts counts to a Python list and loops over active experts. PyTorch [moves CUDA tensors to the CPU for tolist](https://docs.pytorch.org/docs/stable/generated/torch.Tensor.tolist.html). Across 16 layers this can repeatedly stall host submission. [NextGen's static graph branch](https://github.com/Stratum-Research-Group/imf/blob/98212c3e74721ef71eede6bd7df7615f55dafb52/imf/nextgen_polytope_lm.py#L572-L588) avoids that transfer by executing every expert before weighting, which trades synchronization for extra arithmetic.

For batch one, test a device-indexed top-two expert kernel. For batches, group tokens by expert on the device and run grouped matrix multiplication. Keep auxiliary balancing metrics optional during inference. Bucket batch sizes before capturing CUDA Graphs and leave dynamic routing data in fixed-address buffers. Compare active expert count, work actually executed, kernel launches, queue delay and output quality. Graph capture comes after removing avoidable work.

### E. Rebuild the GPU benchmark comparison

The [saved benchmark](https://github.com/Stratum-Research-Group/imf/blob/98212c3e74721ef71eede6bd7df7615f55dafb52/benchmark_results/forensic_cuda_kernels.json) reports 29.184 ms for PLQ versus 0.470 ms for cuBLAS at M=2048, N=4096, K=2048. The [benchmark](https://github.com/Stratum-Research-Group/imf/blob/98212c3e74721ef71eede6bd7df7615f55dafb52/benchmarks/forensic_cuda_kernels_bench.cu#L190-L226) directly invokes the legacy scalar kernel. The [current PLQ launcher](https://github.com/Stratum-Research-Group/imf/blob/98212c3e74721ef71eede6bd7df7615f55dafb52/csrc/fused_blackwell_plq_gemm.cu#L138-L157) invokes a different WMMA implementation. The [FP4 benchmark](https://github.com/Stratum-Research-Group/imf/blob/98212c3e74721ef71eede6bd7df7615f55dafb52/benchmarks/forensic_cuda_kernels_bench.cu#L282-L302) also bypasses its [new launcher](https://github.com/Stratum-Research-Group/imf/blob/98212c3e74721ef71eede6bd7df7615f55dafb52/csrc/fused_blackwell_fp4_plq.cu). The historical 62.08× deficit does not measure the newer path. The PLQ launcher rejects odd K. The legacy pair loop reads k+1 unconditionally, so do not route odd K to it without tail handling.

Benchmark legacy, current launcher, pre-dequantized cuBLAS and unpack-plus-cuBLAS on identical reconstructed weights. Separate persistent unpack memory from per-call unpack time. Include M=1, 2, 4, 8, 32, 128 and prompt-sized matrices with real model dimensions. Record compiler targets, actual dispatch and executed instructions. Check numerical parity against dense reconstruction and quantify compression loss separately against original weights. A codebook lookup followed by half-precision WMMA is distinct from native low-bit matrix arithmetic.

The [speculation script](https://github.com/Stratum-Research-Group/imf/blob/98212c3e74721ef71eede6bd7df7615f55dafb52/scripts/benchmark_speculative_acceptance_real_text.py#L76-L134) evaluates known text candidates, forces the first acceptance and reports an analytical factor. Its [2.96 figure](https://github.com/Stratum-Research-Group/imf/blob/98212c3e74721ef71eede6bd7df7615f55dafb52/benchmark_results/speculative_acceptance_real_text.json) is accepted tokens per round. Measure actual draft generation, verification, rollback and total target-only time on the same prompts before enabling it by default.

## 3. NVMe and checkpoint loading

### What the measurements support

These values come from one [forensic storage JSON](https://github.com/Stratum-Research-Group/imf/blob/98212c3e74721ef71eede6bd7df7615f55dafb52/benchmark_results/forensic_dma_storage.json). The [audit narrative](https://github.com/Stratum-Research-Group/imf/blob/98212c3e74721ef71eede6bd7df7615f55dafb52/docs/manuals/FORENSIC_BENCHMARK_AND_CLAIMS_AUDIT.md) contains slightly different figures. Keep results tied to individual runs.

| Path | Reported result | Interpretation |
|---|---:|---|
| 256 MiB direct pread, two pinned buffers | 2.342 GB/s | Useful simple baseline |
| 256 MiB direct io_uring, registered buffers, queue depth 8 | 3.663 GB/s | 1.564× baseline throughput, about 36% less elapsed time |
| Same with submission polling | 3.685 GB/s | 0.60% increment, measure CPU cost and repeatability first |
| Depth 32, 1 MiB, registration inactive | 3.448 GB/s | Confounded by registration fallback |
| Depth 32, 128 KiB, registration active | 3.667 GB/s | Similar rate, weaker verification in this benchmark |
| cuFile compatibility flag set | 2.068 GB/s | Does not establish the performance of a direct GPU path |
| 96 MiB host upload, pinned / pageable / pinned allocation inside loop | 7.077 / 7.275 / 41.536 ms | Reuse buffers. The allocation penalty dwarfs the observed pinned versus pageable delta |

For random 4 KiB reads, the same JSON reports 181,364 IOPS at depth 128 for cooperative single-issuer mode and 13,647 at depth one. At depth 128 this is only 0.743 GB/s and the reported timing variation is large. Coalesce adjacent expert requests. Do not infer single-request latency from saturated IOPS. The [separate 4 GiB direct read run](https://github.com/Stratum-Research-Group/imf/blob/98212c3e74721ef71eede6bd7df7615f55dafb52/benchmark_results/iouring_direct_read.json) also differs from the 256 MiB suite. Repeat with sustained reads on the intended drive and report thermal state.

### Fix the measurement and integration gaps first

* **False success.** The [weight streamer](https://github.com/Stratum-Research-Group/imf/blob/98212c3e74721ef71eede6bd7df7615f55dafb52/csrc/fused_iouring_weight_streamer.cpp#L64-L131) allocates the entire requested span and waits after every submission. A missing path or failed open can lead to a no-op completion counted as a block of bytes. The direct flag reflects configuration. Registration failure also takes the no-op branch. Return explicit failures or a labeled real fallback. Count only completed read bytes and distinguish full, short, failed and simulated requests. The separate [direct read benchmark](https://github.com/Stratum-Research-Group/imf/blob/98212c3e74721ef71eede6bd7df7615f55dafb52/csrc/fused_iouring_weight_streamer.cpp#L312-L345) already demonstrates multiple in-flight reads. Its setup truncates the target file, so use a dedicated disposable benchmark file exclusively.
* **Emulated prefetch.** The [prefetch queue](https://github.com/Stratum-Research-Group/imf/blob/98212c3e74721ef71eede6bd7df7615f55dafb52/csrc/fused_nvme_async_prefetch_pipeline.cpp#L69-L93) marks a request fetched immediately. The [KV pager](https://github.com/Stratum-Research-Group/imf/blob/98212c3e74721ef71eede6bd7df7615f55dafb52/csrc/fused_nvme_direct_kv_pager.cpp#L65-L105) copies RAM. Keep both explicitly labeled as simulations until a real backend returns validated data.
* **Transfer correctness.** In [Tier 0 and B](https://github.com/Stratum-Research-Group/imf/blob/98212c3e74721ef71eede6bd7df7615f55dafb52/benchmarks/forensic_dma_storage_suite.cu#L296-L371), the next host read can overwrite a pinned source before its asynchronous copy finishes. In [Tier D](https://github.com/Stratum-Research-Group/imf/blob/98212c3e74721ef71eede6bd7df7615f55dafb52/benchmarks/forensic_dma_storage_suite.cu#L420-L501), slot synchronization protects reuse, but the content check samples host data only for 1 MiB blocks. The 128 KiB variant checks the read length. Corruption counters reset each repetition. A zero in the JSON cannot certify every device payload. Validate the destination with a per-block reference checksum outside the transfer timer and report any failed repetition. Never hand a failed read to inference.
* **Loading overhead.** The API scans the file for SHA-256, constructs a complete CPU state dictionary, then loads device parameters. [IMFReader](https://github.com/Stratum-Research-Group/imf/blob/98212c3e74721ef71eede6bd7df7615f55dafb52/imf/imf_container.py#L392-L428) memory maps input and explicitly copies NumPy buffers. This can create substantial host traffic even on a warm cache. A second logical pass need not cause a second physical SSD read. Measure both. Preserve integrity validation, process chunks in file order and publish the model only after validation succeeds.

### Implement a bounded pipeline

1. Lay out weights by layer and expert with contiguous, aligned extents, logical lengths, quantization metadata and checksums. Honor device/filesystem alignment and handle the last partial extent explicitly. Preserve a portable buffered fallback.
2. Start with eight 1 MiB registered, pinned host slots on the Linux/NVIDIA test rig. Compare 128 KiB, 512 KiB, 1 MiB and 4 MiB at queue depths 1, 4, 8, 16 and 32 under a fixed memory budget. Tune disk queue depth separately from GPU copy streams.
3. Track each request by slot, generation, offset, expected length and destination. Move it from free to reading, ready, copying and reusable. Recycle a host slot after its copy event completes. Keep device pages protected until the last compute consumer finishes. Never substitute a submitted read for a completion.
4. Submit batches and harvest whichever reads finish. Use copy events and compute-stream waits instead of blocking the submitter behind one busy slot. Test one and two transfer streams. On errors, drain outstanding work and prevent publication of incomplete tensors. See [NVIDIA transfer guidance](https://docs.nvidia.com/cuda/cuda-c-best-practices-guide/).
5. Compare standard staged I/O against cuFile only after checking the actual route and fallback counters. The recorded compatibility run is insufficient evidence for a storage hardware purchase. See [NVIDIA GPUDirect Storage](https://docs.nvidia.com/gpudirect-storage/overview-guide/).

### Choose what to keep resident

When the model fits, load it once. Keep recurrent states and active weights on the device. For oversized expert models, pin the common layers and router, keep frequently reused experts resident, place the next tier in host memory and use NVMe for cold misses. Budget memory for concurrent states, workspace and prefetch first. Rank experts by measured stall time saved per resident byte. Replay actual routing traces before building a predictor. Compare least-recently-used eviction, frequency-based placement and short lookahead under identical capacity. Charge unused prefetch traffic against each policy.

At 3.663 decimal GB/s, an optimistic single-request storage budget at 50 tokens/s is 73.26 MB/token. At 100 tokens/s it is 36.63 MB/token. This assumes sustained bandwidth and full overlap. For 256 MB of unique disk reads per output token, the storage floor is 69.89 ms, or 14.31 tokens/s. Reducing the reads to 16 MB lowers that floor to 4.37 ms. This 16× change concerns storage demand alone. Compute, host transfer, contention and dependency stalls remain. For batching, divide total physical bytes by total accepted output tokens across requests.


## 4. Release plan and decision gates

| Order | Change | Evidence required before keeping it |
|---|---|---|
| 1 | Separate startup, prefill and decode timing. Fix fabricated transfer counters | Missing file, short read, failed registration and data corruption tests all fail visibly or identify a real fallback |
| 2 | Cache frozen geometry and skip unused heads | No repeated matrix exponentials after warm-up, matched outputs, lower time per step |
| 3 | Implement full per-request state and shared streaming generator | Chunked and full-reference parity, same stop policy, no state leakage |
| 4 | Device-side expert dispatch and stateful 72-wide kernels | Measured p95 and throughput gains on deployed shapes with bounded memory and quality loss |
| 5 | Stage verified checkpoint chunks through a reusable buffer pool | Lower cold start or peak memory with matching final model tensors |
| 6 | Add expert caching, compression, graphs or speculation individually | End-to-end improvement at the intended workload, including fallback and rollback cost |

**Measurement protocol.** Pin the commit, model and tokenizer digests, precision, compiler, driver, storage path, power state and background load. Trace one representative run with CPU, storage, copy and GPU ranges. Report unprofiled timings separately. Compare one change at a time, randomize variant order, warm compilation separately and record independent runs. Use prompt lengths 32, 256, 512 and 2,048, output length 128, concurrency 1, 4 and 16 subject to memory. Start with 30 requests per cell for screening and collect hundreds or thousands before relying on tail percentiles. Separate time waiting in queue from execution. Include completions, cancellations and out-of-memory failures.

Collect time to first token, p50/p95/p99 inter-token latency, total accepted tokens/s, peak host RAM and VRAM, CPU utilization, physical disk bytes per token, cache hits, wasted prefetch bytes, copy/compute overlap and energy per token when available. Validate deterministic token parity on unchanged arithmetic, then compare long-context loss and task accuracy for lossy alternatives. If only 10% of wall time is storage, even eliminating it caps total improvement at about 1.11×. Re-rank work after every profile.

## 5. Reproduce the estimates

Use the [published transfer measurements](https://github.com/Stratum-Research-Group/imf/blob/98212c3e74721ef71eede6bd7df7615f55dafb52/benchmark_results/forensic_dma_storage.json). Decimal MB and GB are used for bandwidth. MiB denotes 1,048,576 bytes.

| Quantity | Calculation |
|---|---|
| Throughput ratio | 3.663 / 2.342 = 1.564 |
| Polling increment | 100 × (3.685 / 3.663 − 1) = 0.60% |
| Pinned allocation cost ratio | 41.536 / 7.077 = 5.87 |
| Optimistic storage budget | 3,663 MB/s divided by target output tokens/s |
| Full stream positions in the example | 128 × (256 + 383) / 2 = 40,896 |
| Incremental positions in the example | 256 + 127 = 383 |
| Cached rotation storage | 16 layers × 8 heads × 72 × 72 × 4 bytes = 2.53125 MiB |

[Return to the branch review and checklist](README.md)
