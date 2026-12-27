# Cleanup C7 — idle-check echo fix

**Status** — Prepared on branch `claude/cleanup-idle-echo-fix`; offline tests pass; bench confirmation pending the owner's run.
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

## Revision notes

- 2026-12-27 — Claude Code (Claude Sonnet 5.5): created.
