# Agent workflow status

**Prepared by** — Claude Code (Claude Sonnet 5.5), 2026-12-09; owner direction recorded in the project thread

**Status** — Living record. It records coordination only; milestone status and acceptance remain in `packaging/milestones/`.

Rules are in section 5 of [`AGENTS.md`](../../AGENTS.md). Before starting work, check this record, open pull requests and `main`. After a commit or merge, add a log entry and update the other sections in the same change where practical.

## In-flight work

| Agent | Branch or `main` | Task / files | PR | Next step |
| --- | --- | --- | --- | --- |
| Claude Code | `claude/ncc5-and-ncc-closure` | NCC.5 and Native Cambridge Compiler milestone closure records (`packaging/milestones/`) | PR pending | Owner merges |
| Claude Code | `claude/bsl2-closure-proposal` | BSL.2 closure proposal record and milestone index line | PR pending | Owner decides closure (qualified) or asks for more |
| Claude Code | `claude/bsl3-closure-proposal` | BSL.3 closure proposal record and milestone index line | PR pending | Owner decides closure (qualified) or asks for more |
| Claude Code | `claude/bsl4-implementation` | BSL.4 offline implementation: suite 025, examples, manual, checker, scripts, evidence summary, distribution proposal | PR pending | Owner merges, then runs round A |
| Claude Code | `claude/rel4-guide-repack-*` | REL.4 CLOSED (qualified) by the owner 30 Dec 06:45Z; rounds A to C PASSED (owner-reported). In this change: guide revision 2 text, `repack-release` (tested, not run), round D teardown script (approved by the owner, not run), closure records | PR pending | Owner merges, runs round D, later runs the repack |
| Claude Code | `claude/rel5-published-1` | Registry record of the published 0.2.0-rc1 prerelease, README and guide pointers, REL.5 and Release milestone closed (qualified) by the owner 30 Dec 17:53Z | PR 230 | Owner merges |
| Claude Code | `claude/third-party-notices-1` | `THIRD-PARTY-NOTICES.md`, `PUBLIC-RELEASE-AUDIT.md`, `LICENSE.md` origin-of-the-parts update | PR pending | Owner merges |
| Claude Code | `claude/owner-review-modes-opening-1` | Owner Review (marches OR.1 to OR.4) and Execution Modes (EM.0 to EM.3) openings, both OPEN by the owner 30 Dec 22:14Z, under `packaging/milestones/owner-review/` and `execution-modes/` | PR 232 merged | Owner decides the listed decisions |
| Claude Code | `claude/em0-record-1` | Execution Modes EM.0 record (`packaging/milestones/execution-modes/`) and milestone index line; probes stay untracked | PR 234 merged | Owner merges |
| Claude Code | `claude/readme-refresh-1` | Owner Review findings 1 to 3: `README.md`, `system-extensions/README.md`, compile-and-run how-to, Standard Library reference (documentation only) | PR 235 merged | Owner merges |
| Claude Code | `claude/em0-closed-em1-open-1` | EM.0 closed and EM.1 open (owner, 31 Dec 12:33Z): EM.0 record, milestone index line | PR 236 merged | Owner merges |
| Claude Code | `claude/em1-update-1` | Execution Modes EM.1 record update: EM.1 CLOSED (qualified) and EM.2 open for offline preparation (owner, 31 Dec 15:21Z) | PR 238 merged | Owner merges |
| Claude Code | `claude/em2-results-1` | Execution Modes EM.2 results record (`packaging/milestones/execution-modes/`) and milestone index line; probes stay untracked | PR 239 merged | Owner merges; owner decides EM.2 closure |
| Claude Code | `claude/em3-closure-1` | EM.3 result of the first passing bench round: case READMEs, EM.3 decision record, how-to page build steps, milestone index line; closure wording drafted, held until the owner decides | PR 243 merged | Owner decides closure (now, or after a 3270 trial of CONVERSE) and merges |
| Claude Code | `claude/mvs-clock-milestone-definition` | MVS Clock milestone definition (`packaging/milestones/mvs-clock/`, defined, not open) and index line; record corrections for Execution Modes and the status rows | PR pending | Owner merges; opening needs the owner's separate yes |
| Claude Code | `claude/define-five-milestones-1` | Seven milestone definitions (not open), proposed order, index lines (`packaging/milestones/`) | PR pending | Owner merges; opening each needs the owner's separate yes |
| Claude Code | `claude/ac3-closure-1` | AC.3: `AGENTS.md` section 5 note on automatic checks, closure record (qualified), index line | PR pending | Owner merges; milestone closes on merge |
| Claude Code | `claude/nc2-results-1` | Native Coroutines NC.2 results, NC.3 documentation and closure record (merge closes the milestone) | PR pending | Owner merges; Owner merges; the merge closes the milestone |
| Claude Code | `claude/project-thread-ujsdtr` | MVS Clock opened by the owner 2 Jan 12:10Z: CK.0 record, Hercules time-base overview, reader `ck_clock.py`, CK.1 measurement job and bench script (not run); Problem Reporting and Performance recorded as shelved (`packaging/milestones/`, `tools/checks/`) | PR pending | Owner merges; CK.1 round A needs the owner's separate yes |

Add a row before starting work that spans more than one commit or PR; remove it when merged. The other agent does not start work on listed files.

## Completed work log

### 2027-01-02 — Suite 026 passed on MVS; test-result identification rule (owner-reported)

`tools/tests/run-promoted-suite native-coroutines --run` at `main` 27423adc, 2027-01-02 03:37 UTC, evidence folder `workarea/promoted-suites/native-coroutines/20270102T033736Z-4m8iiyd7`: 6 PASS, 0 FAIL, including the first run of NCOF (jobs 6071 to 6076, extra). Recorded in the [NCQ record](../milestones/native-coroutines/ncq-qsam-coroutines-20270101.md). The owner's rule that job numbers are never an identifier alone (they wrap after 10000) is now in `AGENTS.md` section 6. The BCPLQSAM-with-coroutines work (PRs 256 to 260) is complete and its in-flight row is removed.

### 2026-12-31 — EM.3 closure proposed on merge; CONVERSE worked at a 3270 (owner-reported, PR 243 merged)

`CONVERSE` built into `HERC02.BCPL.EMODES.LOAD` (jobs 5963 to 5966, RC 0) and run at a 3270 by the owner, 22:49Z. The merge of this change closes EM.3 and the Execution Modes milestone (qualified). Recorded in the [EM.3 record](../milestones/execution-modes/em3-decisions-20261231.md).

### 2026-12-31 — EM.3 cases 201 and 202 passed on TK5 (owner-reported)

PRs 241 and 242 merged. The first bench round stopped with runner RC 65 (`run-regression` did not list 201 and 202); after the fix, `em3-run-cases` at `main` 708e1f8d ran both cases: 2 PASS, 0 FAIL, run-suite rc 0, first compile (production profile). Recorded in the [EM.3 record](../milestones/execution-modes/em3-decisions-20261231.md). Agent-side checks and owner-reported results are kept apart there.

### 2026-12-30 — Third-party notices brought up to date (PR pending)

`THIRD-PARTY-NOTICES.md` gains "Origin of the parts", matching the `0.2.0-rc1` guide (native compiler, Standard Library, extensions, owner statements of 30 Dec). Rights unchanged. The published zip and tape keep the notices frozen at `7630ffc4`; `check-rel5-zip` reads that commit, so it is unaffected. Agent-side read only; nothing run on the bench.

### 2026-12-30 — 0.2.0-rc1 published as a GitHub prerelease; REL.5 and the Release milestone closed (qualified)

Tag `v0.2.0-rc1` on main 217d2f83, release id 504309729, asset `BCPL-0.2.0-rc1-BC0007.zip` SHA-256 `b7bb3d5e…2dc0` (repack-2, guide revision 3); `publish-release --verify` PASSED (owner-reported). Closed by the owner 17:53Z. Rights remain unresolved. Recorded in the [REL.5 record](../milestones/release/rel5-result-and-closure-proposal-20261230.md) (PR 230).

### 2026-12-28 — Release REL.0 gate passed (owner-reported); closure proposed

At main 98417a69: clean rebuild RC 0 in 10m 17s (JOBs 4981, 4983, 5044, 5055, 5090, 5092); production 219 PASS / 1 SKIP (083) / 0 FAIL with device cases; suites 011 to 025 all PASS. One uninterrupted run. Not closed; the owner decides. See the [result record](../milestones/release/rel0-result-and-closure-proposal-20261228.md). The existing MVS instance was rebuilt, not an untouched TK5.

### 2026-12-26 — BSL.4 round A passed (owner-reported); PR 166 merged

Round A at main 99c01e94: BSL4A JOB 3564, BSL4B 3565, BSL4C 3566, BSL4D 3567 all PASS with every step RC 0000 (all 63 subsets run); BSL4E JOB 3568 PASS, only the run step RC 0016 as intended. Recorded in the [evidence summary](../evidence/bcpl-standard-library/README.md). The closing gate (clean rebuild, evidence, full regression with suite 025) is next and needs the owner's own Y per stage; the gate script no longer runs stage 4 itself (the evidence manifest is cumulative).

### 2026-12-26 — BSL.4 opened (PR 165 merged); rules I1 to I10 confirmed; offline implementation drafted

[Opening record](../milestones/bcpl-standard-library/bsl4-opening-20261226.md). Offline only: suite 025 `bsl-integration` (five identities), `run-bsl4-build` (BSL4A to BSL4E), two all-sections workflows (`BSLTI1`, `BSLTI2`), the selective-link program and its 63 subsets, the duplicate-export job, four tested examples, the manual `docs/Guide-to-the-BCPL-Standard-Library.md`, `check_bsl_consistency.py`, `run-bsl4-round-a`, `run-bsl4-keep-evidence`, `run-bsl4-closing-gate`, an [evidence summary](../evidence/bcpl-standard-library/README.md) and a [distribution proposal](../milestones/bcpl-standard-library/bsl4-distribution-proposal-20261226.md). Agent-side checks: unit tests, deck lint, registry checks, an independent Python recomputation of the expected values. Nothing has run on MVS; the BCPL has not been compiled.

### 2026-12-26 — BSL.3 opened (PR 160 merged); rules S1 to S10 confirmed; offline implementation drafted

[Opening record](../milestones/bcpl-standard-library/bsl3-opening-20261226.md). Offline only: headers `BSLSORT` and `BSLCOLL`, sections `BSLSORT` (8 routines, G!362-G!369) and `BSLCOLL` (19, G!371-G!389), thirteen test applications (six sorting and searching with 158 cases, four collections with 154, two cross-family with 37, one all-headers with 15), `run-bsl3-build`, suite 024, `run-bsl3-round-a` and `run-bsl3-round-b`, registry rows. Agent-side checks: unit tests, deck lint, and a Python model of the heapsort, the bounds and the queue ring (not evidence about the BCPL source, which has not been compiled). Nothing has run on MVS.

### 2026-12-26 — BSL.3 bench rounds passed (owner-reported); closed (qualified) by the owner

Round A first run (BSL3A JOB 2963, main 5e025ba4) ABENDed S0C4 in BSLTS4 (a test helper overran its vector; PR 163). Rerun at main 80759353: BSL3A JOB 2967 (95 steps) and BSL3B JOB 2968 (101 steps) all RC 0000; round B: suite 024 2/2, suites 011 to 023 156/156, production 219 PASS / 1 SKIP (083) / 0 FAIL with device cases. Record: [closure proposal](../milestones/bcpl-standard-library/bsl3-closure-proposal-20261226.md). The owner closed BSL.3 (qualified, eleven qualifications) by card on 26 December. Next: BSL.4 needs a separate owner yes.

### 2026-12-26 — BSL.2 bench rounds passed; CLOSED (qualified) by the owner

Owner-reported at main fc48d817: round A BSL2A JOB 2368 (91 steps) and BSL2B JOB 2369 (95 steps) all RC 0000 after the PR 158 test split (the first run, JOB 2364, hit the compiler workspace limit); round B: suite 023 2/2, suites 011 to 022 154/154, production 219 PASS / 1 SKIP (083) / 0 FAIL with device cases. Record: [closure proposal](../milestones/bcpl-standard-library/bsl2-closure-proposal-20261226.md). The owner closed BSL.2 (qualified, seven qualifications) by card on 26 December. Next: BSL.3 needs a separate owner yes.

### 2026-12-25 — BSL.2 opened (PR 156 merged); rules M1 to M10 confirmed; offline implementation drafted

[Opening record](../milestones/bcpl-standard-library/bsl2-opening-20261225.md). Offline only: headers, sections `BSLMATH` and `BSLARR`, thirteen test applications (283 math, 101 array and 19 header cases), `check_bsl_names.py`, suite 023, round A and B scripts, registry rows G!391-G!400 and G!434-G!449. Agent-side checks: unit tests, deck lint, and a Python transliteration of `BSLMATH` against all 283 math cases (not evidence about the BCPL source, which has not been compiled). Nothing has run on MVS.

### 2026-12-25 — NCC.5 and the Native Cambridge Compiler milestone CLOSED (qualified) by the owner (24 December EST)

[NCC.5 closure](../milestones/native-cambridge-compiler/ncc5-closure-20261225.md) and [milestone closure](../milestones/native-cambridge-compiler/milestone-closure-20261225.md) (PR pending); BSL is a separate thread.

### 2026-12-25 — NCC.5 closing gate passed as a combination of runs; closure proposed (owner-reported)

Rebuild at e6bbb7b6; production and 011 to 016 at 8bcb0640; 017 to 020 at 955d7cd1 (after the date-stamp normalization of suite 017);
suite 021 PASS 4/4 at f9e00cc0 (after the report-decoding fix). Not one uninterrupted campaign; diffs between the commits touch only
`tools/` and `packaging/`. Proposal: [closure proposal](../milestones/native-cambridge-compiler/ncc5-closure-proposal-20261225.md); the owner decides closure.

### 2026-12-24 — NCC.5 closing gate, first attempt (owner-reported, main e6bbb7b6)

Clean rebuild RC 0 in 8m 49s including Guide Step 10; the full regression did not complete (bcplqsam device cases BLOCKED by the
owner's answer; coordinator crash in `parse_icint20g`). Fix and rerun plan in the
[record](../milestones/native-cambridge-compiler/ncc5-closing-gate-20261224.md).

### 2026-12-24 — NCC.5 suite 021 and Guide Step 10 merged (PR 130); closing-gate script drafted

`tools/checks/run-ncc5-closing-gate` (drafted, not run): offline checks, evidence step, clean rebuild with `--unattended` after one Y,
then the full regression (production selection, then promoted and NCC selections) after a separate Y, then the final evidence step.
Logs go to `mvs-state/ncc5-closing-gate/` because the rebuild deletes `workarea/`. `--regression-only` reruns only the regression.

### 2026-12-24 — NCC.5 evidence selection merged; suite 021 and Guide Step 10 drafted

PRs 124 to 129 merged: the evidence selection tool, its two widened passes and the rule that the clean rebuild deletes everything
in `workarea/`. Drafted offline, not run: suite 021 and Step 10 of the rebuild, in the
[record](../milestones/native-cambridge-compiler/ncc5-suite-and-restore-20261224.md).

### 2026-12-24 — NCC.5 round B resume run, tooling corrections drafted

Owner-reported (main 3f707081): `NCCRT` JOB 742 proved `NCCLIB` defines `BLIB`; two tooling faults (marker COND after the
expected RC 4, strict UTF-8 read of a report holding raw bytes) stopped the round. Corrected in the
[round B record](../milestones/native-cambridge-compiler/ncc5-round-b-20261224.md); 20 NCC.5 tests pass.
`NCCAPP`, `NCCREB`, `NCCMOD` have not run.

### 2026-12-24 — NCC.5 round B first run, correction drafted

Owner-reported: JOBs 697 (install), 699-730 (populate), 732 (`NCCRT`) passed; JOB 734 (`NCCAPP`) failed at the link
(unresolved `BLIB`; `NCCLIB` contributed nothing). The JCL error followed from the condition-code bypass. Correction,
proof of the library and `--resume` drafted in the [round B record](../milestones/native-cambridge-compiler/ncc5-round-b-20261224.md).
Agent-checked: 16 NCC.5 tests. `NCCREB` and `NCCMOD` have not run.

### 2026-12-24 — NCC.5 round B drafted

Seed image merged (PR 116, digest verified on the bench by the owner). Round B script `tools/checks/run-ncc5-round-b`,
`judge-ncc5` and marker steps in the job bodies drafted, see the
[round B record](../milestones/native-cambridge-compiler/ncc5-round-b-20261224.md).
Agent-checked: 16 NCC.5 tests, the script's gates, offline checks and skip path in a scratch worktree. Not run on the bench.

### 2026-12-24 — NCC.5 opened, round A prepared (offline)

Owner directed NCC.4 closure (PR 112, merged), opened NCC.5 and approved D1-D8 ([PR 113](https://github.com/cbmira01/BCPL-for-MVS/pull/113), merged). Round A in PR 114:
[design](../milestones/native-cambridge-compiler/ncc5-design-20261224.md),
[record](../milestones/native-cambridge-compiler/ncc5-round-a-20261224.md).
Agent-checked: 14 new tests, `prepare-ncc5.py --check`, `dspal populate all --dry-run`. Nothing ran on the bench.
Open: D8 seed-image regeneration after workarea cleanup; suite 021 waits for round B.

### 2026-12-24 — NCC.4 KLTD classified, suite 020 passed on the bench

PR 111 merged (`29d96b54`). Owner-reported: suite 020 PASS 2 of 2; KLTD is 18 RX index/base swaps (36 bytes)
plus translator IDR record 9, with the same 36-byte total as the NCC.2 deck difference. NCC.4 is not closed;
the closure proposal awaits the owner's decision.

### 2026-12-24 — NCC.4 closed (qualified)

The owner directed [NCC.4 closure](../milestones/native-cambridge-compiler/ncc4-closure-20261224.md) with the nine
qualifications. The milestone remains open. NCC.5 is not opened by this record.

### 2026-12-23 — NCC.4 round B passed (JOB 694), suite 020 and closure proposal drafted

Owner-reported: JOB 694 at `ba75f447` passed (18 applications, 33 object compares, load modules
differ between generations only in the IDR link time stamp). Agent-checked offline: KLTD classifier,
suite 020 registration (20 suites, 375 owners, 384 references), registry and NCC.4 unit tests.
Not yet run: `--loadcmp`/`--deckdiff` on the real report, and suite 020 on the bench.
[Round B record](../milestones/native-cambridge-compiler/ncc4-round-b-20261223.md),
[closure proposal](../milestones/native-cambridge-compiler/ncc4-closure-proposal-20261223.md).
NCC.4 is not closed. Closure is the owner's decision.

### 2026-12-23 — NCC.4 opened (planning only)

Owner directed opening [NCC.4](../milestones/native-cambridge-compiler/ncc4-opening-20261223.md)
at 845030b. Agent scanned compiler sources offline: one above-2^31 literal
(`GLOBWORD=#XC7D3F000`, bcpl line 458). No JES submission or bench evidence.
Decisions D1-D6 await owner approval.

### 2026-12-23 — NCC.3 closed (qualified)

The owner directed [NCC.3 closure](../milestones/native-cambridge-compiler/ncc3-closure-20261223.md)
after Batch G. The milestone remains open. NCC.4 remains unopened.

### 2026-12-23 — NCC.3 Batch G review

[JOBs 676–690](../milestones/native-cambridge-compiler/ncc3-registry-20261223.md)
account for all 15 Batch F submissions. NCC.3 remains open pending owner direction.

### 2026-12-23 — NCC.3 Batch F passed

Operator reported [47 passes](../milestones/native-cambridge-compiler/ncc3-registry-20261223.md)
at 8f9f6869. NCC.3 remains open.

### 2026-12-23 — NCC.3 approved registrations implemented

Owner approved [Batch E](../milestones/native-cambridge-compiler/ncc3-registry-20261223.md)
at 5c7c098e. Agent counted 373 identities and 382 references across 19 suites,
checked 47 dispatches and ran isolated tests. Full offline validation pending.
Batch F requires separate JES authorization.

### 2026-12-23 — NCC.3 Batch D target checks passed

Operator reported [JOB 660](../milestones/native-cambridge-compiler/ncc3-debugint-20261223.md)
PASS at 3e37a86c. Agent reconciled the binary comparison and prepared the
[Batch E proposal](../milestones/native-cambridge-compiler/ncc3-registry-20261223.md).
No live registry change or further submission.

### 2026-12-23 — NCC.3 DEBUGINT behavior and bindings passed

Owner reported [JOBs 657–659](../milestones/native-cambridge-compiler/ncc3-debugint-20261223.md)
PASS at 722721d0. Agent checked four isolated tests and simulated rendering
of the private IODRET observations. NC3STATD preflight pending.

### 2026-12-23 — NCC.3 Batch C passed

Owner reported [JOBs 655 and 656](../milestones/native-cambridge-compiler/ncc3-frames-20261223.md)
PASS at 902177b5. Agent counted 128 zero and 12 expected RC36 steps.
[Batch D](../milestones/native-cambridge-compiler/ncc3-debugint-20261223.md)
prepared with three isolated tests and simulated application renders.
Operator preflight and MVS evidence pending.

### 2026-12-23 — NCC.3 Batch B target probes passed

Operator reported [653 replay and 654](../milestones/native-cambridge-compiler/ncc3-static-20261223.md)
RC0 at 7a131c75. Agent prepared [Batch C](../milestones/native-cambridge-compiler/ncc3-frames-20261223.md)
and checked synthetic reports and simulated decks. Target preflight pending.

### 2026-12-23 — NC3STAT verifier correction

Operator reported [JOB 653](../milestones/native-cambridge-compiler/ncc3-static-20261223.md)
completed with expected RCs at a443c0c3. Agent reproduced the host ASM
lookup error and passed three isolated tests after repair. Replay pending.
NC3NAME was not submitted.

### 2026-12-23 — NCC.3 dependencies passed

Owner reported [NC3DEPS JOB 652](../milestones/native-cambridge-compiler/ncc3-static-20261223.md)
PASS at 44db6a2d. Agent prepared NC3STAT and NC3NAME, passed two isolated
tests and simulated rendering. Operator preflight and MVS execution pending.

### 2026-12-23 — NCC.3 section boundary verified

Operator reported [JOBs 649–651](../milestones/native-cambridge-compiler/ncc3-size-20261223.md)
PASS at aa3f4152. Campaign RC0. Agent prepared NC3DEPS and checked three
synthetic verifier tests and simulated rendering. Operator preflight pending.

### 2026-12-23 — NCC.3 size alignment

Owner reported JOBs 646–647 PASS and JOB 648 failed prediction at 36c9c0bb.
[Size record](../milestones/native-cambridge-compiler/ncc3-size-20261223.md)
explains the even trailer length, corrected oracle and three-job selection.
Agent passed three isolated tests. Target retry pending.

### 2026-12-23 — NCC.3 Batch A verified and Batch B size probes prepared

Owner reported dbe7e120 pull, diff, registry and coordinator RC0, 49 tests OK,
17 suites, 338 owners, 347 references and 10,926 historical references in 440 files.
Agent checked two isolated tests and five simulated deck renders for the
[size probes](../milestones/native-cambridge-compiler/ncc3-size-20261223.md).
Operator preflight and target verification pending. No JES submission.

### 2026-12-23 — NCC.3 opened

Owner approved [D1–D7](../milestones/native-cambridge-compiler/ncc3-opening-20261223.md)
at 05e08e7c. Agent checked all 17 suite manifests, counted 338 owners and compared
the two DEBUGINT routines. CBR.9 rows 1 and 2 resolved within JOBs 598, 601 and 602.
No new registration, JES activity or production change.

### 2026-12-23 — NCC.2 closed with qualifications

Owner reported JOBs 628–645 on 12f3d03f and directed
[NCC.2 closure](../milestones/native-cambridge-compiler/ncc2-closure-20261223.md).
Agent reconciled 18 PASS, zero FAIL and zero NOT_RUN with the job list.
CBR.9 rows 4 and 10 are resolved. NCC remains open. NCC.3 awaits opening.

### 2026-12-22 — NCC.2 permanent registration

Owner approved [suite 017](../milestones/native-cambridge-compiler/ncc2-registry-20261222.md).
Agent added 18 identities, two shared units, a private adapter and coordinator
support on the JOB 627 acceptance baseline 19ad7364. Host checks passed.
No JES job submitted. Target verification and owner review remain open.

### 2026-12-22 — NCC.2 NC2LIB acceptance

Owner approved [JOB 627](../milestones/native-cambridge-compiler/ncc2-compiler-20261221.md)
after reporting 81 tests and both replays passing on 8491e090. Agent
reviewed 48 raw comparisons per replay and both aggregate inventories.
NCC.2 remains open. Registry changes await proposal review.

### 2026-12-22 — NCC.2 NC2LIB offline replay

Owner reported [JOB 627](../milestones/native-cambridge-compiler/ncc2-compiler-20261221.md)
on 378cfc4d. All 86 steps passed. Two shifted LA sites caused panel RC=1.
Owner authorized comparator and replay changes. Agent verified the supplied
TXT pairs, 81 offline tests and four templates. Retained evidence review
and owner acceptance remain pending. No new submission.

### 2026-12-22 — NCC.2 NC2RUN accepted

Owner reported and accepted [JOB 626](../milestones/native-cambridge-compiler/ncc2-visits-20261222.md)
on 63c5220a. All twelve headings and 240 raw counts passed. Agent checked
the existing NC2LIB selection with simulated replay and checked shell syntax.
Targeted generation, qualification review and permanent registration remain open.

### 2026-12-22 — NCC.2 MAPSTORE heading repair

[JOB 625](../milestones/native-cambridge-compiler/ncc2-visits-20261222.md)
passed 12 executions and 240 raw counts on 8fb5c98f. The six IFOX
headings were missing. Owner authorized the BLIB repair. Agent passed
79 NCC.2 and five startup tests. Target verification remains pending.

### 2026-12-22 — NCC.2 NC2RUN prepared

After 0efc4db9 froze the site predictions, prepared [NC2RUN](../milestones/native-cambridge-compiler/ncc2-visits-20261222.md).
Agent passed 77 offline tests and a 74-step template. Operator preflight
and all OFF, P and CP executions remain pending.

### 2026-12-22 — NCC.2 site inventory accepted

Owner accepted [JOB 624](../milestones/native-cambridge-compiler/ncc2-sites-20261222.md).
All 18 artifact hashes and 30 independent predictions for each instrumented
mode were frozen before execution. No application result yet.

### 2026-12-22 — NCC.2 site inventory prepared

Following overflow acceptance at 22abc66a, prepared
[NC2SITES](../milestones/native-cambridge-compiler/ncc2-sites-20261222.md)
for OFF, P and CP. Agent passed 70 offline tests and the generation
template. Site review and hand-derived per-site visits remain pending.

### 2026-12-22 — NCC.2 controlled overflow accepted

Owner accepted [JOBs 622 and 623](../milestones/native-cambridge-compiler/ncc2-overflow-20261222.md)
on a8ff6cfe. Eight executions passed with all differences reconciled.
NCC.2 remains open for P/CP, coverage registration and review.

### 2026-12-22 — NCC.2 controlled overflow prepared

After normal entry acceptance at 19631ffc, prepared the
[overflow jobs](../milestones/native-cambridge-compiler/ncc2-overflow-20261222.md).
Agent passed 66 tests and two 69-step templates. No target evidence yet.
Review C and CK output and all differences before P/CP work.

### 2026-12-22 — NCC.2 normal entries accepted

Owner accepted [JOBs 619–621](../milestones/native-cambridge-compiler/ncc2-entries-20261222.md)
on 3c58dda1. Twelve executions passed with zero unexplained differences.
Controlled overflow and rejected-entry counting remain open.

### 2026-12-22 — NCC.2 normal entries prepared

Following 84131d8f, [C/K/CK checks](../milestones/native-cambridge-compiler/ncc2-entries-20261222.md)
passed 61 offline tests and three 68-step placeholder plans. No target
claim. Inspect all differences before overflow and count-order work.

### 2026-12-22 — NCC.2 aggregate acceptance

Owner accepted JOBs 610 and 611 and [compiler generation](../milestones/native-cambridge-compiler/ncc2-compiler-20261221.md).
Operator replay passed 72 artifacts and export inventory, RC 0.
Follow the NCC.0 interface for C stack checking and K call counting.

### 2026-12-22 — NCC.2 library review

JOBs 614, 616 and 617 replayed successfully. [JOB 618](../milestones/native-cambridge-compiler/ncc2-compiler-20261221.md)
passed on MVS. The comparator stopped before inventory. Owner approved
four scoped LA dispositions. Agent passed 57 offline tests. Operator
replay of 72 artifacts and aggregate export review remain pending.

### 2026-12-22 — NCC.2 code generator review

The operator verified both replays on 602c904f. NC2GEN JOB 617 returned
RC 0000. The owner approved the [CGC and CGD dispositions](../milestones/native-cambridge-compiler/ncc2-compiler-20261221.md).
All 55 offline tests passed. NC2LIB awaits three successful replays.

### 2026-12-22 — NCC.2 translation review and continuation

[JOB 616](../milestones/native-cambridge-compiler/ncc2-compiler-20261221.md)
passed all 86 MVS steps on ebda1411. Owner approved the stack correction
and TRNA comparison at +008C. Agent passed 53 offline tests. Replay the
two saved jobs before submitting only NC2GEN and NC2LIB.

### 2026-12-22 — NCC.2 workspace retry prepared

On a0558acb the operator replayed JOB 614 successfully. JOB 615 stopped
in GENCNT with translator error 145. The owner approved a 128 KiB native
stack for NC2TRANS, NC2GEN and NC2LIB. See the [campaign record](../milestones/native-cambridge-compiler/ncc2-compiler-20261221.md).
Agent passed 51 tests and verified the NC2FRONT template stayed identical.
New target evidence remains pending.

### 2026-12-21 — NCC.2 JOB 613 acceptance and JOB 614 review

Owner accepted the lexer repair and JOB 613 and approved the
[JOB 614 comparison rules](../milestones/native-cambridge-compiler/ncc2-compiler-20261221.md).
Agent passed 51 offline tests and checked supplied card excerpts.
Full saved-report replay and three private jobs remain on the bench.
Do not repeat NC2FRONT for this continuation.

### 2026-12-21 — NCC.2 source characters

[JOB 612](../milestones/native-cambridge-compiler/ncc2-compiler-20261221.md)
stopped at GENANT RC=8 on 6fb86331. Owner approved the native LEX repair.
Agent passed 47 offline tests, input inventory and five placeholder decks.
Verify NC2CHARS before retrying NC2FRONT and continuing the other jobs.
No new target results.

### 2026-12-21 — NCC.2 compiler matrix prepared

On base a25386ab the owner authorized continuation, commit and push.
[Compiler generation](../milestones/native-cambridge-compiler/ncc2-compiler-20261221.md)
covers ten compiler sections and two BLIB configurations. Agent passed
43 NCC.2 tests and four 86-step templates. No new JES results. Jobs 610
and 611 remain reconciled pending owner acceptance.

### 2026-12-21 — NCC.2 linked sections PASS

Operator reported [JOB 611](../milestones/native-cambridge-compiler/ncc2-sections-20261221.md)
at 0614297c. Both sections reconciled automatically. Agent repeated 38
offline tests successfully. No retry needed. NCC.2 remains open.

### 2026-12-21 — NCC.2 linked sections prepared

On base f9659fb6 the owner directed continuation and authorized commit and push.
[NC2SECTS](../milestones/native-cambridge-compiler/ncc2-sections-20261221.md)
pairs two private sections on all four paths. Agent passed 38 offline tests.
No submission. JOB 610 reconciliation remains recorded separately.

### 2026-12-21 — NCC.2 storage review and automatic diagnostics

On base 0ea67962 the operator reported JOB 610 PASS. All 81 raw differences
are explained in the [application record](../milestones/native-cambridge-compiler/ncc2-apps-20261221.md).
Owner requested automatic reviews. Agent passed 34 NCC.2 tests including
synthetic JOB 610 fields and checked three application templates offline.
No new JES submissions.

### 2026-12-21 — NCC.2 application review and storage fixture

On base c8573bdb the owner accepted JOB 608 and qualified JOB 609.
See [application evidence](../milestones/native-cambridge-compiler/ncc2-apps-20261221.md).
Agent verified both reconstructed CODE hashes and the reviewed exception.
The separate run-ncc2-store runner selects NC2STORE alone. No JES submission.

### 2026-12-21 — NCC.2 application campaign prepared

On base eb46d9e1, tools/checks/run-ncc2-apps prepares NC2WORDS followed
by NC2FLOAT. Each private job compares four builds and executions. The
runner checks the JOB 606 image digest before submission. Agent passed
80 NCC and 57 CBR tests and prepared both 68-step templates with placeholder
INTIN. Actual candidate staging and MVS execution remain pending separate
JES authority. Preserve reports and investigate any failure before retry.

### 2026-12-21 — NCCEMPTY accepted

[Owner evidence and difference review](../milestones/native-cambridge-compiler/ncc2-entry-20261221.md)
at 856a8b0d. JOB 606 built the repaired private candidate. JOB 607 passed
all four executions. Agent reconciled all 48 differences per cross-path
pair from the owner-supplied lists. Keep jobs 604 and 605 as failed attempts.
Next use the pinned private image for the expanded NCC.2 corpus.
No installation or further JES authorization.

### 2026-12-21 — NCC.2 CGB scope correction

[JOB 605](../milestones/native-cambridge-compiler/ncc2-entry-20261221.md)
at d3857bb6 failed C07CMP with CODE=8 despite zero step RCs. Owner confirmed
HOSTNAMECHAR was undeclared. NC2ENTRY did not run. Agent checked 75 NCC
and 57 CBR tests and prepared the two private decks. Owner authorized
one corrected retry. Await fresh bench evidence.

### 2026-12-21 — NCC.2 procedure-name listing repair

[JOB 604 and repair](../milestones/native-cambridge-compiler/ncc2-entry-20261221.md)
on base 14ac6e80. Owner reported all MVS steps successful and CODE comparison
failure. Agent verified 74 NCC and 57 CBR offline tests and private JCL
preparation. NC2CGB and NC2ENTRY await operator execution under separate
JES authority. Installed RSTCOMP remains unchanged.

### 2026-12-21 — NCC.2 NC2EMPTY prepared

On base b01606e5 the owner approved the push and one NC2EMPTY submission.
Agent verified 69 offline tests and generated one private 67-step job.
The shared panel now supports an optional pre-submission check. NC2EMPTY
checks the retained JOB 599 and 600 hashes and decoded sections before JES.
Compare RSTCOMP and private CBRCOMP via IFOX and direct SYSGO. Preserve
the two CODE streams, four objects, raw difference reports and JES evidence.
The decoder targets one named zero-origin BCPL section. Bench replay,
execution and review of record differences remain pending. Investigate
failures before retry.

### 2026-12-20 — NCC.2 decoded section comparison

On base e92d36fe, added tools/checks/ncc2_compare.py and test_ncc2_compare.py.
Agent ran 59 offline tests successfully (53 NCC.1 and six NCC.2).
Synthetic NCCEMPTY fragments exercise byte coverage, entry, relocation
semantics and common origins. Binary FB80 decoding and replay of actual
decks remain pending. No NCC.2 JES activity or target acceptance.

### 2026-12-20 — NCC.2 opened by owner direction

[Opening and approved comparisons](../milestones/native-cambridge-compiler/ncc2-opening-20261220.md)
on base c029c6bc. Agent reviewed the contract and existing comparison tools.
Owner-reported NCC.1 results remain separate. No NCC.2 JES authority or
target evidence. Next prepare the offline comparator before a code push.


### 2026-12-20 — NCC.1 closed by owner direction

Owner reported JOB 603 at 3643e626. [Closure](../milestones/native-cambridge-compiler/ncc1-closure-20261220.md)
records the four acceptance categories and retained limits. NCC.2 is unopened.
No further JES activity authorized.

### 2026-12-20 — Native handler selection passed

Owner reported JOB 602. Agent prepared [NC1WORK](../milestones/native-cambridge-compiler/ncc1-workspace-20261220.md) and verified 53 offline tests. No agent JES submission.

### 2026-12-20 — Native interface passed and handler verification prepared

Owner reported JOB 601. Agent prepared [NC1HAND](../milestones/native-cambridge-compiler/ncc1-handlers-20261220.md) and ran 51 passing offline tests. No target activity by agent.

### 2026-12-20 — Direct SYSGO passed and compiler interface cases prepared

Owner accepted [NCCEMPTY functional equivalence](../milestones/native-cambridge-compiler/ncc1-first-20261220.md).
Agent prepared [NC1IFACE](../milestones/native-cambridge-compiler/ncc1-interface-20261220.md)
and verified 49 passing offline tests. No agent target activity.

### 2026-12-20 — Native /LN/ passed and direct SYSGO prepared

Owner reported [JOB 599](../milestones/native-cambridge-compiler/ncc1-first-20261220.md).
Agent verified unchanged /LN/ deck generation and 47 passing offline tests.
No agent JES submission.

### 2026-12-20 — Live bindings passed and first native compilation prepared

Owner reported [JOB 598](../milestones/native-cambridge-compiler/ncc1-bindings-20261220.md).
Agent prepared [NC1FIRST](../milestones/native-cambridge-compiler/ncc1-first-20261220.md)
and ran deck preflight and 45 passing offline tests. No agent submission.

### 2026-12-20 — Pre-COMPILE startup prepared

Construction evidence reached main at 13ac924d. No Actions run.
[NC1BOUND](../milestones/native-cambridge-compiler/ncc1-bindings-20261220.md)
replaces the private startup transfer with a live snapshot and cleanup.
Agent ran 43 passing offline tests and deck preflight. No JES submission.

### 2026-12-20 — Private construction passed

Owner reported [JOB 597](../milestones/native-cambridge-compiler/ncc1-construction-20261220.md)
at 6c2d9b7d. All 72 steps and both static checks passed. No COMPILE entry.

### 2026-12-20 — Private CBRCOMP construction prepared

MAPSTORE evidence reached main at e73bb6d0. No Actions run.
[NC1BUILD](../milestones/native-cambridge-compiler/ncc1-construction-20261220.md)
prepares two temporary links with the same private runtime. Agent verified
40 offline tests and preflight. No JES submission or CBRCOMP execution.

### 2026-12-20 — MAPSTORE probes passed

Owner reported [jobs 595–596](../milestones/native-cambridge-compiler/ncc1-readiness-20261220.md)
at b8103893, both PASS, 70 passing jobs total. Preparation of the
construction campaign approved. No compiler execution.

### 2026-12-20 — NCC.1 diagnostic follow-up

The deferred maintenance record reached main at 8342352f. No Actions run.
[Readiness review](../milestones/native-cambridge-compiler/ncc1-readiness-20261220.md)
records PRINTWIDTH adaptation, save-area findings, 37 passing offline
tests and two prepared map decks. No new target evidence. Next verify
those maps with owner approval before private construction.

### 2026-12-20 — Pending repository maintenance

Recorded the [directory review](README.md#pending-repository-maintenance)
after NCC and before BSL. No files moved. At bae542bc the agent ran
34 NCC.1 offline tests successfully. No new bench evidence.

### 2026-12-19 — NCC.1 runtime limits retry passed

Owner ran [jobs 589–594](../milestones/native-cambridge-compiler/ncc1-limits-20261219.md)
at 06e3467f. All 74 steps returned RC 0 with the expected probe output.
NCC.1 has 68 passing jobs across 526–587 and 589–594. JOB 588 never
executed. Review the contract, ten compiler sections, effective bindings
and compiler stack measurement plan next. CBRCOMP has not run.
No target campaign or march transition is authorized by this record.

### 2026-12-19 — NCC.1 PARM continuation repair

Owner reported IEF629I at statement 102 and IEF605I at 103–104 in
[JOB 588](../milestones/native-cambridge-compiler/ncc1-limits-20261219.md).
No steps ran. The other five jobs were never submitted. The repaired
panel passed deck preparation and 31 offline tests.

### 2026-12-19 — NCC.1 runtime limits panel approved

[Six private jobs](../milestones/native-cambridge-compiler/ncc1-limits-20261219.md)
cover TIME, PARM, stack high-water readings and coroutine switching and
overflow. Offline preparation and 31 tests passed. No target evidence
yet for this panel. CBRCOMP execution remains separate.

### 2026-12-19 — NCC.1 private batch logging passed

Owner ran [jobs 583–587](../milestones/native-cambridge-compiler/ncc1-logging-20261219.md). All 60 step results matched expectations. NCC.1 remains open.

### 2026-12-19 — NCC.1 batch logging prepared

Owner approved the fallback design and implementation push.
[Five private jobs](../milestones/native-cambridge-compiler/ncc1-logging-20261219.md)
passed offline preparation. Target authorization and results remain pending.

### 2026-12-19 — NCC.1 DATE and controlled ABORT passed

Owner ran [jobs 575–582](../milestones/native-cambridge-compiler/ncc1-diagnostics-20261219.md) at c8087119. All 96 step results matched expectations. NCC.1 remains open. CBRCOMP has not run.

### 2026-12-19 — NCC.1 DATE and controlled ABORT prepared

[Eight private jobs](../milestones/native-cambridge-compiler/ncc1-diagnostics-20261219.md)
passed offline preparation. No target results or compiler execution.

### 2026-12-19 — NCC.1 private stream and FB80 panel passed

Owner approved and ran [jobs 565–574](../milestones/native-cambridge-compiler/ncc1-io-20261219.md)
at a1707d59. Transcript review confirmed 155 expected step results and
panel RC 0. NCC.1 remains open. No CBRCOMP execution or installation.

### 2026-12-19 — NCC.1 stream and record panel prepared

[Private BCPLIO and panel](../milestones/native-cambridge-compiler/ncc1-io-20261219.md)
passed offline deck preparation and synthetic receipt checks. No new
target evidence. Owner authorized implementation and push only.

### 2026-12-19 — NCC.1 PARM and stack panel passed

Owner reported [jobs 548–564](../milestones/native-cambridge-compiler/ncc1-parm-20261219.md)
at c0bf9bec (no push workflow). Campaign RC 0. Agent matched 187 step
results and 17 verdicts to the plans using the supplied transcript.
The approved campaign is complete. NCC.1 remains open.

### 2026-12-19 — NCC.1 private campaign authorized

Owner reported 17 decks passed preflight (RC 0) at f8d52863 and approved
one private EXEC PARM and stack campaign. Agent repeated offline validation.
No target results yet. Preserve reports and inspect JES before any retry.

### 2026-12-19 — NCC.1 parameter and stack candidate

Following startup evidence recorded at e95a89e1, prepared the
[private panel](../milestones/native-cambridge-compiler/ncc1-parm-20261219.md).
Agent checked 22 host tests, nine build decks and 17 parameter/stack decks.
No JES submission or installed changes. Target results pending.

### 2026-12-19 — NCC.1 native startup panel passed

Owner reported [jobs 535–547](../milestones/native-cambridge-compiler/ncc1-startup-execution-20261219.md)
at b18cd7b9 (no push workflow). Six RC 0 runs and seven expected RC 16
rejections passed. Agent reviewed returned output. NCC.1 remains open
for further runtime reconciliation before CBRCOMP.

### 2026-12-19 — NCC.1 private startup execution preparation

Owner returned jobs 526–534 PASS at 101d8994 (no push workflow).
[Execution procedure](../milestones/native-cambridge-compiler/ncc1-startup-execution-20261219.md)
and runner in this commit. Agent ran 18 focused host tests successfully.
Await operator execution of the 13 probes. NCC.1 remains open.

### 2026-12-19 — NCC.1 export bounds

Owner JOB 525 at b0b17ad3 (no push workflow) established the G!150
export above MAXGN 100. [Evidence and repair](../milestones/native-cambridge-compiler/ncc1-startup-build-20261219.md)
in this commit. Agent verified 15 focused tests and nine deck checks.
New assembly and link evidence pending.

### 2026-12-19 — NCC.1 JOB 524 build failure

At ffb8edab (no workflow triggered), owner recovered actual JOB 524 evidence: all three candidate assemblies RC0/severity0; CEMPTY RC12 VARIABLE_TEXT; later steps bypassed/JCL error. No candidate links or runs accepted. [Correction and evidence](../milestones/native-cambridge-compiler/ncc1-startup-build-20261219.md) in the commit containing this entry removes CODE DUMMY, uses PS FB80 SYSGO, globally gates dumps, handles identical START banner copies. Agent checks: 14 focused unit tests and 9 build-only decks PASS. Fresh build required because JCL changed; preserve original failure.

### 2026-12-19 — NCC.1 startup submission recovery

At c52efb43 (no workflow triggered), owner reported NCC1POS acknowledged as JOB 524; runner rejected its own acknowledgement format. JES reported idle afterward. [Recovery correction](../milestones/native-cambridge-compiler/ncc1-startup-build-20261219.md) in the commit containing this entry reuses the saved job and cursor; no duplicate submission. Agent checks: 9 build-only decks and 12 focused unit tests PASS. No target build/link verdict yet; remaining eight jobs gated on recovered evidence.

### 2026-12-19 — NCC.1 startup verification authorized

Candidate at a7c20c9 (no push workflow triggered). Owner approved the job-private panel. [Build/link evidence stage](../milestones/native-cambridge-compiler/ncc1-startup-build-20261219.md) prepared in the commit containing this entry. Nine build-only decks and nine host unit checks PASS. Await owner bench results; no candidate programs execute in this stage. No permanent writes, device operations or CBRCOMP execution.

### 2026-12-19 — NCC.1 startup candidate

Owner approved the first batch. Opening committed at 19291526 (no push workflow triggered). [Startup candidate and evidence](../milestones/native-cambridge-compiler/ncc1-startup-20261219.md): nine review-only private decks, five host unit checks, registry and coordinator PASS. The exact candidate revision is the commit containing this entry; no target evidence or production changes. Next: separately approved staged startup panel, then remaining runtime reconciliation.

### 2026-12-19 — NCC.0 closed

Owner accepted the contract at ed30f702 and [closed NCC.0](../milestones/native-cambridge-compiler/ncc0-closure-20261219.md). No workflow triggered at ed30f702. Agent checked closure links and status consistency. No MVS work. Await owner opening of NCC.1 before runtime reconciliation.

### 2026-12-18 — NCC.0 contract review

No workflow triggered at abe6244d. Owner retained D6, D8 and D9. Agent consolidated the [execution contract and acceptance matrix](../milestones/native-cambridge-compiler/ncc0-execution-contract-20261218.md) for review. Agent verified document links and matrix coverage, 70 offline unit tests, both CBR.7 self-tests, registry and coordinator. NCC.0 remains open. No target activity.

### 2026-12-18 — NCC.0 historical compiler interface

No workflow triggered at 8e3ec688. Owner approved [historical DD names and EXEC PARM syntax](../milestones/native-cambridge-compiler/ncc0-compiler-interface-20261218.md). Agent checked source references and CBR.4 and CBR.8 offline cases. No target activity.

### 2026-12-17 — NCC.0 static section registration

No workflow triggered at 8fc86a60. Owner approved the nine-address compiler table, empty single-section table and byte-exact dated stage comparisons in [general section registration](../milestones/native-cambridge-compiler/ncc0-static-sections-20261217.md). Agent checked ten source witnesses and 55 CBR.4 and CBR.8 offline tests. No target activity.

### 2026-12-17 — NCC.0 shared Core Runtime

No workflow triggered at 5b1f982b. Owner approved [shared objects and library selection](../milestones/native-cambridge-compiler/ncc0-core-runtime-20261217.md). Agent verified 55 focused offline tests. Multi-section initialization remains open. No MVS activity.

### 2026-12-17 — NCC.0 organization approved

Opening f79041d5 triggered no Actions workflows. Owner approved [source ownership and qualifiers](../milestones/native-cambridge-compiler/ncc0-source-ownership-20261217.md). Agent ran 36 CBR.4 and 19 CBR.8 offline tests successfully. Runtime selection remains proposed. No migrations or MVS operations.

### 2026-12-17 — NCC and NCC.0 opened

Owner authorized planning at 99de10cc. [Opening](../milestones/native-cambridge-compiler/ncc0-opening-20261217.md) records the accepted baseline and pending decisions. Agent verified registry and coordinator offline, RC 0. Next review source ownership and runtime selection. No target activity.

### 2026-12-17 — Standalone Step 6 repair closed

[Clean-room evidence](clean-room-rebuild-20261217.md) at 8fdde790 supersedes the pending verification below. Agent verified DR.5 run 12. Owner reported a fresh RC 0 rebuild and 312 PASS with one expected SKIP across 14 supported selections. Next is owner-directed NCC.0 planning. NCC remains unopened.

### 2026-12-17 — Full-driver test fixture

- DR.5 run 11 at 5b2ca044 failed the unit gate. Nine full-driver tests lacked the restored builder stub and installed member listings. The other nine gates passed. Added those fixture responses and included both rebuild tests in the push filter. All 24 local rebuild tests passed. Check the new run separately. Morkies verification remains pending.

### 2026-12-17 — Clean-room Step 6 repair before NCC

- Owner-reported Morkies evidence at 4a585927: CAMBBLD 9865 completed all 20 steps at RC 0. CAMBCOMP 9867 failed S806-04 loading ICINT20G. Step 6 stopped at RC 2. Neither regression panel ran.
- The automated driver omitted the manual guide's restored compiler build. Step 6 now runs the existing rebuild and checks both ICINT20G and RSTCOMP before compilation. DR.5 watches both drivers and the focused test.
- Agent verification: compared the remaining stages with the manual guide. Bash syntax passed. The offline harness reproduced the omission before repair and passed the sequence and five failure scenarios after repair.
- Pending operator evidence: fresh rebuild from Step 0 and supported regression panels. NCC remains unopened.

### 2026-12-17 — GitHub Actions after each push

The owner approved the standing rule in AGENTS.md section 5. The pushing agent checks the exact revision, follows triggered runs, inspects failure logs and reports outcomes. Compared the draft against 1b380f32 and confirmed that the only AGENTS.md change is the new rule. Neither documentation path matches the current DR.5 push filters.

### 2026-12-16 — Standalone DR.5 DEBUGINT maintenance

- After RTR closure 1bebd802, the owner directed a separate repair. ChatGPT Codex reproduced the failed source comparison. The CBR.7 source at e2b3a0a9 differs from cedf8dd4 in four regions outside DEBUGINT.
- Offline verification now proves the exact two-card delta from 0fde1b7c to cedf8dd4, checks the register 7 save and restore and compares the whole current source with e2b3a0a9. Future approved runtime edits need a reviewed update to that last reference. Use a checkout containing all three revisions.
- The offline driver and eight focused tests passed locally. Neither historical MVS mode changed its source precondition. No runtime changes, JES submissions or installation. DR.5 now also runs on pushes changing this driver, its tests or BCPLMAIN. Verify the published workflow independently.


### 2026-12-16 — RTR.4 and Regression Test Registry CLOSED without qualification

Owner accepted [closure](../milestones/regression-test-registry/rtr4-closure-20261216.md) at 859c65f8. DEBUGINT follows separately. NCC.0 remains unopened.

### 2026-12-16 — RTR.4 implementation

- CI revision 8c5cda4e passed the registry gate, coordinator, bootstrap inputs, 1,028 host tests and 813 packaging tests. The existing DEBUGINT gate alone failed. Documentation and acceptance matrix prepared. Await owner decision.

- ChatGPT Codex opened RTR.4 at e738bb94. Removed stale in-flight assignments after checking merged PRs 89–95, 99 and 100.
- Verified all 14 converted input tables against the original rows, including the byte-identical MR10 export. The original 1,025 host tests passed after retiring 13 TSVs. No target work.
- Published migration 4f4a337f. All 48 focused tests passed. The citation scan now excludes the 305 references in the 13 retired TSVs. The frozen reference tables are unchanged. Added explicit full registry validation to DR.5. DEBUGINT remains separate.

### 2026-12-16 — RTR.3 CLOSED without qualification

- ChatGPT Codex recorded [owner acceptance and both MVS campaigns](../milestones/regression-test-registry/rtr3-closure-20261216.md) at tested revision e0e611b4. All 19 ordinary comparisons matched and authorized BCPLQSAM passed 17/17. Both phases returned RC 0.
- Await approval for RTR.4. D7 remains open. The independent DEBUGINT check is unchanged.

### 2026-12-15 — RTR.3 opened and bench driver implemented

- ChatGPT Codex prepared the [bench driver and verification record](../milestones/regression-test-registry/rtr3-bench-20261215.md) on 45174ae7. All 1,025 host tests and 20 offline selection comparisons passed.
- Next verify on Morkies with --check. JES and devices require separate approval. No target results yet.

### 2026-12-15 — RTR.2 CLOSED without qualification

- ChatGPT Codex (GPT-6) recorded [owner closure and WSL verification](../milestones/regression-test-registry/rtr2-closure-20261215.md) at implementation revision ceadfb49. All 45 focused tests, registry and coordinator checks passed on Morkies.
- Regression Test Registry remains OPEN. Await approval for RTR.3 and separate authorization for target operations. The DR.5 DEBUGINT comparison remains a separate maintenance item.


### 2026-12-15 — RTR.2 selective execution and reporting

- ChatGPT Codex (GPT-6) worked from 3731b2a0. The owner verified the host coordinator on Morkies at that revision. The [dispatch record](../milestones/regression-test-registry/rtr2-dispatch-20261215.md) separates the owner results from simulated execution and 1,017 host tests.
- Eight offline gates passed. DR.5 still compares all of BCPLMAIN against the pre-CBR.7 source with the two-card DEBUGINT correction. The correction remains present. No gate changes or JES submissions.
- Next await owner acceptance of RTR.2. RTR.3 remains unopened.


### 2026-12-15 — RTR.2 coordinator host selection

- ChatGPT Codex (GPT-6) integrated the planner published at 9ecfba51 into the coordinator. [Agent checks](../milestones/regression-test-registry/rtr2-coordinator-20261215.md) covered 32 historical commands and all owner, test and family selections. Owner WSL verification of the combined changes is pending.
- New selectors are host-only. Selective execution and reporting remain open. The DR.5 DEBUGINT discrepancy is unchanged.


### 2026-12-15 — RTR.2 planner and independent parity

- ChatGPT Codex (GPT-6) worked from 11d7c7b8. Owner WSL verification passed there. The [record](../milestones/regression-test-registry/rtr2-baseline-20261215.md) separates those results from the agent's 993 host tests and eight passing offline gates.
- The coordinator remains unchanged in this revision. Next integrate CLI selection. DEBUGINT remains outstanding.


### 2026-12-15 — RTR.2 opening and independent baseline

- ChatGPT Codex (GPT-6) verified main a7b51d9c and found no open PRs. The owner approved the [approach](../milestones/regression-test-registry/rtr2-opening-20261214.md).
- [Host baseline](../milestones/regression-test-registry/rtr2-baseline-20261215.md) captured before coordinator changes. Agent evidence only. No JES or dataset operations.
- Next work on main covers the independent parity checks and registry planner. The DR.5 DEBUGINT discrepancy remains separate.


Newest first. Each entry records the revision, the work, evidence the agent checked itself, evidence the owner reported from the target system, outstanding obligations and the recommended next action.

### 2026-12-14 — RTR.1 CLOSED by owner direction

- **Revision** — main, this closure commit immediately after `bb72edcd4dace57b7c9f0ea8d9cc39b0f7d5e774`.
- **Work** — [RTR.1 closure](../milestones/regression-test-registry/rtr1-closure-20261214.md) and milestone status. Cleared completed index reservations for merged PRs #96 (42721056), #97 (61e2d02c), #104 (e683167f) and #105 (696c7be8).
- **Agent evidence** — registry parity across all 16 named selections and 14 focused tests passed at the implementation revision.
- **Owner evidence** — Morkies WSL at the same revision. Pull, registry and focused tests each returned RC 0. No MVS activity.
- **Next** — await owner approval for RTR.2. Track the existing DR.5 DEBUGINT verification failure separately.

### 2026-12-14 — RTR.1 registry and validator

- **Revision** — main, this publication commit following `e7229df8ff33235f6525807c10fd92199eaa1fe9`. ChatGPT Codex (GPT-6).
- **Work** — [opening](../milestones/regression-test-registry/rtr1-opening-20261214.md), YAML registry, offline validator and focused tests. Coordinator unchanged.
- **Agent-checked** — [verification](../milestones/regression-test-registry/rtr1-verification-20261214.md) covers all 16 selections, 320 owners, 329 references and 14 focused tests. Eight DR.5 gates passed. DEBUGINT also fails on clean main.
- **Owner evidence** — none for this march. No JES activity.
- **Next** — owner WSL checks and review. Resolve the stale DEBUGINT check separately. RTR.1 remains open.

### 2026-12-14 — RTR.0 CLOSED by owner direction

- **Revision** — main, this record's publication commit after `11754a8c6f34b0d298a829766b56a775647f97f7` (PR #106). Agent — ChatGPT Codex (GPT-6).
- **Work** — published [RTR.0 closure](../milestones/regression-test-registry/rtr0-closure-20261214.md), opening, approved contract, inventory, selection crosswalk and MR10 study.
- **Agent-checked** — 320 identities, 329 ordered references, 16 selectors, primary fixture paths, gate definitions, YAML examples and both TSV checksums.
- **Owner evidence** — historical receipts retained. No new target runs.
- **Next** — await owner approval to open RTR.1 for the registry and offline validator.

### 2026-12-14 — Regression Test Registry milestone proposal (merged in PR #106)

- **Revision:** branch `claude/regression-registry-proposal` from `main` `696c7be`. Agent: Claude Code (Claude Sonnet 5.5).
- **Work:** [proposed milestone](../milestones/regression-test-registry/milestone-regression-test-registry.md) (proposed, not started), from a read-only audit of the regression panel and the owner's structure; milestone index and a sequencing note in the Native Cambridge Compiler proposal. Documentation only.
- **Agent-checked:** inventory counts and the citation counts come from the repository at `696c7be`; links resolve; no code, JCL or MVS change.
- **Outstanding:** owner decisions D1 to D10 in the proposal; opening is the owner's call.

### 2026-12-14 — Native Cambridge Compiler milestone proposal (in review)

- **Revision:** branch `claude/native-cambridge-compiler-proposal` from `main` `e683167`. Agent: Claude Code (Claude Sonnet 5.5).
- **Work:** [proposed milestone](../milestones/native-cambridge-compiler/milestone-native-cambridge-compiler.md) (proposed, not started); milestone index; sequencing note in the BSL proposal. Documentation only.
- **Outstanding:** owner decisions D1 to D9 in the proposal; opening is the owner's call.

### 2026-12-14 — BSL milestone proposal (in review)

- **Revision:** branch `claude/bsl-milestone-proposal` from `main` `b3805b2`. Agent: Claude Code (Claude Sonnet 5.5).
- **Work:** [proposed milestone](../milestones/bcpl-standard-library/milestone-bcpl-standard-library.md) (status: proposed, not started), written from the 3 November BSL scope note at the owner's request; indexes updated. Documentation only.
- **Agent-checked:** links resolve to existing files; no code, JCL, registry or MVS change.
- **Outstanding:** owner decisions D1 to D9 in the proposal; opening the milestone is the owner's call.

### 2026-12-14 — Promoted suites, first bench round (merged, PRs 101 and 102)

- **Revision:** branch `claude/fix-promoted-build-judge` from `main` `c5d6b74e`. Agent: Claude Code (Claude Sonnet 5.5).
- **Owner-reported evidence:** bench round at `c5d6b74e`: icint20g 9/9, icint20-interp 42/42, native-float 5/5, native-checking 12/12, native-runtime-candidate 17/17 PASS. native-compiler-build ran jobs CBR8RDC 8826 and CBR5OBJ 8827, then the runner crashed in its judging step (`check_receipt()` needs `private=`), so no summary was written.
- **Agent-checked:** the call is fixed, a runner crash now writes an all-FAIL summary with the reason, and `--run --replay <evidence dir>` judges saved reports without a new job; unit tests pass offline.
- **Owner-reported replay (`885e736e`):** the saved reports of jobs 8826 and 8827 judged by the fixed runner: native-compiler-build 8 PASS / 0 FAIL. All six promoted suites are green, 93 cases; native-compiler-build has no uninterrupted fresh run.
- **Outstanding:** `run-cbr5-limits`, `run-cbr5-static` and `run-cbr7-round-b` are not promoted; native F/ABORT and a native compiler run are the native-compiler milestone's.

### 2026-12-14 — Promote CBR round tests into the regression panel (in review)

- **Revision:** branch `claude/promote-round-tests` from `main` `51f465f`. Agent: Claude Code (Claude Sonnet 5.5).
- **Owner direction:** survey the outside-the-panel tests and promote the useful ones; "Let's do all six in one PR, one command" (14 December 2026).
- **Agent-checked evidence (offline only):** manifests and decks for the six suites, judging against synthetic output, coordinator registration, 20 new or updated unit tests pass; the CBR.4 unit tests and `--check` modes pass after the host change. No target evidence: none of the new suites has run on the bench.
- **Outstanding:** owner runs `tools/checks/run-promoted-suites-bench` and pastes the output; expect one or two settling rounds. `run-cbr5-limits`, `run-cbr5-static` and `run-cbr7-round-b` are not promoted yet (see the record).

### 2026-12-13 — Fix stale distribution offline tests (in review)

- **Revision:** branch `claude/fix-stale-offline-tests` from `main`. Agent: Claude Code (Claude Sonnet 5.5).
- **Owner direction:** "Yes, let's fix those up as you recommend" (13 December 2026).
- **Agent-checked evidence:** before, 51 failures in `packaging/distribution/{manifest,compiler-source}/tests`; after, all four distribution test suites pass (manifest 393, compiler-source 162, create-tape 218, install-from-tape), also with `TMPDIR` under `workarea/` as CI sets it. Causes: 46 tests used `/tmp` where the tools require `workarea/` (now default to `workarea/unit-test-tmp`); `test_mvs_build_evidence` fixtures lacked the BLIBBLD `COMPRPT` step and the `EXECUTION CYCLES` completion record that CBR.9 tooling expects; `test_pack` expected the 29-entry selection from before the BOOTHOST removal (now 28; support 2). The four suites were added as gates to the DR.5 offline workflow; not yet run on GitHub.
- **Outstanding:** confirm the workflow run after merge.

### 2026-12-13 — Audit follow-ups: scan, retirements, docs, rights position (in review)

- **Revision:** branch `claude/audit-followups` from `main` `edbe637c`. Agent: Claude Code (Claude Sonnet 5.5).
- **Owner direction:** "Run the secret scan, retire old scripts and tooling, update BOOTHOST paragraphs, and rights position on tape material." (13 December 2026). The rights wording was drafted by the agent; merging confirms it.
- **Agent-checked evidence:** gitleaks 8.24.2 over 4,249 commits: one finding, a synthetic test string. Retirement: 14 `ta2-*` scripts, 8 CO.1 probe/oracle scripts, `capture-writef-cg370` and 28+7 dedicated tests removed after a transitive dependency check; distribution, manifest and `tools/checks` unit tests have the same failing set as before (51 pre-existing failures in manifest and compiler-source tests remain, none new; one failure disappeared with a removed test), `run-project-regressions --check` and `prepare-bootstrap --check-inputs` pass. No target evidence.
- **Outstanding:** author email in history left unchanged (no decision); BT0021 `compiler-source` tools and `tools/distribution` library kept; the 51 remaining pre-existing offline failures are untouched and unexplained here.

### 2026-12-13 — Public-release audit refresh (merged, PR 98)

- **Revision:** branch `claude/public-release-audit-refresh` from `main` `42721056`. Agent: Claude Code (Claude Sonnet 5.5).
- **Owner direction:** audit-only refresh, no bench work, no release candidate (13 December 2026).
- **Agent-checked evidence (static):** history path and pattern scans for credentials; hash comparison of all tracked files against the 59 tape files (eight identical pairs, four of them newly listed); stale `intcode/` and `asm/` paths in the notices corrected. No history scanner was run; no target evidence.
- **Work:** dated refresh section in `PUBLIC-RELEASE-AUDIT.md`; notices and `LICENSE.md` path/provenance corrections. Docs only.
- **Outstanding:** owner decisions listed under "Open owner decisions" in the audit (author email in history, legacy `ta2-*` chain, historical rights, history scan, two stale doc paragraphs).
### 2026-12-13 — Milestone closure record (this PR)

Records the Cambridge Compiler Bootstrap Restoration milestone as CLOSED (qualified) on the owner's direction. Checked by the agent: milestone section 4 against the CBR.8 and CBR.9 closure records; indexes updated. Owner-reported evidence is as recorded in those closures. Obligations: the native-compiler milestone is named, not opened. Next action: owner merges, then decides whether and how to open the follow-on milestone.

### 2026-12-13 — CBR.9 formal qualified closure (in review)

- **Revision:** branch `claude/cbr9-closure` from `main` after PR 95. Agent: Claude Code (Claude Sonnet 5.5).
- **Owner direction:** "CBR.9 closure proposal aacepted, proceed" (13 December 2026).
- **Work:** [closure record](../milestones/cambridge-compiler-bootstrap-restoration/cbr9-formal-qualified-closure-20261213.md) with the accepted ledger; milestone and milestones indexes show CBR.9 CLOSED (qualified); proposal marked accepted. Closing the Cambridge Compiler Bootstrap Restoration milestone itself is not recorded and needs its own owner act.
- **Outstanding:** none for CBR.9. Carried items are listed in the record.

### 2026-12-13 — CBR.9 D8 documentation sweep (in review)

- **Revision:** branch `claude/cbr9-docs-sweep` from `main` `743eb94e`. Agent: Claude Code (Claude Sonnet 5.5).
- **Owner-reported target evidence:** bcplqsam with `--allow-device` on the final build: 17/17 PASS, RC 0 (175 and 176 included).
- **Work:** current development docs now describe `RSTCOMP` under `ICINT20G` and the retired shim/CAMBCOMP (README, rebuild guides, tool reference, compiler docs, tests README, repository map, bootstrap READMEs). RC4 statements ("RC4 does not include CAMBCOMP") and archive/milestone records are unchanged. Closure proposal and evidence record updated with the device rerun.
- **Outstanding:** owner acceptance of the closure proposal (CLOSED (qualified)); nothing else pending in CBR.9.

### 2026-12-13 — CBR.9 BOOTHOST-retirement evidence (in review)

- **Revision:** branch `claude/cbr9-retirement-record` from `main` `60819989`. Agent: Claude Code (Claude Sonnet 5.5).
- **Owner-reported target evidence:** clean rebuild 34/34 PASS at `8e826972`; round C at `60819989` all as expected (`mvs-state/cbr9-round-c-20261213-170441`). See [the record](../milestones/cambridge-compiler-bootstrap-restoration/cbr9-boothost-retirement-evidence-20261213.md).
- **Work:** evidence record; closure proposal updated (ledger rows 7 and 16). Docs only.
- **Outstanding:** device cases 175 and 176 not rerun on the final build; D8 documentation sweep; owner acceptance of the closure proposal.

### 2026-12-13 — Compat runner default host (in review)

- **Revision:** branch `claude/cbr9-fix-compat-host` from `main` `8e826972`. Agent: Claude Code (Claude Sonnet 5.5).
- **Owner-reported target evidence:** rebuild at `8e826972` completed 34/34 RC 0 (BLIB job 7231). Round C (`workarea/cbr9-round-c-20261213-150949`, saved to `mvs-state`): every suite as expected except the plain `bootstrap` run (RC 1, 146 PASS, FAIL 190, 191, 192); `bootstrap-icint20g-rstcomp` 149 PASS, RC 0.
- **Cause (agent, from the runner source; the 190 to 192 job reports were not read):** `run-bootstrap-compatibility.py` derived the expected compile program from `CAMBRIDGE_HOST` with default `icint19`, while `compile-mvs` now defaults to `icint20g`. The cases compiled correctly under ICINT20G and the runner then rejected the unexpected program name. The run with `CAMBRIDGE_HOST=icint20g` set explicitly passed, which fits this cause.
- **Work:** runner default changed to `icint20g`; test updated; new test compares the runner's default with the program in `compile-mvs --show-jcl`. 1070 offline tests pass.
- **Outstanding:** owner merges and reruns round C only (the rebuild is unaffected).

### 2026-12-13 — BLIB card fixer accepts the correct constant card (in review)

- **Revision:** branch `claude/cbr9-fix-blib-fixer` from `main` `7f0035e4`. Agent: Claude Code (Claude Sonnet 5.5).
- **Owner-reported target evidence:** rebuild step 25 failed (`20261213T193400Z-vgub7yty`): BLIBBLD job 6975, COMP/COMPRPT/PREPASM/PREPLK RC 0, FIXASM RC 8. Job 6975 report holds one `EXECUTION CYCLES = 8303174, CODE = 0` line. Diagnostic recompile BLIBDX job 6976 (`workarea/blib-rstcomp.asm`, 2143 lines): one ` CSECT` card, no garbled ` DC F'-./,),(-*,('` card, and one correct ` DC X'80000000'` card at line 2047.
- **Cause (agent, from that evidence and the fixer source):** FIXASM required exactly one garbled card; the restored compiler emits the correct card, so the count was 0 and it returned 8.
- **Work:** FIXASM now counts a correct card (either column form) toward the single required minimum-integer card and leaves it unchanged; the garbled form is still repaired; the total must still be exactly one. Static contract tests added. 1069 offline tests pass. **The assembler change itself has not been assembled or run offline**; the next rebuild is its first test.
- **Outstanding:** owner merges and reruns the rebuild and round C.

### 2026-12-13 — Rebuild fixes: CAMBBLD step list and BLIBBLD compiler host (in review)

- **Revision:** branch `claude/cbr9-fix-cambbld-steps` from `main` `8176f82e`. Agent: Claude Code (Claude Sonnet 5.5).
- **Owner-reported target evidence:** second BOOTHOST-free rebuild: step 15 failed again; evidence `mvs-state/reconstruction-evidence/20261213T190932Z-1g33g_ug` shows CAMBBLD payload job 6720 with all 20 steps C01CMP to C10CG RC 0000, rejected by `verify.EXPECTED_STEPS` (still C01 to C11 plus PACKCOMP).
- **Cause (agent, from that evidence and the code):** PR 89 and PR 90 changed the code count but not the expected step and program tables.
- **Work:** step tables now 20 ICINT19 steps with no PACKCOMP; new test compares them with every EXEC step in `cambbld.jcl`. Found by reading ahead: `blibbld.jcl` step COMP (rebuild step 25) ran the removed `CAMBCOMP` under ICINT19 with a CAMBPARM DD, so it would have failed next. It now runs `RSTCOMP` under `ICINT20G` with `PARM='P2000/N/'`; verifier program table and the DR.5 BLIB verification script anchors updated. 1067 offline tests pass.
- **Qualification:** the production `BOOT_OBJ(BLIB)` is now generated by the restored compiler instead of the demoted shim compiler; the BLIB step and the regression suites are its first test.
- **Outstanding:** owner merges and reruns the rebuild and round C. Steps 16 to 34 have not run on the new chain.

### 2026-12-13 — Reconstruction verifier CAMBBLD code count (in review)

- **Revision:** branch `claude/cbr9-fix-cambbld-codes` from `main` after PR 89. Agent: Claude Code (Claude Sonnet 5.5).
- **Owner-reported target evidence:** first BOOTHOST-free rebuild (fingerprint `5f91f513ad5f`): steps 01 to 14 PASS (ICINT19 job 6477); step 15 "Build compiler units" failed with `VerificationError`; round C skipped.
- **Cause (agent, from the code; the evidence directory was not read):** `verify.CODE_COUNTS['CAMBBLD']` still required 22 interpreted CODE=0 records; PR 89 removed two compile steps, so the job reports 20. My PR 89 offline run did not catch it because the tests used the same constant.
- **Work:** count set to 20; payload tests updated; new test ties the count to the number of ICINT19 compile steps in `cambbld.jcl`. 1066 offline tests pass.
- **Outstanding:** owner merges and reruns the rebuild (MVS is partly built; it starts from zero). Later steps (16 to 34) have not run with the new chain.

### 2026-12-13 — CBR.9 D1 step 2: BOOTHOST retired (in review)

- **Revision:** branch `claude/cbr9-boothost-retire` from `main` after PR 88. Agent: Claude Code (Claude Sonnet 5.5).
- **Work (agent-checked, 1065 offline tests pass):** `CAMBBLD` no longer compiles BOOTHOST or packs `CAMBCOMP` (20 compile steps); `compile-mvs` defaults to `--host icint20g`; BOOTHOST removed from `dspal.yaml`, `prepare-bootstrap`, `source-selection.json`, `verify.py`; reconstruction contract and docs updated; `build-restored-compiler` BLIB steps now template on `C10`. Correction recorded in the design record: no shim-free seed was needed.
- **Not verified:** nothing has run on MVS. A full `tools/reconstruction/run --run` rebuild and round C are required.
- **Outstanding:** owner merges; rebuild; round C; D8 docs sweep; closure proposal update.

### 2026-12-13 — CBR.9 D1 step 2 design (in review)

- **Revision:** branch `claude/cbr9-d1s2-design` from `main`. Agent: Claude Code (Claude Sonnet 5.5).
- **Work:** [design record](../milestones/cambridge-compiler-bootstrap-restoration/cbr9-boothost-retirement-design-20261213.md). Finding: the shim-carrying `CAMBCOMP` is also the seed that builds `RSTCOMP` under ICINT19, so retirement needs a shim-free seed under `ICINT20G`. Docs only.
- **Outstanding:** owner approval of option A or B.

### 2026-12-13 — CBR.9 closure proposal draft (in review)

- **Revision:** branch `claude/cbr9-closure-proposal` from `main` after PR 86. Agent: Claude Code (Claude Sonnet 5.5).
- **Work:** [closure proposal](../milestones/cambridge-compiler-bootstrap-restoration/cbr9-closure-proposal-20261213.md) with the D7 ledger dispositions. Docs only; CBR.9 stays OPEN.
- **Outstanding:** owner decision on D1 step 2; D8 documentation PR; owner acceptance.

### 2026-12-13 — CBR.9 D12 default image and D5 evidence (in review)

- **Revision:** branch `claude/cbr9-d12-rstcomp-default` from `main` `1efb99e7`. Agent: Claude Code (Claude Sonnet 5.5).
- **Owner-reported target evidence:** `run-project-regressions --run --suite bcplqsam --profile production --allow-device`: 17/17 PASS, RC 0, including 175 and 176 (`mvs-state/cbr9-devcases-20261213-112941`).
- **Work (agent-checked, 1065 offline tests pass):** `compile-mvs` `DEFAULT_ICINT20_IMAGE` and the `icint20g` suite default are now `RSTCOMP`; tests and tests README updated; round C record gains the D5 section.
- **Outstanding:** `tools/checks/install-icint20g` and `run-cbr9-round-a` still name `CBR6COMP`, which the clean rebuild purged; they are historical one-shot tools and were left unchanged. D7, D8, D1 step 2 and the closure proposal remain.

### 2026-12-13 — CBR.9 B4 and round C evidence (in review)

- **Revision:** branch `claude/cbr9-round-c-record` from `main` `592593c9`. Agent: Claude Code (Claude Sonnet 5.5).
- **Owner-reported target evidence:** clean rebuild 34/34 PASS; round C every suite as expected (bootstrap 149/150 on both hosts, icint20g 7/7, bcplqsam 175/176 BLOCKED, mr10-probes known failure). Details in [the record](../milestones/cambridge-compiler-bootstrap-restoration/cbr9-round-c-evidence-20261213.md).
- **Outstanding:** D12 default switch, D5 (175/176), D7, D8, D1 step 2, closure proposal.

### 2026-12-13 — Reconstruction runner decode fix (in review)

- **Revision:** branch `claude/cbr9-fix-decode` from `main` `f62c837`. Agent: Claude Code (Claude Sonnet 5.5).
- **Owner-reported target evidence:** third live B4 attempt on `f62c837`: steps 1 to 24 PASS (ICINT19 job 5167, CAMBCOMP job 5187, Core Runtime job 5217); step 25 "Build BLIB" failed with `UnicodeDecodeError`. An earlier block at the JES idle guard was transient console traffic (4 unrecognised lines beside `$HASP000 NO ACTIVE JOBS`).
- **Cause (agent, from the exception type and the code; the traceback itself was not seen):** `execute_project_command` ran child tools with `text=True`, which decodes strictly; the BLIB job report contains bytes that are not valid UTF-8. A unit test reproduces the same exception on the old code.
- **Work:** child output is decoded with `errors='replace'`. All checks are regexes over ASCII markers, so no verdict changes. 1064 offline tests pass.
- **Outstanding:** owner merges and reruns the rebuild; steps 26 to 34 have not run live yet.

### 2026-12-13 — Reconstruction step 20 verifier (in review)

- **Revision:** branch `claude/cbr9-fix-smoke-verifier` from `main` `a293f35`. Agent: Claude Code (Claude Sonnet 5.5).
- **Owner-reported target evidence:** second live B4 attempt (evidence `mvs-state/reconstruction-evidence/20261213T011447Z-6oo4b0we`): steps 1 to 19 PASS again; step 20 `compile-mvs` returned RC 0 (job 4963) and printed `saved Cambridge CODE: workarea/m3-clean-smoke.s370.asm`, but the runner failed it: "expected exactly one interpreter CODE=0".
- **Cause (agent, from the evidence and the tool source):** `compile-mvs` raises on a nonzero interpreter code itself and prints only `JOB n` and the saved-CODE line on success; the runner still looked for a `CODE=0` record, which that tool never prints. The test fixture faked an output the real tool does not produce, so the offline tests passed.
- **Work:** the `asm-smoke` check now requires exactly one `JOB n` line and the saved-CODE line (the same contract as the coroutine-compile gate), plus the existing assembler-content checks. The fixture and a new test use the real output. Step names of all nine build payloads were compared with their tracked JCL (all match); prepare, stage and oracle output formats were compared with their tools. 1063 offline tests pass. Steps 21 to 34 have not run live in this attempt.
- **Outstanding:** owner merges and reruns the rebuild.

### 2026-12-13 — Reconstruction contract: stale smoke-test path (in review)

- **Revision:** branch `claude/cbr9-fix-smoke-path` from `main` `c92d573`. Agent: Claude Code (Claude Sonnet 5.5).
- **Owner-reported target evidence:** first live B4 attempt (evidence `mvs-state/reconstruction-evidence/20261213T004548Z-4x9e7jyr`): steps 1 to 19 PASS, including the 6B build and install and both member listings (CBR9BLD/CBR9INST ran); step 20 failed RC 2: `BCPL source does not exist: bootstrap-toolchain/regression/00-most-degenerate-bcpl-program/source.bcpl`. The JES idle guard passed on the retry; an earlier block was transient console traffic.
- **Cause (agent, from the evidence and the tree):** the numbered regression fixtures moved to `tests/bootstrap/` in the Stage 2C relocation; `contract.py` still pointed at the old directory. A dry-run plan never opens that path.
- **Work:** path corrected; a new offline test checks that every repository path in the contract exists. 1062 offline tests pass. All other contract paths exist; later steps (21 to 34) have not run live in this attempt, so further drift is possible.
- **Outstanding:** owner merges and reruns `tools/reconstruction/run --run` (full rebuild from zero).

### 2026-12-13 — CBR.9 round C script (in review)

- **Revision:** branch `claude/cbr9-round-c` from `main`. Agent: Claude Code (Claude Sonnet 5.5).
- **Owner-reported target evidence:** pre-rebuild baseline on `603390e` (13 December 2026), saved under `mvs-state/cbr9-baseline-regression/`: mr10 12/12; mr10-probes 7 PASS and 1 known FAIL (`fixed-stack-producer-consumer`, RC 1); mr10-coroutines-supported 5/5; coroutine-contract 2/2; icint20g 7/7; bootstrap 149 PASS and 1 SKIP (083); runtime-extensions 17/17; bcpltime 4/4; bcplqsam 15 PASS and 2 BLOCKED (175, 176; RC 2); coroutines 13/13.
- **Work:** `tools/checks/run-cbr9-round-c` runs that list once on the rebuilt image, adds the icint20g suite and the bootstrap suite on `CAMB_INTCODE(RSTCOMP)` (`CAMBRIDGE_ICINT20_IMAGE`), flags any RC differing from the baseline, and saves logs under `mvs-state/`. `tools/tests/run-icint20g-regression` takes the image from `CAMBRIDGE_ICINT20_IMAGE` (default unchanged: CBR6COMP). Offline tests pass (1061); nothing was run on the bench.
- **Outstanding:** owner merges, runs the B4 rebuild, then round C. The D12 default switch to RSTCOMP follows a passing round C.

### 2026-12-13 — Reconstruction acknowledgment simplified to Y (in review)

- **Revision:** branch `claude/cbr9-ack-y` from `main` `603390e`. Agent: Claude Code (Claude Sonnet 5.5). Owner request: "I do not want to acknowledge with long strings ... just require a upper-case Y" (13 December 2026).
- **Work:** `authorize.request_approval` accepts exactly `Y` (interactive terminal only). The plan, fingerprint, one-run scope, the second preflight against the displayed plan, and the JES idle guard are unchanged. Tests updated and extended (lower-case, padded and empty answers cancel). README updated. 1058 offline tests pass; the live gate was not exercised.
- **Outstanding:** owner merges, then runs the B4 rebuild block.

### 2026-12-12 — CBR.9 B2 evidence and B3 stage 6B (in review)

- **Revision:** branch `claude/cbr9-b3-stage6b` from `main` `f1f0317`. Agent: Claude Code (Claude Sonnet 5.5).
- **Owner-reported target evidence:** build job 3871 (BLIBI equals the CBR.3 record; 11 of 13 modules identical to `CBR6COMP`, CGA and CGE differ as the profile predicts) and install job 3881 (`CAMB_INTCODE(RSTCOMP)` installed, read-back identical, incumbents unchanged). Recorded in [round B2 evidence](../milestones/cambridge-compiler-bootstrap-restoration/cbr9-round-b2-evidence-20261212.md). The CGA/CGE hunk reading was reported by the owner and matches the profile source.
- **Work:** `build-restored-compiler --rebuild --out DIR`; three new operations in `tools/reconstruction/contract.py` (build and install, then `ls CAMB_LOAD` and `ls CAMB_INTCODE`); runner and `verify.py` checks; the test fixture now includes `CAMB_INTCODE` (30 managed datasets, as in `config/dspal.yaml`; the label and doc count no longer say 29). All 1056 offline tests pass. The destructive rebuild was not run.
- **Outstanding:** owner merges; B4 (full destructive rebuild) only with the typed acknowledgment from `tools/reconstruction/authorize`; round C regression follows.

### 2026-12-12 — CBR.9 B2 image cleanup (in review)

- **Revision:** branch `claude/cbr9-b2-clean` from `main` `114ad68`. Agent: Claude Code (Claude Sonnet 5.5).
- **Owner-reported target evidence:** job 3865 (54 steps RC 0): variant B matches the BLIBI in `CBR6COMP`; modules LEX, TRNB, CGB, CGD, BLIBI, ICLIB and wrappers identical. BCPL, SYN, TRNA and CGC differed only by leading IEBGENER SYSPRINT text; a stray no-export module 10 was the same text plus the empty first module of the MR10 BLIBI deck. CGA and CGE showed label renumbering hunks.
- **Work:** `clean_intcode` removes the IEBGENER banner lines and empty modules from every extracted stream; `compare_installed` now separates "identical except label numbers" from real differences. Offline tests pass (20). Not run on the bench.
- **Outstanding:** owner reruns the read-only build; install is a separate approval.

### 2026-12-12 — CBR.9 B2 BLIBI derivation (in review)

- **Revision:** branch `claude/cbr9-b2-blibi` from `main` `1e3a7f3` (PR 76 merged). Agent: Claude Code (Claude Sonnet 5.5).
- **Owner-reported target evidence:** job 3858 (54 steps RC 0): BLIB variants A and B identical (SHA256 `390ac534...`), neither matching the CBR.3 record or the BLIBI in `CBR6COMP`. Read-only comparison of the BLIBI modules (token streams): `CBR6COMP` and the generated variant differ only in PACKSTRING (`N/4` four-byte layout, body `S!I := 0` ... `PUTBYTE(S,I,X)`) plus label renumbering; the tracked `blibi.int` differs from the generated one only in constant folding.
- **Agent reading:** the matching source edit is the four-byte `PACKSTRING` already tracked in `cambridge-compiler/tests/icint20/packstring.bcpl`. The old variant B (`BYTESPERWORD=4`) was a no-op because the MR10 `blib` never reads that manifest.
- **Work:** variant B now applies the four-byte PACKSTRING; the oracle compares token streams (wrapping and `/` continuations ignored). Offline tests pass (18). Not run on the bench.
- **Outstanding:** owner reruns the read-only build; install is a separate approval.

### 2026-12-12 — CBR.9 B2 build run 2 and baseline-input correction (in review)

- **Revision:** branch `claude/cbr9-b2-hint` from `main` `41d6df4` (PR 75 merged). Agent: Claude Code (Claude Sonnet 5.5).
- **Owner-reported target evidence:** `tools/bootstrap/build-restored-compiler` on `41d6df4`: job 3853 `CBR9BLD`, 48 steps RC 0; host stage PASS; image SHA256 `27ff5370…`; the five BOOTHOST services (G!15, 26, 29, 33, 39) come from module 11 (ICLIB). The regenerated BLIBI SHA256 `8ca93912…` differs from the CBR.3 record `dd9a7d95…`. Nothing was installed.
- **Agent findings (code and record reading, not run):** the tool built the wrong baseline inputs. (1) The CBR.2 BLIBI came from the "adapted MR10 library source" (`richards-bcpltape/mr10/bcplkit/blib`, exports 11 globals), not the Cambridge BLIB; the built module exported G!3, which the compiler master also exports (the COMPBLIB hazard in the CBR.0 architecture). (2) The CBR.2 baseline used the four-byte ICINT20 TRNB (`make-demoted.py --icint20-trnb`), not the two-byte `BOOT_INTCODE(TRNB)`. (3) The printed install hint lacked `--image-only` and would have overwritten the installed ICINT20G.
- **Work:** the tool now builds two MR10-kit BLIB variants (as preserved, and `BYTESPERWORD=4`) and the four-byte TRNB, selects the BLIBI variant that matches the CBR.3 SHA256 or the BLIBI module in the installed `CBR6COMP`, and compares every module of the new image with `CBR6COMP`. The install hint now names `--image-only`.
- **Agent-checked:** 16 offline tests; not run on the bench.
- **Outstanding:** owner merges and reruns the build (read-only); the install stays unrun and needs a separate OK.

### 2026-12-12 — CBR.9 B2 step 1 build run and unit-copy fix (merged, PR 75)

- **Revision:** branch `claude/cbr9-b2-unit-copy` from `main` `3f33db6` (PR 74 merged). Agent: Claude Code (Claude Sonnet 5.5).
- **Owner-reported target evidence:** `tools/bootstrap/build-restored-compiler` on `3f33db6`: job 3846 `CBR9BLD`, all 28 steps RC 0, including the BLIB compile (`C12CMP`, `C12CG`), `SVBLIBI` and the ten `SU*` unit copies. The host stage then failed with "saved INTCODE unit 21 begin marker not found" (RC 1). The profile sections and BLIBI were extracted before that point.
- **Agent diagnosis (code reading, unconfirmed on the report):** the unit copy concatenated a `DD *` marker card (BLKSIZE 80) ahead of the `BOOT_INTCODE` member (BLKSIZE 800), an unlike-block-size concatenation with the smaller size first. The unit copy is now three steps (begin marker, member alone, end marker).
- **Agent-checked:** offline tests (11 in `test_build_restored_compiler.py`).
- **Outstanding:** owner merges and reruns the build step.

### 2026-12-12 — CBR.9 B1 restored-compiler build tool (merged, PR 74)

- **Revision:** branch `claude/cbr9-b1-build-tool` from `main` after PR 73. Agent: Claude Code (Claude Sonnet 5.5). Owner approved D9 to D13 ("proceed", 12 December 2026).
- **Work:** `tools/bootstrap/build-restored-compiler` (build job plus separate `--install` gate), `tools/checks/test_build_restored_compiler.py`, README section. Traced the BLIBI: it is the Cambridge `BLIB` (BOOT_SOURCE generated member) compiled with MR10; the tool regenerates it and compares its SHA256 with the CBR.3 record.
- **Agent-checked:** offline tests only (deck structure, step plan, write targets, install deck). Not run on the bench; the BLIB compile step is modeled on CAMBBLD's C11 step and is unproven.
- **Outstanding:** owner runs B2 (build step, then separate install approval).

### 2026-12-12 — CBR.9 restored-build design note (merged, PR 73)

- **Revision:** branch `claude/cbr9-restored-build-design` from `main` after PR 72. Agent: Claude Code (Claude Sonnet 5.5). Docs only. Owner chose "new build tool and rebuild stage" on the decision card.
- **Work:** [design note](../milestones/cambridge-compiler-bootstrap-restoration/cbr9-restored-build-design-20261212.md): proposed D9 to D13 for rebuilding ICINT20G and a restored compiler image (`RSTCOMP`) from source.
- **Agent-read, not run:** the BLIBI generator provenance is untraced; first step of the work.
- **Outstanding:** owner approval of D9 to D13; then tool and tests (one PR).

### 2026-12-12 — CBR.9 round A passed (merged, PR 72)

- **Revision:** branch `claude/cbr9-round-a-evidence` from `main` `c4384a7` (PR 71 merged). Agent: Claude Code (Claude Sonnet 5.5). Docs only.
- **Owner-reported target evidence:** cases 190, 191, 192 under `CAMBRIDGE_HOST=icint20g`: 3 PASS, RC 0. With the earlier 146 PASS, all 149 required bootstrap cases pass on the ICINT20G host; 083 expected SKIP. Record: [round A evidence](../milestones/cambridge-compiler-bootstrap-restoration/cbr9-round-a-evidence-20261212.md).
- **Outstanding:** choice of the resident image and of how the default compile path switches; round B (reconstruction).

### 2026-12-12 — CBR.9 round A result and compat-runner fix (merged, PR 71)

- **Revision:** branch `claude/cbr9-compat-host` from `main` `cd94ead`. Agent: Claude Code (Claude Sonnet 5.5).
- **Owner-reported target evidence:** `tools/checks/run-cbr9-round-a` on `cd94ead`. A0 PASS. A1: 7 fixtures compiled with no failure on both hosts; CODE differs only in the header DC block (real date `12 DEC 26` and `X'40'` padding under ICINT20G, against `*UNDATED*` and `X'20'` under the shim) and the `ENTRY TO` comment line; no instruction lines differ. A2: `bootstrap` suite with `CAMBRIDGE_HOST=icint20g`, production profile: 146 PASS, 3 FAIL (190, 191, 192), 1 SKIP (083), RC 1.
- **Agent diagnosis (code reading, not yet confirmed on the bench):** `run-bootstrap-compatibility.py` requires the `COMP` step's program to be `ICINT19`; under the new host it is `ICINT20G`, so its JES step check fails right after the compile. The fix makes the expected program follow `CAMBRIDGE_HOST`. Case 191 is described as using the actual CAMBPARM DD; under ICINT20G the same option text is passed by EXEC PARM, so its intent is covered only by that equivalent path.
- **Agent-checked:** offline tests pass, including a new check of the expected program name.
- **Outstanding:** owner reruns cases 190 to 192 on the new host; the full `bootstrap` suite is rerun afterwards, not before.

### 2026-12-12 — CBR.9 stage 2 audit (in review)

- **Revision:** branch `claude/cbr9-stage2` from `main` `d880f83` (PR 69 merged). Agent: Claude Code (Claude Sonnet 5.5). Docs only. Owner approved D1 to D8 as recommended (12 December 2026).
- **Work:** [CBR.9 stage 2 audit](../milestones/cambridge-compiler-bootstrap-restoration/cbr9-stage2-audit-20261212.md): BOOTHOST reference inventory, candidate image definition, case 175/176 note, qualification ledger draft.
- **Finding (agent-read, not bench-checked):** the shim exists because the resident compiler runs under ICINT19 with a CAMBPARM DD; a shim-free compiler must run under ICINT20 with EXEC PARM. Owner answer: move the resident bootstrap path to ICINT20G; ICINT19 stays for the MR10 kit compiler.
- **Work added:** opt-in `--host icint20g` mode in `tools/bootstrap/compile-mvs` (default deck byte-identical), `tools/checks/test_compile_mvs_host.py`, operator script `tools/checks/run-cbr9-round-a`. Agent-checked: the 5 new offline tests pass; script syntax checked with `bash -n`. Not run on the bench.
- **Outstanding:** owner runs round A and pastes the A0, A1, A2 lines; choice of the final resident image follows.

### 2026-12-12 — CBR.9 opened (merged, PR 69)

- **Revision:** branch `claude/cbr9-opening` from `main` `f26eb4a`. Agent: Claude Code (Claude Sonnet 5.5). Docs only. Owner direction: "Yes, proceed with CBR9" (12 December 2026).
- **Work:** [CBR.9 opening record](../milestones/cambridge-compiler-bootstrap-restoration/cbr9-opening-20261212.md) with proposed decisions D1 to D8; milestone status updated to OPEN.
- **Agent-checked:** documents only; no MVS job was run.
- **Outstanding:** owner approval of D1 to D8; every install, promotion and device run needs separate authorization.
- **Next:** owner reviews and merges; stage 2 offline preparation follows approval.

### 2026-12-12 — CBR.8 tidy-up complete (in review)

- **Revision:** branch `claude/cbr8-tidyup-result` from `main` `97263a7a`. Agent: Claude Code (Claude Sonnet 5.5). Docs only.
- **Owner-reported target evidence:** third run of `run-project-regressions --run --suite icint20g` on `97263a7a`: 7 of 7 PASS, RC 0.
- **Outstanding:** none for the tidy-up. CBR.9 opening, BOOTHOST retirement and the carried-forward qualifications remain owner decisions.

### 2026-12-12 — ICINT20G suite second run (merged, PR 67)

- **Revision:** branch `claude/icint20g-cycles` from `main` `8080ad9c`. Agent: Claude Code (Claude Sonnet 5.5).
- **Owner-reported target evidence:** rerun after PR 66: still 5 of 7 PASS. The owner's diff showed the generated-code listings of baseline, K and F are identical except the final `EXECUTION CYCLES = n, CODE = 0` line and a trailing blank line. The owner also deleted the stale remote branch `claude/cbr8-round-d-plan` (my deletion attempt was refused by the proxy).
- **Work:** the listing comparison ignores the cycle line and trailing blanks.
- **Agent-checked:** `tools/checks` pass. Not run on the bench.
- **Next:** owner merges and reruns `--suite icint20g`.

### 2026-12-12 — ICINT20G suite first bench run (merged, PR 66)

- **Revision:** branch `claude/icint20g-codecompare` from `main` `5e7d259c`. Agent: Claude Code (Claude Sonnet 5.5).
- **Owner-reported target evidence:** `run-project-regressions --run --suite icint20g`: 5 of 7 PASS; `ig-option-unknown` and `ig-option-f` FAIL because the IEBCOMPR steps (RC 12) compared stale `SYSGO` contents; the compile steps themselves were RC 0 with the expected output. My test design fault, not an interpreter fault.
- **Work:** the two cases now compare the generated-code listings of the compile steps; IEBCOMPR steps dropped. Record updated.
- **Agent-checked:** `tools/checks` (1028 tests) pass. The corrected suite has not been run.
- **Next:** owner merges and reruns `--suite icint20g`.

### 2026-12-12 — CBR.8 tidy-up (merged, PR 65)

- **Revision:** branch `claude/cbr8-tidyup` from `main` `cb86682`. Agent: Claude Code (Claude Sonnet 5.5). Owner direction: a small CBR.8 tidy-up march before CBR.9 (12 December 2026). Record: [CBR.8 tidy-up](../milestones/cambridge-compiler-bootstrap-restoration/cbr8-tidyup-20261212.md).
- **Work:** removed the stale in-flight row for `claude/install-icint20g` (PR 63, merged); new suite `icint20g` (7 cases, `tools/tests/run-icint20g-regression`, manifest `tests/icint20g/manifest.tsv`) registered in `run-project-regressions`.
- **Agent-checked:** `tools/checks` suite (1028 tests) passes, including 5 new offline tests; `run-project-regressions --check` lists the new suite. No MVS job was run.
- **Outstanding:** owner runs the new suite once on the bench; the stale remote branch `claude/cbr8-round-d-plan` is deleted only with the owner's explicit OK.
- **Next:** owner merges and runs the stanza; then decides on CBR.9.

### 2026-12-11 — ICINT20G installed (merged, PR 64)

- **Revision:** branch `claude/icint20g-installed` from `main` `086afec4`. Agent: Claude Code (Claude Sonnet 5.5). Docs only.
- **Owner-run installation (owner-reported):** `tools/checks/install-icint20g --install`, job 3062 `ICINT20G`: `ASM` (IFOX00) RC 0 with no flagged statements, `LKED` RC 0, smoke step `V1` (compile of float literals with the installed `CBR6COMP` image under the new interpreter) RC 0. `CAMB_LOAD(ICINT20G)` is present. The member listings of `BOOT_INTCODE`, `MR10_LOAD`, `CAMB_OBJ` and `CAMB_INTCODE` are unchanged. The earlier dry run (rc 0) passed preflight.
- **What is installed:** the interpreter as CBR.8 round D ran it (repository source with X46 and the D8 trailing-blank trim, the CBR.3 patch, PROGVEC 60001). `ICINT20F` and every other member are untouched. Nothing else was promoted. Rollback if needed: `tools/datasets/dspal rm CAMB_LOAD ICINT20G`.
- **Not done:** no regression suite was run against `ICINT20G`; installed regressions still use the incumbent members. CBR.9 is not opened.
- **Next:** owner decisions on CBR.9 and on any use of `ICINT20G`.

### 2026-12-11 — ICINT20G installer (merged, PR 63)

- **Revision:** branch `claude/install-icint20g` from `main`. Agent: Claude Code (Claude Sonnet 5.5).
- **Owner direction:** "Do install ICINT20 that includes X46" (11 December 2026 EST); card choice "New member ICINT20G" (additive; `ICINT20F` untouched).
- **Work:** `tools/checks/install-icint20g` (dry run by default; `--install` writes only `CAMB_LOAD(ICINT20G)`, refuses if it exists, smoke-tests with the installed `CBR6COMP` image) and `tools/checks/test_install_icint20g.py`. Rollback: `tools/datasets/dspal rm CAMB_LOAD ICINT20G`.
- **Agent-checked:** 2 new offline tests and the full `tools/checks` suite (1023 tests) pass. No MVS job was run and nothing was installed.
- **Outstanding:** owner runs the dry run, then `--install`; evidence record.
- **Next:** owner merges, then runs the dry run and the install.

### 2026-12-11 — X46 in the ICINT20 source verified on the target (merged, PR 62)

- **Owner-reported target evidence:** `main` at `13f640a3` (PRs 60 and 61 merged): build 3050, round D campaign job 3051 PASS. `ASM` (IFOX00) of the repository `icintv20.asm` with X46 RC 0, no flagged statements; DR1 (float literals) RC 0; E1 to E8 and both IEBCOMPR checks identical to job 3049. Truncated paste; the coordinator supplied the summary.
- **Revision:** branch `claude/x46-source-verified` from `main`. Agent: Claude Code (Claude Sonnet 5.5). Docs only.
- **Outstanding:** installing an `ICINT20` that carries X46, and opening CBR.9, remain owner decisions. Nothing was installed.

### 2026-12-11 — X46 merged into the ICINT20 source (merged, PR 61)

- **Revision:** branch `claude/icint20-x46-source` from `main` (merged with `main` after PR 60). Agent: Claude Code (Claude Sonnet 5.5).
- **Owner direction:** "OK merge X46, proceed" (11 December 2026 EST). Source only; installing `ICINT20` or promoting is a separate approval.
- **Work:** the CBR.6 helper fragment, the `X46` dispatch and `FLTGO` entry are now in `cambridge-compiler/asm/icintv20.asm` (the text jobs 2494 and 3049 assembled); the CBR.6 patch step in `run-cbr6-literals` is a no-op when the source has it; registry row updated; `tools/checks/test_icint20_x46.py` added.
- **Agent-checked:** 3 new offline tests and the full `tools/checks` suite (1021 tests) pass. The merged source has not been assembled: no assembler runs here.
- **Outstanding:** owner reruns `tools/checks/run-cbr8-round-d` (assembles the merged source); expected PASS as job 3049.
- **Next:** owner merges, then runs it.

### 2026-12-11 — CBR.8 formally closed (merged, PR 60)

- **Owner direction:** "Accept the closure." CBR.8 is CLOSED (qualified): [formal closure record](../milestones/cambridge-compiler-bootstrap-restoration/cbr8-formal-qualified-closure-20261211.md). CBR.9 is not opened.

### 2026-12-11 — CBR.8 round D and closure proposal (merged, PRs 56 to 59)

- **Owner-reported target evidence:** round D job 3049 PASS (build 3048); the first runs (jobs 3045 and 3047) found the missing FLTOP helper and X46 service, fixed in PRs 57 and 58. Records: [round D plan](../milestones/cambridge-compiler-bootstrap-restoration/cbr8-round-d-plan-20261211.md), [closure proposal](../milestones/cambridge-compiler-bootstrap-restoration/cbr8-closure-proposal-20261211.md).

### 2026-12-11 — CBR.8 closure readiness (merged, PR 54)

- **Revision:** branch `claude/cbr8-closure-proposal` from `main` after PR 53. Agent: Claude Code (Claude Sonnet 5.5).
- **Agent-checked:** assessed the milestone acceptance elements against the records on `main`. Error behavior including first-phase F and the compiler-dependent ABORT tests have no evidence.
- **Work:** [closure readiness](../milestones/cambridge-compiler-bootstrap-restoration/cbr8-closure-readiness-20261211.md), recommending round D before a closure proposal.
- **Outstanding:** owner decision (round D, or qualified closure now).
- **Next:** owner decides.

### 2026-12-11 — CBR.8 round C passed (merged, PR 53)

- **Revision:** branch `claude/cbr8-round-c-result` from `main` `70793bd`. Agent: Claude Code (Claude Sonnet 5.5).
- **Owner-reported target evidence:** job 3043 PASS: all compiles, assemblies and both links RC 0; both modules 19 sections, entry 00, length 18960 (hex), identical on the two paths; no `IEW0461`.
- **Agent-checked:** offline tests pass after fixing the runner's informational entry-address comparison (it printed DIFFERS for 00 versus 00).
- **Work:** result section in the [round C plan](../milestones/cambridge-compiler-bootstrap-restoration/cbr8-round-c-plan-20261211.md).
- **Outstanding:** G!3/G!112 ownership check; closure proposal.
- **Next:** owner merges; I draft the CBR.8 closure proposal.

### 2026-12-11 — CBR.8 round C runner (merged, PR 52)

- **Revision:** branch `claude/cbr8-round-c-runner` from `main` `bc1fbf5`. Agent: Claude Code (Claude Sonnet 5.5).
- **Owner direction:** D12 to D14 approved on 2026-12-11 (decision card), followed by "proceed".
- **Agent-checked:** `tools/checks/test_cbr8_round_c.py` (4 tests) and the full `tools/checks` suite (1015 tests) pass offline. The campaign JCL could not be generated end to end here because the CBR.3 baseline workarea is absent in this checkout; the deck shape is tested instead. No MVS job was run.
- **Work:** `tools/checks/run-cbr8-round-c`, its tests, and the operator script in the [round C plan](../milestones/cambridge-compiler-bootstrap-restoration/cbr8-round-c-plan-20261211.md).
- **Outstanding:** owner runs the script; evidence record; closure proposal.
- **Next:** owner merges, then runs round C.

### 2026-12-11 — CBR.8 round B passed; round C plan (merged, PR 51)

- **Revision:** branch `claude/cbr8-round-b-result` from `main` `6a47ef1`. Agent: Claude Code (Claude Sonnet 5.5).
- **Owner-reported target evidence:** build 3040, campaign job 3041 PASS: 11 text-path and 5 direct-path compiles RC 0, 11 assemblies RC 0, 16 inventory links RC 4 (`BCPLMAIN` unresolved everywhere, `$LOAD$` in the master); all 11 sections have identical lengths on both paths. The agent saw a truncated paste; the full result was relayed by the coordinator.
- **Work:** [round B result](../milestones/cambridge-compiler-bootstrap-restoration/cbr8-round-b-plan-20261211.md) and [round C plan](../milestones/cambridge-compiler-bootstrap-restoration/cbr8-round-c-plan-20261211.md) with decisions D12 to D14.
- **Outstanding:** owner approval of D12 to D14; round C runner and run; closure proposal.
- **Next:** owner decides.

### 2026-12-11 — CBR.8 round B per-section text path (in review)

- **Revision:** branch `claude/cbr8-round-b-split` from `main` `1db6650`. Agent: Claude Code (Claude Sonnet 5.5).
- **Owner-reported target evidence:** job 3039 replay: shared sections have identical lengths on both paths (BCPL 6960, SYN 10608, TRNA 7496, CGA 8088, BLIB 7088); the text path produced only the first section of syn, trn and cg; only `BCPLMAIN` (and `$LOAD$` in the master) is unresolved.
- **Agent analysis (unverified):** IFOX00 stops at the first `END`. Qualification on the round A `ASS`, `AST`, `ASC` evidence recorded in the plan record. Repair: per-section text compile, assembly and link. Offline: full tool suite passes.
- **Next:** owner merges and reruns round B.

### 2026-12-11 — CBR.8 round B first run and parser repair (in review)

- **Revision:** branch `claude/cbr8-round-b-parser` from `main` `3b8299b`. Agent: Claude Code (Claude Sonnet 5.5).
- **Owner-reported target evidence:** job 3039: all compiles, assemblies RC 0; ten IEWL inventory links RC 4 (`IEW0461` unresolved `BCPLMAIN`, and `$LOAD$` in the master). The runner failed on its own map parser; real map text for `LDS` was pasted.
- **Agent-checked offline:** parser rewritten for the real layout (merged maps, variable-width hex, `$UNRESOLVED`); 4 round B tests pass.
- **Next:** owner merges and replays `workarea/cbr8-round-b-rjkvdsgu`.

### 2026-12-11 — CBR.8 round B runner (in review)

- **Revision:** branch `claude/cbr8-round-b-runner` from `main` `7a42047` plus PR 47. Agent: Claude Code (Claude Sonnet 5.5). Owner direction: approved D9 to D11 on the decision card.
- **Work:** `tools/checks/run-cbr8-round-b` and its offline tests; `compile_step` in the round A runner gained an optional output DD. The [round B plan](../milestones/cambridge-compiler-bootstrap-restoration/cbr8-round-b-plan-20261211.md) records the approval and the operator script.
- **Agent-checked offline:** 1011 tests pass. No job submitted. The IEWL map parser is written against a stored sample, not a live map.
- **Next:** owner merges and runs round B.

### 2026-12-11 — CBR.8 round B plan (in review)

- **Revision:** branch `claude/cbr8-round-b-plan` from `main`. Agent: Claude Code (Claude Sonnet 5.5).
- **Work:** [round B plan](../milestones/cambridge-compiler-bootstrap-restoration/cbr8-round-b-plan-20261211.md): native objects for the compiler components on both paths, IEWL map inventory, decisions D9 to D11.
- **Outstanding:** owner approval of D9 to D11; runner; round B bench run; round C.
- **Next:** owner decides.

### 2026-12-11 — CBR.8 D8 verified on the target (in review)

- **Revision:** branch `claude/cbr8-d8-evidence` from `main` `ad35939`. Agent: Claude Code (Claude Sonnet 5.5).
- **Owner-reported target evidence:** `ICSKIP` 26, `ICSKEDGE` 27, `ICTRIM` 28, `MEMBERCH` PASS, ICINT20 panel 2 PASS, FINDPARM PASS (jobs 3020 to 3034). Round A rerun (builds 3035 and 3036, campaign 3037) PASS with the repository trimming interpreter.
- **Outstanding:** round B (native objects); round C (link).
- **Next:** owner merges; round B plan.

### 2026-12-11 — CBR.8 D8: ICINT20 drops trailing blanks (in review)

- **Revision:** branch `claude/cbr8-d8-trim-input` from `main` `af2d794`. Agent: Claude Code (Claude Sonnet 5.5). Owner direction: chose "Trim by default, amend 2 oracles" on the decision card.
- **Work:** [D8 record](../milestones/cambridge-compiler-bootstrap-restoration/cbr8-d8-trailing-blanks-20261211.md): `GETREC` trim in `icintv20.asm`; padding checks removed from three CBR.2 oracles (two were expected, `membercheck` is a third); new `trimblank` regression; `run-icint20-unrddd --rebuild`.
- **Agent-checked offline:** 1007 tests pass. Assembler source not assembled; nothing run on MVS.
- **Outstanding:** operator checks in the D8 record; round B.
- **Next:** owner merges and runs the checks.

### 2026-12-11 — CBR.8 round A result recorded (in review)

- **Revision:** branch `claude/cbr8-round-a-evidence` from `main` `af2d794`. Agent: Claude Code (Claude Sonnet 5.5).
- **Owner-reported target evidence:** job 3019: all expected-0 steps RC 0000, including `TSB` to `TRC`, `Q6`, `Q7`, four seed-versus-reduced CODE comparisons and four IFOX00 assemblies; observed steps as predicted. The paste was truncated after `SS`.
- **Outstanding:** D8; round B (native objects); round C (link); fixed point; shim retirement; READFLOAT and `$LOAD$` carried-in items.
- **Next:** owner decides D8, then round B.

### 2026-12-11 — CBR.8 round A seventh attempt: assembler option (in review)

- **Revision:** branch `claude/cbr8-round-a-7` from `main` `271765b`. Agent: Claude Code (Claude Sonnet 5.5).
- **Owner-reported target evidence:** job 3016: trimming compiles of all eight components RC 0, `GET "HEADERS(...)"` works, `CMPB` to `CMPC` RC 0 (seed and reduced CODE identical); `ASB` to `ASC` RC 16 (paste truncated, no IFO text seen).
- **Agent analysis (unverified until the next run):** my assemble step passed `XREF(NO)`, not an IFOX00 option (profiles use `NOXREF`). Fixed. Offline: 44 tests pass.
- **Next:** owner merges and reruns `tools/checks/run-cbr8-round-a`; D8 open.

### 2026-12-11 — CBR.8 round A sixth attempt: job-number wait (in review)

- **Revision:** branch `claude/cbr8-round-a-6` from `main` `9356c48`. Agent: Claude Code (Claude Sonnet 5.5).
- **Owner-reported target evidence:** builds 3014 and 3015 RC 0000; the campaign was submitted but no JES number was found within the runner's 120 seconds.
- **Agent analysis (unverified):** the runner finds the job from the banner the printer writes when the job finishes, so a campaign that now runs deeper (headers found) can outlast 120 seconds. Repair: wait up to 60 minutes; `--replay DIR --job N` attaches to an already-submitted job. Offline: 44 tests pass.
- **Next:** owner merges, then either attaches to the submitted job or reruns.

### 2026-12-11 — CBR.8 round A fifth attempt: HEADERS staging, ASB diagnostics (in review)

- **Revision:** branch `claude/cbr8-round-a-5` from `main` `8b33482`. Agent: Claude Code (Claude Sonnet 5.5).
- **Owner-reported target evidence:** campaign job 3013: trimming interpreter compiles the master on seed and reduced (`TSB`, `TRB`, `Q7` RC 0), `CMPB` RC 0; `GET "HEADERS(...)"` still fails; `ASB` RC 16 (messages not seen; paste truncated).
- **Agent analysis (unverified until the next run):** `DYNFIND` requires the member DD's JFCB to be PO, FB, 80/80; `BOOT_SOURCE` is blocked at 800. Repair: stage the three header members into a job-private BLKSIZE=80 PDS. ASB: markers, IFO message capture, larger region. Offline: 44 tests pass.
- **Next:** owner merges and reruns `tools/checks/run-cbr8-round-a`, pasting the whole log; D8 still open.

### 2026-12-11 — CBR.8 round A fourth attempt: trailing blanks (in review)

- **Revision:** branch `claude/cbr8-round-a-4` from `main` `8dfa8b0`. Agent: Claude Code (Claude Sonnet 5.5).
- **Owner-reported target evidence:** builds 3008 and 3009 RC 0000; campaign job 3010: undemoted compiles RC 8; probes P1 to P5 and P8 RC 0, P6 and P7 RC 8. Errors: continued strings fail (`newline in a string`), HEADERS member GET reports not provided.
- **Agent analysis (unverified until the next run):** FB80 padding defeats the historical `*`-newline continuation because ICINT20 does not truncate trailing blanks (historical `TRIMINPUT` default). The row 7 and master string splits share this cause; PR 37's "real MR10 limit" conclusion is probably wrong about the cause. HEADERS DD lacked a PO/FB80 DCB.
- **Repair:** DCB on HEADERS; private trimming interpreter candidate; both interpreters in the campaign. Offline: 44 tests pass.
- **Decision requested:** D8, restoring trailing-blank truncation in ICINT20 (plan record section 8).
- **Next:** owner merges and reruns `tools/checks/run-cbr8-round-a`.

### 2026-12-11 — CBR.8 round A third attempt: baseline has no BOOTHOST (in review)

- **Revision:** branch `claude/cbr8-round-a-3` from `main` `16125ea`. Agent: Claude Code (Claude Sonnet 5.5).
- **Owner-reported target evidence:** jobs 3006 and 3007 (builds) RC 0000; the runner's module table of the seed image shows no BOOTHOST module (13 modules; the candidate ICLIB provides DATE, WRAPOUTPUT and others). The campaign was not submitted.
- **Finding:** the CBR.2 baseline image never carried the shim; the earlier `NB` failure was the ICLIB being dropped by mistake. Only the resident `CAMBCOMP` build still concatenates BOOTHOST.
- **Repair:** no-shim arm removed; offline service check added. Offline: 7 + 35 tests pass.
- **Next:** owner merges and reruns `tools/checks/run-cbr8-round-a`.

### 2026-12-11 — CBR.8 round A second attempt and diagnostics (in review)

- **Revision:** branch `claude/cbr8-round-a-2` from `main` `530e258`. Agent: Claude Code (Claude Sonnet 5.5).
- **Owner-reported target evidence:** jobs 3003 and 3004 (builds) RC 0000; job 3005: ASM, LKED, staging RC 0000, all eight undemoted compiles RC 8, `NB` RC 12 UNSUPPORTED_INSTRUCTION, E1 to E3 RC 8; E2 printed the missing-HEADERS-member diagnostic. Causes of the compile failures were not captured.
- **Repair:** per-step output capture, stricter shim-module selection with a module table, eight feature probes. Offline: 7 + 36 tests pass.
- **Next:** owner merges and reruns `tools/checks/run-cbr8-round-a`.

### 2026-12-11 — CBR.8 round A first attempt and repair (in review)

- **Revision:** branch `claude/cbr8-round-a-fix` from `main` `3791151`. Agent: Claude Code (Claude Sonnet 5.5).
- **Owner-reported target evidence:** job 3001 (seed build) RC 0000 on all steps; job 3002 (reduced build) failed at C03CMP, MR10 compiling LEX with unsplit word tables: STRING TOO LONG, code 8. The campaign job was not submitted.
- **Finding:** row 7 split is a genuine MR10 limit (literals measure 248 and 299 raw characters, 152 and 179 decoded). See the plan record, section 5.
- **Repair:** profile `cbr8` is `cbr7` plus the row 11 change only. Offline tests pass (5 + 36).
- **Next:** owner merges and reruns `tools/checks/run-cbr8-round-a`.

### 2026-12-10 — CBR.8 round A prepared (in review)

- **Revision:** branch `claude/cbr8-round-a` from `main` `4238fa7` (PR 35 merged). Agent: Claude Code (Claude Sonnet 5.5). Owner direction: "I approve D1, D6, and D7. Proceed".
- **Work:** `tools/checks/run-cbr8-round-a` (seed and reduced images, undemoted compiles, object comparison, assembly, shim-free image, error probes); `cbr5-compiler.py` gains profile `cbr8`; [plan and operator script](../milestones/cambridge-compiler-bootstrap-restoration/cbr8-round-a-plan-20261210.md), which also records a second correction to the audit (row 5 cannot leave the MR10-built image).
- **Agent-checked evidence:** `test_cbr8_round_a.py` (6 tests) and the existing `test_cbr[4567]*` (36 tests) pass; `--prepare-only` with a synthetic baseline produced the three JCL decks within record-length limits. Existing profiles generate byte-identical sources.
- **Owner-reported target evidence:** none. The real baseline lives in the owner's `workarea/`, so the generated campaign has never run.
- **Outstanding:** owner authorization for the three jobs; error-probe expectations are observation only.
- **Next:** owner merges, then runs the script in the plan.

### 2026-12-10 — CBR.8 stage 2 offline audit (PR 35, merged)

- **Revision:** branch `claude/cbr8-audit` from `main` `7c7a18f` (PR 34 merged). Agent: Claude Code (Claude Sonnet 5.5). Owner direction: "D1 thru D5 approved, start the audit".
- **Work:** [stage 2 audit](../milestones/cambridge-compiler-bootstrap-restoration/cbr8-stage2-audit-20261210.md): provenance checks, 13-row ledger with proposed dispositions, unlisted generator transformations, shim service matrix, compiler component list. Corrects D1 (the fixed point is at native-object level, not INTCODE).
- **Agent-checked evidence:** `cmp` of generator inputs against `richards-bcpltape` (identical); occurrence counts match the inventory; source reading.
- **Owner-reported target evidence:** none.
- **Outstanding:** owner answers D1 refinement, D6 and D7; round A script not written.
- **Next:** owner merges the PR; the agent prepares the consolidated round A bench script.

### 2026-12-10 — CBR.8 opening and design note (PR 34, merged)

- **Revision:** branch `claude/cbr8-opening` from `main` `80e4cfc`; PR pending merge. Agent: Claude Code (Claude Sonnet 5.5). Owner direction: "Let's open CBR8. Describe its scope, and begin."
- **Work:** [CBR.8 opening](../milestones/cambridge-compiler-bootstrap-restoration/cbr8-opening-20261210.md) and [design note](../milestones/cambridge-compiler-bootstrap-restoration/cbr8-design-note-20261210.md) proposing D1 to D5; milestone table and index mark CBR.8 OPEN (index also brought up to date for CBR.7).
- **Agent-checked evidence:** offline reading of milestone, closure, inventory and design records only.
- **Owner-reported target evidence:** none.
- **Outstanding:** owner decisions D1 to D5; stage 2 offline audit and transformation ledger not started.
- **Next:** owner merges the PR and answers D1 to D5.

### 2026-12-10 — BCPLMAIN CBR.7 runtime installed (PRs 31 and 32)

- **Revision:** tooling merged as PR 31 (`8ac0276`) and PR 32 (`a12da01`); evidence record in the PR that follows. Agent: Claude Code (Claude Sonnet 5.5). Owner direction: "Let's get BCPL installed before we open a new march" and approval of the install and regression runs.
- **Work:** `tools/checks/install-bcplmain-runtime` (preflight, install with `BOOT_DEVOBJ(BMAINPRE)` backup, rollback); stale `check-bcplmain-canonical` and `check-native-jcl-manifest` expectations repaired.
- **Agent-checked evidence:** host checks and JCL record lengths only.
- **Owner-reported target evidence:** jobs 2534 and 2542 abended S913 (plain job card, nothing written); job 2553 RC 0000 on all four steps. Production regression: bootstrap 149 PASS and 1 expected SKIP, runtime-extensions 17 PASS (after one JES idle-check flake on case 194 that passed on rerun), bcpltime 4, bcplqsam 15 PASS and 2 BLOCKED (175, 176), coroutines 13, coroutine-contract 2. See the [install record](../milestones/cambridge-compiler-bootstrap-restoration/bcplmain-cbr7-install-20261210.md).
- **Outstanding:** cases 175 and 176 not run; `BMAINPRE` backup kept; CBR.8 not opened.
- **Next:** owner decides on CBR.8.

### 2026-12-10 — CBR.7 runtime adoption (source only)

- **Revision:** PR 28 merged to `main` as `52b73cd` (commit `e2b3a0a`); PR 29 (formal CLOSED (qualified) record, `ecafbce`) merged as `a1a5795`. CBR.7 is CLOSED (qualified) per the owner's acceptance. Agent: Claude Code (Claude Sonnet 5.5). Owner direction: "Close CBR7 and adopt the runtime fix".
- **Work:** `bcplmain.asm` now carries the CBR.7 `CNTIMPL`, `STKCIMP` and overflow-safe `STKIMPL`; `tools/checks/cbr7_runtime.py` returns an adopted source unchanged. The text is byte-identical to the candidate the round A and B jobs ran.
- **Agent-checked evidence:** `check-asm-source`, `check-native-runtime`, `check-bcplmain-modules`, `run-suite bootstrap --check`, both CBR.7 runner self-tests. `check-bcplmain-canonical` and `check-native-production-build` fail identically on unchanged `main` (stale BOOT_ASM and BOOT_JCL manifest expectations); not caused by this change.
- **Outstanding:** CBR.7 qualifications are listed in the formal closure record. CBR.8 is not opened.
- **Next:** owner decides on installing `BOOT_OBJ(BCPLMAIN)` and on opening CBR.8.
- **Not done:** assembling and installing `BOOT_OBJ(BCPLMAIN)` (separate owner approval); the installed runtime still has the stubs. A BCPLMAIN rebuild also changes the production object, so the full regression belongs to CBR.9.

### 2026-12-10 — CBR.7 opening and design note

- **Revision:** PR 19, merge `39c8dd0`. Agent: Claude Code (Claude Sonnet 5.5).
- **Work:** [CBR.7 opening](../milestones/cambridge-compiler-bootstrap-restoration/cbr7-opening-20261210.md); [design note](../milestones/cambridge-compiler-bootstrap-restoration/cbr7-design-note-20261210.md) with decisions D1 to D4; milestone table marks CBR.7 OPEN.
- **Agent-checked evidence:** offline source reading only (`cg`, `blib`, `bcplmain.asm`). Finding: `STKIMPL` adds the frame to W and compares signed, so a huge frame can wrap and pass.
- **Owner-reported target evidence:** none.
- **Owner decision:** D1 to D4 approved as recommended, 10 December 2026.
- **Round A, first bench attempt (owner-reported):** job 2517 (CBR5CG) RC 0000; job 2518 (CBR7NAT) assembled and linked, RT1 (textual, option C) ended S0C4, PSW 078D2000 000A6226, INTC 0010 (segment translation, a wild address); later steps bypassed. No count evidence yet.
- **Agent hypothesis, unverified:** the probe dereferences routine values; if they are not the word pointers assumed, that read is wild. The rerun guards the read and uses EVEN so every build runs.
- **Round A, third bench attempt (owner-reported):** jobs 2520 (CBR5CG) and 2521 (CBR7NAT): every step RC 0000, no abend; the raw entry counts printed by all builds were 1, 10, 11, 5, 5 for START, LEAF, DEPTH, EVN, ODD, as derived from the source. The checker then reported failures on the BAL word: the agent's expectation used `45E0B0xx`, but CG370 and MAPSTORE use `45EB00xx` (R11 as index). This is a defect in the agent's oracle, not in the runtime. The first S0C4 (job 2518) is not explained; the guarded probe and the EVEN conditions came in between.
- **Replay (owner-reported):** `--replay` of the saved job 2521 report: PASS, 11 builds, 0 problems. See the [round A evidence record](../milestones/cambridge-compiler-bootstrap-restoration/cbr7-round-a-evidence-20261210.md).
- **Owner decision:** round B plan approved (PR 24 merged, 10 December 2026). Coroutine worker cases (B6) and the code-site oracle (B8) are not in this round: B6 needs the CBR.4 private BCPLAPT candidate integration, B8 needs a listing-derived oracle; both stay open qualifications unless the owner asks for them.
- **Round B first run (owner-reported):** jobs 2522 (CBR5CG) and 2523 (CBR7RB). 16 of 18 builds passed: huge frames, the three boundary offsets on C and CK, and the malformed frame words (RC 36). The two wrap builds printed the expected counter words (`00000001`, `80000001`, `00000000`) and MAPSTORE counts, then ended RC 12: the MAPSTORE line carrying `-2147483647` was cut off, consistent with the 132-byte output buffer filling (STOP(12)). MAPSTORE sizes its wrapping with PRINTWIDTH, which is documented as unreliable in native code.
- **Round B rerun (owner-reported):** jobs 2524 (CBR5CG) and 2525 (CBR7RB): PASS, 18 builds, 0 problems (RC 0036 on the six malformed-frame builds as expected). See the [round B evidence record](../milestones/cambridge-compiler-bootstrap-restoration/cbr7-round-b-evidence-20261210.md) and the [closure proposal](../milestones/cambridge-compiler-bootstrap-restoration/cbr7-closure-proposal-20261210.md).
- **Outstanding:** owner decision on closure (qualified); whether to adopt the candidate runtime changes into `bcplmain.asm` now or in CBR.9; CBR.8 not opened.
- **Next:** owner decision.

### 2026-12-10 — CBR.6 additive install (PRs 15 to 17)

- **Revisions on `main`:** PR 15 (closure, qualified), PR 16 (install tool, `CAMB_INTCODE` manifest entry), PR 17 (hash-check fix); `e401409b`. Agent: Claude Code (Claude Sonnet 5.5).
- **Owner-reported target evidence:** jobs 2495 and 2496 (`dspal initbcpl`), job 2509 (`CBR6INST`) RC 0000. `CAMB_LOAD(ICINT20F)` and `CAMB_INTCODE(CBR6COMP)` installed; read-back identical; incumbent listings unchanged. See the [additive install record](../milestones/cambridge-compiler-bootstrap-restoration/cbr6-additive-install-20261210.md).
- **Outstanding:** nothing selects the new members by default; resident `CAMBCOMP` keeps the stub; the CBR.6 qualifications stand. CBR.7 awaits its own opening.
- **Next:** owner decides on CBR.7 and on any wider adoption of the installed members.

### 2026-12-10 — CBR.6 round B (PR 13)

- **Revision on `main`:** `8e271aeb` (PR 13). Agent: Claude Code (Claude Sonnet 5.5).
- **Owner-reported target evidence:** jobs 2493 and 2494; 59 of 59 literals on both paths, five bad literals rejected. See the [round B evidence record](../milestones/cambridge-compiler-bootstrap-restoration/cbr6-round-b-evidence-20261210.md). A checker false positive (S0C4 in a listing comment) is fixed offline.
- **Outstanding:** CBR.6 closure record for owner acceptance; stub removal and candidate promotion are the owner's decisions.

### 2026-12-09 — CBR.6 round A2 (PRs 10 to 12)

- **Revisions on `main`:** PR 10 (A1 evidence), PR 11 (JCL comment fix), `7cd3933` merged by PR 12 (`e7f3433`, CG370 candidate profile). Agent: Claude Code (Claude Sonnet 5.5).
- **Owner-reported target evidence:** jobs 2489 to 2492; 2492 passed on both generation paths. See the [round A2 evidence record](../milestones/cambridge-compiler-bootstrap-restoration/cbr6-round-a2-evidence-20261209.md).
- **Outstanding:** CG370 candidate promotion not approved; round B literals; PUTFW(#XAAAAAAAA) flagged for CBR.7.

### 2026-12-09 — CBR.6 opening, design note and round A1 (PRs 8 and 9)

- **Revisions on `main`:** `bb619f4` (PR 8, opening), `518407e` (PR 9, design note and round A1 probe). Agent: Claude Code (Claude Sonnet 5.5). Owner merged both and approved B1, X46 and G!311 (not yet allocated in the registries).
- **Work:** [CBR.6 opening](../milestones/cambridge-compiler-bootstrap-restoration/cbr6-opening-20261209.md); [design note](../milestones/cambridge-compiler-bootstrap-restoration/cbr6-design-note-20261209.md); round A1 probe and host model.
- **Agent-checked evidence:** model self-test; offline JCL preparation.
- **Owner-reported target evidence:** JES job 2488 (`CBR6PRB`) RC 0000; 1,495 of 1,495 records match the model. See the [round A1 evidence record](../milestones/cambridge-compiler-bootstrap-restoration/cbr6-round-a1-evidence-20261209.md).
- **Outstanding:** round A2 (native programs, both generation paths); helper implementation; round B.
- **Next:** run round A2.

### 2026-12-09 — PRs 4 to 6 (agent governance)

- **Revisions on `main`:** `e549dc0` (merged by PR 4, `6590ce9`); `c8b1877` (merged by PR 6, `0a7ccca`). Agent: Claude Code (Claude Sonnet 5.5). Owner merged both.
- **Work:** AGENTS.md section 9 (agent authorship markers); section 5 reconciliation of the Git workflow for direct-commit and branch-only agents; WSL operator policy rules 1, 3 and 8 aligned; this status record created.
- **Agent-checked evidence:** commit history review (all prior commits under the owner identity, no trailers); diffs reviewed; PRs showed a clean merge state and no CI check runs.
- **Owner-reported target evidence:** none; documentation only, no MVS activity.
- **Outstanding:** ChatGPT has agreed in principle to the arrangement (message relayed by the owner); first ChatGPT commit with markers not yet observed.
- **Next:** owner direction.

### 2026-12-08/09 — CBR.5 qualified closure (PR 5)

- **Revisions on `main`:** `79ef6c2`, merged by PR 5 as `36fec13`. Agent: Claude Code (Claude Sonnet 5.5).
- **Work:** [CBR.5 qualified closure record](../milestones/cambridge-compiler-bootstrap-restoration/cbr5-formal-qualified-closure-20261208.md), milestone status and index updated. Records owner acceptance of CBR.5 as CLOSED (qualified); verified acceptance record at `bda08a1`.
- **Agent-checked evidence:** source review of the acceptance record against the opening record.
- **Owner-reported target evidence:** MVS jobs 2477–2487 and the 8 December limits replay (jobs 2486 and 2487 passed, no job submitted), as summarized in the closure record.
- **Outstanding:** promotion of the job-private CG370 candidate is not approved; CBR.8 owns native compiler construction and the `$LOAD$` audit; the 4,095-word ceiling is bracketed (4,018 accepted, 4,202 rejected) but not located.
- **Next:** CBR.6 — Floating-Point Restoration awaits its own owner opening. Not opened by this entry.

## Revision notes

- 2026-12-09 — Claude Code (Claude Sonnet 5.5): created.
- 2026-12-09 — Claude Code (Claude Sonnet 5.5): added completed work log with PRs 4 to 6 and the CBR.5 closure as first entries.
- 2026-12-09 — Claude Code (Claude Sonnet 5.5): added in-flight row for CBR.6 opening.
- 2026-12-09 — Claude Code (Claude Sonnet 5.5): CBR.6 opening merged by PR 8 (`bb619f4`); in-flight row now covers the stage 1 design note.
- 2026-12-09 — Claude Code (Claude Sonnet 5.5): added the CBR.6 round A1 floating-point oracle probe to PR 9.
- 2026-12-09 — Claude Code (Claude Sonnet 5.5): added the CBR.6 log entry and round A2 in-flight row.
- 2026-12-09 — Claude Code (Claude Sonnet 5.5): round A2 first attempt failed offline with an overlong JCL record (fixture comment lines starting with `//`); no job submitted; fixture fixed.
- 2026-12-09 — Claude Code (Claude Sonnet 5.5): CBR.6 A2 diagnosis recorded as in-flight work: job 2490 findings, `cbr6` candidate profile.
- 2026-12-09 — Claude Code (Claude Sonnet 5.5): logged round A2; in-flight row now covers the X46 helper and round B.
- 2026-12-10 — Claude Code (Claude Sonnet 5.5): logged round B; in-flight row covers the evidence record and checker fix.
- 2026-12-10 — Claude Code (Claude Sonnet 5.5): CBR.6 closure record drafted from owner acceptance; in-flight row updated. Promotion not performed.
- 2026-12-10 — Claude Code (Claude Sonnet 5.5): additive install tool and CAMB_INTCODE manifest entry prepared on owner direction; nothing installed yet.
- 2026-12-10 — Claude Code (Claude Sonnet 5.5): additive install first run refused safely at the hash check (wrapper step); fix in a new PR; `CAMB_INTCODE` allocated, empty.
- 2026-12-10 — Claude Code (Claude Sonnet 5.5): logged the additive install and its evidence (job 2509).
- 2026-12-11 — Claude Code (Claude Sonnet 5.5): CBR.8 round A fifth attempt (in-flight row and log entry).
- 2026-12-11 — Claude Code (Claude Sonnet 5.5): CBR.8 round A sixth attempt (in-flight row and log entry).
- 2026-12-11 — Claude Code (Claude Sonnet 5.5): CBR.8 round A seventh attempt (in-flight row and log entry).
- 2026-12-11 — Claude Code (Claude Sonnet 5.5): CBR.8 D8 in-flight row and log entry.
- 2026-12-11 — Claude Code (Claude Sonnet 5.5): logged the round A result.
- 2026-12-11 — Claude Code (Claude Sonnet 5.5): CBR.8 round B plan (in-flight row and log entry).
- 2026-12-11 — Claude Code (Claude Sonnet 5.5): logged D8 target evidence.
- 2026-12-11 — Claude Code (Claude Sonnet 5.5): CBR.8 round B runner (in-flight row and log entry).
- 2026-12-11 — Claude Code (Claude Sonnet 5.5): CBR.8 round B parser repair (in-flight row and log entry).
- 2026-12-11 — Claude Code (Claude Sonnet 5.5): CBR.8 round B per-section text path (in-flight row and log entry).
- 2026-12-11 — Claude Code (Claude Sonnet 5.5): CBR.8 round B result and round C plan (in-flight row and log entry).
- 2026-12-13 — Claude Code (Claude Sonnet 5.5): milestone closure record row and log entry.
- 2026-12-14 — ChatGPT Codex (GPT-6) recorded owner approval of Regression Test Registry and closure of RTR.0.

- 2026-12-14 — ChatGPT Codex (GPT-6) recorded RTR.1 implementation and offline results.
- 2026-12-14 — ChatGPT Codex (GPT-6) recorded RTR.1 closure and reconciled merged milestone index reservations.
- 2026-12-15 — ChatGPT Codex (GPT-6) recorded the RTR.2 opening and offline baseline.
- 2026-12-15 — ChatGPT Codex (GPT-6) recorded the planner checks.
- 2026-12-15 — ChatGPT Codex (GPT-6) recorded coordinator host selection.
- 2026-12-15 — ChatGPT Codex (GPT-6) recorded selective execution and verification.
- 2026-12-15 — ChatGPT Codex (GPT-6) recorded owner closure of RTR.2.
- 2026-12-16 — ChatGPT Codex (GPT-6) recorded the RTR.4 opening. Owner approved D7 and inventory growth.

- 2026-12-16 — ChatGPT Codex (GPT-6) recorded owner acceptance and closure of RTR.4 and RTR.
- 2026-12-16 — ChatGPT Codex (GPT-6) recorded standalone DEBUGINT maintenance.

- 2026-12-17 — ChatGPT Codex (GPT-6) recorded the owner-approved post-push verification rule.

- 2026-12-17 — ChatGPT Codex (GPT-6) recorded the standalone reconstruction repair.

- 2026-12-17 — ChatGPT Codex (GPT-6) recorded the full-driver test fixture correction.

- 2026-12-17 — ChatGPT Codex (GPT-6) recorded standalone repair closure and the pre-NCC baseline.
- 2026-12-17 — ChatGPT Codex (GPT-6) recorded NCC and NCC.0 opening for planning only.
- 2026-12-17 — ChatGPT Codex (GPT-6) recorded organization approval and offline verification.
- 2026-12-17 — ChatGPT Codex (GPT-6) recorded the shared runtime decision.
- 2026-12-17 — ChatGPT Codex (GPT-6) recorded section registration approval.
- 2026-12-18 — ChatGPT Codex (GPT-6) recorded the interface decision and next review.
- 2026-12-18 — ChatGPT Codex (GPT-6) recorded the contract review.
- 2026-12-19 — ChatGPT Codex (GPT-6) cleared the NCC.0 coordination row and recorded closure.

- 2026-12-19 — ChatGPT (GPT-6.2): recorded NCC.1 opening and owner authorization for first implementation batch; no target work.
- 2026-12-19 — ChatGPT Codex (GPT-6) recorded the parameter and stack candidate.
- 2026-12-19 — ChatGPT Codex (GPT-6) recorded private campaign approval.
- 2026-12-19 — ChatGPT Codex (GPT-6) recorded completion of the private PARM and stack campaign.

- 2026-12-19 — ChatGPT Codex (GPT-6) recorded the I/O candidate and pending panel.

- 2026-12-19 — ChatGPT Codex (GPT-6) recorded the completed I/O campaign.

- 2026-12-19 — ChatGPT Codex (GPT-6) recorded the private DATE and ABORT panel.

- 2026-12-19 — ChatGPT Codex (GPT-6) recorded jobs 575–582 and the pending logging review.

- 2026-12-19 — ChatGPT Codex (GPT-6) recorded missing SYSPRINT work and the pending panel.

- 2026-12-19 — ChatGPT Codex (GPT-6) recorded the completed logging campaign.

- 2026-12-19 — ChatGPT Codex (GPT-6) recorded runtime limits panel approval.

- 2026-12-19 — ChatGPT Codex (GPT-6) recorded JOB 588 and retry approval.

- 2026-12-19 — ChatGPT Codex (GPT-6) recorded jobs 589–594 and the readiness review handoff.

- 2026-12-20 — ChatGPT Codex (GPT-6) recorded pending maintenance and NCC.1 follow-up.

- 2026-12-20 — ChatGPT Codex (GPT-6) recorded diagnostic work and offline verification.

- 2026-12-20 — ChatGPT Codex (GPT-6) recorded the map panel results.

- 2026-12-20 — ChatGPT Codex (GPT-6) recorded private construction preparation.

- 2026-12-20 — ChatGPT Codex (GPT-6) recorded construction results.

- 2026-12-20 — ChatGPT Codex (GPT-6) recorded private binding probe preparation.

- 2026-12-20 — ChatGPT Codex (GPT-6) recorded bindings and NC1FIRST preparation.

- 2026-12-20 — ChatGPT Codex (GPT-6) recorded first native run and direct preparation.

- 2026-12-20 — ChatGPT Codex (GPT-6) recorded JOB 600 and interface preparation.

- 2026-12-20 — ChatGPT Codex (GPT-6) recorded JOB 601 and NC1HAND preparation.

- 2026-12-20 — ChatGPT Codex (GPT-6) recorded JOB 602 and prepared NC1WORK.

- 2026-12-20 — ChatGPT Codex (GPT-6) recorded owner closure of NCC.1.
- 2026-12-20 — ChatGPT Codex (GPT-6) recorded NCC.2 opening and comparator work.
- 2026-12-20 — ChatGPT Codex (GPT-6) recorded offline section comparison tests.
- 2026-12-21 — ChatGPT Codex (GPT-6) recorded NC2EMPTY preparation and authority.
- 2026-12-21 — ChatGPT Codex (GPT-6) recorded JOB 604 and private CGB repair.
- 2026-12-21 — ChatGPT Codex (GPT-6) recorded CGB scope correction and retry.
- 2026-12-21 — ChatGPT Codex (GPT-6) recorded NCCEMPTY acceptance.
- 2026-12-21 — ChatGPT Codex (GPT-6) recorded application campaign preparation.
- 2026-12-21 — ChatGPT Codex (GPT-6) recorded application review and NC2STORE preparation.
- 2026-12-21 — ChatGPT Codex (GPT-6) recorded storage and difference review.
- 2026-12-21 — ChatGPT Codex (GPT-6) prepared NC2SECTS.
- 2026-12-21 — ChatGPT Codex (GPT-6) recorded NC2SECTS results.
- 2026-12-21 — ChatGPT Codex (GPT-6) prepared the NCC.2 compiler matrix.
- 2026-12-21 — ChatGPT Codex (GPT-6) recorded JOB 612 and lexer repair.
- 2026-12-21 — ChatGPT Codex (GPT-6) recorded lexer acceptance and JOB 614 review.
- 2026-12-22 — ChatGPT Codex (GPT-6) recorded JOB 614 replay and JOB 615 workspace boundary.
- 2026-12-22 — ChatGPT Codex (GPT-6) recorded JOB 616 and two-job replay.
- 2026-12-22 — ChatGPT Codex (GPT-6) recorded JOB 617 review and three-job replay support.
- 2026-12-22 — ChatGPT Codex (GPT-6) recorded JOB 618 review and replay preparation.
- 2026-12-22 — ChatGPT Codex (GPT-6) recorded aggregate acceptance.
- 2026-12-22 — ChatGPT Codex (GPT-6) recorded normal entry preparation.
- 2026-12-22 — ChatGPT Codex (GPT-6) recorded normal entry acceptance.
- 2026-12-22 — ChatGPT Codex (GPT-6) recorded overflow preparation.
- 2026-12-22 — ChatGPT Codex (GPT-6) recorded overflow acceptance.
- 2026-12-22 — ChatGPT Codex (GPT-6) recorded P and CP inventory preparation.
- 2026-12-22 — ChatGPT Codex (GPT-6) recorded site acceptance.
- 2026-12-22 — ChatGPT Codex (GPT-6) recorded execution preparation.
- 2026-12-22 — ChatGPT Codex (GPT-6) recorded JOB 625 and MAPSTORE verification preparation.
- 2026-12-22 — ChatGPT Codex (GPT-6) recorded owner acceptance of JOB 626 and targeted NC2LIB follow-up.
- 2026-12-22 — ChatGPT Codex (GPT-6) recorded JOB 627 and prepared offline replay.
- 2026-12-22 — ChatGPT Codex (GPT-6) recorded owner acceptance of JOB 627 and both NC2LIB replays.
- 2026-12-22 — ChatGPT Codex (GPT-6) recorded suite 017 registration.
- 2026-12-23 — ChatGPT Codex (GPT-6) recorded suite 017 acceptance and NCC.2 closure.
- 2026-12-23 — ChatGPT Codex (GPT-6) recorded NCC.3 opening and approved scope.
- 2026-12-23 — ChatGPT Codex (GPT-6) recorded Batch A results and size preparation.
- 2026-12-23 — ChatGPT Codex (GPT-6) recorded NCC.3 size alignment.
- 2026-12-23 — ChatGPT Codex (GPT-6) recorded boundary acceptance and NC3DEPS preparation.
- 2026-12-23 — ChatGPT Codex (GPT-6) recorded JOB 652 and static preparation.
- 2026-12-23 — ChatGPT Codex (GPT-6) recorded the static verifier correction.
- 2026-12-23 — ChatGPT Codex (GPT-6) recorded Batch B results and Batch C preparation.
- 2026-12-23 — ChatGPT Codex (GPT-6) recorded Batch C and prepared Batch D.
- 2026-12-23 — ChatGPT Codex (GPT-6) recorded DEBUGINT behavior and bindings.
- 2026-12-23 — ChatGPT Codex (GPT-6) recorded JOB 660 and Batch E review.
- 2026-12-23 — ChatGPT Codex (GPT-6) recorded Batch E implementation.
- 2026-12-23 — ChatGPT Codex (GPT-6) recorded Batch F results.
- 2026-12-23 — ChatGPT Codex (GPT-6) reconciled Batch F receipts and qualifications.
- 2026-12-23 — ChatGPT Codex (GPT-6) recorded qualified closure of NCC.3.

### 2026-12-27 — Cleanup CLOSED (qualified)

Owner closed the milestone ("Close the milestone"). GitHub DR.5 offline verification on main 9875efc7: success. No disk backup confirmed; owner not concerned. [Closure record](../milestones/cleanup/cleanup-closure-20261227.md).

### 2026-12-27 — Cleanup: last two unit-test failures resolved

Per Cal: BSL suites excluded in the NCC.5 gate test; RTR.3 bench tool and test retired. Agent-checked full unit run: 1457 tests OK. [Findings](../milestones/cleanup/unit-test-failures-20261227.md).

### 2026-12-27 — Cleanup: failing unit tests investigated

Full unit run is 6 failures and 2 errors (not 4 and 1); all eight are stale test expectations, same in GitHub Actions. Six fixed in a PR; two need an owner choice. [Findings](../milestones/cleanup/unit-test-failures-20261227.md).

### 2026-12-27 — Cleanup C7 bench check (owner-reported): clean

At main d51ec23f: `jes-idle --live` two CLEAR samples, `runtime-extensions` 17 of 17 in 0m 50s. No refusal occurred, so the straddle case is offline-tested only. See the [C7 record](../milestones/cleanup/c7-idle-echo-fix-20261227.md). Cleanup stays open.

### 2026-12-27 — Cleanup C7: idle-check echo fix prepared (owner approved the change)

`jes-idle` accepts the two `$DA` echo pairs when they straddle a clock tick (all timestamps within one second) and prints every captured line on any refusal. Likely cause of the test 194 refusals; original lines never captured. [C7 record](../milestones/cleanup/c7-idle-echo-fix-20261227.md). Offline only; bench rerun pending.

### 2026-12-27 — Cleanup K.1 follow-ups done; K.4 opened as a proposal (not closed)

Owner "Yes": library manual moved to `docs/product/Reference-for-the-BCPL-Standard-Library.md`, five unused probes deleted, test 069 to 075 READMEs noted, recipient script kept as a known gap ([K.1 record](../milestones/cleanup/k1-repo-and-documents-20261227.md)). [K.4 acceptance proposal](../milestones/cleanup/k4-acceptance-proposal-20261227.md) lists item results and nine qualifications; closure awaits the owner. Offline checks only since the last bench run.

### 2026-12-27 — Cleanup K.2 bench gate (owner-reported): 23 of 23 suites passed

At main a3b7d06d: production 12m 24s net (reference about 15m), suites 011 to 025 35m 48s net (about 36m); FETCH_HEAD removed; idle check clear. See the [K.2 record](../milestones/cleanup/k2-log-scanning-and-idle-20261227.md). Remaining: owner choices on K.1 findings F1 to F4, K.4 acceptance (not opened).

### 2026-12-27 — Cleanup K.2 prepared (offline only; bench gate pending the owner's Y)

[K.2 record](../milestones/cleanup/k2-log-scanning-and-idle-20261227.md): guarded printer cursor in the MR10 runners, suites 011 to 016 runners and dspal; `jes-idle` records unrecognized console lines; `tools/checks/run-cleanup-k2-regression` runs the full regression suite by suite with timings. Rehearsed offline end to end; nothing run on the bench.
### 2026-12-27 — Cleanup K.1 prepared (owner: "Agree, proceed")

K.1 in [its record](../milestones/cleanup/k1-repo-and-documents-20261227.md): ten empty guides deleted, links repointed and fixed, `tools/checks/check_docs.py` added, findings F1 to F6 listed for the owner. Offline checks only. K.2 in preparation (separate PR).

### 2026-12-27 — Cleanup K.3 run (owner-reported); 281 stale datasets deleted

Run of `tools/mvs/cleanup-datasets.py delete` at main cf3c724a: install-trials 210, tape-staging 44, tape-test 9, native-old 6, old-naming 12 (JOBs 4335 to 4346); verification audit managed 30 of 30, nothing lost, 23 release source sets protected, 0 unfamilied. Regression suites not run after the deletion. Next: the owner decides whether to start K.1 and K.2. See the [K.3 record](../milestones/cleanup/k3-stale-dataset-families-20261227.md).

### 2026-12-27 — Cleanup milestone opened (owner decision card); MVS dataset audit tool drafted

Cleanup opened with K.0 ([record](../milestones/cleanup/milestone-cleanup.md), PRs 171, 172). C5 widened by the owner to an audit of the whole MVS filesystem. `tools/mvs/audit-datasets.py` (collect on the bench, classify offline) is read-only and unrun; its parsers are checked only against synthetic text, not real IDCAMS or IEHLIST output.
