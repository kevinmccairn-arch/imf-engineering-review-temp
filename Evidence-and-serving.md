# Evidence, cognition and serving

[Review index](README.md) · [Training and model quality](Model-quality.md) · [GPU and storage](GPU-NVMe.md)

**Scope** — Public IMF main at [98212c3](https://github.com/Stratum-Research-Group/imf/blob/98212c3e74721ef71eede6bd7df7615f55dafb52/README.md). This is an independent review. “Reproduced” means a small local probe against the pinned source. “Source review” means the relevant code was inspected. Proposed tests have no measured result unless one is given.

**Nick, the first change I’d ship is to make the proof badge honest about what ran.** It is a small user-visible fix that does not depend on a GPU, a new model or a complete Lean rebuild. Follow it with the memory regression and Unicode tests below. Each change can land independently.

## 1. Separate editor hints from verified declarations

**Source review · high priority.** The [gutter decorator](https://github.com/Stratum-Research-Group/imf/blob/98212c3e74721ef71eede6bd7df7615f55dafb52/tools/metis-vscode/src/vs/workbench/contrib/void/browser/metisIMFLeanGutterDecorator.ts#L39-L103) gives immediate feedback as a user types. It scans a declaration and up to 40 following lines for the text `sorry`. When absent it can show a green certification claiming zero axioms. This scan cannot establish that Lean accepted the declaration. It even covers definitions.

IMF already has a [verification endpoint](https://github.com/Stratum-Research-Group/imf/blob/98212c3e74721ef71eede6bd7df7615f55dafb52/scripts/serve_openai_compatible_api.py#L1853-L1863) and [compiler-backed checks](https://github.com/Stratum-Research-Group/imf/blob/98212c3e74721ef71eede6bd7df7615f55dafb52/imf/domain_execution_verifiers.py#L390-L442). Use separate results for successful compilation, accepted axiom policy and proof of the requested statement. Show the actual policy name and dependencies. An allowed dependency is still a dependency.

| Editor state | What the user should see |
|---|---|
| Only local scan completed | Unchecked, or a specific placeholder warning |
| Verification running | Pending for this revision |
| Verifier absent, timed out or did not identify the declaration | Unavailable or inconclusive |
| Compiler rejected the declaration | Failed with diagnostic |
| Named declaration accepted under the selected policy | Checked, with revision, toolchain and dependencies |

Bind each result to the file content digest, fully qualified declaration, imported environment, toolchain and policy. Clear the result on edits. Ignore late responses for earlier revisions. Use the Lean environment to identify declarations where possible rather than relying on a limited name regex.

**Acceptance test.** An ill-typed theorem without a placeholder never turns green. A valid theorem turns green only after its own result arrives. Edit while checking, then deliver the old response. The new buffer stays unchecked. Test namespaced and Unicode names, comments containing placeholder words and an unavailable verifier.

## 2. Make every cognitive verdict traceable to its inputs

**Reproduced.** Calling [CognitiveClosedLoop](https://github.com/Stratum-Research-Group/imf/blob/98212c3e74721ef71eede6bd7df7615f55dafb52/imf/cognitive_closed_loop.py#L32-L122) on “2+2” and “Explain photosynthesis” gave identical final verdicts. The first returned result’s nested cycle count changed to two after the second call on the same instance. Device information and synthesis are fixed, and the reported duration includes an added 16 ms. The [API route](https://github.com/Stratum-Research-Group/imf/blob/98212c3e74721ef71eede6bd7df7615f55dafb52/scripts/serve_openai_compatible_api.py#L1530-L1559) creates a fresh loop and persists its output as a derived memory. The mutable-state problem applies to callers that reuse an instance.

**What to keep.** Named phases, a clear cycle record and the separate [five-phase workflow](https://github.com/Stratum-Research-Group/imf/blob/98212c3e74721ef71eede6bd7df7615f55dafb52/imf/cognitive_engine.py#L25-L65) make execution inspectable. A completed workflow says which steps ran. It cannot establish that a conclusion is correct.

**Change.** Mark the current route as a demonstration. Attach an explicit mode, input ID, actual backend, timing and evidence status. Return an immutable snapshot. Keep demo verdicts out of evidence retrieval and training. Preserve old records with their original provenance and mark unknown provenance for review. A missing live backend should return a clear unavailable result.

The [council](https://github.com/Stratum-Research-Group/imf/blob/98212c3e74721ef71eede6bd7df7615f55dafb52/imf/council_orchestrator.py#L65-L137) does call an engine, but the phase prompts mostly receive the same directive. The verdict prompt omits the proposal, audit, verification and sandbox output. The sandbox prints the length of the instruction. That is a useful process check with no bearing on the answer’s truth.

**Smallest useful council experiment.** Pass the proposed answer to the auditor, the contested claim to an independent fixed checker, then feed the bounded findings to synthesis. Keep every phase output with its parent IDs. A failed check must be visible even if the final prose is confident. Compare a single pass with the council at the same total token budget. Score independently supported corrections, incorrect reversals, abstentions and latency. Retire phases that add cost without improving the result.

**Acceptance test.** Use a deterministic stub that records the phase inputs. Inject a failing check and assert that synthesis receives it, the final status cannot become verified, and no demo output enters valid evidence. The test should inspect structured status even when two legitimate answers happen to be identical.

## 3. Close a memory type-transition gap

**Reproduced · high priority.** The version snapshots, migration backfill, cycle resolution and transitive invalidation are useful. All seven selected [state-store regressions](https://github.com/Stratum-Research-Group/imf/blob/98212c3e74721ef71eede6bd7df7615f55dafb52/tests/test_fwsp_and_dune.py#L165-L295) passed. The remaining issue concerns changing a node’s kind in place.

Run this in a disposable checkout from the repository root. The example writes only to a temporary SQLite database.

```python
from pathlib import Path
from tempfile import TemporaryDirectory
import gc, runpy

Store = runpy.run_path("imf/cognitive_state_store.py")["CognitiveStateStore"]
with TemporaryDirectory() as d:
    s = Store(str(Path(d) / "probe.db"))
    s.record_cycle({"cycle": 1})
    s.upsert_fact("A", "a")
    s.record_derived_memory("B", "b", ["A"])
    s.record_derived_memory("C", "c", ["B"])
    s.upsert_fact("B", "independent")
    s.upsert_fact("A", "a2")
    print([(r["node_id"], r["kind"]) for r in s.get_valid_memories()])
    gc.collect()
```

Observed valid set **A only**. B is now a fact but still has the incoming edge from A. When A changes, B becomes a stale fact. C was already subject to invalidation when B changed. The [fact update](https://github.com/Stratum-Research-Group/imf/blob/98212c3e74721ef71eede6bd7df7615f55dafb52/imf/cognitive_state_store.py#L323-L368) changes the kind without removing incoming edges. The [derived update](https://github.com/Stratum-Research-Group/imf/blob/98212c3e74721ef71eede6bd7df7615f55dafb52/imf/cognitive_state_store.py#L414-L467) does replace incoming edges.

Choose one explicit contract.

- **Simplest:** reject kind changes on an existing ID and require a new ID for an independently sourced fact. Leave the graph and history unchanged on rejection.
- **If promotion is required:** perform it atomically, remove incoming edges, preserve outgoing edges, record the kind change even when text is identical, and invalidate dependent conclusions. On rewind, restore both kind and edges.

Test promotion with changed and identical text, followed by a parent edit, process restart and rewind. Also decide whether changing only the relation label alters the meaning of an inference. If so, include it in change detection.

[Rewind](https://github.com/Stratum-Research-Group/imf/blob/98212c3e74721ef71eede6bd7df7615f55dafb52/imf/cognitive_state_store.py#L216-L240) deletes future snapshots. Document this as destructive rollback. If a research run must be reproducible, retain an immutable export or a branch identifier before rewinding. Existing migration can preserve current values but cannot recover versions that were never recorded.

## 4. Preserve Unicode and conversation context

**Reproduced.** The two [existing tokenizer tests](https://github.com/Stratum-Research-Group/imf/blob/98212c3e74721ef71eede6bd7df7615f55dafb52/tests/test_code_bpe_tokenizer.py) passed. Byte fallback works when all bytes arrive together. The [foundation stream](https://github.com/Stratum-Research-Group/imf/blob/98212c3e74721ef71eede6bd7df7615f55dafb52/scripts/serve_openai_compatible_api.py#L733-L761) decodes each generated token separately. The [decoder](https://github.com/Stratum-Research-Group/imf/blob/98212c3e74721ef71eede6bd7df7615f55dafb52/imf/code_bpe_tokenizer.py#L187-L206) flushes the pending byte buffer on each call. Splitting a character can therefore emit replacement characters. The [pre-tokenizer](https://github.com/Stratum-Research-Group/imf/blob/98212c3e74721ef71eede6bd7df7615f55dafb52/imf/code_bpe_tokenizer.py#L81-L85) also omits some Unicode whitespace.

```python
import runpy
Tokenizer = runpy.run_path("imf/code_bpe_tokenizer.py")["CodeBPETokenizer"]
t = Tokenizer()
t.train("alpha beta alpha beta", target_vocab_size=380)
for text in ["π", "🙂", "a\u00a0b", "a\u2028b", "x\ty\nz"]:
    ids = t.encode(text)
    print(ascii(text), ascii(t.decode(ids)), ascii("".join(t.decode([i]) for i in ids)))
```

| Input | Whole sequence | Individual token concatenation |
|---|---|---|
| π | π | Two replacement characters |
| 🙂 | 🙂 | Four replacement characters |
| a + nonbreaking space + b | ab | ab |
| a + Unicode line separator + b | ab | ab |
| ASCII with tab and newline | Preserved | Preserved |

Use a per-response incremental UTF-8 decoder. Retain partial byte sequences until a complete character, ordinary token boundary or end of stream. Give all input characters a pre-tokenization path. Version changes to segmentation so older checkpoint/tokenizer pairs remain reproducible. Test every possible chunk boundary, normal finish and cancellation.

**Source review.** The [API passes the message history](https://github.com/Stratum-Research-Group/imf/blob/98212c3e74721ef71eede6bd7df7615f55dafb52/scripts/serve_openai_compatible_api.py#L1080-L1105) to the [domain dispatcher](https://github.com/Stratum-Research-Group/imf/blob/98212c3e74721ef71eede6bd7df7615f55dafb52/imf/domain_team_orchestrator.py#L133-L158), but its prompt uses only the current instruction. Strict missing-weight errors are worth keeping. Either declare this route single-turn or pass a bounded role-aware history consistent with training. Test two different earlier contexts with the same final question by comparing the encoded prompts. Report the resolved checkpoint and tokenizer IDs for each response.

## 5. Connect the Lean ledger, MegaGym and publications

The [faithfulness ledger](https://github.com/Stratum-Research-Group/imf/blob/98212c3e74721ef71eede6bd7df7615f55dafb52/docs/reports/lean-faithfulness-ledger/IMF-LEAN-FAITHFULNESS-LEDGER.md#L1-L18) is unusually useful because it distinguishes file entries, declarations and hypotheses. At its pinned commit it reports 131 file entries, 536 declarations and 144 unresolved hypothesis rows. The last count concerns classification of assumptions. It does not mean 144 failed proofs. Comparing its pinned revision `469352b` with `98212c3` showed a changed [IMFFileFormatSpec.lean](https://github.com/Stratum-Research-Group/imf/blob/98212c3e74721ef71eede6bd7df7615f55dafb52/lean/IMF/IMFFileFormatSpec.lean) among Lean files under the three listed source trees. Regenerate or compare the affected signature and status before claiming current coverage. A file change alone does not establish a proof change.

The [lake shape checker](https://github.com/Stratum-Research-Group/imf/blob/98212c3e74721ef71eede6bd7df7615f55dafb52/scripts/verify_parquet_lake_ci.py#L1-L27) and [manifest checker](https://github.com/Stratum-Research-Group/imf/blob/98212c3e74721ef71eede6bd7df7615f55dafb52/scripts/verify_parquet_manifest_digests.py#L1-L17) explicitly narrow their scope. Keep that clarity in the API and publication text. The [loop verdict](https://github.com/Stratum-Research-Group/imf/blob/98212c3e74721ef71eede6bd7df7615f55dafb52/imf/cognitive_closed_loop.py#L113-L120) currently asserts a fixed certified-step count. Remove that literal or derive a narrower statement from a verifiable artifact.

Publish separate counts for generated records, structurally valid rows, unique statement identities, attempts, successful fresh compiler checks and declarations satisfying a named axiom policy. Include denominator, revision, environment and deduplication rule. A generated record may never reach a compiler. One declaration can have many attempts.

**Acceptance test.** Repeating an attempt increases attempts only. A structurally sound record with no checker receipt cannot increase proof counts. An altered statement makes an earlier receipt stale. For each headline in the papers or IDE, link to its exact input manifest and the command or report that produced it.

## What was actually checked

An isolated Python harness invoked two tokenizer and seven state-store test functions directly. Additional probes covered Unicode, graph promotion and the standalone loop. No full pytest run, live IDE session, Lean build, model inference or full-corpus verification was performed. The proposed checks are a backlog, not passing test claims.
