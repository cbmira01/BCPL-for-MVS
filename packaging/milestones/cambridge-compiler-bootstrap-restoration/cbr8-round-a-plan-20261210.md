# CBR.8 — Round A plan and operator script

**Project** — BCPL for MVS 3.8 Reconstruction

**Milestone** — [Cambridge Compiler Bootstrap Restoration](milestone-cambridge-compiler-bootstrap-restoration.md), march [CBR.8](cbr8-opening-20261210.md)

**Status** — Prepared; not run. Running it needs the owner's authorization of the MVS jobs listed in section 3. This record authorizes none.

**Prepared by** — Claude Code (Claude Sonnet 5.5), 10 December 2026; owner direction: "I approve D1, D6, and D7. Proceed" (10 December 2026 EST)

## 1. A second correction to the audit

The [stage 2 audit](cbr8-stage2-audit-20261210.md) called rows 5 and 10 removable. Reading the build path again shows that overstates it:

- The interpreted compiler **image** is always compiled by MR10 under ICINT19, because only MR10 produces INTCODE. ICINT19 has no member GET, so row 5 (`GET "HEADERS(x)"` mapped to DDNAMEs) cannot be removed from the image build. It can be removed only if MR10's compiler is itself run under ICINT20 with the candidate library, which no march has tried.
- Row 10 (TRNB `WRBYTE` width) is already off in the image: the CBR.2 baseline uses the four-byte TRNB.
- The demotions that MR10's dialect forces (rows 1, 2, 4, 6, 9 and the SECTION and `NEEDS` handling) are not removable from the image at all. Their removal is meaningful only for the *source the restored compiler compiles*, which is the undemoted historical source.

What round A can test, with proven machinery, is therefore: the two demotions whose reasons are about runtime or MR10 limits (row 11 `PK370`; row 7, the word-table split, was also tried and is now settled, see section 5), and the whole undemoted compiler source compiled by the interpreted compiler. Row 5 stays as is until the owner decides whether MR10 under ICINT20 is worth trying. Design note D1 and D7 are otherwise unchanged.

## 2. What round A runs

Two private MR10 build jobs, then one ICINT20 campaign job. Everything is job-private and written to `workarea/`.

| Part | What | Expected result (set before the run) |
| --- | --- | --- |
| Seed image | Baseline plus the CBR.7 CG370 candidate (`cbr7`). Same compiler as the CBR.7 evidence | MR10 steps RC 0 |
| Reduced image | `cbr8`: seed with CGA keeping the historical `PACKSTRING` (row 11). LEX is no longer changed (section 5) | MR10 steps RC 0 |
| Undemoted compiles | Each image compiles the unmodified historical `bcpl`, `syn` (SYN and LEX), `trn` (TRNA and TRNB) and `cg` (CGA to CGE) files as textual CODE (`/LN/`), headers through `GET "HEADERS(...)"` from `BOOT_SOURCE`, 60,001-word PROGVEC | Eight compiles, RC 0 |
| Object comparison | `IEBCOMPR` of seed CODE against reduced CODE for each container | RC 0 for all four. Any difference is a finding about row 11 |
| Assembly | IFOX of each seed CODE | RC 0 (severity reported) |
| Shim services | Offline check of the seed image: no BOOTHOST-like module, and all five services exported (section 7). The earlier no-shim compile arm was removed | Check passes before any job is submitted |
| Error behavior | Seed image: (E1) syntax error, (E2) `GET "HEADERS(NOSUCH)"` missing member, (E3) option `F` with the syntax error | **Observed, not asserted.** The audit found no independent oracle; the first run records actual RC and messages. They become expected values only after the owner accepts them |

Everything except the error probes has a PASS or FAIL rule in the runner.

Known limits: a compile can end in an abend that leaves later `IEBCOMPR` steps with a missing dataset (a JCL error, shown as a failed step); the `TIME=10` and 60,001-word PROGVEC choices come from earlier panels and are not known to be enough for the 2,255-line `cg` file. A resource failure is itself a result.

## 3. Operator script (WSL, from `~/Source/Repos/BCPL-for-MVS`)

Jobs submitted: two MR10 builds (job name CBR5CG) and one campaign job (CBR8RDA). All go through `dspal`. Nothing is installed.

Offline and read-only first (no MVS):

```sh
git fetch origin && git merge --ff-only origin/main
python3 tools/checks/test_cbr8_round_a.py
tools/checks/run-cbr8-round-a --prepare-only; echo "prepare rc=$?"
```

The bench round (submits three jobs; needs the owner's go-ahead):

```sh
tools/checks/run-cbr8-round-a 2>&1 | tee workarea/cbr8-round-a.log; echo "round A rc=${PIPESTATUS[0]}"
```

Then paste `workarea/cbr8-round-a.log`. A saved campaign directory can be re-checked without a new job with `tools/checks/run-cbr8-round-a --replay workarea/cbr8-round-a-XXXXXXXX`.

## 4. After round A

Results go in an evidence record. Decide, with the owner: which of rows 7 and 11 are removed; whether the shim can leave the manifests (D3 step 2); the error expectations to lock; and whether to try row 5 with MR10 under ICINT20. Round B (native objects, both generation paths, compiler libraries) and round C (IEWL) follow in that order.

## 5. First attempt, 11 December 2026 (owner-reported)

The owner ran the script on the bench. Job 3001 (seed build) passed: every step RC 0000. Job 3002 (reduced build) failed at `C03CMP`, the MR10 compile of the LEX unit with the historical unsplit reserved-word tables: `SYNTAX ERROR NEAR LINE 290: STRING TOO LONG`, then `ERROR IN COMMAND`, `'*/' MISSING` and `'$)' EXPECTED`, execution code 8. The runner stopped there, so no campaign job (CBR8RDA) was submitted and no Cambridge-compiler result exists yet.

**Finding (row 7).** MR10 rejects the unsplit literals; the split is a real MR10 limit, not a guess. The audit's reasoning was incomplete: the decoded lengths (152 and 179) are under 255, but the literals as written span 9 and 11 source lines with continuation syntax, and measure 248 and 299 characters raw (counted with `*`, newlines and indentation). MR10 evidently counts something closer to the raw text. The first literal at 248 is also rejected, so the exact counting rule was not isolated. The split stays on the MR10 seed path (retained with justification). The reduced image no longer changes LEX; it differs from the seed only in row 11.

**Repair.** Profile `cbr8` is now the `cbr7` candidate with CGA keeping `PACKSTRING` and nothing else changed; the runner and its test were updated. The seed build already passed in job 3001 and is unchanged.

## 6. Second attempt, 11 December 2026 (owner-reported)

Jobs 3003 (seed) and 3004 (reduced) built with every step RC 0000. Campaign job 3005 (CBR8RDA, about ten seconds): `ASM`, `LKED` and the three staging steps RC 0000; **all eight undemoted compiles RC 0008** (`COMPILATION FAILED`, one `COMPILATION ABORTED`); **`NB` (image without BOOTHOST) RC 0012, `ICINT20 COMPLETION CLASS=INTERPRETER ... REASON=UNSUPPORTED_INSTRUCTION`**; E1, E2 and E3 RC 0008. The compares and assemblies were bypassed. The printed workspace was 30,029 to 30,205 words with about 21,400 unused after `SB`, so the master compile did not run out of space.

What the output does and does not show:

- E2 printed `Syntax error near line 2: Input HEADERS(NOSUCH) not provided for GET`, so `HEADERS(member)` input reaches `BOOT_SOURCE` and the missing-member diagnostic works at compiler level.
- The runner printed only a few pattern-matched lines, so the cause of the syntax errors in the undemoted compiles was not captured. This is a defect in the runner's reporting, not a result.
- `NB`: exactly one module in the seed image exports G!29, G!33 and G!39, but the candidate `cambridge-compiler/source/iclib.int` also defines those globals. The dropped module may therefore have been the interpreted library rather than BOOTHOST, which would explain the unsupported instruction. This is a hypothesis; the repair makes the selection stricter and prints the module table so the next run shows it.

**Repair in this round.** The runner now (1) writes an `@@STEP name@@` marker before each compile and compare and prints the compiler's own error lines, with the echoed source line, for each step; (2) drops only a *small* module (at most 8 globals) exporting the three shim globals, and prints a table of every module's size and globals; (3) adds eight feature probes `P1` to `P8` on the seed image, each a few lines of the dialect the historical source uses and each expected to compile with RC 0: `SECTION` plus `NEEDS "$LOAD$"`, `~=`, `*C` and `*E`, `ABS`, `FLOAT` and `#` operators, `GET "HEADERS(SYNHDR)"`, a continued string literal, and two sections separated by a period. A failing probe names the construct the seed cannot parse.

## 7. Third attempt, 11 December 2026 (owner-reported): the shim finding

Jobs 3006 and 3007 (builds) RC 0000. The runner then stopped before submitting the campaign: its module table of the seed image shows 13 modules and none of them is BOOTHOST.

| Module | Records | Globals | Reading |
| --- | --- | --- | --- |
| 0 to 9 | 136 to 252 | 5 to 32 | Compiler: master BCPL, SYN, LEX, TRNA, TRNB, CGA to CGE (by order and global ranges) |
| 10 | 40 | 11 (60 to 78) | Base library |
| 11 | 43 | 20, including 6, 11 to 15, 26, 29 to 33 | Candidate ICLIB: provides UNRDCH (15), SKIPREC (26), DATE (29), WRAPOUTPUT (33) |
| 12 | 5 | 4 (21, 23, 24, 25) | The CBR.3 wrapper entries |

(The table prints the first twelve globals only; FINDPARM G!39 is not visible in module 11's truncated list. The runner now checks all five.)

**Finding.** The CBR.2 baseline image used by every CBR.2 to CBR.8 candidate **never contained `bootstrap-host.bcpl`**. The five services come from the candidate ICLIB. The earlier `NB` result (`UNSUPPORTED_INSTRUCTION`) was therefore my error: `drop_shim` removed the ICLIB, the one module matching G!29, G!33 and G!39. Only the resident production image (`CAMBBLD`, `BOOT_INTCODE(CAMBCOMP)`) still concatenates `BOOTHOST`; retiring the shim there means building the resident image with the candidate ICLIB instead, which is an install decision for CBR.9 and not made here.

**Repair.** The no-shim arm (`NB`, `CMPN`, the third staged image) is removed, since every campaign compile is already shim-free. The runner instead checks that no BOOTHOST-like module is present and that each of the five services is exported by some module, and prints which module. Campaign: 8 undemoted compiles, 8 dialect probes, 3 error probes, 4 compares, 4 assemblies.

## 8. Fourth attempt, 11 December 2026 (owner-reported): trailing blanks

Jobs 3008 and 3009 (builds) RC 0000; the shim-service check passed (all five services in module 11). Campaign job 3010 ran (14 seconds). `ASM`, `LKED`, staging and every marker step RC 0000. Results:

| Step group | RC | What the compiler printed |
| --- | --- | --- |
| `SB`, `RB` (bcpl master) | 8 | `Incorrect use of newline in a string` at line 80, then `Error in command`, at the stack-diagnostic literal that ends `option*N*` and continues on the next line; `COMPILATION FAILED` |
| `SS`, `ST`, `SC` (and the `R` arm) | 8 | `Input HEADERS(SYNHDR)`, `HEADERS(TRNHDR)` and `HEADERS(CGHDR)` `not provided for GET`; `COMPILATION ABORTED` |
| `E1`, `E2`, `E3` | 8 | observed; `E2` printed the missing-member message |
| `P1` to `P5`, `P8` | 0 | `NEEDS "$LOAD$"` with `SECTION`; `~=`; `*C` and `*E`; `ABS`; `FLOAT`, `#*`, `#+` and `FIX`; two period-separated sections: all compile |
| `P6` | 8 | `GET "HEADERS(SYNHDR)"` for an existing member: not provided |
| `P7` | 8 | continued string literal: newline in a string |
| `CMP*`, `AS*` | bypassed | |

(The owner's paste of the full table was truncated at `RB`; the `RS` to `E3` text was not seen.)

**Finding 1: trailing blanks.** The historical lexer accepts `*` immediately followed by newline as a string continuation. The source records here are FB80, so each line arrives padded with blanks. After the `*` the lexer then sees a blank, not newline, and later reports a newline inside the string. The historical runtime avoids this: DOCMEMO says that character input truncates trailing blanks by default (`TRIMINPUT`, G!20), and the native BCPLIO contract here trims trailing blanks too. ICINT20 has no such truncation (CBR.3 deferred `TRIMINPUT`). The only continued strings in the compiler source are the master's stack message (1) and the LEX word tables (17 lines in `syn`). That is exactly the master's "unlisted" split and row 7.

**Correction to section 5.** Job 3002's `STRING TOO LONG` is very probably the same effect, not an MR10 literal-length limit: nine padded lines are far beyond 255 characters. Section 5's conclusion that the split is "a real MR10 limit" is therefore unproven and probably wrong about the cause. The split is still required while the MR10 compile runs under ICINT19 with padded records, but the underlying cause is record trimming. The earlier section is kept as history.

**Finding 2: HEADERS member.** `GET "HEADERS(...)"` failed for existing members. The earlier CBR.2 member tests declared the PDS with `DSORG=PO,RECFM=FB,LRECL=80,BLKSIZE=...`. My `HEADERS` DD named the cataloged PDS without a DCB. This round adds the DCB.

**Repair and candidate.** (1) The `HEADERS` DD now carries `DCB=(DSORG=PO,RECFM=FB,LRECL=80,BLKSIZE=800)`. (2) A second, job-private interpreter `T` adds one block to `GETREC` (after the record is loaded, for generic character input only): `SDLEN` becomes the length without trailing EBCDIC blanks, so `RDCH` supplies newline there. `READREC` copies a full record and does not use `SDLEN`, so exact-record reads are unchanged. The `INTIN` image reader is untouched. (3) The campaign runs the compiles on both interpreters: on the accepted interpreter `SB`, `SS`, `RB`, `RS` and `P7` are observed (expected to fail), `ST`, `SC`, `RT`, `RC` are expected to pass; on `T` all eight undemoted compiles (`TSB` to `TRC`) and probes `Q6` and `Q7` are expected to pass, and the seed and reduced CODE are compared and the seed CODE assembled from the `T` runs.

**Decision D8 requested.** Whether ICINT20 should implement the historical trailing-blank truncation of character input as a restored runtime behavior (the interpreted counterpart of the native BCPLIO contract), with `TRIMINPUT` (G!20) left for later. Recommendation: yes, after this round shows the candidate removes the failures without changing the existing CBR.3 to CBR.7 results. The candidate in this round is private and installs nothing; any promotion into `ICINT20` and any `TRIMINPUT` allocation stay separate approvals.

## 9. Fifth attempt: job 3013 (trimming works; HEADERS and ASB repaired)

Builds 3011 and 3012 RC 0000. Campaign job 3013: `ASM`, `LKED`, `ASMT`, `LKEDT`, staging RC 0. Owner-reported results (the paste was truncated, so per-step text for `TS*`, `TR*`, `Q6` and `ASB` was not seen):

| Step group | RC | Reading |
| --- | --- | --- |
| `TSB`, `TRB`, `Q7` (trimming interpreter) | 0 | Trimming removes the continued-string failures: the master compiles on seed and reduced, and the continued-string probe compiles |
| `CMPB` | 0 | Seed and reduced master CODE are identical (not informative for row 11: the master does not use `PK370`) |
| `TSS`, `TST`, `TSC`, `TRS`, `TRT`, `TRC`, `Q6` | 8 | `GET "HEADERS(member)"` still not provided, even with the DCB |
| `ASB` | 16 | IFOX00 terminal error on the master CODE; messages were not captured |
| Accepted-interpreter compiles | 8 | As expected (padded continuation); `P1` to `P5`, `P8` still 0 |

**Cause of the HEADERS failure (agent source reading, not yet run).** `DYNFIND` in `icintv20.asm` accepts a member DD only if, after `RDJFCB`, the JFCB is `DSORG=PO` (flag `X'02'` at offset 98), `RECFM` byte `X'90'` and `BLKSIZE`/`LRECL` both `X'0050'`. `BOOT_SOURCE` is blocked at 800, and my DD override to 800 (and, without it, the label value) fails that test, so `FINDINPUT` returns 0 and the compiler prints "not provided". Every earlier member test used an unblocked PDS (`BLKSIZE=80`), which is why they passed. The member reader (`MREAD`) issues an 80-byte `READ`, so the DD cannot simply be forced to 80 over an 800-blocked dataset.

**Repair.** A new `HDR` stage copies `SYNHDR`, `TRNHDR` and `CGHDR` from `BOOT_SOURCE` with IEBGENER into a job-private `&&HDRLIB` (`DSORG=PO,RECFM=FB,LRECL=80,BLKSIZE=80`), and the `HEADERS` DD now points at it. Nothing in `BOOT_SOURCE` is changed.

**ASB.** Cause unknown. This round adds a marker per assembly step, widens the output filter to IFO/IEC/IEB/IEF/IEW message ids and storage messages, and raises the IFOX00 region from 1024K to 4000K. If RC 16 recurs, the captured IFO message will name the limit (CODE size, symbol table or work-file space).

**Next.** Rerun, and paste the whole log (`2>&1 | tee workarea/cbr8-round-a.log`) because the last paste was truncated. D8 (restoring trailing-blank truncation in ICINT20) is still open; this round's `TSB`, `TRB` and `Q7` results support it.

## 10. Sixth attempt: job 3016 (compiles pass; assembler option error)

Builds 3014 and 3015 RC 0000. The runner timed out after 120 seconds looking for the campaign job number (the banner prints when the job ends), so the report was fetched with `--replay DIR --job 3016`. Job 3016 (17.50.36 to 17.53.38) results, owner-reported:

| Step group | RC | Reading |
| --- | --- | --- |
| `ASM`, `LKED`, `ASMT`, `LKEDT`, staging, `HDR` copies | 0 | The BLKSIZE=80 header PDS was built |
| Accepted interpreter: `SB`, `SS`, `RB`, `RS` | 8 | Padded continued strings fail, as predicted; `ST`, `SC`, `RT`, `RC` RC 0 |
| `P1` to `P6`, `P8` | 0 | `GET "HEADERS(SYNHDR)"` now works |
| `P7` (accepted interpreter) | 8 | Continued string, as predicted |
| `TSB` to `TRC`, `Q6`, `Q7` (trimming interpreter) | 0 | All eight undemoted component compiles pass on seed and reduced |
| `CMPB`, `CMPS`, `CMPT`, `CMPC` | 0 | Seed and reduced CODE are identical for all four containers |
| `ASB`, `ASS`, `AST`, `ASC` | 16 | See below |

(The owner's paste was truncated after `P1`; the remaining per-step text was not seen.)

**Cause of the assembler RC 16 (agent finding).** My assemble step passed `XREF(NO)`, which is not an IFOX00 option; the repository's own profiles use `NOXREF`. All four assemblies failed for this reason, with no statements flagged. This was my error, introduced in the first round A runner. The step now uses `OBJECT,NODECK,NOLIST,NOXREF`. The 4000K region and the message capture stay.

**Reading for row 11.** Seed (`PK370`) and reduced (historical `PACKSTRING`) compiles of the cg container produce identical CODE, which is evidence for removing row 11 from the demoted-source list; the assembled objects are the next check.

**Next.** Rerun the whole campaign (about three minutes). D8 is still open; this round shows the trimming interpreter compiles every component.

## 11. Round A result: job 3019

Builds 3017 and 3018 RC 0000 (seed and reduced images; SHA256 `a98627451b61...` and `9978ada3160c...`, unchanged). Campaign job 3019 (19.27.36 to 19.30.43), runner at `main` `af2d794`, owner-reported. Every expected-0 step is RC 0000, including the four IEBCOMPR comparisons and the four IFOX00 assemblies (`ASB`, `ASS`, `AST`, `ASC`). The step-summary line "JOB RESULT: FAILURE, HIGHEST RC 0008" comes from the observed steps below, which are expected to fail or are recorded without a contract. The owner's paste was truncated after `SS`, so the runner's final verdict line and the text for later steps were not seen by the agent; the owner reported the run as passing.

| Group | Result |
| --- | --- |
| Accepted interpreter, `SB`, `SS`, `RB`, `RS`, `P7` | RC 8, as predicted (padded continued strings); `SB` and `SS` text seen: `Incorrect use of newline in a string` at lines 80 and 958 |
| Accepted interpreter, `ST`, `SC`, `RT`, `RC`, `P1` to `P6`, `P8` | RC 0 (headers staged into the BLKSIZE=80 PDS) |
| `E1`, `E2`, `E3` | RC 8, recorded as observed (`E2`: `Input HEADERS(NOSUCH) not provided for GET`) |
| Trimming interpreter, `TSB` to `TRC`, `Q6`, `Q7` | RC 0 for all |
| `CMPB`, `CMPS`, `CMPT`, `CMPC` | RC 0: seed and reduced CODE identical for the master, SYN, TRN and CG containers |
| `ASB`, `ASS`, `AST`, `ASC` | RC 0: the CODE of all four components assembles |

**What this supports.** (1) The restored (undemoted) bcpl, syn, trn and cg sources compile under the interpreted Cambridge compiler (seed and reduced images) once character input is trimmed of trailing blanks; the accepted interpreter does not do this, which is decision D8. (2) Demotion row 11 (`PACKSTRING` versus `PK370`) makes no difference to the compiled CODE of the four containers, so the row looks removable. (3) The member `GET` mechanism needs an unblocked (BLKSIZE=80) PDS; a blocked source library such as `BOOT_SOURCE` cannot be used directly. That constraint is a qualification for round B and for any installed procedure.

**Not shown.** No native compiler object was linked or run. The `HEADERS` staging, the trimming interpreter and the 60001-word PROGVEC are job-private. Component-level equality is shown by comparison of the two images; no fixed point has been attempted yet.

**Next (needs Cal).** D8 (trim in ICINT20), then round B: generate the native objects with CG370 for BCPL, SYN, LEX, TRNA, TRNB, CGA to CGE and BLIB, both generation paths, then round C (IEWL link, map, unresolved symbols).

## Revision notes

- 2026-12-11 — Claude Code (Claude Sonnet 5.5): added section 5 (first attempt, row 7 finding) and narrowed the reduced image to row 11.
- 2026-12-11 — Claude Code (Claude Sonnet 5.5): added section 6 (second attempt, jobs 3003 to 3005, runner repair).
- 2026-12-11 — Claude Code (Claude Sonnet 5.5): added section 7 (jobs 3006 and 3007; the baseline image has no BOOTHOST module) and removed the no-shim arm.
- 2026-12-11 — Claude Code (Claude Sonnet 5.5): added section 8 (jobs 3008 to 3010; trailing blanks, HEADERS DCB, trimming candidate interpreter).
- 2026-12-11 — Claude Code (Claude Sonnet 5.5): added section 9 (job 3013; HEADERS staged into a BLKSIZE=80 PDS, ASB diagnostics).
- 2026-12-11 — Claude Code (Claude Sonnet 5.5): added section 10 (job 3016; assembler option `XREF(NO)` corrected to `NOXREF`).
- 2026-12-11 — Claude Code (Claude Sonnet 5.5): added section 11 (round A result, job 3019).
