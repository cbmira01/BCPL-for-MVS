# Coroutine tests

These probes show how the historical MR10 compiler lays out calls and how the reconstructed coroutine library saves and resumes work.

| Source | Check |
| --- | --- |
| `compiler-probe.bcpl` | CHANGECO argument order in generated INTCODE |
| `frame-layout-probe.bcpl` | Synthetic coroutine call-frame slots |
| `fixed-stack-producer-consumer.bcpl` | Switching between two fixed stacks |
| `resumeco-chain.bcpl` | Passing control through a coroutine parent chain |
| `create-delete-static-pool.bcpl` | Creating, deleting, and reusing coroutine storage |

## Important frame layout

The compiler probes establish these slots for `CREATEFRAME(FN,SIZE,C)`:

```text
P!2 = FN
P!3 = SIZE
P!4 = C
```

The persistent coroutine descriptor must sit **below** this frame. Nested calls would overwrite a descriptor placed above it:

```text
C!0 = saved P
C!1 = parent
C!2 = COLIST link
P = C+3
```

The call probes also show that `CHANGECO(VALUE, CPTR)` uses the two argument slots `P!2` and `P!3`. These observations come from saved OCODE/INTCODE in `evidence/`; keep those files.

## Run and check

Use `tools/mr10/compile-and-run --results` with `"$(tools/mr10/current-icint)"` and the chosen BCPL source. The create/delete test also needs `+mr10-kit-compiler/library/getvec-freevec.bcpl` and `+mr10-kit-compiler/library/coroutines.bcpl`. A successful run returns interpreted `CODE=0`.

| Runtime result | What it proves |
| --- | --- |
| Producer and consumer exchange 1 through 5 | Suspended loop state survives |
| RESUMECO passes the result to the root | Parent-chain switching works |
| New coroutine works after older ones are deleted | Freed storage can be reused |

The portable BCPL modules provide the allocator and coroutine calls. The machine-dependent `CHANGECO` for this interpreted bootstrap is in `source/iclib.int`. A native System/370 runtime will need its own switching routine.

## Accepted MR10 development probes — 11 November 2026

All five identities in this directory are **ACCEPTED** as interpreted-MR10 development probes with exact `.expected` files. The [owner-approved acceptance record](acceptance-20261111.md) documents JES jobs 5223–5227, 62 zero-RC JES steps, 23 interpreted CODE=0 phases, exact program traces, and four matching compiler-artifact pairs. These results apply to **ICINT19**, not native System/370 coroutine support or the missing historical `KM10.COMAIN`.

They are included in the coordinator's `mr10-probes` suite alongside the original six accepted development probes. Fresh post-promotion JES execution remains pending separate authorization.

## CO.0 continuation-divergence experiment (not accepted)

The source `continuation-divergence.bcpl` deliberately contrasts ordinary
`COWAIT` with `STAGEDWAIT`, which performs work after `CHANGECO` returns.
Nested `NORMALLEAF` and `STAGEDLEAF` calls exercise differing generated
post-call instruction sequences. This is a **candidate, not a golden test**.
Even a zero interpreted CODE is insufficient: inspect the generated OCODE,
INTCODE, complete output and saved interpreter evidence.

The source is mapped to `MR10_TESTS(T10CDIV)`; its stored JCL body
`mr10-kit-compiler/jcl/co0-continuation-divergence.jcl` is mapped to
`MR10_JCL(CO0TRACE)`. The deck uses installed ICINT19, the existing
`MR10_LIBRARY(GETVEC)` and `MR10_LIBRARY(COROUTIN)` modules, and temporary
sequential data sets. It compiles all three units, generates INTCODE,
prints the main source's OCODE/INTCODE under steps `SVOCMAIN`/`SVINMAIN`,
and runs the result with a 10-second CPU limit.

**Reference hypothesis, not observed:** ordinary A should yield 101 and,
when resumed with 17, compute 118 before yielding 103. The staged B
path would yield 201, resume with 27, compute 228 and yield 203 **only if**
the continuation semantics permit that transition. Divergence, unexpected
return values or an interpreted/MVS error are evidence to investigate, not
an acceptance failure of the established five coroutine probes.

On an explicitly authorized MVS session, first synchronize only these two
new members from Git using `tools/datasets/dspal put MR10_TESTS T10CDIV
mr10-kit-compiler/tests/10-coroutines/continuation-divergence.bcpl` and
`tools/datasets/dspal put MR10_JCL CO0TRACE
mr10-kit-compiler/jcl/co0-continuation-divergence.jcl`; then submit with
`tools/datasets/dspal submit MR10_JCL CO0TRACE`. These are instructions,
**not** a record of executed work. Preserve JES reports and both saved
compiler artifacts; this probe is excluded from all regression manifests
until independently verified and owner accepted.

### JOB 5231 observed — continuation ordering not correct

The operator's 11 November 2026 CO0TRACE run returned 14 zero-RC JES
steps and seven interpreted CODE=0 phases. Nevertheless, it printed
STAGEDWAIT RETURNED 201 **before** ROOT B1 201: post-CHANGECO code
executed while the caller should have been suspended. See the
[CO.0 evidence review](../../../packaging/milestones/coroutines/co0-changeco-continuation-divergence-jes-5231-review-20261111.md).
Exact SVINMAIN/SVOCMAIN records remain pending inspection. This
experimental probe is **not accepted** and is not in any regression manifest.

## CO.0 isolated ICLIB repair candidate — not accepted

The [approved MR10 repair decision](../../../packaging/milestones/coroutines/co0-mr10-iclib-repair-design-decision-20261111.md)
retains original ICLIB, COROUTIN, all five accepted coroutine tests,
and the original failed JOB 5231 experiment. The separate candidate
introduces `SOURCE(ICLIBC)` and `LIBRARY(COCAND)` with a distinct
initialization trampoline (`COBOOT`). Its descriptor still has three
words; C!0 now points to the saved CHANGECO call frame rather than
the caller's P. The synthetic first frame has P!0=P and P!1=COBOOT.

Run offline-only checks with:

```sh
python3 -B -m unittest discover -s mr10-kit-compiler/tests/10-coroutines \
    -p 'test_iclib_candidate.py' -v
```

This tests a **limited instruction-level model**, not the real MR10
compiler, ICINT19, or MVS. The following distinct stored jobs are
available for separately authorized operator execution:

- `MR10_JCL(CO0CAND)`: the original unchanged `TESTS(T10CDIV)`
  continuation probe compiled with `SOURCE(ICLIBC)` and
  `LIBRARY(COCAND)`, plus unchanged `LIBRARY(GETVEC)`.
  `SVOCMAIN` and `SVINMAIN` print compiler outputs.
- `MR10_JCL(CO0FSTK)`: adapted `TESTS(T10FIXC)` fixed-stack
  producer/consumer source with `SOURCE(ICLIBC)`; the accepted
  `T10FIXED` source and output remain unchanged.

**Observed in JOBS 5238/5240:** `STAGEDWAIT RETURNED 27` occurred
after `ROOT B1 201`; the fixed-stack test matched the existing
ten-line golden. All 24 JES steps returned RC=0000 and all ten
interpreted phases returned CODE=0. See the [CO.0 MVS candidate
evidence review](../../../packaging/milestones/coroutines/co0-mr10-iclib-repair-candidate-jes-5238-5240-review-20261111.md).
These are positive, operator-reported candidate observations, not
canonical acceptance. Generated OCODE/INTCODE are not yet independently
archived.

The additional separate `MR10_JCL(CO0CHAIN)` and
`MR10_JCL(CO0REUS)` decks target unchanged `TESTS(T10CHAIN)`
and `TESTS(T10CRDEL)`, respectively. Each builds with candidate
`SOURCE(ICLIBC)` and `LIBRARY(COCAND)`, plus original GETVEC.
Compare complete records to the existing `.expected` files.
Neither job has been executed; both require separate MVS authorization.
Do not add candidate tests to accepted manifests or switch canonical
module mappings until the broader regression and owner gates pass.

## CO.6 supported regression versus historical diagnostic — 16 November 2026

The original `fixed-stack-producer-consumer.bcpl` retains its accepted
historical source, ten-record golden, and genuine **CODE=-1 FAIL** under
canonical ICINT19. That result is not a successful or expected-failure
regression. Its hand-built `C!0 := C` initial frame does not satisfy the
reconstructed interpreter continuation requirements. Preserve the earlier
historical acceptance record; that record does not supersede the later
actual failure.

The separately named existing `fixed-stack-co0-candidate.bcpl` uses a
valid `P=C+3`, `P!0 := P`, `P!1 := COBOOT` first-activation frame.
Its standalone candidate JOB 5321 previously completed with the ten
producer/consumer oracle records. The same ten records are now in an
independent, source-controlled `fixed-stack-co0-candidate.expected`;
the original historical golden is unchanged.

The registry `tests/registry/002-mr10-coroutines-supported.yaml` owns five supported interpreted cases:
compiler-probe, frame-layout-probe, resumeco-chain,
create-delete-static-pool, and fixed-stack-co0-candidate. The new
`mr10-coroutines-supported` coordinator suite uses these five IDs,
runs the first four through the existing accepted development-probe
JES verifier, and checks the corrected candidate with exact program
records, ten zero-RC JES steps and three interpreted CODE=0 phases.
It does not modify the historical 17-entry development-probe manifest.

The existing `mr10-coroutines` selection continues to run all five
*original* identities, reporting the real fixed-stack FAIL. It is a
separate diagnostic, not part of the all-PASS eligible suite set.

**Verification state:** source/runner host checks PASS; the new
coordinated supported selection is **MVS UNVERIFIED** until the
operator completes the consolidated acceptance batch.

## 16 November 2026 — supported suite MVS verification

At GitHub `main` `216b6707c404a91c796ed8f1419a99ef172b184a`, the operator reported the coordinated `mr10-coroutines-supported` **5 PASS, 0 FAIL, 0 SKIP/BLOCKED, RC=0**. The separate original five-probe `mr10-coroutines` diagnostic yielded **4 PASS, 1 genuine original fixed-stack FAIL, RC=1**. See [CO.6 qualified acceptance candidate](../../../packaging/milestones/coroutines/co6-qualified-acceptance-review-candidate-20261116.md). The original BCPL source/golden and development-probe manifest remain unchanged. Owner qualified closure is pending.
