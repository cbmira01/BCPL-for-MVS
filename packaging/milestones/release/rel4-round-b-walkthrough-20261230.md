# REL.4 round B — recipient walk-through, edits and failure rules (for owner approval)

**Prepared by** — Claude Code (Claude Sonnet 5.5), 2026-12-30; owner direction: G1 to G8 approved 30 December 2026 00:09Z. Round B is **not approved to run**; it needs the owner's Y when its command is handed over.

**Status** — Offline preparation. `tools/checks/run-rel4-round-b` and 12 offline tests (real installer renderer, real bootstrap decks, stubbed Docker, reader and printer) are in the same pull request as this record. Nothing has run on MVS.

## Round A result (owner-reported, 30 December 2026 00:17Z, `main` 26a55345)

Compose RC 0; the container `mvs-recipient` came up; the readiness test job finished; the anonymous job and the jobs as HERC01, HERC02, HERC03 and HERC04 each allocated and scratched a tiny dataset; the 6000-track dataset and the `VOL=SER=TSO002` dataset were allocated (the candidate needs 5656 tracks). Evidence: `workarea/rel4/round-a/20261230T001659Z`. The container is still running. This shows the stock system accepts stock users and has the space and the volume; it says nothing yet about the tape.

## Choices for round B

- **HLQ and user: `HERC03`.** An ordinary stock user that round A showed can allocate. It is not `HERC02`, so REL.3 qualification 2 can close if the run passes.
- **Site names:** `R7MR`, `R7NT`, `R7CB` (`--site-prefix R7`), not the bench's `R0007xx`, so the SITE edits are real edits.
- **All three profiles** are installed because REL.4's job is to test the tape. A real recipient installs one.

## The walk-through

The command quotes the zip's own guide on screen at step 1. Guide sentences below are quoted from `create-release package()` at the frozen commit 7630ffc4; the script prints the real `README.md` from the zip, which governs if it differs. **ADDED** marks something I had to supply because the guide does not say it (a guide gap).

| # | Guide says | What round B does | ADDED (guide gap) |
| --- | --- | --- | --- |
| 1 | "Install on MVS 3.8J using an authorized JOB card and an empty target namespace." | Checks the zip against the registry digests (archive `4dc4857c…`, AWS `0bc69bf2…`) and its own `SHA256SUMS`; extracts into a new empty `workarea/rel4/zip/`; prints the guide. Asks for the stock user's password at a hidden prompt. | **A1** which users/HLQs a stock TK5 accepts; **A2** the zip carries digests but the guide never says to check them; **A3** the guide gives no example JOB card |
| 2 | "Mount the AWS read-only." | Copies the AWS to the container's tape directory and runs `devinit 480 /tk5/tape/<file>`, then checks `devlist`. | **A4** no `devinit` command, no unit number (480 is only visible inside `BOOT.jcl`); **A5** "read-only" is not a Hercules option here |
| 3 | "Use BOOT.jcl to read BT0001" | Submits `BOOT.jcl` unchanged behind a job card. | **A6** how a stock TK5 takes a job (card reader port) and where the output appears |
| 4 | "and BT2.jcl (adapt the destination, units and volume) to restore DIST.INST." | Submits `BT2.jcl` behind a job card with one edit, the output name `HERC02.BCPL.R0007MR.DIST.INST` to `HERC03.BCPL.<SITE>.DIST.INST`. Units (480, SYSDA) and volume (TSO002) already fit the stock system. | **A7** DIST.INST must be restored **once per profile namespace** (each installer reads `&HLQ..BCPL.&SITE..DIST.INST(COPY)`), but the guide says it once; **A8** "destination" means both HLQ and SITE |
| 5 | "Submit the selected tape-resident MR10, NATIVE or COMBINED member after reviewing HLQ, SITE, TU, DU and DV defaults" | Prints the member from the restored `DIST.INST`, edits it (below) and submits it behind a job card. | **A9** how to get the member off the tape-restored PDS (print job here; TSO `EDIT`/`SUBMIT` for a person); **A10** which profile to choose |
| 6 | "(a native-layout member also names HLQ and SITE in its EDIT steps after //GO; change both places together)" | Overrides HLQ and SITE on `//GO` and rewrites the same names in every EDIT step (4, 10 and 14 steps). | **A11** the count and exact lines are not stated; a hand edit of 14 steps is error-prone |
| 7 | "Do not overwrite existing datasets or retry an ambiguous failure." | Judges each job from its own job log: every step `COND CODE 0000`, the job ended, the expected number of steps ran. Stops at the first failure. | **A12** no space estimate (about 5656 tracks for the candidate) |
| 8 | "Verify PDS members and DCBs against the manifest. … Check zero return codes and TEST/EXP/RP/CODE against independent goldens." | Not in round B. Round C. | **A13** the guide does not name the jobs to run |

Also noted for the gap log: the guide's native-compiler paragraph says the native jobs and the Standard Library sample "are not covered by this archive … none is claimed here", which REL.3's recipient proof has since superseded; the tape's RELEASE text says "see the evidence record", which is not shipped. Both were already recorded in the opening record.

## Edits made (all logged in `edits.json`, each numbered)

Per profile, nothing else is changed:

1. Job card added in front of `BOOT.jcl` (once), `BT2.jcl`, the print job and the installer member (A3).
2. `BT2.jcl`: `HERC02.BCPL.R0007MR.DIST.INST` becomes `HERC03.BCPL.<SITE>.DIST.INST` (one occurrence; the script refuses if the count differs).
3. Installer member: `//GO EXEC <PROC>` becomes `//GO EXEC <PROC>,HLQ=HERC03,SITE=<SITE>`; after `//GO`, `HERC02.BCPL.R0007xx.` becomes `HERC03.BCPL.<SITE>.`, `/HERC02/` becomes `/HERC03/` and `/R0007xx/` becomes `/<SITE>/`. The `PROC` body above `//GO` is not touched.
4. The script refuses a member whose `//GO` card is not the plain default.

## Judging without repo tools touching the install

The jobs are the zip's and the tape's own text plus the edits above. Judging reads only each job's own printed log: all `IEF142I … COND CODE 0000`, `IEF404I` ended, step count equal to the steps in the printed member (R-steps plus EDIT steps). No dspal, no `tools/distribution` installer code and no repo job is submitted. The script reads two things from the repo: the registry digests and, in tests only, the renderer. Round C is where repo tools may look at the installed namespaces, under a separate Y.

## If something fails in the middle

- The script stops at the first failure and writes `result.json` and `edits.json`. It deletes nothing.
- A stage that dies leaves what it already created: a failed install can leave some of its PDSes cataloged (IEBCOPY ends normally with RC 8 and the `DELETE` disposition does not apply), and `BT2` can leave `DIST.INST`.
- **A fresh SITE name is enough** for the next attempt: run again with `--site-prefix R8` (then R9). Dataset names then cannot collide, the tape position is independent (`LABEL=(n,SL)`), and the first namespace stays as evidence. A retry is a new run, not a continuation, and is reported that way. Space is not a concern on the second system (about 12,000 free tracks before round A's scratch probes; each profile needs a fraction of the 5656).
- What a failure means: a fault in the **tape or installer** (a step fails, a member is missing or wrong) means `0.2.0-rc2` on BC0008 and BC0007 stays unchanged; a fault in **what the zip tells a recipient** is a guide gap and the owner decides whether it needs a new rc or only a corrected zip; an **environment** fault (password, unit, Hercules) is neither and is retried with a fresh SITE.

## Risks I could not rehearse offline

1. The printed layout of a member (the stand-in prints exact records, as the REL.3 proof saw). The script refuses to submit a member that is not a complete job body.
2. Whether MVS accepts the tape mounted before the first job asks for it (the bench driver does the same).
3. Whether `devlist` shows the file name in full.

## Next, for the owner

Merge, then run the command in the thread (one Y per profile and one at the start). After round B passes: round C (the 80 MR10 cases and the recipient proof pointed at the second container and `HERC03.BCPL.R7xx`, which need a way to name another config and prefix: a separate small pull request), then round D (teardown, listing first).

## Revision notes

- 2026-12-30 — Claude Code (Claude Sonnet 5.5): created.
