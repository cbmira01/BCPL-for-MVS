# Native Cambridge Compiler — Milestone Closure

**Status** — CLOSED (qualified) by owner direction on 24 December 2026 EST (25 December 03:24 UTC).
**Prepared by** — Claude Code (Claude Sonnet 5.5), 2026-12-25; owner direction recorded below

## Owner direction

After asking whether to close NCC.5, close the milestone and work on BSL, the owner wrote "OK: Close NCC5, close NCC milestone, and proceed BSL".
This record applies the milestone part. It follows the form of the [CBR milestone closure](../cambridge-compiler-bootstrap-restoration/milestone-formal-qualified-closure-20261213.md).
Acceptance is of CLOSED (qualified), not unconditional closure. **This closure does not authorize a release, a tape, an install, a promotion or a rights position.**

## The marches

| March | Closure |
| --- | --- |
| NCC.0 Execution contract and plan | [CLOSED, 19 December](ncc0-closure-20261219.md) |
| NCC.1 First native run | [CLOSED, 20 December](ncc1-closure-20261220.md) |
| NCC.2 Equivalence with the restored compiler | [CLOSED (qualified), 23 December](ncc2-closure-20261223.md) |
| NCC.3 Carried checks and qualifications | [CLOSED (qualified), 23 December](ncc3-closure-20261223.md) |
| NCC.4 Self-compilation fixed point | [CLOSED (qualified), 24 December](ncc4-closure-20261224.md) |
| NCC.5 Integration and acceptance | [CLOSED (qualified), 24 December](ncc5-closure-20261225.md) |

## Acceptance against the milestone page

Each item of the [milestone page](milestone-native-cambridge-compiler.md) and where it was settled. Anything not settled is listed as open, not smoothed over.

### Carried CBR.9 ledger rows

| Row | Item | Where settled | State |
| --- | --- | --- | --- |
| 1 | Native `F`/ABORT behavior; native module never run | NCC.1 [JOB 602](ncc1-handlers-20261220.md) and [JOB 601](ncc1-interface-20261220.md): controlled dispatch STOP(16) and STOP(100), syntax STOP(8) | **Resolved for controlled native execution. Open: automatic ABEND dispatch remains unverified** ([NCC.3](ncc3-closure-20261223.md), NCC.4 qualification 8) |
| 2 | G!3 / G!112 ownership; record it in the Global Number Registry | JOB 602 measured G!3 and G!112 distinct at start and equal after `F`; the [contract](ncc0-core-runtime-20261217.md) assigns G!112 to COMPBLIB's `ABORT:112` and G!3 to the master | **Measured and accepted in the NCC.1 records. Open: the [Global Number Registry](../../architecture/global-number-registry.md) has no G!3 or G!112 entry for the native compiler** (only G!150 and G!310 were reconciled on 23 December) |
| 3 | `$LOAD$` omitted | [NCC.1 construction](ncc1-construction-20261220.md) (JOB 597): the static compiler links with no `$LOAD$` reference and no IEW0461; `test_ncc1_startup.py` fixes the single removal in prepared input | Resolved; kept as permanent qualification 3 (NCC.3, NCC.4 qualification 8) |
| 4 | Byte-level comparison of native paths | [NCC.2](ncc2-closure-20261223.md), suite 017 (four paths, raw records, decoded sections, relocations) | Resolved for the compared corpus. NCC.4 qualification 3: text and direct `CBRCOMP1` differ in 36 bytes (18 RX swaps) and are not claimed byte-equal |
| 10 | P/CP code-site oracle | NCC.2: [frozen sites](ncc2-sites-20261222.md), [execution](ncc2-visits-20261222.md), suite 017-0016 to 0018 | Resolved. NCC.5 qualification 3: the frozen digests compare after normalizing the job date stamp and the assembler's END-record date |

### Also in scope

| Item | Where settled | State |
| --- | --- | --- |
| `COMPBLIB` versus `BLIB` | NCC.0 D7 ([core runtime](ncc0-core-runtime-20261217.md)): one shared assembled runtime, `BLIB` and `COMPBLIB` built from common source, exactly one selected per link; compared in 017-0010 | Link selection settled. **Open: which library the distribution carries ("detailed release inventory remains separate" in the contract) and the native `BLIB` against interpreter-built `LIB` comparison (NCC.5 qualification 7)** |
| `DEBUGINT` and G!150 | NCC.1 JOB 598 and [NCC.3](ncc3-debugint-20261223.md): FORMTREE at G!150, DEBUGINT at G!310, no reassignment; registry reconciled 23 December; suite 019 | Resolved. Limit: no BCPL expression result of DEBUGINT is specified; private status is 0 or 12 |
| Three unpromoted checks | [NCC.3](ncc3-closure-20261223.md): `run-cbr7-round-b` into suite 014 (all 18 cases), `run-cbr5-limits` and `run-cbr5-static` into suite 018; historical runners retained, duplicate shared-vector execution retired | Resolved |
| Self-compilation to a fixed point | [NCC.4](ncc4-closure-20261224.md): stage objects byte-identical; load modules differ only in the link time stamp (owner-approved); the three `X'80000000'` spelling differences are the only exceptions against the bootstrap build; suite 020 | Resolved (qualified, nine qualifications) |
| `PM`, `$IOS$`, `EDITMAIN` | NCC.0 D6: historical evidence only, revisit only on a demonstrated dependency; no later march recorded one, and the compiler builds linked and rebuilt themselves without them | Resolved: not restored |

### Self-compilation criteria

| Criterion | State |
| --- | --- |
| 1 Stage 1 compiles the compiler's own sources | NCC.4 round A and B (seed `CBRCOMP`, eleven inputs) |
| 2 Stage 2 from `CBRCOMP1` | NCC.4: `CBRCOMP2` linked from generation 2 |
| 3 Fixed point, and match with bootstrap-built objects where the oracle says | NCC.4, with the approved variance above |
| 4 The compiler builds without the bootstrap compiler; bootstrap seed kept for clean-room reconstruction, never on tape | NCC.5, **qualified**: routine jobs use no bootstrap step, but the seed install uses it once and every rebuild repeats it; jobs were submitted through host tools |

### Original decisions D1 to D9

| ID | Outcome | Where |
| --- | --- | --- |
| D1 name and prefix | Accepted, 17 December | [opening](ncc0-opening-20261217.md) |
| D2 sequencing | Cambridge first, then BSL: this closure satisfies the condition; BSL opens separately | [contract](ncc0-execution-contract-20261218.md) |
| D3 scope | Accepted: five carried rows, library selection, DEBUGINT, three checks | contract |
| D4 fixed-point definition | Approved: identical date inputs, byte-identical raw decks; load-module variance limited to the link time stamp | contract, NCC.4 |
| D5 bootstrap dependence | Contract wording: routine application development and self-reconstruction entirely on MVS, repository bootstrap recovery kept. Shown for the build cycle; **submission from MVS alone not shown** | NCC.5 qualification 5 |
| D6 PM, $IOS$, EDITMAIN | Evidence only | contract |
| D7 COMPBLIB vs BLIB | Link selection settled; release inventory open (above) | contract, NCC.0 core runtime |
| D8 unpromoted checks | Promoted (014, 018) with historical runners retained | NCC.3 |
| D9 registry | No new allocation; G!150 and G!310 recorded; **G!3 and G!112 not recorded** (row 2) | registry, NCC.1 |

### Baseline kept green

The suites named on the milestone page and the later promoted suites passed at the closing gate (011 to 016 at 8bcb0640; 017 to 020 at 955d7cd1; 021 at f9e00cc0).
Permanent coverage: suites 017 to 021; 21 suites, 379 owned identities, 388 references.

## Qualifications

The milestone closes with every qualification of the march closures NCC.2 to NCC.5 unchanged, in particular the eleven of NCC.5 and the nine of NCC.4. No row is converted to unconditional acceptance.

## Later obligations (release, tape and later work)

1. **Show builds submitted from MVS alone** (NCC.5 qualification 5): no host Python or WSL tool in the submission path.
2. **Settle how a release carries both the native compiler and the historical Cambridge source.** The current release manifest [`BCPL-0.1.0-rc4.yaml`](../../distribution/manifest/releases/BCPL-0.1.0-rc4.yaml) declares `native_compiler: absent` and `cambridge_source: included`. `tools/distribution/validate-manifest.py` (line 141) already refuses `native_compiler: included` together with `cambridge_source: included`, as recorded in [`schema-v1-design.md`](../../distribution/manifest/schema-v1-design.md) lines 101 to 102 "pending a separate native-executable schema review"; `native_compiler: included` also requires TA.6 evidence and the nine compiler datasets. The obligation is that review and the manifest change for a release that includes the native compiler, not a new refusal. The "included" configuration is described in the [release decision](../../distribution/release-without-native-compiler-decision-20261116.md).
3. **Site-independent JCL** without `HERC02` and without a `dspal` job card: the checked-in `native-cambridge-compiler/jcl/*.jcl` members name `HERC02` datasets, and they carry no job card of their own (`dspal submit` and the suite runner add one).
4. **Unresolved rights.** The seed image is committed with owner approval; other compiler binaries and object decks are not. Rights stay preserve-first with no new grant.
5. **Registry:** record G!3 and G!112 for the native compiler (row 2); decide which of `BLIB` and `COMPBLIB` the distribution carries.
6. **Automatic ABEND dispatch** verification; native `BLIB` against `LIB`; the NCC.4 qualifications (large literals, three fixtures, text against direct path).

## Not claimed

Release, tape or publication production; installation or promotion beyond the additive `CAMB_LOAD(CBRCOMP)` installed in NCC.5; historical-compatibility certification beyond the demonstrated corpus; BSL; a rights position. Opening BSL or the release milestone needs its own approval and is not done here.

## Revision notes
- 2026-12-25 — Claude Code (Claude Sonnet 5.5): initial record.
- 2026-12-25 — Claude Code (Claude Sonnet 5.5): corrected later obligation 2 (the `cambridge_source` key, the validator refusal and the current manifest already exist).
