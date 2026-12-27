# Cleanup milestone — opening proposal

**Prepared by** — Claude Code (Claude Sonnet 5.5), 2026-12-27; owner direction: request to open a cleanup milestone, 27 December 2026

**Status** — PROPOSAL. Not open until the owner confirms the rules below. Nothing in this record has run on MVS. Source read at `main` 27dc864.

## Purpose

Collect disjoint housekeeping items left over from the NCC and BSL milestones into one milestone with one set of rules. No new functionality, no change to accepted contracts, ABI, global numbers or X-class instructions.

## Item inventory (read from `main`, not from memory)

| ID | Item | Finding at 27dc864 | Needs bench |
| --- | --- | --- | --- |
| C1 | `FETCH_HEAD` in the repository root | Not tracked. No repo script creates it: the only references are the read-only probes in `run-ncc5-closing-gate` and `run-bsl4-closing-gate`. Git writes this file itself on every `git fetch` or `git pull`, in the git dir, never in the root. A root file dated 20 Dec points to a manual redirect or an agent-written command, not to project tooling. | Owner looks once (`ls -l FETCH_HEAD`); no job |
| C2 | Document sweep after Cambridge native and BSL | Not started. Scope below. | No |
| C3 | Diataxis discipline in documentation | DR.1 adopted it (`docs/product`, `docs/project`). Proposed: a checker that every manual in those directories carries one quadrant in its name (Tutorial, How-to, Explanation, Reference) and that `docs/README.md` links each. | No |
| C4 | Empty files in `docs/` | Ten zero-byte files: `Guide-to-BCPL-Programming-on-MVS.md`, `Guide-to-the-BCPL-Runtime-Core.md`, `Guide-to-BCPL-Libraries.md`, `Guide-to-Building-and-Installing-BCPL.md`, `Guide-to-the-Bootstrap-BCPL-Compiler.md`, `Guide-to-Project-Tools.md`, `Guide-to-the-Cambridge-BCPL-Compiler.md`, `Guide-to-BCPL-Optional-Extensions.md`, `Guide-to-the-BCPL-System-Architecture.md`, `Guide-to-the-MR10-kit-BCPL-Compiler.md`. Each is still referenced by 1 to 4 files (probably migration-era stubs). Referrers must be repaired or the stubs justified before deletion. `Guide-to-the-BCPL-Standard-Library.md` is the BSL manual and is not empty. | No |
| C5 | Stale PDSes in MVS | Cannot be seen from the repository. Needs a read-only listing from the bench, compared with `config/dspal.yaml`. Deletion only with the owner's own Y after the list is shown. | Yes, read-only listing; deletion separate |
| C6 | Log-file search scheme in dspal and regression testing | Guarded offset cursor (`tools/mvs/printer-window.py`) is used by `submit-jcl`, `job-summary`, `dump-report-for-job` and suites 005-009 and 017-025. Still whole-log rereads: `tools/mr10/compile-and-run-core.py` and `run-intcode` (`wait_for_job_report`), suites 011-016, and `dspal-core.py` `submit_and_wait` unless a cursor file is passed. Proposal: one shared helper, adopted by those callers, behavior-preserving. | Yes, one bench round (focused suites, then 011-016) |
| C7 | Test 194 issue | The job was never submitted. The pre-submit idle check (`tools/reconstruction/jes-idle`, return 2) saw `$HASP000 NO ACTIVE JOBS` beside unrecognized console lines and refused. It passed on rerun (53/53). Proposal: log every non-reply console line when the check is uncertain, then decide from evidence whether to recognize them; keep the check strict about a really busy system. Offline unit tests with the captured lines. | Yes, same round as C6 |

"Things like" in the request: this list may grow by owner addition. Candidates seen but not proposed: the 4 failures and 3 errors in the full offline unit run that predate NCC.4 (triage only).

## C2 document sweep scope

- Terms: MR10 kit, bootstrap, Cambridge compiler; native compiler status; BSL as a shipped option.
- Update living documents (README, `docs/`, packaging indexes, tests README). Milestone closure records are history: flag stale statements in a findings table, do not rewrite them.
- Stale statements already known: the BSL line in `packaging/milestones/README.md` still says "OPEN" and "no bench run authorized yet" before its closing sentence.
- Output: a findings table first (file, statement, proposed change), then the edits, in separate commits.

## Proposed rules (owner to confirm)

- K1 Milestone name "Cleanup"; marches K.0 (inventory and findings, offline), K.1 (repository and documentation: C1-C4), K.2 (tooling: C6, C7), K.3 (MVS datasets: C5), K.4 (acceptance).
- K2 Each march needs the owner's separate yes to open. This record opens only the milestone and K.0.
- K3 Behavior-preserving: no change to expected results, test IDs, suite ownership or oracles. Frozen digests unchanged.
- K4 Deletions (files or datasets) are listed first and need the owner's Y. Dataset deletion is manifest-driven (`tools/datasets/dspal rm`), never ad hoc.
- K5 One bench script per bench round; C6, C7 share one round, C5 listing runs in it read-only.
- K6 Regression gate: suites 011-025 and production at the end of K.2, same combination rules as BSL.4. No clean rebuild unless an owner-approved change touches the reconstruction path.
- K7 Permanent offline tests for the changed helpers; the document checker registered under `tools/checks/`.
- K8 Release milestone stays separate and not opened.

## Recommendation

Open the milestone and K.0 now. Do C1-C4 in one PR (no bench), C6+C7 in one PR and one bench round, C5 as a read-only listing in that round and a separate deletion decision.

## Revision notes

- 2026-12-27 — Claude Code (Claude Sonnet 5.5): created.
