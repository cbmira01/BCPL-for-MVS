# Milestone Native Cambridge Compiler

**Status** — **CLOSED (qualified)** by owner direction on 24 December 2026 EST: see the [milestone closure](milestone-closure-20261225.md) (opened 17 December 2026 EST). [NCC.5 — Integration and acceptance](ncc5-closure-20261225.md) **CLOSED (qualified)** the same day. History: OPEN since 17 December 2026 EST. [NCC.0 closed](ncc0-closure-20261219.md) on 19 December with the [execution contract and acceptance matrix](ncc0-execution-contract-20261218.md) approved. [NCC.1 — First native run](ncc1-closure-20261220.md) closed by owner direction on 20 December 2026 EST. [NCC.2 — Equivalence with the restored compiler](ncc2-closure-20261223.md) **CLOSED (qualified)** by owner direction on 23 December 2026 EST. The [readiness review](ncc1-readiness-20261220.md) follows 68 owner-reported passing jobs. [JOB 599](ncc1-first-20261220.md) passed native /LN/ compilation and application execution. JOB 600 passed direct SYSGO execution. The owner accepted functional equivalence for NCCEMPTY. [Native interface cases](ncc1-interface-20261220.md) passed in JOB 601. [Native handler verification](ncc1-handlers-20261220.md) passed in JOB 602. [Workspace boundary checks](ncc1-workspace-20261220.md) passed in JOB 603. [NCC.3 — Carried checks and qualifications](ncc3-closure-20261223.md) **CLOSED (qualified)** by owner direction on 23 December 2026 EST. [NCC.4 — Self-compilation fixed point](ncc4-closure-20261224.md) **CLOSED (qualified)** by owner direction on 24 December 2026 EST (opened 23 December, [opening](ncc4-opening-20261223.md)). The approved contract governs the original proposal below.

**Prepared by** — Claude Code (Claude Sonnet 5.5), 2026-12-14; drafted at the owner's request on 14 December 2026. Owner approval: none yet.

[Approved source organization and dataset qualifiers](ncc0-source-ownership-20261217.md) govern the intended native layout.

[Shared Core Runtime decision](ncc0-core-runtime-20261217.md) settles runtime and library selection under D7. [General static section registration](ncc0-static-sections-20261217.md) is approved. The same record governs the approved nine-address compiler table, empty single-section table and D4 dated object comparison.

[Historical DD names and EXEC PARM syntax](ncc0-compiler-interface-20261218.md) are approved for the native compiler.

**Basis** — The CBR milestone closure and its [CBR.9 qualification ledger](../cambridge-compiler-bootstrap-restoration/cbr9-formal-qualified-closure-20261213.md) (D7, rows 1 to 4 and 10 carried), the [CBR.8 closure](../cambridge-compiler-bootstrap-restoration/cbr8-formal-qualified-closure-20261211.md), the [promoted round tests record](../../operations/promoted-round-tests-20261214.md) and the [release payload scope decision](../../distribution/release-payload-scope-decision-20261116.md).

## Objective

Run the native Cambridge Compiler (`CBRCOMP`, linked but never run) on System/370 under MVS 3.8J, show that it behaves as the restored compiler does, and carry it to a **self-compilation fixed point**, so that the compiler can be rebuilt by itself and routine builds no longer depend on the bootstrap compiler.

## The three compilers

| Compiler | Role | On tape |
| --- | --- | --- |
| **MR10 kit compiler** (ICINT19) | Preserved interpreter-hosted compiler, independently usable | Yes |
| **Bootstrap compiler** (RSTCOMP under ICINT20G) | Interpreter-hosted; used once to produce `CBRCOMP`; repository-only | **No, never** |
| **Cambridge compiler** (native `CBRCOMP`) | The historical compiler running natively, with its applications library (BSL) | Yes, with BSL |

Per the owner's tape rule of 13 December 2026, release tapes carry only the MR10 kit compiler and the Cambridge compiler with its applications-oriented library. This milestone does not authorize tape or release production, which stay separately authorized.

## Sequencing

**Regression Test Registry** — [RTR.4 closure](../regression-test-registry/rtr4-closure-20261216.md) confirms completion. The RTR.2 prerequisite is satisfied.

**Cambridge compiler first, then BSL** (owner direction, 14 December 2026). The [proposed BSL milestone](../bcpl-standard-library/milestone-bcpl-standard-library.md) follows this one. BSL design work (BSL.0) may run alongside only if the owner decides so; its D1 stays open.

## Scope

**Carried rows (CBR.9 ledger D7):**

| Ledger row | Item | Disposition here |
| --- | --- | --- |
| 1 | Native `F` / ABORT behavior; native module never run | Run `CBRCOMP`; specify and test native `F`/ABORT against the interpreted contract |
| 2 | G!3 / G!112 ownership not shown by the map | Establish ownership and record it in the Global Number Registry |
| 3 | `$LOAD$` omitted | Confirm the permanent omission is safe for the static compiler, with a test |
| 4 | Map-level comparison of native paths | Byte-level comparison of the two native construction paths |
| 10 | P/CP code-site oracle | Build the oracle and apply it to native output |

**Also in scope:**

- `COMPBLIB` versus production `BLIB`: decide whether the native compiler links `COMPBLIB`, `BLIB` or both, and what the distributed compiler carries.
- `DEBUGINT` and the **G!150** conflict with FORMTREE:150, and DEBUGINT's normative behavior (carried since the DR.5/DR.6 qualifications).
- The three **unpromoted checks**: `run-cbr5-limits`, `run-cbr5-static` and `run-cbr7-round-b`, promoted into permanent suites or retired with a recorded reason.
- **Self-compilation to a fixed point** (see below).
- **Scope decision for the unused historical sections `PM`, `$IOS$` and `EDITMAIN`.** The compiler build does not use them (CBR.8 stage 2 audit). Decide whether they are restored, carried as evidence only, or excluded (D6).

**Baseline kept green:** the permanent `native-compiler-build` suite (8 cases) and the other promoted suites (`icint20g`, `icint20-interp`, `native-float`, `native-checking`, `native-runtime-candidate`) must stay green at every gate; any change to them is a recorded decision, not a drift.

## Self-compilation criteria (see approved D4)

1. **Stage 1:** `CBRCOMP` (built by the bootstrap compiler) compiles the compiler's own sources into native objects.
2. Link stage 1 into `CBRCOMP1`, run it on the same sources to produce stage 2 objects and `CBRCOMP2`.
3. **Fixed point:** stage 1 and stage 2 objects are byte-identical (and `CBRCOMP1`/`CBRCOMP2` load modules equal, apart from documented link-edit variance), and both match the bootstrap-built objects where the oracle says they must.
4. The compiler then builds without the bootstrap compiler. The bootstrap seed stays in the repository for clean-room reconstruction and is never on tape.

The exact comparison levels and the permitted variance are decision D4.

## Dependencies

| Dependency | State |
| --- | --- |
| CBR milestone (restored compiler, `CBRCOMP` link, `ICINT20G`, `RSTCOMP`) | Closed (qualified) |
| Promoted suites incl. `native-compiler-build` | Green (14 December 2026) |
| Native runtime pieces: `BCPLMAIN` (CBR.7 fix installed), float helpers, checking and counting | Accepted in CBR |
| Effective ownership of G!3, G!112, G!150 and G!310 | D9 approved. Target verification outstanding |
| Bench access for MVS runs | Owner runs the bench; commands are drafts the owner runs |

## Exclusions

Release, tape or publication production; BSL or other libraries; historical-compatibility certification beyond what is demonstrated; new language features or optimization; changes to accepted CBR evidence; Decimal Arithmetic.

## Approved march order

| March | Scope | Exit gate |
| --- | --- | --- |
| **NCC.0 — Execution contract and plan** | Native run model and parameters, I/O and library selection (COMPBLIB/BLIB), G!3/G!112/G!150 ownership proposals, PM/$IOS$/EDITMAIN decision, oracle designs for byte comparison and P/CP, plan for the three unpromoted checks | Approved contract, registry proposals and test matrix; baseline recorded |
| **NCC.1 — First native run** | Run `CBRCOMP` on trivial programs; `$LOAD$` confirmation; native `F`/ABORT behavior | Native module runs on the bench; `F`/ABORT tested; failure evidence kept |
| **NCC.2 — Equivalence with the restored compiler** | Compile a corpus (regression sources, compiler sources) natively; byte-level comparison with bootstrap output; P/CP oracle | Differences explained or zero; oracle suite permanent |
| **NCC.3 — Carried checks and qualifications** | Promote or retire `run-cbr5-limits`, `run-cbr5-static`, `run-cbr7-round-b`; DEBUGINT and G!150 resolution; registry updates | Suites promoted and green; qualifications closed or re-recorded |
| **NCC.4 — Self-compilation fixed point** | Stage 1 and stage 2 per the criteria above | Fixed point demonstrated on the bench with job evidence |
| **NCC.5 — Integration and acceptance** | Rebuild stage without the bootstrap compiler for routine builds, documentation, clean rebuild, full regression, input to the later release and tape milestone | Owner acceptance; qualifications recorded; no release claimed |

The owner approved this order on 19 December 2026. Each opening requires separate approval.

## Acceptance and verification plan

- Independent expected results; never the sole expectation from the implementation under test. Keep offline, assembly, link, run and installed-object verification distinct.
- Every run records source revision, profile, job identity, step return codes, assembler severity, linkage evidence, expected and actual output, with failure evidence preserved.
- New permanent suites follow the existing test coordinator, with no `--profile` rules changed. Accepted expensive panels are not rerun without cause.
- Candidates stay in job-private or candidate namespaces. Installation or promotion of a native compiler load module is a separate owner approval.
- Nothing claims release certification or historical compatibility beyond the demonstrated scope.

## Original decisions for the owner (see consolidated contract for current status)

| ID | Decision | Recommendation |
| --- | --- | --- |
| D1 | **Name and prefix:** "Native Cambridge Compiler", marches `NCC.n`, directory `packaging/milestones/native-cambridge-compiler/`. | Accept, or give names. |
| D2 | **Sequencing:** Cambridge first then BSL; allow BSL.0 design in parallel? | Cambridge first; BSL.0 waits unless you say otherwise. |
| D3 | **Scope:** accept the carried rows, the three unpromoted checks, DEBUGINT/G!150 and COMPBLIB/BLIB as in scope. | Accept. |
| D4 | **Fixed-point definition:** byte-identical stage 1 and stage 2 objects, and what link-edit variance is tolerated; whether the bootstrap-built objects must also match. | As in the criteria above, with variance listed in NCC.0. |
| D5 | **Bootstrap dependence:** after the fixed point, do routine builds use the native compiler, with the bootstrap seed kept only for clean-room reconstruction? | Yes. |
| D6 | **`PM`, `$IOS$`, `EDITMAIN`:** restore, keep as evidence only, or exclude. | Keep as evidence only; revisit if a feature needs them. |
| D7 | **`COMPBLIB` vs `BLIB`:** which library the native compiler links and what the distribution carries. | Decide in NCC.0 from the build and link evidence. |
| D8 | **Unpromoted checks:** promote all three, or retire any with a recorded reason. | Promote what still applies; decide per check in NCC.3. |
| D9 | **Registry:** G!3, G!112 and G!150 handled here, with any allocation needing your approval. | Handle here; no allocation without approval. |

## Revision notes

- 2026-12-14 — Claude Code (Claude Sonnet 5.5): initial proposal.
- 2026-12-14 — Claude Code (Claude Sonnet 5.5): sequencing note for the proposed Regression Test Registry milestone.
- 2026-12-14 — Claude Code (Claude Sonnet 5.5): sequencing note updated: NCC.0 waits for RTR.2.
- 2026-12-17 — ChatGPT Codex (GPT-6) recorded NCC and NCC.0 opening for planning only.
- 2026-12-17 — ChatGPT Codex (GPT-6) linked the owner-approved organization.
- 2026-12-17 — ChatGPT Codex (GPT-6) recorded shared runtime approval and linked the startup review.
- 2026-12-17 — ChatGPT Codex (GPT-6) recorded approval of general static section registration.
- 2026-12-17 — ChatGPT Codex (GPT-6) recorded approval of table design and D4 object comparison.
- 2026-12-18 — ChatGPT Codex (GPT-6) linked the approved historical compiler interface.
- 2026-12-18 — ChatGPT Codex (GPT-6) recorded D6, D8 and D9 and linked the consolidated NCC.0 review.
- 2026-12-19 — ChatGPT Codex (GPT-6) recorded NCC.0 acceptance and closure.

- 2026-12-19 — ChatGPT (GPT-6.2) prepared the NCC.1 opening and prerequisite review; no target activity.

- 2026-12-20 — ChatGPT Codex (GPT-6) linked NCC.1 readiness and diagnostic follow-up.

- 2026-12-20 — ChatGPT Codex (GPT-6) linked first native execution evidence.

- 2026-12-20 — ChatGPT Codex (GPT-6) recorded direct execution and interface preparation.

- 2026-12-20 — ChatGPT Codex (GPT-6) recorded JOB 601 and NC1HAND preparation.

- 2026-12-20 — ChatGPT Codex (GPT-6) recorded JOB 602 and prepared NC1WORK.


- 2026-12-20 — ChatGPT Codex (GPT-6) recorded owner closure of NCC.1.
- 2026-12-20 — ChatGPT Codex (GPT-6) recorded owner opening of NCC.2.
- 2026-12-23 — ChatGPT Codex (GPT-6) recorded suite 017 acceptance and NCC.2 closure.
- 2026-12-23 — ChatGPT Codex (GPT-6) recorded NCC.3 opening and approved scope.
- 2026-12-23 — ChatGPT Codex (GPT-6) recorded qualified closure of NCC.3.
- 2026-12-23 — Claude Code (Claude Sonnet 5.5) recorded the NCC.4 opening.
- 2026-12-24 — Claude Code (Claude Sonnet 5.5) recorded qualified closure of NCC.4.
- 2026-12-25 — Claude Code (Claude Sonnet 5.5) recorded qualified closure of NCC.5 and of the milestone.
