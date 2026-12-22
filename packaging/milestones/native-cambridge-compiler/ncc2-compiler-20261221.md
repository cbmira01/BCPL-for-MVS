# NCC.2 — Compiler and library generation

**Status** — JOB 612 failed. Lexer repair pending target verification. NCC.2 remains open.
**Prepared by** — ChatGPT Codex (GPT-6), 2026-12-21, owner direction recorded below

The owner directed continuation and authorized commit and push on
a25386abfd0eff5f20f380afa0492216b6764f0f. This implements item 3 in the
[opening](ncc2-opening-20261220.md). The first execution is recorded below.

## Private campaign

| Job | A | B | C |
| --- | --- | --- | --- |
| NC2FRONT | BCPL | SYN | LEX |
| NC2TRANS | TRNA | TRNB | CGA |
| NC2GEN | CGB | CGC | CGD |
| NC2LIB | CGE | COMPBLIB | BLIB |

Each job builds a private CBRCOMP from the digest-checked JOB 606 image
and the NCC.1 construction inputs. Its link uses the compiler BLIB alone.
The generation steps compare the restored compiler under ICINT20G and
that private CBRCOMP. Each input has its own SYSIN and independent IFOX
assembly. Use GEN plus the column letter and IT, ID, NT or ND to locate
a compilation. ASM plus the same suffix identifies assembly on text paths.

Use /CLN/ and /C/ for the ten sections and COMPBLIB, matching checked
construction. For ordinary BLIB use /LN/ and / as in the application
campaign. Both libraries use the same BLIB source. Only COMPBLIB
appends ABORT:112 to LIBHDR. Check G!76 plus G!112 versus G!3, compare
the remaining export sets and apply the compiler ownership check when
all four jobs pass together. Preserve native workspace margins.
Four paths for each input share one job and its MVS date. Do not
normalize date changes. No new output is linked, executed or installed.
NCC.4 convergence and the separate NCC.2 generator option checks remain open.

## Evidence and operation

Run `tools/checks/run-ncc2-compiler` without arguments for offline
placeholder templates. With separate owner authorization, `--run` stages
the retained image and submits in table order, stopping at the first
failure. A job name before the option restricts the selection to one job.
Use the same selection for offline `--replay DIRECTORY` on a copy of
the campaign evidence. Preserve the original directory and investigate
before authorizing any repeat. A single job cannot verify aggregate ownership.

Each 86-step job retains the redacted deck, plan, receipt and report.
Each input gets two CODE files, four object decks and four raw JSON
comparisons after extraction. Require CODE and object identity between
compilers on each path. Retain the approved RX, ER, card and IFOX metadata
checks. For unequal deck lengths, attribute an RLD boundary change only
after matching the starting record, validating both headers, padding and
sequence fields, comparing all relocation tuples with multiplicity and
checking the shifted END. Section and relocated bytes must still pass.
Three-character section names use a blank fourth identification byte.

## Offline evidence

Agent passed 43 NCC.2 tests and four placeholder templates. Synthetic
reports exercise all twelve selections. Negative tests cover misplaced
exports, workspace failure, library selection, relocation changes, padding,
identification and END changes. Actual private image staging, JES output
volume, compiler workspace and target comparisons remain bench checks.

## NC2FRONT JOB 612 — failed evidence retained

The operator authorized the four jobs once each at
6fb863315cbbef5a0c1442214d0854d1927a7436. Morkies passed 43 tests,
the JOB 606 digest and four private templates. Preserve
`workarea/ncc2-compiler-46clxvw7/NC2FRONT` including jes.report and review.jcl.
On 21 December 21:27:55–21:28:46 MVS time, LCOMP, GENAIT, ASMAIT and
GENAID returned zero. Both interpreted compilations reported 21,135
unused workspace words out of 29,992. GENANT returned 8 on /CLN/.
Native workspace reported 4,861 unused out of 13,448. Assembler severity
was zero. Later steps including FB80 dumps were bypassed. Campaign RC=1.
NC2TRANS, NC2GEN and NC2LIB were never submitted.

The six illegal X'6A' diagnostics match the six vertical bars on master
lines 78, 190, 278, 359 (twice) and 420. Loss of the double-bar comment
on line 359 is consistent with both subsequent UNUSED diagnostics.
No equivalence result is claimed for this job.

## Approved source repair

The owner approved a compiler-only repair. ICINT20 ETOATAB accepts
Hercules input and CODE370 uses inverse CODEA for target literals.
Native BCPLIO returns the source byte. RCH in the maintained LEX section
now records the original byte for source echo and CHBUF, then maps these
five input values before token recognition, including quoted literals.

| Character | Hercules hex | Historical target hex |
| --- | --- | --- |
| Vertical bar | 6A | 4F |
| Backslash | E0 | 62 |
| Tilde | A1 | 5F |
| Left bracket | AD | 42 |
| Right bracket | BD | 43 |

Only the vertical bar failed in JOB 612. The four other aliases follow
the tables. Keep 5F as historical tilde. No new caret rule is implied.
Preserve all other values, including newline and EOF. No change to
shared I/O, historical sources, bootstrap sources or installed artifacts.

## Regression and retry

`tools/checks/run-ncc2-chars` builds one private 68-step application
template. With separate operator authorization use --run. Check OR,
both comment forms, alternate logical operators, inequality, brackets,
all five character constants, packed words 054F625F and 42430000 (hex),
and logical newline 10. STOP 81–88 identify failures. Require NC2 CHARS
PASS once per path plus existing CODE, object, map and section checks.
Only after success and authorization run the four compiler jobs in order.
Preserve each fresh workarea. Never reuse the failed folder for replay
with changed sources.

Agent passed 47 offline NCC.2 tests, compiler input/table verification
and all five placeholder templates. No target execution of this repair
claimed. The offline mapping check reads source tables and statements.
Only the MVS campaign executes the generated native lexer.

## Revision notes

- 2026-12-21 — ChatGPT Codex (GPT-6) recorded JOB 612 and the approved repair.
