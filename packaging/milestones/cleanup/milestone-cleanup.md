# Cleanup milestone

**Prepared by** — Claude Code (Claude Sonnet 5.5), 2026-12-27; owner direction/approval recorded below

**Status** — CLOSED (qualified), 27 December 2026 EST. See the [closure record](cleanup-closure-20261227.md).

## Owner decision

On 27 December 2026 the owner confirmed by decision card ("Y, open as recommended") the opening of this milestone and march K.0 with rules K1 to K8 and items C1 to C7 exactly as proposed in the [opening proposal](cleanup-opening-proposal-20261227.md) (PR 171). The owner also widened C5: the MVS dataset audit covers the whole MVS filesystem (all online volumes, catalog and VTOCs), to separate stale research datasets from the TK5 distribution and from project-managed datasets. The audit is read-only; deletions follow later as a listed proposal with the owner's Y (K4).

## K.3 opened (27 December 2026 EST)

The owner decided to delete the stale `HERC02.BCPL.*` leftovers in place ("Let's delete the leftovers") rather than recreate the MVS container. K.3 is open under the [family proposal](k3-stale-dataset-families-20261227.md). Each family is deleted only after its own upper-case Y in `tools/mvs/cleanup-datasets.py delete`; the old pre-M3 names, which the configuration says were kept on purpose, are a separate family with their own Y. **Exception to K4:** `dspal rm` removes one PDS member and `purgebcpl` only managed datasets, so whole-dataset removal of unmanaged names uses this tool, with the Y per family and the listing kept. Nothing is deleted until the owner runs the tool.

## K.3 result (27 December 2026 EST, owner-reported)

The owner ran the tool and answered Y for all five families: 281 datasets deleted (JOBs 4335 to 4346), then a verification audit showed managed 30 of 30, nothing lost, no leftovers and 23 protected release sets. Details and follow-ups in the [K.3 record](k3-stale-dataset-families-20261227.md). K.3 is not formally closed; that is part of the milestone's final acceptance. K.1, K.2 and K.4 are not open.

## K.1 and K.2 started (27 December 2026 EST)

The owner answered "Agree, proceed" to starting K.1 and K.2. K.1 is prepared in the [K.1 record](k1-repo-and-documents-20261227.md) (merged, PR 180); K.2 is prepared in the [K.2 record](k2-log-scanning-and-idle-20261227.md) (not yet run on the bench). K.4 is not open.

## K.2 bench result (27 December 2026 EST, owner-reported)

The K.2 gate passed 23 of 23 suites with the device cases (only the expected bootstrap 083 skip), and removed the stray `FETCH_HEAD`. Production list 12m 24s net against about 15m; suites 011 to 025 35m 48s against about 36m, so the log-cursor gain shows only in production ([K.2 record](k2-log-scanning-and-idle-20261227.md)). The run also confirms the K.3 deletions broke nothing. Open before acceptance: owner decisions on K.1 findings F1 to F4; C7 (test 194) is instrumented but unproven, since the idle check was clear; K.4 is not open.

## K.1 follow-ups and K.4 (27 December 2026 EST)

The owner answered "Yes" to the follow-ups (library manual moved to Diataxis form, four old probes deleted, test READMEs noted, the missing recipient script kept as a known gap) and to opening K.4. K.4 is open as an [acceptance proposal](k4-acceptance-proposal-20261227.md); **the milestone is not closed** and its closure needs the owner's separate approval.

## Closure (27 December 2026 EST)

The owner closed the milestone as CLOSED (qualified) with the nine qualifications of the [K.4 proposal](k4-acceptance-proposal-20261227.md); see the [closure record](cleanup-closure-20261227.md).

## Revision notes

- 2026-12-27 — Claude Code (Claude Sonnet 5.5): recorded the closure.
- 2026-12-27 — Claude Code (Claude Sonnet 5.5): recorded the K.1 follow-ups and the K.4 opening.
- 2026-12-27 — Claude Code (Claude Sonnet 5.5): recorded the K.2 bench result.
- 2026-12-27 — Claude Code (Claude Sonnet 5.5): recorded the K.1 and K.2 start.
- 2026-12-27 — Claude Code (Claude Sonnet 5.5): recorded the K.3 result.
- 2026-12-27 — Claude Code (Claude Sonnet 5.5): created; recorded the K.3 go-ahead and the K4 exception.
