# Cleanup C7 — idle-check echo fix

**Status** — Merged (PR 184); owner's bench check passed, with no refusal to exercise the new rule.
**Prepared by** — Claude Code (Claude Sonnet 5.5), 2026-12-27; owner direction: "OK, make the change you propose" (27 December 2026).

## Finding

Test 194's refusals (2026-12-10 in `bcplmain-cbr7-install-20261210.md`, and the BSL.4 closing gate) were not BCPL failures: `tools/reconstruction/jes-idle` refused an idle MVS before the job was submitted. Reading the code (not a capture): `recognized_tk5_echoes` required the second Hercules `HHC00013I` line to equal the first exactly, and the first typed echo to carry the first line's second. With echo seconds listed as Hercules-1, typed-1, Hercules-2, typed-2, the sequences 36,36,36,36 and 36,36,36,37 were accepted and 36,36,37,37 and 36,37,36,37 were refused with "4 non-reply line(s)". Both recorded refusals show exactly four extra lines, which fits. The K.2 logging would have printed nothing for this case, because each echo line is recognized on its own (a correction to the K.2 record's expectation).

The real console lines were never saved, so the cause is inferred.

## Change

- Two echo pairs are accepted when the console and command are the same in both, all four timestamps lie within one second (midnight included), no typed echo precedes its Hercules line, and the second command does not precede the first. A lone pair keeps the original same-second rule.
- Any other line, another console, a wider spread, three or more pairs, or an active job still blocks.
- On any refusal `jes-idle` prints every captured console line (plain `--live` too), not only with `--diagnose`.
- `test_reconstruction_jes_idle.py`: one case of `test_tk5_one_second_rollover_is_strictly_bounded` (first typed echo one second after its Hercules line, two pairs) moved from refused to accepted by this owner-approved relaxation; all other refusals unchanged.

## Evidence

Agent-checked offline: `test_reconstruction_jes_idle.py` and `test_k2_log_cursor.py` (70 tests with the cleanup flow tests) pass. Not run on MVS.

## Bench check (owner-reported, 27 December 2026)

At main d51ec23f the owner ran `tools/reconstruction/jes-idle --live` and then `run-project-regressions --run --suite runtime-extensions --profile production --progress`. The idle check returned two CLEAR samples (17:41:47 and 17:41:49, each a plain `$HASP000 NO ACTIVE JOBS` reply), rc 0. The suite passed 17 of 17 in 0m 50s, including the registrar cases 194 to 197 (the cases that follow the idle check). Evidence on the bench: `workarea/project-regressions/20261227T174157Z-52371-huuo_ahw`.

What this does and does not show: the new code ran and still accepts a clean idle system. No refusal occurred, so the one-second straddle case was not seen live; it is covered only by the offline tests. The original cause stays inferred, since the lines of the two earlier refusals were never captured.

## Revision notes

- 2026-12-27 — Claude Code (Claude Sonnet 5.5): recorded the owner-reported bench check.

- 2026-12-27 — Claude Code (Claude Sonnet 5.5): created.
