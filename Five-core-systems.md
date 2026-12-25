# Five core IMF systems | What to keep, what to test, what to change

[Review index](README.md) · [Model quality](Model-quality.md) · [Evidence and serving](Evidence-and-serving.md)

**Nick, start with the evidence graph and the compression report.** Both can be improved with tiny fixtures before committing another training run. Then use the same correction task to test what each memory, routing and orchestration component contributes.

Reviewed [IMF main at 320f39a](https://github.com/Stratum-Research-Group/imf/blob/320f39a1d7af2f257fd81417b8b33f2b3ae2050b/README.md). The only change from the earlier review at 98212c3 is the new [computational consciousness guide](https://github.com/Stratum-Research-Group/imf/blob/320f39a1d7af2f257fd81417b8b33f2b3ae2050b/docs/specs/COMPUTATIONAL_CONSCIOUSNESS.md). It clearly separates the simulated loop from real engine calls and documents destructive rewind. The corresponding runtime code is unchanged. The next step is to expose those distinctions in the API, stored records and evaluation results.

| System | Strength | Main uncertainty | First deliverable |
|---|---|---|---|
| Lie-algebraic neural memory | Fixed-size state and an explicit rotation | Repeated writes, interference and corrections | A write/overwrite/retain test |
| Geometric manifolds | Explicit distance-based expert routing | Geometry and routing sharpness are entangled | Matched comparison of distance logits |
| Sub-bit quantization | Compact sparse coordinates | Estimated rate, payload and file size differ | A byte-accurate codec report |
| Recursive evidence graphs | Version snapshots, dependency traversal and rollback | Meaning of a relation change and delayed writes | A typed-edge regression test |
| Multi-model orchestration | Real inference calls and timed phases | Roles, model identity and independent checks are conflated | A trace showing what each phase consumed |

## 1. Lie-algebraic neural memory

The [continuous Lie SSM](https://github.com/Stratum-Research-Group/imf/blob/320f39a1d7af2f257fd81417b8b33f2b3ae2050b/imf/continuous_lie_ssm.py#L107-L145) rotates the previous state and adds a skew-symmetric write. This is attractive for long sequences because the state size stays fixed for a given head width. Three distinct properties deserve separate tests.

**Rotation.** The [existing check](https://github.com/Stratum-Research-Group/imf/blob/320f39a1d7af2f257fd81417b8b33f2b3ae2050b/imf/continuous_lie_ssm.py#L88-L105) measures the residual of UᵀU against identity. Keep it, and label the metric as rotation orthogonality.

**Accumulated writes.** With zero initial state, U equal to identity and a fixed nonzero write W, the recurrence gives Mₜ = tW. After 128 identical writes its Frobenius norm is 128 times the one-write norm even though the rotation check is perfect. This is an analytical edge case under those inputs. It makes no claim about how often a learned checkpoint produces them.

**Readout.** A skew matrix M has qᵀMq = 0. With one write W = vkᵀ − kvᵀ and a unit key, reading at k returns v − k(vᵀk). The component parallel to the key disappears. Test v parallel, perpendicular and partially aligned with k. This property is local to the skew branch. Other branches and learned projections can compensate. The [symmetric and antisymmetric erase reference](https://github.com/Stratum-Research-Group/imf/blob/320f39a1d7af2f257fd81417b8b33f2b3ae2050b/imf/savg_erase.py#L45-L66) is a useful existing comparator.

**Experiment.** Feed matched synthetic keys to three variants: rotation plus write, bounded retention plus write, and the existing split-memory erase update. Give them equal state bytes or report the actual difference. Repeatedly write key A, insert unrelated keys, replace A’s value, then read A and an untouched key B after 1, 8, 64 and 512 distractors. Include a no-write rotation control. Report latest-value accuracy, obsolete-value selection, unrelated-key retention, maximum state norm and bytes per request. Repeat with fixed teacher-forced sequences after the operator test.

**Decision.** Keep a retention or erase rule only if it improves delayed corrections without a meaningful loss on unrelated keys at the same budget. Set the tolerance from baseline seed variation. A monotonic norm reduction alone is insufficient.

**Optional storage improvement.** A pure skew 72 × 72 matrix has 2,556 independent entries versus 5,184 dense entries. A packed triangle could almost halve stored scalar count for an inactive request. Start with snapshots and measure pack/unpack cost. Do not apply this layout to a combined symmetric and antisymmetric state.

## 2. Geometric manifold representations

[HyperbolicPolytopeTiling](https://github.com/Stratum-Research-Group/imf/blob/320f39a1d7af2f257fd81417b8b33f2b3ae2050b/imf/hyperbolic_polytope_tiling.py#L25-L86) projects inputs and learned vertices into a Poincaré ball, computes distances and returns softmax coordinates. The [expert router](https://github.com/Stratum-Research-Group/imf/blob/320f39a1d7af2f257fd81417b8b33f2b3ae2050b/imf/polytope_moe.py#L91-L148) passes its curvature argument as the distance temperature and then applies another softmax after the coordinate projection. In the equal-width case the projection is the identity.

**Why this matters.** At outer temperature one, even if the first distribution reaches [1, 0, …, 0], the second distribution’s maximum over 16 experts is e/(e+15), or **15.34%**. After selecting two and renormalizing, the leading weight is at most e/(e+1), or **73.11%**. These bounds apply to the identity projection and that temperature. The learnable outer temperature can change them. The second softmax preserves order here, but changes mixing weights and the distribution used for balancing.

**Small change.** Expose a raw distance-logit method alongside the existing coordinate method. Preserve the current behavior for old checkpoints. Rename the configuration argument or document that it controls temperature. If curvature itself becomes trainable, make it a separate parameter with consistent projection and distance definitions.

**Experiment.** Compare a linear router, normalized cosine, negative hyperbolic distance with one softmax, and the current two-stage router. Use the same experts, top-k, prompt groups, optimizer, training budget and random seeds. Run one comparison matched for routing entropy, then tune each on validation data. Log projection clipping fraction before and after training, top-two mass, per-expert load, token drops, quality, latency and sensitivity to precision near the ball boundary.

**Decision.** Keep the geometric route when it improves held-out performance or expert utilization against a comparably sharp simple baseline at acceptable cost. If clipping is pervasive, compare a smooth radial mapping before increasing dimensions. Publish the result even if cosine wins.

## 3. Sub-bit lattice quantization

The [discrete E8 path](https://github.com/Stratum-Research-Group/imf/blob/320f39a1d7af2f257fd81417b8b33f2b3ae2050b/imf/polytope_lattice_quantizer.py#L151-L219) explicitly includes its scale cost. An eight-bit index for eight weights plus a 16-bit scale for 64 weights gives 1.25 payload bits per weight. The [sparse barycentric path](https://github.com/Stratum-Research-Group/imf/blob/320f39a1d7af2f257fd81417b8b33f2b3ae2050b/imf/polytope_lattice_quantizer.py#L48-L149) returns int32 IDs, FP16 coefficients and one FP16 scale per vector. Its reported formula estimates support and sign cost plus the scale. It omits the coefficient payload and assumes a more compact index representation than the returned tensors.

| Vector width D | Default active k | Formula in stats, bits per weight | Returned tensor payload, bits per weight |
|---:|---:|---:|---:|
| 100 | 8 | 0.6469 | 4.0000 |
| 1,000 | 12 | 0.1219 | 0.5920 |
| 10,000 | 16 | 0.0204 | 0.0784 |

The arithmetic uses (48k + 16)/D for the three returned tensors. These are calculated payload sizes before serialization. They do not measure trained model accuracy, actual file size, Python object overhead or peak working memory. A sub-bit payload is possible at high D. Its usefulness depends on retained information.

**A second issue is magnitude.** The sparse path normalizes retained absolute coefficients to sum to one, then multiplies by the original L2 norm. For eight equal nonzero coordinates with all eight retained, a unit input reconstructs with norm 1/√8 ≈ 0.354 and cosine one, ignoring rounding. A cosine-only test misses this. For weight reconstruction, compare the current scale with the sum of retained original magnitudes or the least-squares scale for the quantized direction. For direction-only retrieval, explicitly document scale invariance. The [chamber store](https://github.com/Stratum-Research-Group/imf/blob/320f39a1d7af2f257fd81417b8b33f2b3ae2050b/imf/hyper_lattice_chamber_store.py#L185-L256) keeps indices and normalized weights as lists and uses [cosine retrieval](https://github.com/Stratum-Research-Group/imf/blob/320f39a1d7af2f257fd81417b8b33f2b3ae2050b/imf/hyper_lattice_chamber_store.py#L270-L299).

**First implementation.** Keep an estimated rate field, add measured tensor bytes from numel × element_size, and add serialized bytes from a completed save. Divide total bits by the actual original scalar count. Count alignment, codebooks, scales, fallback layers and headers once at the model level. Publish peak memory separately. Compare fixed-width packing, delta-coded sorted indices with matching coefficient order, and lower-precision coefficients before designing a custom kernel.

**Decision.** Label the precise scope of any sub-bit result. Require a working decoder, a saved-file round trip, a predeclared quality tolerance and an equal-byte baseline. Record relative L2 error, norm ratio, layer output error, held-out loss and rare-token behavior. Use source recall and rank agreement instead of language-model loss for index-only compression.

## 4. Recursive memory and evidence graphs

The [store](https://github.com/Stratum-Research-Group/imf/blob/320f39a1d7af2f257fd81417b8b33f2b3ae2050b/imf/cognitive_state_store.py#L209-L312) already tracks versions, traverses dependencies and restores earlier snapshots. The [earlier review](Evidence-and-serving.md#3-close-a-memory-type-transition-gap) identifies a fact-promotion issue. Here is a separate reproducible decision about relation semantics.

**Observed with a temporary SQLite database.** Create A, derive B from A with relation SUPPORTS, and derive C from B. In cycle two, write the same B and parent with relation CONTRADICTS. B advances to version two. The invalidation list is empty and C stays valid. Rewinding to cycle one correctly restores SUPPORTS. The [change detector](https://github.com/Stratum-Research-Group/imf/blob/320f39a1d7af2f257fd81417b8b33f2b3ae2050b/imf/cognitive_state_store.py#L415-L464) compares content, status and parent IDs while ignoring relation labels.

Decide whether a relation is descriptive metadata or changes the meaning of the evidence. If descriptive, document that a support label has no logical effect and reserve a different field for semantic edges. If semantic, compare typed parent links, invalidate downstream conclusions on a change, and re-evaluate the changed node according to its evidence rule. One negative edge need not invalidate a conclusion with sufficient independent support. For mixed evidence, store relation per parent in the version snapshot.

**Second test.** Start cycles A and B, then complete work belonging to A without supplying its ID. The [implicit resolver](https://github.com/Stratum-Research-Group/imf/blob/320f39a1d7af2f257fd81417b8b33f2b3ae2050b/imf/cognitive_state_store.py#L315-L322) chooses the maximum cycle ID. That is reasonable for a serial caller but associates delayed work with B. Pass explicit run and cycle IDs through concurrent orchestration, with an idempotency key for retries. Reject a completion for a rewound run or place it in a separate audit record.

**Decision.** Test relation-only changes, removal of one of two independent sources, unchanged writes, duplicate delivery, cross-run completion, promotion, restart and rewind. The affected branch should change according to the declared rule, unrelated conclusions must survive, and retried work must not create another logical decision.

## 5. Multi-model cognitive orchestration

The [new guide](https://github.com/Stratum-Research-Group/imf/blob/320f39a1d7af2f257fd81417b8b33f2b3ae2050b/docs/specs/COMPUTATIONAL_CONSCIOUSNESS.md) is a useful clarification. The [council](https://github.com/Stratum-Research-Group/imf/blob/320f39a1d7af2f257fd81417b8b33f2b3ae2050b/imf/council_orchestrator.py#L52-L137) loads one engine and reuses it across phase prompts. A board label alone does not select independent model weights. The sandbox measures directive length and the final prompt does not include the earlier findings. These are separate engineering problems from model size or the number of named roles.

**Start with one engine.** Give each phase a typed input and output. The proposer emits claims and source IDs. The auditor receives those actual claims and identifies a disputed span. An approved independent checker evaluates the narrow assertion it supports. Synthesis receives the claim, objection and result. Store the actual checkpoint digest, tokenizer digest, parent phase IDs, elapsed time and status for each phase. Label unavailable results explicitly. A process health check never supplies evidence for the answer.

**Add a second checkpoint only for a measured need.** Compare (A) single answer, (B) one checkpoint with connected phases, (C) distinct proposer and auditor checkpoints with the same checker. Include a matched-token comparison and a matched-wall-time comparison. Use the same held-out prompts, evidence and deterministic checks. Record corrected errors, new errors introduced by review, unsupported claims, abstentions, total tokens, cold model-switch time and p95 latency. Measure how often both checkpoints repeat the same error.

**Decision.** Prefer the least expensive configuration that meets quality and latency targets. Add another checkpoint only if it fixes additional independently scored cases without offsetting regressions. If gains concentrate in a specific domain, call it only for that class. Keep simulations and inconclusive checks outside the verified evidence pool.

## One integration test for all five systems

Use a fictional equipment catalogue with two nearly identical part IDs and one corrected specification. Give each revision a unique source ID. Keep the test separate from training.

1. Store the first revision and an unrelated fact. Insert distractors, then issue a revision that supersedes one value.
2. Compare exact lookup, geometric retrieval and compressed retrieval on the same queries. Log the top candidates and original source IDs.
3. Check whether the recurrent state still proposes the obsolete value. Resolve every candidate against the graph’s current revision before generation.
4. Give the council a deliberately outdated proposal. Verify whether the audit identifies the superseding source and the final answer cites it.
5. Repeat with the authoritative source withheld. The correct status is unresolved. Agreement between models cannot supply the missing source.
6. Replay the historical revision in an isolated snapshot. The historical question should return the previous value while the live answer remains current.

**Report failures at the first failing stage.** Track correct source retrieved, old revision excluded, unrelated fact retained, verified answer, valid abstention, actual bytes and total latency. Compare with direct source lookup first. This protects a small project from adding five complex components to solve a problem a simpler baseline already handles.

## Evidence limits

The SQLite relation and delayed-completion behavior were probed directly. The rotation, routing and storage numbers are analytical checks of the pinned source. No GPU benchmarks, new model training, multi-checkpoint inference or accuracy measurements were performed. The experiments above are proposed acceptance tests.
