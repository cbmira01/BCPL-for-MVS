# REL.1 closure and REL.2 opening — site-independent recipient path (decisions proposed)

**Prepared by** — Claude Code (Claude Sonnet 5.5), 2026-12-28; owner direction: "Close REL1 then open REL2. What decisions need to be made?" (28 December 2026 14:56Z)

**Status** — REL.1 CLOSED (qualified) and REL.2 OPEN as offline design, per that direction. Decisions E1 to E7 below are **proposed, not approved**; offline work on them is under way on the owner's "Proceed" (28 December 2026 14:58Z), which the coordinator read as a go-ahead for offline work only, not as approval of E1 to E7 or of a bench round. Nothing here builds, registers or runs on MVS. Source read at `main` 526e541.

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

## Decisions proposed (each with a recommendation)

| ID | Decision | Recommendation |
| --- | --- | --- |
| E1 | How tape copies become site-specific | Tape copies carry a **placeholder** (`@HLQ@.BCPL.@SITE@.`) and a tailoring job on MVS substitutes the recipient's HLQ and SITE into a copy of each member. PROCs are ruled out by the in-stream data. Hand editing stays the documented fallback. The generator pre-wraps every line for the worst-case 23-character name, so tailoring is pure substitution. An untailored job fails safe: `@HLQ@` names do not exist, so it cannot touch `HERC02.BCPL.*`. The bench round (E6) first probes which tailoring tool works, trying TSO `EDIT` in batch before any shipped program. |
| E2 | What the recipient chooses | HLQ and SITE (the installer's own parameters), tape and DASD units and DASD volume at install time only, and their own job card. Nothing else. |
| E3 | Bench copies | Stay on `HERC02` and keep working with `dspal`. Only the tape copies are generated from Git at freeze time with placeholders and job-card markers. Git sources are not changed, so the accepted rebuild baseline is untouched. |
| E4 | Which job bodies ship | Only jobs a recipient can run. Ship `NCCRT`, `NCCAPP` and `NCCREB` (the last is the self-compilation proof from D6). Drop `NCCMOD` and `NCCDBG`: inspection shows `NCCMOD` differs from `NCCREB` by 14 diff lines, only in using the bench member `BCPLMOD` (the D5 marker copy) in place of `BCPL`, and `NCCDBG` is a bench investigation of one RC 16 question. (`CAMB_LIBRARY(BCPLMOD)` then has no user either; dropping it is a freeze-time decision.) Ship the six `BOOT_JCL` members RC4 shipped, and the MR10 suite jobs as in RC4. Final list is settled when the generator runs. |
| E5 | Standard Library sample | A tested sample job (compile, section table, link, run for the four examples) plus a ready-made section table, both generated with placeholders; the manual rendered as text. The recipient quick start for the native compiler (the current `COMPILE` text says no tested JCL exists) uses the same pattern. |
| E6 | One bench round | One consolidated script, rehearsed offline, on the working system: generate the tailored decks for two trial prefixes other than `HERC02` (for example `TRYA` and `TRYB`), run the tailoring probe, then the quick start and library samples under each prefix from Git-built datasets, no tape. Your own upper-case Y per stage; trial datasets are listed before deletion and deleted only on your Y. The tape install and the untouched TK5 stay in REL.3 and REL.4. |
| E7 | Version default in `create-release` and the guides | `create-release` refuses to guess a version when none is given and prints the numbering rule; both guides use `0.2.0-rc1` and `BC0006` as their example. Small offline change with a test, done at the start of REL.2. |

## Offline work done under the proposals (not approval)

| Item | Result |
| --- | --- |
| E7 | `tools/distribution/create-release` refuses to guess a version (`next_identity` needs `--version`); both release-candidate guides use `0.2.0-rc1` / `BC0006`; tests updated (15 OK). The guides' wording and example follow the owner-approved numbering rule. |
| E1 and E3 | `tools/distribution/tape_jcl.py`: `to_tape_copy` makes a tape copy of a job body (placeholder `@HLQ@.BCPL.@SITE@.`, header comments, no JOB card, pre-wrapping at top-level commas, in-stream data copied byte for byte, refusal on anything it cannot make safe); `tailor` is the reference behavior of the MVS tailoring step; `verify` fails closed unless the tape copy is the source with only the prefix replaced. Run on the 15 members of the draft manifest's `MR10_JCL`, `BOOT_JCL` and `CAMB_JCL` rows (including `NCCMOD` and `NCCDBG`, pending E4): all 15 convert and verify, and tailor with 1- and 8-character names inside column 71. `test_tape_jcl.py`: 6 tests including tamper cases. |
| Not done | The MVS tailoring step itself (which tool does it is unknown until the bench probe), the Standard Library sample job, section table and manual (E5), the one consolidated rehearsed bench script (E6), and wiring the generator into the freeze path. The draft manifest still lists five `CAMB_JCL` members until E4 is approved. |

## Not decided here

NCC loose ends other than the job bodies (automatic ABEND dispatch, builds from MVS alone beyond the sample table), rights and publication (REL.5), the manual's place on tape.

## Revision notes

- 2026-12-28 — Claude Code (Claude Sonnet 5.5): created.
- 2026-12-28 — Claude Code (Claude Sonnet 5.5): recorded the E7 fix, the tape-copy generator, the NCCMOD inspection and that E1 to E7 remain proposed.
