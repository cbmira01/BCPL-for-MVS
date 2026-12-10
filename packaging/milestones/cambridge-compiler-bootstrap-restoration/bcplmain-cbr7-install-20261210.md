# BCPLMAIN CBR.7 runtime install — plan and evidence

**Project** — BCPL for MVS 3.8 Reconstruction

**Status** — INSTALLED and regression-verified at the stated scope (job 2553, 10 December 2026). Evidence below is owner-reported.

**Prepared by** — Claude Code (Claude Sonnet 5.5), 2026-12-10; owner direction: "Let's get BCPLMAIN installed before we open a new march" (10 December 2026), with the install of the production object approved and the dry run to be shown before any write

## Scope

Replace `HERC02.BCPL.BOOT.OBJ(BCPLMAIN)` with an object assembled from `bootstrap-toolchain/asm/bcplmain.asm` as merged by PR 28 (SHA-256 `b56888c1…8b`; byte-identical to the candidate of jobs 2521 and 2525). The change adds `CNTIMPL` and `STKCIMP` and makes `STKIMPL` overflow-safe. No other `BOOT_OBJ` member is written. CBR.8 is not opened by this install.

## Procedure (`tools/checks/install-bcplmain-runtime`)

1. **Preflight (default, read-only).** Host checks (source hash, `check-asm-source`, `check-bcplmain-canonical`, `check-native-runtime`, `check-native-production-build`), then dataset inventory: all eight `BOOT_OBJ` members present, the backup member absent, `BOOT_ASM(BCPLMAIN)` present. Writes only the two generated jobs under `workarea/bcplmain-install/`.
2. **`--install`.** Syncs `BOOT_ASM(BCPLMAIN)` from Git (text member, so a later `BLDBMAIN` cannot reinstall the old stubs) and reads it back. Then job `BMAININ`: `BACKUP` copies the incumbent object to `BOOT_DEVOBJ(BMAINPRE)`; `ASMMAIN` assembles from the resident source; `PUTMAIN` replaces `OBJ(BCPLMAIN)` only if both earlier steps returned 0; `COMPARE` (IEBCOMPR) checks the installed member against the assembled deck. The tool refuses to run if the backup member already exists.
3. **`--rollback`.** Job `BMAINRB` copies `BMAINPRE` back over `OBJ(BCPLMAIN)` and compares.
4. **Regression.** Full production-profile campaign (`run-project-regressions`, profile `production`) over the bootstrap, runtime-extensions, bcpltime, bcplqsam, coroutines and coroutine-contract suites. Device cases 175 and 176 stay BLOCKED unless the owner adds `--allow-device`. Case 083 is the expected SKIP.

Both generated jobs are checked offline for 71-column limits. The JCL has not been executed; the install job's first run is its test.

## Recovery

Exact restoration is by `--rollback`, which depends on `BMAINPRE`. Do not remove `BMAINPRE` until the regression is accepted.

## Stale manifest checks repaired in the same change

`check-bcplmain-canonical` and `check-native-jcl-manifest` (hence `check-native-production-build`) expected the manifest from before the coroutine work. They now expect `BCPLCO` in `BOOT_ASM` and `BLDCORCO` and `BLDCORLB` in `BOOT_JCL`, as `config/dspal.yaml` already carries.

## Owner-reported evidence

All results below were pasted by the owner from the WSL bench on 10 December 2026 (`main` at `a12da01`); the agent did not run anything on MVS.

### Attempts

| Job | Result |
| --- | --- |
| 2534 | First attempt, plain JOB card: `BACKUP` abended S913; later steps bypassed; no member written. |
| 2542 | Same tool revision rerun by mistake (stale local `main`): `BACKUP` abended `IEC150I 913-38` on SYSUT2 `HERC02.BCPL.BOOT.DEVOBJ`; no member written. `BOOT_DEVOBJ` was empty afterwards. |
| 2553 | Fixed tool (job body stored in `CAMB_JCL`, read back identical, submitted with `dspal submit`): `BACKUP`, `ASMMAIN`, `PUTMAIN`, `COMPARE` all RC 0000; assembler 0 statements flagged, highest severity 0. |

The S913 cause was not read from an ICH408I message. The failing SYSUT2 was the `BOOT_DEVOBJ` write and the job passed once submitted through the authenticated `dspal submit` path, which is consistent with, but does not prove, the missing-credentials hypothesis.

### Install checks

- Source `bootstrap-toolchain/asm/bcplmain.asm` SHA-256 `b56888c182a4c982f8a2b12eeac8212ac44c531e3d1b6c1bdf25bc65e84e036b`; `BOOT_ASM(BCPLMAIN)` read back identical to Git.
- The assembly listing carries `CNTIMPL`, `STKCIMP` and `STKIMPL`.
- IEBCOMPR of the installed `BOOT_OBJ(BCPLMAIN)` against the assembled deck: RC 0000 (so the member equals what was assembled; it does not independently prove behavior).
- Other `BOOT_OBJ` members still listed. Backup of the previous object: `BOOT_DEVOBJ(BMAINPRE)`; rollback is `tools/checks/install-bcplmain-runtime --rollback` (not run).

### Regression (profile `production`)

| Suite | Result |
| --- | --- |
| bootstrap (150) | PASS 149, FAIL 0, SKIP 1 (083, expected), BLOCKED 0 |
| runtime-extensions (17) | First run: case 194 FAIL, runner RC 1. Its `idle.log` shows the JES2 idle check refusing the state (`$HASP000 NO ACTIVE JOBS` with unrecognized console lines): the case did not execute. Rerun of 194 alone: PASS. Rerun of the whole suite: PASS 17, FAIL 0 |
| bcpltime (4) | PASS 4 |
| bcplqsam (17) | PASS 15, BLOCKED 2 (175 and 176: device cases, `--allow-device` not given) |
| coroutines (13) | PASS 13 |
| coroutine-contract (2) | PASS 2 |

This is not one uninterrupted campaign: the first run stopped after the 194 flake, and the remaining suites and the runtime-extensions suite were run afterwards, in separate commands, against the same installed object. Cases 175 and 176 were not run against the new runtime.

## Not demonstrated

- Cases 175 and 176 (printer and punch device cases).
- Combined (`/CK`, `/CP`) output against the installed runtime beyond what the regression suites exercise; CBR.7 qualification 5 is therefore satisfied for the installation of the object, not extended to new coverage.
- The full CBR.9 campaign.

CBR.8 is not opened by this record.

## Revision notes

- 2026-12-10 — Claude Code (Claude Sonnet 5.5): created.
- 2026-12-10 — Claude Code (Claude Sonnet 5.5): job 2534 S913 recorded; submission moved to `dspal submit`.
- 2026-12-10 — Claude Code (Claude Sonnet 5.5): install and regression evidence recorded.
