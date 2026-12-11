# CBR.8 round D — compiler error behavior, option F, READFLOAT

**Project** — BCPL for MVS 3.8 Reconstruction

**Milestone** — [Cambridge Compiler Bootstrap Restoration](milestone-cambridge-compiler-bootstrap-restoration.md)

**Status** — D15 and D16 APPROVED by the owner on 2026-12-11 (decision card). Runner `tools/checks/run-cbr8-round-d` written; not yet run. No MVS job is run until the owner runs the script below. The native compiler load module is not to be executed.

**Prepared by** — Claude Code (Claude Sonnet 5.5), 11 December 2026; owner direction recorded in the project thread

## Aim

Close the three acceptance gaps found in the [readiness assessment](cbr8-closure-readiness-20261211.md): verified interpreter-hosted compiler error behavior including first-phase F, the compiler-dependent ABORT tests, and READFLOAT in the compiler.

## What the source says about F and ABORT (agent-checked, offline)

- Option `F` is parsed in the master (`bcpl`, option loop) as `ABORT := STANDARDABORT`. Front-end options precede the first `/` in the PARM.
- The master defines its own `ABORT` (G!3), which prints `BCPL compiler abort, ...` with system or user completion codes and `Possibly missing membername for PDS input`, then stops. `STANDARDABORT` (G!112) is supplied only by the non-standard BLIB (COMPBLIB) of the native build.
- ICINT20 has no abort concept (no `ABORT` text in `icintv20.asm`), and G!112 in the interpreted image is a different library routine (registry: `MEMCPY`, MR10 interpreted library). Nothing in the interpreted run calls G!3.

Consequence (the finding behind D15): in the interpreted compiler, `F` can be verified as an accepted option with no diagnostic and no change in output. Its actual meaning, replacing the compiler's abort with the full post-mortem abort, can only appear in a native run of the compiler, which this march excludes. I therefore propose to read "verified interpreter-hosted error behavior including F" as the interpreted behavior, and to record native `F`/ABORT semantics as an obligation for the first march that runs the native compiler.

## Proposed tests (one job, reduced image, repository ICINT20)

Expected values marked * are predictions from the source; any other observation is reported before the oracle is fixed.

| ID | Source and PARM | Expectation |
| --- | --- | --- |
| E1 | Faulty source (undeclared name, unbalanced `$(`), `/LN/` | RC 8*, `COMPILATION FAILED`, error text with a line number, no CODE |
| E2 | Same source, `R1` option (ERRORMAX) | Stops after one error*; differs from E1 in count |
| E3 | `GET` of a missing header member | RC 8*, `not provided for GET`, `COMPILATION ABORTED` (job 3005 showed this text) |
| E4 | Unknown option letter, e.g. `K/LN/` | `Unknown compilation option K ignored`*, compile succeeds, CODE equals the no-option compile |
| E5 | Good source, `F/LN/` versus `/LN/` | Both RC 0; CODE identical (IEBCOMPR); no message |
| E6 | Faulty source with `F` | Same diagnostics as E1 (F changes only the abort routine) |
| E7 | Option `Q` | Fewer messages than E1*; RC unchanged |
| R1 | A source using the historical float-literal forms the `FLTOP` default replaces (what the stage-2 audit row 8 describes) | Compile with the default helper; record CODE shape; the historical `#`-operator body cannot be compiled by MR10, so only the restored compiler path is tested |

## Offline items (no job)

- G!3/G!112 ownership: from the round C map and the compiled sections, list which section defines `ABORT` (G!3) and which supplies `STANDARDABORT` (G!112). The map shows only section lengths and symbols, so this may remain a qualification; the check is made from the CODE of the master and COMPBLIB.
- MAPSTORE wide counts: no test; see D16.
- First-phase A (CODEA): reading the option code only. The master warns `the A option is only suitable for cross compilation`; assessment is that message plus a CODE comparison from E5 using `A`. Reported, not extended.

## Decisions requested

| ID | Decision | Recommendation |
| --- | --- | --- |
| D15 | Read the acceptance element "verified interpreter-hosted compiler error behavior including F" as the interpreted behavior in E1 to E7, with native F/ABORT semantics recorded as an obligation for the first native compiler run | Approve. The alternative cannot be tested without executing the native compiler, which CBR.8 excludes |
| D16 | MAPSTORE wide-count limit (CBR.7 qualification 1) | Leave the historical `MAPSTORE` unchanged and keep it as a permanent qualification; changing it alters historical output behavior |

## Stays out of scope

Executing the native compiler; installing or promoting objects; allocating globals or X-class instructions (none proposed); changing ICINT20; the P/CP code-site oracle.

## Runner and operator script

`tools/checks/run-cbr8-round-d` (offline tests `tools/checks/test_cbr8_round_d.py`; fixtures `cambridge-compiler/tests/cbr8/faulty.bcpl`, `missing-get.bcpl`, `float-literals.bcpl`). It submits two jobs through the repository tools (the MR10 build of the reduced image, then campaign `CBR8RDD`), writes no BOOT or CAMB dataset and installs nothing. Cases: DB0 baseline, DE1 to DE8 (E1 to E7 and the option A assessment), DR1 (R1), and two IEBCOMPR checks (`CK4`, `CK5`: unknown option K and option F against the baseline).

The PASS verdict covers only the strict checks (DB0, DE4, DE5, DR1 and the two compares at RC 0, plus a clean job). The faulty and warning cases are observed and compared with the predictions; a differing observation prints as a FINDING and is analysed before an oracle is fixed. R1 only shows that the default `FLTOP` path still compiles float literals. Restoring the historical READFLOAT expression sequence in the compiler source is not attempted here; it remains an open obligation.

Operator (submits jobs, writes only `workarea/`):

```sh
cd ~/Source/Repos/BCPL-for-MVS && git pull --ff-only origin main
tools/checks/run-cbr8-round-d 2>&1 | tee workarea/cbr8-round-d.log
echo "round D rc=$?"
```

## Revision notes

- 2026-12-11 — Claude Code (Claude Sonnet 5.5): D15 and D16 recorded as approved; runner and operator script added.

- 2026-12-11 — Claude Code (Claude Sonnet 5.5): created.
