# REL.3 — tape build and install-from-tape proof: opening, path and decisions (F1 to F8 approved)

**Prepared by** — Claude Code (Claude Sonnet 5.5), 2026-12-28; owner direction: "Close REL2 as qualified, and move on to REL3" (28 December 2026 20:12Z). The decisions F1 to F8 below were **approved by the owner's card choice "Y, approve F1-F8" (28 December 2026 20:25Z)**. Each bench round still needs the owner's separate upper-case Y when its script is handed over; nothing runs on MVS or tape without it.

**Status** — REL.3 **OPEN**, offline planning only. No tape is built, no registry row is written and nothing runs on MVS until the owner approves each stage.

## Goal

Build the `0.2.0-rc1` release tape (30 datasets, profiles `mr10-only`, `native-only`, `combined`) and prove from the tape alone that a recipient can install it and run the quick start jobs. This is the first march that tests the **installer** path with the native compiler and the Standard Library. It is not an untouched-TK5 proof (REL.4) and not publication (REL.5).

## What the existing tool does and does not cover (read from `main`)

- `tools/distribution/create-release` plans, reserves, runs and records a candidate, but is **hard-wired to the RC4 layout**: it reads the frozen RC4 manifest as its base, expects 21 logical datasets and 18 prepared project PDSes (sequences 4 to 21), checks `count=21` on the tape, and refuses any other payload ("only the accepted RC4 selection and three profiles are supported"). The 0.2.0-rc1 layout has 30 datasets and 27 prepared PDSes (sequences 4 to 30).
- Its driver orchestration has **never passed an actual MVS run** (the guide says so); only the earlier BC0005 private integration did, with the older code. The first live run of the generalized driver is therefore itself a risk, and its `--run` consumes a no-retry marker and a VOLSER even if it fails.
- It verifies MR10 (80 cases in two profiles) from the installed tape contents; it does not run the native jobs or the Standard Library sample.
- The installer (BT0002) renders only the dataset names (`<HLQ>.BCPL.<SITE>.*`); restored JCL members keep literal `HERC02` names (the REL.2 finding). REL.2 proved the `EDIT` tailoring on a copy from the working datasets, not from tape.
- Utility operands: `IEBUPDTE` (`ADD NAME=`, `LIST=ALL` only), `IEBCOPY` (`COPY OUTDD=,INDD=`) and TSO `EDIT` (`CHANGE * count /old/new/ ALL`, `TOP`) are checked against the 3.8 manuals (see the [REL.2 record](rel2-opening-and-decisions-20261228.md)). `IEBGENER`, `IEFBR14` and `IEHLIST` are already used by the driver and proven on MVS by BC0005; REL.3 adds no new utility operand beyond those. If a new operand appears, it is checked against GC26-3902-1 before it goes into a script.

## The whole path, in order

| # | Step | Where | Creates | Deletes | Authorization |
| --- | --- | --- | --- | --- | --- |
| 1 | Generalize `create-release`, the installer and verification to the 30-dataset layout; generators (`tape_jcl`, `render_bsl_sample`) wired into the freeze; tailoring packaged (F2); offline tests and rehearsals | offline | nothing | nothing | in scope now |
| 2 | **Bench round 1 — prepare the payload.** Copy the 23 managed source datasets to 27 prepared PDSes `HERC02.BCPL.R3PREP.BTnnnn` (sequences 4 to 30) with `IEBCOPY`, build the four Standard Library datasets (headers, sources, the six object decks with `CBRCOMP`, sample), write the sealed evidence folder. | bench, `HERC02.**` only | 27 prepared PDSes (kept until REL.3 closes) | job-private temporaries | owner's Y |
| 3 | **Freeze.** `--prepare --inputs`: source commit (the reviewed `main` head after step 1), allocations, evidence seal; `--reserve` writes the candidate manifest and registry row; the owner commits both to `main` (F6). | host, Git | manifest, registry row | nothing | owner commit |
| 4 | **Bench round 2 — integration run** (F4): `create-release --run` on a registered integration-test identity. Stages BT0001 to BT0003, writes the AWS tape, restores and installs the three profiles in fresh namespaces, runs MR10 verification; then the recipient proof (step 6) on the installed copies. | bench, `HERC02.**` | about 63 DASD datasets and an AWS image in `mvs-state/tape` (planning estimate from the RC4 budget of 45 datasets and 1,954 tracks; the driver's preflight computes the exact figure and refuses unless free tracks are at least twice the need) | nothing | owner's Y at the driver's confirmation |
| 5 | **Bench round 3 — candidate run** with the candidate identity, same driver and proof. | bench | same again, plus the candidate image | nothing | owner's Y |
| 6 | **Recipient proof** (part of rounds 2 and 3, `run-rel3-recipient-proof`): from the installed `combined` and `native-only` copies only, run `NCCRT`, `NCCAPP`, `NCCREB` and the Standard Library sample from the tape-installed JCL; scan every job report and show that no dataset outside the installed namespace is named. | bench | job outputs inside the installed namespace | nothing | owner's Y |
| 7 | Owner review, registry annotation (`--record`), commit; REL.3 closure. | host, Git | registry annotation | nothing | owner |
| 8 | **Bench round 4 — cleanup**, only after REL.3 is closed: list, then delete, the prepared PDSes and the installed namespaces of the integration run (the candidate's stay as acceptance evidence until the owner says). | bench | nothing | named datasets only | owner's Y after a listing |

Three bench rounds are needed to reach a verified candidate (rounds 1, 2 and 3); round 4 is cleanup. If the owner chooses to skip the integration run (F4, option b), rounds 2 and 3 collapse into one and the first live run of the new driver is the candidate itself.

An install under a prefix other than `HERC02` is already proven (REL.2). Because the installed layout `HERC02.BCPL.R0006xx.*` is the same `<HLQ>.BCPL.<SITE>.*` shape the tailoring writes, the installer can tailor with `HLQ=HERC02` and `SITE=<namespace>` and the installed JCL runs as it stands, so no second foreign prefix is needed in this march.

## Decisions F1 to F8 (approved 28 December 2026 20:25Z)

| ID | Decision | Recommendation |
| --- | --- | --- |
| F1 | Generalize the existing `create-release` to the 30-dataset layout instead of writing a second release tool. | Yes: keep one registry-bound, seal-checked path. The RC4 reuse mode stays working for its own tests. |
| F2 | Where the tailoring lives. | In the **install job**: after the restore, the installer tailors the shipped JCL members in place (`EDIT` steps generated from `tape_jcl`) for the recipient's HLQ and SITE, so there is nothing separate to find or forget; an untailored member still fails safe. A short recipient note says how to repeat it for a changed name. |
| F3 | What runs from the tape-installed copy. | MR10 (80 cases, as RC4) plus `NCCRT`, `NCCAPP`, `NCCREB` and the Standard Library sample. Boot job bodies and MR10 suite jobs are checked for correct tailoring by the host comparison, and run only where an accepted recipient-side judge already exists; any other is listed as unrun in the closure. |
| F4 | First live run of the new driver. | Run it first as a registered **integration test** (VOLSER `BC0006`, not a candidate), then the candidate on `BC0007` with version `0.2.0-rc1`. A failure then burns an integration identity, not the candidate's. This changes your earlier note that the volume stays `BC0006`: volume serials are independent of the version (the approved rule), so the candidate's volume would be `BC0007`. If you prefer `BC0006` for the candidate, the alternative is to run the candidate directly and accept that a failed first run burns `BC0006`. |
| F5 | How the Standard Library datasets are prepared. | Bench round 1 builds them as prepared PDSes (headers, sources and sample from Git, the six object decks compiled by `CBRCOMP`) outside `config/dspal.yaml`, as decided in REL.1, so the managed dataset list and the rebuild baseline do not change. |
| F6 | Freeze mechanics. | `source_commit` is the `main` head after the offline work merges; the draft becomes the frozen manifest and the registry row is appended by `--reserve`; you commit both together. Nothing is reserved earlier. |
| F7 | How "from tape alone" is judged. | The recipient proof runs only the installed JCL and the report scan shows no dataset named outside the installed namespace. The tape and the working `HERC02` datasets share one system, so this proves tape sufficiency, not isolation; isolation is REL.4. |
| F8 | Limits on bench rounds. | One consolidated script per round with an upper-case Y per stage, a listing before any deletion, offline rehearsal first, and a stop on the first failed stage. The driver's marker rule stands: after a failed `--run`, no retry on the same identity. |

## Offline progress (agent-checked, nothing run on MVS)

- **F1 and F2 (code, unit-tested):** `tools/distribution/create-release` now takes `--template` (the 30-dataset draft) with `--prepare --inputs`, accepts prepared payloads for datasets 4 to N, and derives its counts from the manifest (RC4 stays pinned at 45 targets and 11/11/20 PDSes). The 0.2.0 install JCL carries one TSO `EDIT` step per tape-copy JCL member (4 for MR10, 10 for NATIVE, 14 for COMBINED: every member of the three `*.JCL` PDSes and the Standard Library sample job SAMPJCL) with literal default names, the same sequence that passed in REL.2 round B. A PROC cannot hold in-stream data, so these steps sit after `//GO`: a recipient who overrides HLQ or SITE on `//GO` must change the same names in the EDIT steps. The driver reads every tailored member back and refuses any leftover `@HLQ@` or `@SITE@`.
- **F4 mechanism:** an identity such as `BCPL-0.2.0-tooltest1` is reserved and recorded under `integration_tests`, never under `candidates` or `lifecycle`, and takes the next free VOLSER (`BC0006`). The candidate that follows then takes `BC0007` automatically.
- **Bench round 1 script (`tools/checks/run-rel3-round-1`, 10 offline tests):** creates only `HERC02.BCPL.R3PREP.BT0004` to `BT0030` (27 PDSes): 20 copied from their managed `HERC02.BCPL.*` datasets with `IEBCOPY SELECT` (the manifest's members only), three JCL PDSes loaded from Git as tape copies with placeholders, three Standard Library PDSes loaded from Git plus the generated sample members, and `BT0029` filled by six native compiles. It first deletes any leftover of an earlier attempt (listed before the Y), reads every loaded member back record by record, runs the driver's own inventory check on all 27, then writes a flat sealed evidence folder and the `inputs.json` that `create-release --prepare` needs. Deletes nothing else.
- **Recipient proof script (`tools/checks/run-rel3-recipient-proof`, 8 offline tests):** reads the installed job bodies of the native-only and combined namespaces, refuses any body that still holds a placeholder or names a dataset outside its namespace, submits NCCRT, NCCAPP, NCCREB (native-only) and the Standard Library sample SAMPJCL, and scans the reports for datasets outside the namespace. Writes and deletes nothing outside job-private temporary datasets.
- **Offline checks run:** `tools/checks` unit run 1505 OK; `tools/distribution` 65 OK; manifest tests 402 OK; `check_docs.py` 0 findings.
- **Rounds, in order, each needing your separate Y:** (1) round 1 as above; (2) freeze: `create-release --prepare --version 0.2.0-tooltest1 --template ... --inputs ...`, `--reserve`, you commit the manifest and registry row; (3) integration run: `--run BCPL-0.2.0-tooltest1` (about 63 DASD datasets, tape `BC0006`), then the proof; (4) the same for the candidate `0.2.0-rc1` on `BC0007` after the integration test passes; (5) cleanup after closure, listing first. Nothing outside `HERC02.**` is written.
- **Expected totals for the 0.2.0 layout, computed from the draft:** 63 targets, 60 installed PDSes, 451 installed members, 203 prepared payload members, 30 tape files, tailoring steps 4, 10 and 14.

## What is not decided here

The tape's documentation wording beyond the generated set, the recipient quick-start text (drafted offline under F1), publication and rights (REL.5), the untouched-TK5 proof (REL.4).

## Revision notes

- 2026-12-28 — Claude Code (Claude Sonnet 5.5): created; REL.3 opened offline by owner direction; F1 to F8 proposed.
- 2026-12-28 — Claude Code (Claude Sonnet 5.5): recorded the owner's approval of F1 to F8 (card "Y, approve F1-F8", 20:25Z); offline generalization of the release driver started.
- 2026-12-28 — Claude Code (Claude Sonnet 5.5): added the offline progress section (F1, F2 and the F4 identity mechanism implemented and unit-tested).
- 2026-12-28 — Claude Code (Claude Sonnet 5.5): added the round 1 and recipient-proof scripts to the offline progress; tailoring now also covers the Standard Library sample job (4, 10, 14 steps).
- 2026-12-29 — Claude Code (Claude Sonnet 5.5): round 1 ran on the bench (JOBs 5711-5714, all RC 0000, 37 loaded members equal their expected text); the inventory check refused BT0005 (volume or DCB). Cause under repair: the prepared PDSes were allocated without `VOL=SER=TSO002`, which the driver requires. Allocations now name the volume, the inventory check lists every mismatch, and `--inventory` reports them read-only.
- 2026-12-29 — Claude Code (Claude Sonnet 5.5): BC0006 run halted in preflight, no marker (owner-reported: "empty tape not confirmed by MVS"; Hercules showed unit 480 empty, MVS showed plain `O`). `drive_state` now accepts `O` or `O-NRD` for an empty unit, as TA.1b already did for an initial mount; allocated or busy rows still refuse. IBM's System Commands manual (GC38-0229-1) does not define the `O-NRD` column, so the rule rests on the TA.1b record and bench observation, not the manual. Also: the freeze made main's own rel3 tests fail (they read the live registry); they now read a pinned pre-freeze copy under `tools/distribution/testdata/`.

