# REL.4 — bench result and closure proposal (qualified)

**Prepared by** — Claude Code (Claude Sonnet 5.5), 2026-12-30; the results are owner-reported script output. The closure below is a **proposal**: the owner has not closed REL.4.

**Status** — Rounds A, B and C **PASSED** on the bench, owner-reported 30 December 2026. REL.4 **CLOSED (qualified)** by the owner on 30 December 2026 06:45Z ("proceed to close REL4"), with the qualifications below and these decisions: the new guide goes into a repacked zip around the unchanged BC0007 tape; the owner **will not try the new guide by hand** (the guide trial is dropped); `mvs-recipient` is to be deleted (round D). The teardown has since passed (see Round D). The guide and the repack are written and tested offline but **not yet run**: carried forward, not dropped. REL.5 is not opened.

## Results (owner-reported)

| Round | Revision | Result | Evidence |
| --- | --- | --- | --- |
| A | `main` 26a55345 | Second container `mvs-recipient` (project `bcplrecipient`, ports 3271/3506/8039) came up from the unmodified image; the stock users HERC01 to HERC04 each allocated; a 6000-track dataset and `VOL=SER=TSO002` allocated (the candidate needs 5656 tracks) | `workarea/rel4/round-a/20261230T001659Z` |
| B | `main` 51fab282 | From the BC0007 zip alone, as HERC03 with fresh sites R8MR, R8NT and R8CB: MR10 14 steps, NATIVE 29, COMBINED 42, every step `COND CODE 0000`; 22 logged edits; tape image digest unchanged. A first try under R7 halted on a printing fault of the round B script (not of the tape); its `HERC03.BCPL.R7MR.DIST.INST` is a leftover | `workarea/rel4/round-b/20261230T011503263948Z` (first try `…T010411408816Z`) |
| C | `main` 6ab9c4af | 23 of 23 checks: all 60 PDSes cataloged on TSO002 with the manifest DCBs and 451 members equal to the manifest (11/94, 20/139, 29/218); DIST.DOCS equal to the tape; every tailored JCL member free of placeholders, HERC02 and other sites; 80 of 80 MR10 cases (MR10 and COMBINED); NCCRT, NCCAPP and SAMPJCL in NATIVE and COMBINED and NCCREB in NATIVE pass with the accepted NCC.5 judge, the EX1EXP block check and a scan for datasets outside the site | `workarea/rel4/round-c/20261230T063006207575Z` (re-judge with `--replay`) |

## What the result shows, and what it does not

- **Shows.** The BC0007 tape, restored from the zip's own `BOOT.jcl` and `BT2.jcl` on a TK5 that never held bench datasets, installs under another HLQ (HERC03) and fresh site names, and the installed contents, tailoring, MR10 suites and native recipient jobs all judge correct. No fault in the tape or the installer was found, so BC0007 stands and no `0.2.0-rc2` is needed for tape reasons.
- **Does not show.** (a) That a person who has only the zip can follow its guide: the round B script printed the guide and then supplied everything the guide leaves out, 22 edits and a remount before every tape job; the 14 gaps A1 to A14 are the measure, not a pass. (b) Independence from the bench's TK5: `mvs-recipient` uses the same local image and the same host as `mvs38j`, so a TK5 download, Hercules build or Docker difference is not tested (G6's optional `--no-cache` round was not run). (c) An independent IPL, or any run by someone other than the owner.

## Round D (teardown), owner-reported

Round D **PASSED** on 30 December 2026 at 06:53Z on `main` 11544335 (evidence `workarea/rel4/round-d/20261230T065108567344Z`): `mvs-recipient` and its project network were removed, its ports are free, `mvs38j` is the same container and still running, and the BC0007 tape image and zip still match their registry digests. The R7 and R8 installs went with the container. Rounds A and B can recreate it. This is the owner's reported output; the thread that owns REL.4 did not see the evidence folder.

## Qualifications proposed for closure

1. **Same image and host.** The second system was built from the same `mvs38j-tk5:local` image on the same machine; "untouched" means no bench datasets, not a different TK5 build.
2. **Scripted recipient.** Rounds B and C were run by repo scripts that printed the guide and applied its instructions mechanically. They prove the instructions are sufficient once the gaps are filled, not that a stranger would fill them.
3. **Nobody has followed the new guide by hand.** The owner declined the guide trial on 30 December 2026 (06:45Z), so the guide's readability for a person outside the project is untested; the second install was scripted. **Guide gaps A1 to A14 stand** until the repacked zip is run and accepted and the guide's native-compiler paragraph is now out of date; the fix is the owner's choice in the guide proposal. BC0007's tape and DIST.DOCS text are unchanged either way.
4. **REL.3 qualification 2 is closed** (a prefix other than HERC02 installed from the tape and judged). **REL.3 qualification 1 is narrowed, not closed** (see 1). REL.3 qualifications 3, 4, 5 and 8 are unchanged. Qualification 6 is narrowed: NCCREB now passes from the tape on a second system, in NATIVE only. REL.3 qualification 7 stays open (see 2).
5. **Leftovers.** `HERC03.BCPL.R7MR.DIST.INST` and the R8 installs exist only inside the container; they disappear with it at teardown (round D, not approved). The evidence folders under `workarea/rel4/` are kept.
6. **Not published, rights unresolved, no registry change.** The registry record stays `verified-qualified-pending-owner-review`, `publication_authorized: false`. REL.5 is not opened.
7. **Bench-only evidence.** All results are in the owner's `workarea/`, not in Git; this record is the Git copy of the pasted output.

## Decisions (owner, 30 December 2026)

1. **Close REL.4 (qualified)** with the qualifications above: decided 06:45Z.
2. **Repack the zip around the unchanged BC0007 tape** (06:43Z): the text is [guide revision 2](rel4-guide-revision-2-20261230.md) and the tool is `tools/distribution/repack-release`; both tested offline, **not yet run**. Carried forward: running the repack is a separate step that asks two upper-case Ys; the registry then records the old archive digest as superseded.
3. **No guide trial by hand** (06:45Z).
4. **Delete `mvs-recipient`** (06:45Z): `tools/checks/run-rel4-round-d --run` lists everything and asks one upper-case Y. Not done until the owner's output is recorded here.
5. REL.5 (rights, publication) is not opened.

## Revision notes

- 2026-12-30 — Claude Code (Claude Sonnet 5.5): created from the owner-reported output of rounds A to C.
- 2026-12-30 — Claude Code (Claude Sonnet 5.5): recorded the owner's decisions of 06:43Z and 06:45Z: REL.4 closed (qualified), repacked zip chosen, guide trial dropped, teardown approved but not yet run; added the qualification that nobody has followed the guide by hand.
- 2026-12-30 — Claude Code (Claude Sonnet 5.5): recorded round D (teardown) as passed, owner-reported, in the REL.5 opening change.
