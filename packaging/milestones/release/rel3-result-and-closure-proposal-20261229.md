# REL.3 — bench result and closure proposal (qualified)

**Prepared by** — Claude Code (Claude Sonnet 5.5), 2026-12-29; the results are owner-reported output, the closure, the cleanup and everything after it are proposals for the owner

**Status** — The `0.2.0-rc1` candidate on **BC0007 PASSED in one uninterrupted run on the bench**, owner-reported 29/30 December 2026 (`main` 3ef3e2f0). REL.3 **CLOSED (qualified)** by the owner on 29 December 2026 23:12Z ("Yes to close REL3, record the candidate in the registry, and delete trial leftovers"); the eight qualifications below stand. The owner also approved recording the candidate in the registry lifecycle and deleting the trial leftovers listed below; each runs from its own script behind the owner's Y (see the revision notes for what has run). REL.4 and REL.5 are **not opened**; publication is not authorized.

## Results (owner-reported, from the pasted script output)

| Step | Revision | Jobs | Result |
| --- | --- | --- | --- |
| Preflight | `main` 3ef3e2f0 | | `PREFLIGHT PASS`: 63 absent targets, 12022 free tracks (need 5656), 203 prepared members |
| Tape | same | 5858 | `TAPE PASS`, volume BC0007, AWS SHA-256 `0bc69bf2db4dfb20de10fd82e6867ac3b644016f00a51b134f1926700810a2db` |
| MR10 | same | install 5862; cases 5874, 5876, 5878 | 11 PDSes / 94 members; MRLANGDM 11, MRBCDEMO 17, MRREGRES 12 cases pass |
| NATIVE | same | install 5881 | 20 PDSes / 139 members |
| COMBINED | same | install 5894; cases 5906, 5908, 5910 | 29 PDSes / 218 members; the same 40 cases pass again |
| Candidate | same | | `RELEASE CANDIDATE VERIFIED (QUALIFIED)`: `BCPL-0.2.0-rc1-BC0007.zip`, SHA-256 `4dc4857c7027cfe9aa18ed97e07ea5e61fa707c15c6e67c600ee21aacfb47254`, "Publication requires separate approval"; evidence `workarea/create-release/20261229T230253Z-29357` |
| Recipient proof | same | 5911 to 5919 | Installed job bodies placeholder-free and closed inside `R0007NT` and `R0007CB`; NCCRT (18 steps, `LIBCHK` RC 4 expected), NCCAPP (37 steps) and the Standard Library sample (`LNK` and `RUN` RC 0, `EX1EXP` printed exactly once) pass in both installs; NCCREB (41 steps) passes in the native-only install; `Failed: none`; evidence `workarea/rel3-recipient-proof/20261229T230540Z` |

The earlier steps of REL.3 are in [the REL.3 record](rel3-opening-and-path-20261228.md): round 1 (27 prepared PDSes), the integration identity `0.2.0-tooltest1` on BC0006 (consumed; completed as a two-part continuation, not a pass), the proof fixes, and the repair of `BT0029` (all six Standard Library object decks rebuilt and proved by content, the sample run against them). The evidence folders are in the owner's `workarea/` and not in Git. Evidence the agent checked itself (offline tests and rehearsals) is in the REL.3 record and the pull requests; this table is what the owner reported from the target system.

## What the result shows, and what it does not

- The generalized driver runs the whole 30-dataset path once, uninterrupted: a labeled tape is written and verified, three profiles restore from that tape alone, the MR10 suites pass in two profiles, and the native compiler jobs and the Standard Library sample run from the installed copies.
- It does not show an install on an **untouched** TK5 (REL.4), an install from the tape under a site prefix other than `HERC02` (the tape install used `HERC02`; REL.2 proved the tailoring itself under `RELA` and `RELAHLQ1` from the working copies), a build of the tape elsewhere than this bench, or any rights clearance (REL.5).

## Qualifications proposed for closure

1. Everything ran on the same long-lived TK5 and Hercules bench that built the payload, under the `HERC02` prefix; nothing was tried on an untouched system (REL.4).
2. The BC0007 install used `HERC02`; the tailoring under other prefixes was proved by REL.2 on the working copies, not from this tape.
3. BC0006 ended as a two-part continuation (MR10 install then the rest from the same tape) and is **not** a candidate pass; it stays as integration evidence only. BC0007 is the first uninterrupted run of the generalized driver.
4. The candidate is a private, verified, qualified candidate: it is **not** recorded in the registry lifecycle, **not** published and has no rights clearance (rights remain unresolved; preserve first, no new grant).
5. The archive and all evidence are in the owner's `workarea/` and are not in Git. Cleanup of `workarea/` must preserve the accepted evidence, the BC0006 and BC0007 no-retry markers and the tape images (`mvs-state/tape`).
6. `NCCMOD` and `NCCDBG` and the rebuild and debug job bodies are not shipped (REL.2 decision E4); the MR10 and boot job bodies were run from the installed copies, but the `NCCREB` rebuild proof exists only in the native-only install.
7. The recipient proof reads the installed job bodies and runs them under their installed prefix with no hand edits; it proves what the tape contains, not how a stranger finds and follows it. Only the owner has run the quick start.
8. Whether the tape holds only the two compilers the TAPE RULE allows (MR10 kit compiler and native Cambridge compiler, no bootstrap compiler) was checked by the manifest validator and the dataset counts, not by a separate content audit of the tape.

## Cleanup round (approved by the owner for the trial leftovers; each deletion still needs the owner's Y at the prompt)

This lists what is removed or kept and why. The deletion shows the exact list first and needs the owner's own upper-case Y, run through the manifest-driven tools (`tools/mvs/audit-datasets.py`, `tools/mvs/cleanup-datasets.py`), and a check afterwards that does not rely on `IEFBR14` RC 0.

| Group | Contents | Recommendation |
| --- | --- | --- |
| `HERC02.BCPL.R3PREP.BT0004` to `BT0030` | 27 prepared payload PDSes (round 1 and the repaired `BT0029`) | **Keep** until the owner accepts the candidate: they are the frozen manifest's inputs, and a rebuild on BC0008 would need them (or a repeat of round 1) |
| `HERC02.BCPL.R0006ST.*`, `R0006MR.*`, `R0006NT.*`, `R0006CB.*` | 3 staging, 11 MR10, 20 native-only, 29 combined data sets of the BC0006 integration run | **Candidate for deletion** once the owner records the BC0006 continuation as evidence only; the evidence is in `workarea/`, the data sets are not needed to rebuild |
| `HERC02.BCPL.R0007ST.*` | 3 staging data sets of BC0007 | **Candidate for deletion** after the candidate is accepted |
| `HERC02.BCPL.R0007MR.*`, `R0007NT.*`, `R0007CB.*` | the installed candidate (11, 20 and 29 data sets) | **Keep** until the owner decides on REL.4: they are the installed objects the recipient proof ran against |
| `mvs-state/tape` images and `workarea/create-release/*-no-retry.json` markers (BC0006, BC0007) | tape images and the consumed-serial markers | **Keep** (a deleted marker would let a serial be reused) |
| `workarea/create-release/`, `rel3-*` evidence folders, the archive zip | the owner-reported evidence | **Keep**; backing it up is the owner's choice |

Free space before the BC0007 run was 12022 tracks; the two integration and candidate namespaces together hold about 126 data sets, so a cleanup is a tidiness step, not a space need.

## Decisions

1. Close REL.3 (qualified) with the qualifications above: **approved by the owner**, 29 December 2026 23:12Z.
2. Cleanup: **approved by the owner** in the same message for the trial leftovers: the BC0006 namespaces (`R0006ST`, `R0006MR`, `R0006NT`, `R0006CB`) and the BC0007 staging (`R0007ST`). Kept, as listed above: `R3PREP`, the installed `R0007MR`, `R0007NT` and `R0007CB`, all tape images and markers, and all evidence. The deletion runs through `tools/mvs/cleanup-datasets.py`, which prints every name and asks for the owner's upper-case Y first (new family `rel3-trials`; the kept sets are protected in code).
3. Record `BCPL-0.2.0-rc1` / BC0007 in the registry lifecycle as privately verified and qualified: **approved by the owner**; runs through `tools/checks/run-rel3-record` (one `create-release --record` prompt, then an upper-case Y before the commit). Not published.
4. REL.4 (untouched-TK5 proof): **opened** by the owner 29 December 2026 23:14Z ([record](rel4-opening-and-decisions-20261229.md)). REL.5 (rights and publication): **not opened**; it needs the owner's separate yes. A GitHub release artifact belongs to REL.5.

## Closeout results (owner-reported, 30 December 2026 00:10 to 00:11Z)

- **Registry:** `run-rel3-record` recorded `BCPL-0.2.0-rc1` / BC0007 as `verified-qualified-pending-owner-review`, `publication_authorized: false`; pushed by the owner as `fa2ca82b` on `main`. Evidence it records: `workarea/create-release/20261229T230253Z-29357`.
- **Cleanup:** 66 datasets of the `rel3-trials` family (R0006ST/MR/NT/CB and R0007ST) deleted in JOBs 5924 to 5926 after the exact list and the owner's Y. The fresh audit (`workarea/mvs-audit-20261230T001113Z`) shows 30 of 30 managed datasets present, none lost, no deleted names still present, no leftovers by family, 110 release-set datasets kept, 0 unfamilied. Kept as planned: R0007MR/NT/CB installs, R3PREP, TA2R3S, TA3R4S, tape images and no-retry markers.

## Revision notes

- 2026-12-29 — Claude Code (Claude Sonnet 5.5): created; the BC0007 run and recipient proof recorded as owner-reported; closure, cleanup list and next marches proposed, not decided.
- 2026-12-29 — Claude Code (Claude Sonnet 5.5): recorded the owner's decisions of 23:12Z (REL.3 closed qualified; registry recording and trial-leftover deletion approved; REL.4 and REL.5 not opened); added the `rel3-trials` cleanup family with kept-set protection and `run-rel3-record`. Neither script has run yet.
- 2026-12-30 — Claude Code (Claude Sonnet 5.5): recorded the owner-reported closeout results (registry record `fa2ca82b`, cleanup JOBs 5924 to 5926, fresh audit) and that REL.4 was opened on 29 December 23:14Z.
