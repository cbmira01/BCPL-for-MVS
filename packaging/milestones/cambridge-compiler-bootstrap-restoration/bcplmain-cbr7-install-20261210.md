# BCPLMAIN CBR.7 runtime install — plan and evidence

**Project** — BCPL for MVS 3.8 Reconstruction

**Status** — PREPARED; first bench attempt failed before any write (S913), second attempt pending.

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

- First install attempt, job 2534 (`BMAININ`, owner-reported): `BACKUP` abended S913 (security violation) and the other steps were bypassed, so `OBJ(BCPLMAIN)` was not written. Agent hypothesis, unverified: the job was submitted with a plain JOB card, so it ran without the authenticated user that `dspal submit` supplies. The tool now stores the job body in `CAMB_JCL` and submits it with `dspal submit`. The ICH408I message in the job report has not yet been read.

## Revision notes

- 2026-12-10 — Claude Code (Claude Sonnet 5.5): created.
- 2026-12-10 — Claude Code (Claude Sonnet 5.5): job 2534 S913 recorded; submission moved to `dspal submit`.
