# REL.1 closure and REL.2 opening — site-independent recipient path (decisions proposed)

**Prepared by** — Claude Code (Claude Sonnet 5.5), 2026-12-28; owner direction: "Close REL1 then open REL2. What decisions need to be made?" (28 December 2026 14:56Z)

**Status** — REL.1 CLOSED (qualified) and REL.2 OPEN as offline design, per that direction. **Decisions E1 to E7 APPROVED by the owner on 28 December 2026 16:00Z** (card: "Y, approve E1-E7", including dropping `NCCMOD` and `NCCDBG`). The bench round (E6) still needs the owner's own upper-case Y per stage when its script is delivered. Nothing here builds, registers or runs on MVS. Source read at `main` 526e541.

## REL.1 closure (qualified)

REL.1 delivered the approved payload decisions D1 to D7, the validator change, the unfrozen draft manifest `0.2.0-rc1` and the site-independence scan ([PR 193](https://github.com/cbmira01/BCPL-for-MVS/pull/193), merged). Qualifications: (1) the draft is not frozen, has no source commit and no VOLSER reservation; (2) the Standard Library datasets have no dspal keys (design alternative recorded in the [schema review](rel1-schema-review-20261228.md)); (3) `create-release` and the two release-candidate guides still reflect `0.1.0-rc5`; (4) `docs/` text in the draft's `DIST_DOCS` still says the library has 29 managed datasets and names `HERC02`; (5) nothing ran on MVS.

## Finding: the RC4 installer does not make member text site-independent (checked at `main`)

- `render_install_jcl` in `tools/distribution/release.py` parameterizes only the **target dataset names** of the restore job: `&HLQ..BCPL.&SITE..<suffix>`, plus tape unit, DASD unit and volume. It does not touch the text of restored members.
- The restored JCL members keep literal development names. The RC4 recipient README (`packaging/distribution/publication/RC4-README.md`, around line 118) tells the recipient to replace `HERC02.BCPL.MR10KIT.` by hand; the RC4 verification harness did the same replacement on the host (`CANON` in `tools/distribution/mvs_release.py`), so the accepted RC4 evidence does not show a recipient-side rewrite.
- Installed datasets are `<HLQ>.BCPL.<SITE>.<suffix>`, but the JCL names are `HERC02.BCPL.<suffix>` (no SITE qualifier), so a hand edit is also a restructuring.
- Danger on a TK5 host: a recipient who submits an unedited job runs against `HERC02.BCPL.*`, the bench's own names.
- The native job bodies say "DSPAL SUPPLIES THE JOB CARD" and carry no job card; recipients have no dspal.

## Facts that bound E1 (measured on the draft's Git-backed JCL)

| Member group | HERC02 lines | In-stream `DD DATA` sections | Lines that would pass column 71 if `HERC02.BCPL.` grew by 10 |
| --- | --- | --- | --- |
| `CAMB_JCL` (5 members) | 174 | 63 (5 to 18 per member) | 34 |
| `BOOT_JCL` shipped in RC4 (6 members) | 38 | 4 | 0 (1 more in `BLIBBLD`, not shipped) |
| `MR10_JCL` suite members `MRLANGDM`, `MRBCDEMO`, `MRREGRES`, `IC19BLD` | 234 | 1 | 0 |

Consequences: JCL procedures cannot hold in-stream data, so converting the native job bodies to PROCs with a site parameter is not an option for them; a recipient's names can be up to 23 characters (`HLQ.BCPL.SITE.`) against `HERC02.BCPL.`'s 12, so column 71 is a real constraint; what on MVS 3.8J alone can do the substitution is **not known** and needs a bench probe (candidates: TSO `EDIT` with `CHANGE ... ALL` run in batch under `IKJEFT01`; a small assembler program; a BCPL program using the Standard Library strings). None of these is verified here.

## Decisions (approved 28 December 2026 16:00Z; recommendations as proposed)

| ID | Decision | Recommendation |
| --- | --- | --- |
| E1 | How tape copies become site-specific | Tape copies carry a **placeholder** (`@HLQ@.BCPL.@SITE@.`) and a tailoring job on MVS substitutes the recipient's HLQ and SITE into a copy of each member. PROCs are ruled out by the in-stream data. Hand editing stays the documented fallback. The generator pre-wraps every line for the worst-case 23-character name, so tailoring is pure substitution. An untailored job fails safe: `@HLQ@` names do not exist, so it cannot touch `HERC02.BCPL.*`. The bench round (E6) first probes which tailoring tool works, trying TSO `EDIT` in batch before any shipped program. |
| E2 | What the recipient chooses | HLQ and SITE (the installer's own parameters), tape and DASD units and DASD volume at install time only, and their own job card. Nothing else. |
| E3 | Bench copies | Stay on `HERC02` and keep working with `dspal`. Only the tape copies are generated from Git at freeze time with placeholders and job-card markers. Git sources are not changed, so the accepted rebuild baseline is untouched. |
| E4 | Which job bodies ship | Only jobs a recipient can run. Ship `NCCRT`, `NCCAPP` and `NCCREB` (the last is the self-compilation proof from D6). Drop `NCCMOD` and `NCCDBG`: inspection shows `NCCMOD` differs from `NCCREB` by 14 diff lines, only in using the bench member `BCPLMOD` (the D5 marker copy) in place of `BCPL`, and `NCCDBG` is a bench investigation of one RC 16 question. (`CAMB_LIBRARY(BCPLMOD)` then has no user either; dropping it is a freeze-time decision.) Ship the six `BOOT_JCL` members RC4 shipped, and the MR10 suite jobs as in RC4. Final list is settled when the generator runs. |
| E5 | Standard Library sample | A tested sample job (compile, section table, link, run for the four examples) plus a ready-made section table, both generated with placeholders; the manual rendered as text. The recipient quick start for the native compiler (the current `COMPILE` text says no tested JCL exists) uses the same pattern. |
| E6 | One bench round (design notes below) | One consolidated script, rehearsed offline, on the working system: generate the tailored decks for two trial prefixes other than `HERC02` (for example `TRYA` and `TRYB`), run the tailoring probe, then the quick start and library samples under each prefix from Git-built datasets, no tape. Your own upper-case Y per stage; trial datasets are listed before deletion and deleted only on your Y. The tape install and the untouched TK5 stay in REL.3 and REL.4. |
| E7 | Version default in `create-release` and the guides | `create-release` refuses to guess a version when none is given and prints the numbering rule; both guides use `0.2.0-rc1` and `BC0006` as their example. Small offline change with a test, done at the start of REL.2. |

## Offline work done

| Item | Result |
| --- | --- |
| E7 | `tools/distribution/create-release` refuses to guess a version (`next_identity` needs `--version`); both release-candidate guides use `0.2.0-rc1` / `BC0006`; tests updated (15 OK). The guides' wording and example follow the owner-approved numbering rule. |
| E1 and E3 | `tools/distribution/tape_jcl.py`: `to_tape_copy` makes a tape copy of a job body (placeholder `@HLQ@.BCPL.@SITE@.`, header comments, no JOB card, pre-wrapping at top-level commas, in-stream data copied byte for byte, refusal on anything it cannot make safe); `tailor` is the reference behavior of the MVS tailoring step; `verify` fails closed unless the tape copy is the source with only the prefix replaced. Run on the 15 members of the draft manifest's `MR10_JCL`, `BOOT_JCL` and `CAMB_JCL` rows (including `NCCMOD` and `NCCDBG`, pending E4): all 15 convert and verify, and tailor with 1- and 8-character names inside column 71. `test_tape_jcl.py`: 6 tests including tamper cases. |
| E4 | Applied: the draft manifest and the validator now pin `CAMB_JCL` to `NCCRT`, `NCCAPP`, `NCCREB` (`NCCMOD` and `NCCDBG` refused), with tests. `CAMB_LIBRARY(BCPLMOD)` has no user any more; whether to drop it is a freeze-time decision. |
| E5 | `tools/distribution/render_bsl_sample.py` writes `SECTAB` (the host generator's table for example 1), `SAMPJCL` (placeholder-form job body: copy LIBHDR and the seven headers into an 80-byte-block temporary PDS, compile `EX1` with `CBRCOMP`, assemble `SECTAB`, link with `NCCLIB`, the runtime objects and the shipped `BSLSTR` and `BSLCVT` objects, run) and `MANUAL` (ASCII text, at most 72 columns). Offline tests: no `HERC02`, no JOB card, worst-case tailoring inside column 71, every dataset it names is in the draft manifest, same sections as the accepted `BSLEX1` definition. **`SAMPJCL` is a draft: nothing yet shows it runs; the bench round judges it.** Note: the shipped `BSL_HEADERS` is FB 80/800 (the validator requires it), so the job copies headers into an 80-byte-block PDS as the accepted BSL builds do. |
| E6 round A (probe) | `tools/checks/run-rel2-round-a` with `test_rel2_round_a.py` (11 tests), **drafted, not run on the bench**. Two jobs. `RL2PRB` loads four copies of the real `NCCAPP` tape copy into the scratch PDS `HERC02.RL2A.JCL` (IEBUPDTE), tries three TSO `EDIT` batch tailoring variants (CNTL with `TOP` and `ALL`, CNTL with line ranges and a count, DATA), dumps every member and deletes the PDS (`COND=EVEN`). The host judge compares each dump with `tape_jcl.tailor` and also checks the untailored dump against the tape copy, so a bad load is not mistaken for a bad tool. `RL2PRH` tries to allocate and delete a tiny dataset under `RELA`, a high-level qualifier other than `HERC02`, and keeps the printed refusal if there is one. Gates: clean `main`, nothing unpushed, JES idle, your upper-case Y. Evidence goes to `workarea/rel2-round-a/<stamp>/` and `--replay` re-judges it offline. Offline findings while writing it: the real `NCCAPP` body prints its own `@@STEP` markers, so the probe uses `@@RL2` markers; the in-stream delimiter must not be `Z9` or `Z8` in the load deck (the job bodies use `Z9`), so the load uses `ZQ`. The three variants are guesses at TSO EDIT syntax on MVS 3.8J that the bench has to confirm. |
| E6 round B (install trials) | `tools/checks/run-rel2-round-b` with `test_rel2_round_b.py` (10 tests), **drafted, not run on the bench**. Stage 1, per trial prefix (`RELA`/`TRYA` and the worst-case `RELAHLQ1`/`TRYSITE1`): delete leftovers, copy the five datasets the three job bodies name (`CAMBRIDG.ASM`, `.LIBRARY`, `.LOAD`, `.OBJ` and `BOOT.OBJ`) from their `HERC02` managed copies with IEBCOPY, load the tape copies of `NCCRT`, `NCCAPP` and `NCCREB` (the second trial runs the first two), tailor them with the round A `EDIT` sequence, read them back and compare them record by record with the host reference; any `@HLQ@`, `@SITE@` or `HERC02` left fails. Stage 2: submit the tailored bodies behind a host-added job card, judged by the accepted `judge-ncc5`. Stage 3: delete the trial datasets. Your upper-case Y before each stage. **Writes outside `HERC02.**` (approved in E6), only to `<HLQ>.BCPL.<SITE>.*`.** Not covered: the Standard Library sample (its object decks exist only inside the BSL builds until the REL.3 freeze, so there is nothing to install yet) and the MR10 and boot job bodies; both remain open for REL.2 closure or REL.3. |
| Not done | Round B result, the Standard Library sample and the MR10 and boot job bodies under a trial prefix, the shipped tailoring step (TSO `EDIT`, to be packaged as a recipient job), and wiring the generators into the freeze path. |

## E6 round A results (owner-reported at the bench; findings below are the agent's reading of the pasted counts)

| Run | Result |
| --- | --- |
| JOBs 5695/5696 at `0a4264b3` | `LOAD` RC 4, dump of the untailored member abended S013, no EDIT ran. Probable cause (not proven): `LIST=NO` is not an IEBUPDTE operand. `RELA` allocated and deleted under JOB 5696. |
| JOBs 5697/5698 at `97604b6f` | `LOAD` RC 0, load fidelity 418/418, **TSO EDIT runs in batch (every step RC 0)**, `RELA` allocated and deleted again, so a prefix other than `HERC02` works for batch allocation. No variant reproduced the reference: V1 and V3 (`TOP`, `CHANGE * 99999 ... ALL`) matched 93/418 with 27 of 56 tokens left; V2 (`CHANGE 1 99999 ... 99`) matched 390/418 with all 56 tokens left. |

Third run (JOBs 5699/5700 at `22a94905`, owner-reported transcripts): V2 gives `IKJ56712I INVALID KEYWORD, 99` (the count operand is not accepted); V4 and V5 (explicit line numbers) give `IKJ52502I DATA SET NOT LINE NUMBERED`; V1 and V3 (`TOP`, then `CHANGE * 99999 ... ALL`) print no error. The agent's first reading of the second run (renumbered or altered records) was **wrong**. The coordinator's simulation fits the counts: the first `CHANGE` replaced every `@HLQ@` and left the current line at the last changed line, so the second `CHANGE *` changed `@SITE@` on that one line only (29 of 56 tokens replaced, 27 left). The reported 93/418 came from the judge, which searched forward for each record and credited a record to a later identical line; the printed want/got pairs were also shifted by IEBGENER's leading blank record. This reading is inferred from counts, not read from the dumps.

Changes made: the judge now compares record by record, exactly, ignoring only that leading blank record, and lists the first differing records with their numbers; the variants are `TOP` before every `CHANGE` (CNTL and DATA, short, 8-character and 1-character names). IBM's TSO/E Command Reference could not be read through the fetch tool available here (only the table of contents of the OS/390 copy), so the `EDIT` syntax rests on the bench output, not on the manual.

**Fourth run, round A PASSED (JOBs 5701/5702 at `60b025d9`, owner-reported, RC 0).** Load fidelity 418/418. `TOP` then `CHANGE * 99999 /@HLQ@/<name>/ ALL`, `TOP`, `CHANGE * 99999 /@SITE@/<name>/ ALL` under `EDIT 'dsn(member)' CNTL OLD NONUM` (and `DATA`) reproduced the reference exactly: V1 (CNTL, `RELA`/`RELB`), V2 (DATA, `RELA`/`RELB`) and V3 (CNTL, `RELAHLQ1`/`RELBSITE`) MATCH 418/418 with no token left. V4 (CNTL, `A`/`B`) had all 418 records equal and no token left, but the judge counted 446 records: the job trailer ran into the last dump's segment (the last marker had nothing after it). The judge now ends the last dump with a marker; this is a probe fault, not a tailoring fault (inferred from the counts and from the same effect on the last variant in the previous run, not read from `segments.json`). A `CHANGE` that is refused still ends the step with RC 0 (seen in run 3), so the tailoring check must always compare the member, never the return code. Decision input for E1: the MVS tailoring tool is **TSO `EDIT` in batch**, proven on the working system under a high-level qualifier other than `HERC02` (`RELA` allocated and deleted in JOBs 5696, 5698, 5700 and 5702). The `EDIT` syntax still rests on bench output; the owner is looking for a TSO manual.

## E6 design notes (checked at `main`)

- `config/dspal.yaml` shows `write_boundary: HERC02.**`, but no code enforces it (the value is validated and printed only), and `mvs.hlq` can be overridden in the untracked `config/dspal.local.yaml`. A trial under another HLQ is therefore possible in principle; whether the bench's security setup lets the batch user create datasets under another HLQ is **not known**. The script will probe with one tiny scratch dataset first and fall back to `HLQ=HERC02` with SITE names `TRYA` and `TRYB` if that is refused, saying so in its summary (the HLQ substitution is then proven only by the probe, not by a full install).
- The installed layout to imitate is the installer's: `<HLQ>.BCPL.<SITE>.<suffix>`.

## Not decided here

NCC loose ends other than the job bodies (automatic ABEND dispatch, builds from MVS alone beyond the sample table), rights and publication (REL.5), the manual's place on tape.

## Revision notes

- 2026-12-28 — Claude Code (Claude Sonnet 5.5): created.
- 2026-12-28 — Claude Code (Claude Sonnet 5.5): recorded the E7 fix, the tape-copy generator, the NCCMOD inspection and that E1 to E7 remain proposed.
- 2026-12-28 — Claude Code (Claude Sonnet 5.5): recorded the owner's approval of E1 to E7, E4 applied, E5 generators, E6 design notes.
- 2026-12-28 — Claude Code (Claude Sonnet 5.5): recorded the drafted E6 round A probe script (unrun) and that E6 is split into a probe round and an install-trial round.
- 2026-12-28 — Claude Code (Claude Sonnet 5.5): recorded round A results (owner-reported) and the V4/V5 probe extension.
- 2026-12-28 — Claude Code (Claude Sonnet 5.5): corrected the reading of the second round A run, recorded the third run and the exact-comparison judge.
- 2026-12-28 — Claude Code (Claude Sonnet 5.5): recorded the passing round A run, the end-marker fix and the EDIT-as-tailoring-tool finding.
- 2026-12-28 — Claude Code (Claude Sonnet 5.5): recorded the drafted round B script and what it does not cover.
