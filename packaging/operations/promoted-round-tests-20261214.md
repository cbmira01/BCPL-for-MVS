# Promoted round tests (CBR.1 to CBR.8 checks in the permanent panel)

**Prepared by** — Claude Code (Claude Sonnet 5.5), 2026-12-14; owner direction: survey the outside-the-panel tests and promote those that would serve as future development checks (13 December 2026); the plan was confirmed as "all six in one PR, one command" (14 December 2026).

**Status** — Merged (PRs 101 and 102); all six suites passed on the bench, 93 cases (owner-reported, below).

## What changed

The Cambridge Compiler Bootstrap Restoration milestone added one permanent suite (`icint20g`). The round scripts under `tools/checks/` and their fixtures under `cambridge-compiler/tests/` stayed outside the panel. They are now promoted where they protect work the native-compiler milestone will touch. The retired paths (BOOTHOST, CAMBCOMP, CBR6COMP and ICINT19-hosted Cambridge paths) are not promoted. The resident path is `CAMB_INTCODE(RSTCOMP)` under ICINT20G.

| Suite | Cases | Built from | Retargeting |
| --- | ---: | --- | --- |
| `icint20g` (extended) | 9 (+2) | `cbr8/missing-get.bcpl`; five CBR.6 malformed literals (`tests/icint20g/malformed-literal-*.bcpl`) | none: same job, two more compile cases |
| `icint20-interp` | 42 | `run-icint20-panel` (CBR.1) | none: the panel is wrapped and its rows read |
| `native-float` | 5 | `run-cbr6-probe`, `run-cbr6-native` | compiler INTIN = installed RSTCOMP instead of a private CG370 candidate |
| `native-checking` | 12 | `run-cbr7-native`, `cbr7/counts.bcpl` | RSTCOMP; the installed BCPLMAIN (CBR.7 fix, job 2553) replaces the private BCPLMAIN step |
| `native-compiler-build` | 8 | `run-cbr8-round-c`, `run-cbr5-object` | RSTCOMP is staged instead of a privately built reduced compiler |
| `native-runtime-candidate` | 17 | `run-cbr4-*` | the CBR.4 scripts compile with ICINT20G and RSTCOMP by default (`CAMBRIDGE_HOST=icint19` replays the old path) |

Case verdicts reuse the original oracles: the host FP model `cbr6_hfp.py`, the source-derived counts of CBR.7, the IEWL map checks of CBR.8 and the object-deck checks of CBR.5. They are not derived from the implementation under test.

## Disposition of every round script

| Script | Disposition |
| --- | --- |
| `run-icint20-panel` | promoted (`icint20-interp`) |
| `run-cbr6-probe`, `run-cbr6-native` | promoted (`native-float`) |
| `run-cbr6-literals` | promoted in part: the five malformed literals are `ig-float-malformed`; the native literal run stays a historical round check |
| `run-cbr7-native` | promoted (`native-checking`) |
| `run-cbr7-round-b` | not promoted yet: counter wrap and malformed frame words use the private CBR.7 candidates; with BCPLMAIN installed they could join `native-checking` later |
| `run-cbr8-round-c`, `run-cbr5-object` | promoted (`native-compiler-build`) |
| `run-cbr8-round-b` | subsumed by round C (same sections and paths) |
| `run-cbr8-round-d` | subsumed by `icint20g` (`ig-errors`, `ig-option-*`, `ig-missing-get`) |
| `run-cbr4-integration`, `-date`, `-exec-parm`, `-aptovec`, `-abort-dispatch`, `-wrap`, `-debugint` | promoted (`native-runtime-candidate`); `-member`, `-skiprec`, `-fb80`, `-compblib` are inside the integration run |
| `run-cbr5-limits`, `run-cbr5-static` | not promoted yet: they build private candidates with their own INTIN handling; carried to the native-compiler milestone |
| `run-cbr2-panel`, `run-cbr3-fb80` | historical: private compilers and saved CBR.2 decks; behaviors are covered by bootstrap 108, 109 and 190 to 192 |
| `run-cbr8-round-a`, `run-cbr9-round-a` | historical: CBR6COMP, ICINT19 and BOOTHOST seed comparisons |
| `run-cbr9-round-c` | stays an operator gate script after a rebuild, not a suite |
| `run-icint20-bootstrap-panel`, `run-icint20-findparm`, `run-icint20-unrddd` | historical: ICINT19 versus ICINT20 comparisons |

Historical scripts stay in the tree as evidence of the rounds; they are not run by the coordinator.

## Not covered (carried forward)

The suites protect what has been demonstrated. They do not run the native compiler: native F/ABORT behavior, a run of the linked CBRCOMP and self-compilation have no case here because they are not established. Adding them is the native-compiler milestone's work, and `native-compiler-build` is the baseline they must keep green.

## Verification

Agent-checked (offline): manifests and case identities for all six suites; decks for the four compiler-hosted jobs build with the intended step lists and name only the installed image and `BOOT_OBJ`; judging logic against synthetic output; coordinator registration; unit tests `tools/checks/test_promoted_suites.py` and `test_icint20g_regression.py`; the CBR.4 `--check` modes and unit tests after the host change. No bench evidence yet. One command runs everything: `tools/checks/run-promoted-suites-bench`.

## Bench evidence (owner-reported, 14 December 2026)

First round at `c5d6b74e` through `tools/checks/run-promoted-suites-bench` (offline checks RC 0; `CAMB_LOAD(ICINT20G)` and `CAMB_INTCODE(RSTCOMP)` present): `icint20g` 9/9, `icint20-interp` 42/42, `native-float` 5/5, `native-checking` 12/12, `native-runtime-candidate` 17/17 PASS. `native-compiler-build` ran its jobs (CBR8RDC 8826, CBR5OBJ 8827) but the runner crashed while judging (a missing keyword argument), so it wrote no summary; PR 102 fixed that and added `--replay`. At `885e736e` the saved reports of those two jobs were judged again: 8 PASS / 0 FAIL. The `native-compiler-build` verdict therefore comes from the first round's jobs judged by the fixed runner, not from a fresh uninterrupted run. Evidence directories are under `workarea/promoted-bench-20261213-194910` and `workarea/promoted-suites/native-compiler-build/20261214T005956Z-1izjx__u` on the owner's checkout (untracked).

## Revision notes

- 2026-12-14 — Claude Code (Claude Sonnet 5.5): created.
- 2026-12-14 — Claude Code (Claude Sonnet 5.5): recorded the bench evidence and status.
