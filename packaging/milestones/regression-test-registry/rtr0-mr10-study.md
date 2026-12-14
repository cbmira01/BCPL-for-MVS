# RTR.0 — MR10 probe study

**Status** — D8 disposition approved by owner, 14 December 2026 EST
**Prepared by** — ChatGPT Codex (GPT-6), 14 December 2026. The owner approved the study.

Baseline [11754a8c](https://github.com/cbmira01/BCPL-for-MVS/tree/11754a8c6f34b0d298a829766b56a775647f97f7). This is a source and evidence review. Job numbers below come from repository records. No fresh MVS execution.

## Accepted development probes

The [manifest](../../../mr10-kit-compiler/tests/dev-probes-manifest.tsv) records historical acceptance. Keep all eleven identities, original inputs, golden files and JES checks. The six non-coroutine cases have acceptance-20261104.md in their fixture directories. The [five coroutine receipts](../../../mr10-kit-compiler/tests/10-coroutines/acceptance-20261111.md) cover ICINT19 only.

| Owner ID | Probe | Protection | Accepted job |
| --- | --- | --- | --- |
| 004-0001 | 04-module-test | Separate modules cooperate to produce factorials | 9545 |
| 004-0002 | 05-named-dd | GET resolves EXTRA, value 12345 | 9543 |
| 004-0003 | 06-dynamic-streams | Nested GET through three DDs, value 24680 | 9547 |
| 004-0004 | 07-many-streams | Twelve opens and individual stream values | 9548 |
| 004-0005 | 09-multiple-assignment | Preserve observed sequential effects, swap 2/2 and Euclid 462/0 | 9549 |
| 002-0001 | compiler-probe | Coroutine compilation marker and compiler artifacts | 5223 |
| 002-0002 | frame-layout-probe | Frame probe compilation marker and artifacts | 5224 |
| 003-0001 | fixed-stack-producer-consumer | Ten alternating producer and consumer records | 5225 |
| 002-0003 | resumeco-chain | Transfer and resume order through the final 666 | 5226 |
| 002-0004 | create-delete-static-pool | Create, delete, list counts and reuse | 5227 |
| 004-0006 | 11-getvec-freevec | Data integrity, block reuse and coalescing | 9550 |

## The fixed-stack exception

The [coroutine history](../../../mr10-kit-compiler/tests/10-coroutines/README.md) preserves job 5225 and later CODE=-1. The original hand-built C!0 := C frame violates the reconstructed first-activation convention. Its source still expects CODE=0 and ten output records. The evidence identifies a frame mismatch but does not establish the exact revision where the observed result changed.

The supported candidate 002-0005 sets P=C+3, P!0 := P and P!1 := COBOOT. Job 5321 demonstrated the ten records. Keep its separate oracle and ten zero-RC steps. The supported five passed. The original five produced four PASS and one FAIL. These are separate campaigns.

[CBR.9 round C](../cambridge-compiler-bootstrap-restoration/cbr9-round-c-evidence-20261213.md) records seven PASS, one FAIL and three other outcomes. The runner stops on failure. At the frozen order the tail is resumeco-chain, create-delete-static-pool and 11-getvec-freevec. Expect NOT_RUN there, even when those cases pass in a different selection. The [closure ledger, row 14](../cambridge-compiler-bootstrap-restoration/cbr9-formal-qualified-closure-20261213.md) permanently carries RC 1.

**Owner decision** — retain the original diagnostic and real FAIL. Compare the identity, CODE, failure reason, preceding passes, unrun tail and suite RC at the campaign level. A different failure, missing receipt or unexpected success requires review. Do not change the golden, apply blanket expected-fail, substitute the candidate or retire the original.

## Six unverified contracts

Keep these in the existing development manifest outside active regression numbering. Preserve the exact legacy strings for future assignment. The [additional verifier](../../../tools/mr10/dev_probe_extras.py) already implements candidate checks. A match is OBSERVED, still UNVERIFIED. A provisional-only or mixed successful observation yields RC 3. Never replace pinned interpreters with ICINT19.

| Existing identity | Required evidence before reconsideration |
| --- | --- |
| 01-echo-test | Confirm BLIBI/ICLIB linkage replacing the historical runtime option. Compare SYSIN echo, including an explicit decision on blank records ignored by the candidate check. |
| 02-honors-thesis-and-mapstore/honors-thesis | Run v12 factorial deck. Reconcile existing full transcript with the verifier's factorial lines and CODE 0. |
| 02-honors-thesis-and-mapstore/mapstore | Run v13 four-frame fault. Require CODE -1, INTCODE error, D=38 and complete MAPSTORE. Review frame contents independently. This is distinct from the coroutine failure. |
| 03-compile-richards-factorial/compile | Verify compiler phases, retained OCODE and INTCODE, exact factorial records and CODE 0. |
| 03-compile-richards-factorial/v14-intcode | Verify pinned v14 execution of the saved deck with libraries, continuation, factorial records and CODE 0. |
| 08-character-translation | Verify operators, compiler artifacts and exact PUNCT byte sequence. The candidate accepts at least nine decimal values in 0–255 and cannot detect every wrong translation. |

Any new target observations and acceptance are separate owner decisions. Do not use an all-candidates run to infer coverage after a fail-stop.

## Revision notes

- 2026-12-14 — ChatGPT Codex (GPT-6) recorded owner approval of the D8 disposition.
