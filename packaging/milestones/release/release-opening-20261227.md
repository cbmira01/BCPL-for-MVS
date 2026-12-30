# Release milestone — opening record and march REL.0

**Prepared by** — Claude Code (Claude Sonnet 5.5), 2026-12-27; owner direction recorded below

**Status** — **CLOSED (qualified), 30 December 2026** (owner: "Close REL5 and the milestone"; see the [REL.5 record](rel5-result-and-closure-proposal-20261230.md)). Opened 27 December 2026 EST. REL.0 gate passed on the bench (owner-reported); see the [result](rel0-result-and-closure-proposal-20261228.md). REL.0 CLOSED (qualified) 28 December 2026; REL.1 is open ([record](rel1-opening-and-payload-decisions-20261228.md)).

## Owner direction

- 2026-12-27 23:04Z: "Open a release milestone. Let's just do a clean rebuild first."
- 2026-12-27 23:47Z, after declining the second-container plan of the [opening proposal](release-opening-proposal-20261227.md) (PR 189, now superseded in its approach): "Proceed with rebuild with existing MVS instance."

I read these together as opening the milestone with REL.0 as its first march, run on the current `mvs38j` system. Nothing in this record opens a later march, installs, promotes, makes a tape or publishes.

## REL.0 — clean rebuild of the existing MVS instance

Run `tools/reconstruction/rebuild-from-source --unattended --batch-populate` from a clean `main` checkout through the gate script `tools/checks/run-rel0-rebuild-gate`, then the full regression with the device cases. This is the same procedure that passed at the BSL.4 gate (main 8e318f36) and in K.2, now recorded as the first step of the release.

### What the rebuild deletes (read before saying Y)

| Where | Deleted | Not touched |
| --- | --- | --- |
| Host `workarea/` | Everything except `.gitignore`: build output, regression reports, any evidence not committed. The gate prints the listing first. | `mvs-state/` (gate logs are written there), the Git tree. |
| MVS | Every managed dataset in `config/dspal.yaml` (30, `HERC02.BCPL.*`: MR10KIT, CAMBRIDG, BOOT, EXT and DIST families), then recreated and repopulated from Git. This includes `CAMB_LOAD(CBRCOMP)`, the installed native compiler, which Step 10 restores from the digest-checked seed image in Git. | TK5 system datasets, other `HERC02` datasets including the protected `TA2R3S.*` and `TA3R4S.*` release sets, tapes, the container itself. |

Anything installed outside the managed datasets is not rebuilt. The BCPL Standard Library is not installed; the regression tests it from job-private datasets.

### Rules (revised from the proposal's R1 to R7)

| ID | Rule |
| --- | --- |
| R1 | The existing container is neither removed nor recreated. No second container, no rename. |
| R2 | Build from a clean checkout of `main` at origin; the gate stops on wrong branch, modified tracked files, or a revision behind origin. |
| R3 | No installation beyond what the rebuild guide restores, no promotion, no tape, no publication. Each needs its own approval. |
| R4 | One script, no shell fail-fast, an upper-case Y for the rebuild and another for the regression; a failed rebuild skips the regression. |
| R5 | Evidence recorded: revision, rebuild return code and time, regression counts, with owner-reported output kept apart from agent checks. Nothing in `workarea/` is protected (Cal's earlier rule: no bulk backup, hash and accept loss). |
| R6 | A failure stops the march. A fix goes through a PR and the rebuild restarts from Step 0. A rerun is reported as a rerun, not as one uninterrupted pass. |

### Qualification recorded at opening

The rebuild runs on a long-lived TK5 that has had every earlier job run on it. A build from an untouched TK5 is still not on record, and the unpinned TK5 download in the image build is unverified. This milestone does not claim either until a later march proves it.

### Acceptance (proposed, for the owner to confirm at closure)

- Rebuild ends `REBUILD COMMANDS COMPLETED`; ten-member `BOOT_OBJ`, `CAMB_LOAD` with `ICINT20G` and `CBRCOMP`, eight `CAMB_OBJ` members, five `CAMB_JCL` procedures, three `EXT_OBJ` members.
- Production list and promoted/NCC/BSL suites pass with the device cases; only the expected 083 skip.
- Guide corrections where the run shows the guide wrong.

### Agent-side checks (offline)

`test_rel0_gate.py` (syntax, no fail-fast, selections identical to the accepted BSL.4 gate and covering every registered suite, the rebuild behind its own Y); the full offline unit run (1460 OK, 4m25s); an end-to-end rehearsal of the script in a throwaway clone with stubbed MVS tools: all-Y path, failed rebuild (regression skipped), declined Y, `--regression-only`, wrong branch. The rehearsal does not exercise the real tools.

## Later marches (not opened)

Release payload and manifest, site-independent JCL and `HERC02` names, the recipient-script gap, the NCC loose ends, rights and publication, and the untouched-TK5 proof. Cal's tape rule applies: only the MR10 kit compiler and the native Cambridge compiler with its library go on release tapes, never the bootstrap compiler.

## Revision notes

- 2026-12-27 — Claude Code (Claude Sonnet 5.5): opening record written after the owner's change of plan.
- 2026-12-28 — Claude Code (Claude Sonnet 5.5): status line points to the REL.0 result.
