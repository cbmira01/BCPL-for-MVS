# Cleanup K.4 — acceptance proposal

**Status** — K.4 opened 2026-12-27 on the owner's "Yes"; **this is a proposal. The milestone is not closed.** Closure needs the owner's separate approval.
**Prepared by** — Claude Code (Claude Sonnet 5.5), 2026-12-27; owner direction recorded in the [milestone record](milestone-cleanup.md).

## Item results

| Item | Result | Evidence |
| --- | --- | --- |
| C1 stray `FETCH_HEAD` | Done: shown and removed on the owner's Y. | K.2 bench run (owner-reported). |
| C2 document sweep | Done as a findings table; plain corrections made (ten empty guides, eight broken links, test README notes, library manual moved). Archive and milestone records not rewritten: 82 broken links left as history. | [K.1 record](k1-repo-and-documents-20261227.md). |
| C3 Diataxis | Done: `tools/checks/check_docs.py` enforces naming and index coverage for `docs/product` and `docs/project`; the library manual now follows it. | Offline tests (agent-checked). |
| C4 empty docs | Done: ten placeholders deleted, live references repointed. | K.1 record. |
| C5 stale MVS datasets | Done: audit tool, 281 datasets deleted, managed 30 of 30, no leftovers; 23 release source sets deliberately kept. | [K.3 record](k3-stale-dataset-families-20261227.md) (owner-reported run). |
| C6 log-file search scheme | Done in the MR10 runners, suite 011 to 016 runners and dspal: guarded printer cursor. Production list about 17 percent faster; suites 011 to 025 unchanged. | [K.2 record](k2-log-scanning-and-idle-20261227.md) (owner-reported run). |
| C7 test 194 | **Likely cause fixed; original lines never captured.** The idle check refused an idle system when the two `$DA` echo pairs straddled a clock tick in some orders (it required the second Hercules line to match the first exactly). `jes-idle` now accepts both echoes when all their timestamps lie within one second and no echo precedes its cause; any other line, another console, a wider spread or an active job still blocks. On any refusal it prints every captured console line, including in the plain `--live` call. The cause is inferred from the code and the four extra lines recorded on 2026-12-10 and in the BSL.4 gate; the real lines were never saved. | [C7 fix record](c7-idle-echo-fix-20261227.md); offline tests (agent-checked); owner's bench check at main d51ec23f: two CLEAR samples and `runtime-extensions` 17 of 17 (the straddle case did not occur live). |

Regression after the changes: 23 of 23 suites passed (production with device cases, 011 to 025; the only skip is bootstrap 083), owner-reported at main a3b7d06d. The K.1 follow-up (library manual move, probe deletions) is covered by offline checks only; no further bench run was made after it.

## Qualifications proposed for a CLOSED (qualified) status

1. C7: likely cause fixed, original lines never captured; the diagnosis is inferred, not proven, and the fix has had only offline tests and one clean bench check (no refusal occurred), recorded in the C7 record.
2. The time gain is indicative only: one run each, rounded references, estimated start-up.
3. The K.1 follow-up changes are offline-checked; the last bench regression predates them. They touch documentation, one doc path in `check_bsl_consistency.py`, and unused tools.
4. `run-dev-probes` and `dev_probe_extras.py` still read job summaries without a cursor.
5. Known gap F4: `scripts/ta3-rc4-recipient` is linked by an evidence record but absent.
6. The 82 broken links inside archive and milestone records are history and unfixed.
7. Unit-test failures on `main` (were 6 failures and 2 errors in 1459 tests; the DR.5 offline-verification workflow had been red since at least 25 December). All eight were stale test expectations, not tool defects. Six were fixed in PR 186; the owner chose on 12-27 to leave the BSL suites out of the NCC.5 closing-gate test and to retire the RTR.3 bench tool and its test. The full local run is now 1457 tests, OK. The GitHub result on the follow-up PR is to be confirmed. See the [unit-test findings](unit-test-failures-20261227.md). (Earlier text here said 4 and 1: a subset miscount.)
8. Optional: no disk backup of `/tk5/dasd` was confirmed before the K.3 deletions.
9. The fresh-container idea was discussed and not done: no build from an untouched TK5 is recorded (a release-milestone matter).

## Downstream obligations

The release milestone stays separate and unopened (rule K8).

## Outcome

Accepted by the owner on 2026-12-27 as CLOSED (qualified); see the [closure record](cleanup-closure-20261227.md).

## Revision notes

- 2026-12-27 — Claude Code (Claude Sonnet 5.5): recorded the outcome.
- 2026-12-27 — Claude Code (Claude Sonnet 5.5): added the C7 bench check.
- 2026-12-27 — Claude Code (Claude Sonnet 5.5): reworded C7 after the idle-echo fix.
- 2026-12-27 — Claude Code (Claude Sonnet 5.5): created.
