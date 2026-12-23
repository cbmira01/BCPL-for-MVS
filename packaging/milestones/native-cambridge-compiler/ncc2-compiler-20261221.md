# NCC.2 — Compiler and library generation

**Status** — Lexer repair accepted. JOBs 614, 616 and 617 replayed. JOB 618 MVS execution passed. Owner accepted generation and aggregate inventory on 22 December 2026. Owner accepted JOB 627 generation and both NC2LIB replays on 22 December 2026. NCC.2 remains open.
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

## JOB 613 and JOB 614 — operator evidence

Revision ba88b93929164c29e8821905d60a76d1d36cca94. The MVS clock showed
22 December 2026. Both jobs used the verified JOB 606 private image.

- NC2CHARS JOB 613, 02:00:02–02:00:52, CPU 46.21 s. All 68 steps RC=0.
  Four executions passed. CODE matched on all 139 cards, with identical
  objects within each path. All 68 cross-path differences reconciled.
  Owner accepted the lexer repair and JOB 613. Retain
  `workarea/ncc2-chars-gts63ga0/NC2CHARS`.
- NC2FRONT JOB 614, 02:00:57–02:02:07, CPU 66.19 s. All 86 steps RC=0,
  including GENANT. Original host campaign RC=1. Retain
  `workarea/ncc2-compiler-y3n0az6b/NC2FRONT` unchanged. The other three
  jobs were never submitted.

| Unit | CODE cards | IFOX/direct object cards | Cross-path raw differences per pair | Native unused of 13,448 words |
| --- | ---: | ---: | ---: | ---: |
| BCPL | 2080 | 130/130 | 636 | 4591 |
| SYN | 3563 | 199/202 | 1270 | 570 |
| LEX | 2113 | 116/117 | 690 | 3823 |

IT=NT and ID=ND byte for byte for all three object pairs. Preserve the
current workspace allocation. The owner approved these explanations.

- BCPL RLD cards 128–129 account for 92 previously unclassified bytes.
  IFOX groups 13+1 entries and direct groups 7+7. Require the same
  decoded relocation multiset and validated card headers, IDs, padding
  and END, even when total deck lengths match.
- SYN +0456 and +04A0 (hex), records 21 and 23, encode LA as 41720710
  versus 41702710. LEX +126C, record 86, uses 41720711 versus 41702711.
  Both load R7 with R2 plus 1808 or 1809 respectively. Accept only those
  exact directional pairs at those sites, with no overlapping relocation.
  The existing prefix rule and relocated comparison remain in force.
- LEX CODE record 2066 columns 5 and 7–18 show the same fullword
  representation as JOB 609. Require the exact 80-byte ordered pair,
  extent, identical surrounding records and both same-path object matches.

Agent passed 51 tests and all four templates. Supplied RLD and TXT
excerpts and LEX record 2066 passed targeted checks with synthetic
surrounding data. Stubbed selection excluded NC2FRONT. Full replay
requires the operator's saved JES report and decks.

Use `tools/checks/run-ncc2-compiler --after-614 workarea/ncc2-compiler-y3n0az6b`
for offline replay. The runner verifies revision, saved plan, redacted
deck and job identity, reads the original report, writes to a fresh
directory and checks all 18 artifacts against the originals. With
separate operator authorization append `--run` to replay first and then
submit NC2TRANS, NC2GEN and NC2LIB only. Retain replayed exports for the
combined inventory. Failure stops the continuation. No new target claim.

## JOB 614 replay and JOB 615 — 22 December 2026

The operator ran a0558acbc510c20b36c738bd3606422f504c4667. JOB 614
passed offline replay, including comparison of all 18 regenerated artifacts
to the retained files. Review directory `workarea/ncc2-review614-i0dxyi9i`.
Keep the original host RC=1 on record.

NC2TRANS JOB 615 ran 13:51:07–13:52:17 MVS time, CPU 67.41 seconds.
Preserve `workarea/ncc2-compiler-bcoqrx46/NC2TRANS`. Campaign RC=1.
TRNA and TRNB completed all four compilations. Both interpreted CGA
generations succeeded. GENCNT failed RC=8 after the 10,546-word tree,
near line 476. TRNB CHECKWORKSPACE issues TRANSREPORT(145) when
DVEC+DVECS-OBUFP reaches zero or below. No FB80 comparison is claimed
for this job because the dumps were bypassed. NC2GEN and NC2LIB did
not run.

| Section | Interpreted unused of 29,992 | Implied use | Native unused of 13,448 |
| --- | ---: | ---: | ---: |
| TRNA | 18,944 | 11,048 | 2,400 |
| TRNB | 18,327 | 11,665 | 1,783 |
| CGA | 16,308 | 13,684 | GENCNT aborted |

The interpreted CGA measurement exceeds the native allocation by 236
words. This is an estimate of the deficit, not a measured native minimum.

## Approved campaign stack override

For NC2TRANS, NC2GEN and NC2LIB prefix only native generation PARMs
with `$128S# NCC.2 — Compiler and library generation

**Status** — Lexer repair accepted. JOB 614 replay passed. JOB 615 workspace retry pending. NCC.2 remains open.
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

## JOB 613 and JOB 614 — operator evidence

Revision ba88b93929164c29e8821905d60a76d1d36cca94. The MVS clock showed
22 December 2026. Both jobs used the verified JOB 606 private image.

- NC2CHARS JOB 613, 02:00:02–02:00:52, CPU 46.21 s. All 68 steps RC=0.
  Four executions passed. CODE matched on all 139 cards, with identical
  objects within each path. All 68 cross-path differences reconciled.
  Owner accepted the lexer repair and JOB 613. Retain
  `workarea/ncc2-chars-gts63ga0/NC2CHARS`.
- NC2FRONT JOB 614, 02:00:57–02:02:07, CPU 66.19 s. All 86 steps RC=0,
  including GENANT. Original host campaign RC=1. Retain
  `workarea/ncc2-compiler-y3n0az6b/NC2FRONT` unchanged. The other three
  jobs were never submitted.

| Unit | CODE cards | IFOX/direct object cards | Cross-path raw differences per pair | Native unused of 13,448 words |
| --- | ---: | ---: | ---: | ---: |
| BCPL | 2080 | 130/130 | 636 | 4591 |
| SYN | 3563 | 199/202 | 1270 | 570 |
| LEX | 2113 | 116/117 | 690 | 3823 |

IT=NT and ID=ND byte for byte for all three object pairs. Preserve the
current workspace allocation. The owner approved these explanations.

- BCPL RLD cards 128–129 account for 92 previously unclassified bytes.
  IFOX groups 13+1 entries and direct groups 7+7. Require the same
  decoded relocation multiset and validated card headers, IDs, padding
  and END, even when total deck lengths match.
- SYN +0456 and +04A0 (hex), records 21 and 23, encode LA as 41720710
  versus 41702710. LEX +126C, record 86, uses 41720711 versus 41702711.
  Both load R7 with R2 plus 1808 or 1809 respectively. Accept only those
  exact directional pairs at those sites, with no overlapping relocation.
  The existing prefix rule and relocated comparison remain in force.
- LEX CODE record 2066 columns 5 and 7–18 show the same fullword
  representation as JOB 609. Require the exact 80-byte ordered pair,
  extent, identical surrounding records and both same-path object matches.

Agent passed 51 tests and all four templates. Supplied RLD and TXT
excerpts and LEX record 2066 passed targeted checks with synthetic
surrounding data. Stubbed selection excluded NC2FRONT. Full replay
requires the operator's saved JES report and decks.

Use `tools/checks/run-ncc2-compiler --after-614 workarea/ncc2-compiler-y3n0az6b`
for offline replay. The runner verifies revision, saved plan, redacted
deck and job identity, reads the original report, writes to a fresh
directory and checks all 18 artifacts against the originals. With
separate operator authorization append `--run` to replay first and then
submit NC2TRANS, NC2GEN and NC2LIB only. Retain replayed exports for the
combined inventory. Failure stops the continuation. No new target claim.

. Core Runtime consumes the directive. Verify 32,832
published words (32,768 plus 64 clearance), workspace 29,832 after
the default P3000 reservation, positive unused count and unchanged
compiler options. Keep REGION=1024K, the Core Runtime default, compiler
sources, application campaigns and interpreted steps unchanged.
NC2FRONT retains its original 16,448 and 13,448 checks for replay.

Agent passed 51 tests. Comparing placeholder decks to a0558acb showed
no NC2FRONT changes and exactly six native PARM changes per remaining
job. Repeat the documented --after-614 procedure with the original
NC2FRONT campaign directory. Submit NC2TRANS once more and NC2GEN
and NC2LIB once each only with operator authorization. Preserve the
new workarea separately. Aggregate ownership remains pending.

## NC2TRANS JOB 616 — 22 December 2026

Operator revision ebda14119449c02329b58476c5d35dea4129b07c. JOB 614
again passed offline replay. JOB 616 ran 16:43:14–16:44:25 MVS time,
CPU 67.34 s. All 86 steps returned zero. Preserve the original host
RC=1 and `workarea/ncc2-compiler-uik340vq/NC2TRANS`. Neither NC2GEN
nor NC2LIB was submitted. The owner accepted the stack correction.

| Unit | Native used | Unused of 29,832 | IFOX/direct cards | Raw differences per cross-path pair |
| --- | ---: | ---: | ---: | ---: |
| TRNA | 11,048 | 18,784 | 140/142 | 866 |
| TRNB | 11,665 | 18,167 | 174/176 | 1,036 |
| CGA | 13,684 | 16,148 | 152/153 | 876 |

CODE matched for each unit. IT=NT and ID=ND for all objects.
The only unclassified pair of bytes was TRNA record 4 columns 46–47.
The owner approved the LA at section +008C. IFOX 41720710 and CG370
41702710 both load R7 with R2 plus 1808. Require these full instructions
in this order, without overlapping relocation, on cross-path comparisons
only. No general instruction exemption. The supplied TXT excerpts passed
the revised review with synthetic surrounding data.

Agent passed 53 offline tests. All four placeholder decks and plans
matched ebda1411. Full JOB 616 replay is pending on Morkies.
Use `tools/checks/run-ncc2-compiler --after-616 DIR614 DIR616` with
the original campaign directories in order. Append `--run` only with
operator authorization. Rebuild comparisons from each original JES report
in fresh directories and verify all 36 artifacts. Carry the six replayed
export lists into the final inventory. Submit only NC2GEN and NC2LIB.
A replay failure prevents both submissions.

## NC2GEN JOB 617 on 602c904f, 22 December 2026

The operator passed 53 tests and replayed JOBs 614 and 616 with all 36
artifacts verified. NC2GEN returned highest RC 0000. The host stopped
with RC 1 before NC2LIB. CGB passed. The owner approved two dispositions.

- CGC at +0F44, CODE record 1183, LA 7,0(1). IFOX 41710000 uses R1
  as index and CG370 41701000 uses R1 as base. Both compute the same
  address. Require this exact directional pair and no overlapping relocation.
- CGD record 2005 of 2077 in the fullword pool uses DC X'80000000'
  for IT and DC F'-2147483648' for NT. Preserve both original decks.
  Require exact padded cards, identity elsewhere and byte-identical
  IT/NT and ID/ND object pairs. Both constants encode the same fullword.

Agent passed 55 offline tests and generated the 86-step NC2LIB placeholder.
Use `--after-617 DIR614 DIR616 DIR617` to replay all three reports and
verify 54 artifacts. With operator-authorized `--run`, only NC2LIB may
follow successful replay. Include all nine saved units in the final
inventory alongside CGE and both BLIB variants. Generation evidence alone
does not establish execution or close NCC.2.

## NC2LIB JOB 618 — 22 December 2026

The operator ran c77b5668 with the pinned JOB 606 image. JOBs 614,
616 and 617 passed offline review with all 54 artifacts. NC2LIB ran
once. All 86 steps returned 0000, with zero flagged statements and
severity zero. Retain workarea/ncc2-compiler-duq2xj9o. CGE passed.
All three units had identical IT/NT CODE and exact IT/NT and ID/ND
object pairs. Cross-path raw counts per pair were 917 for CGE,
798 for COMPBLIB and 789 for BLIB. Four bytes per library pair
remained unexplained. The continuation returned 1 before inventory.

The owner approved only these additional LA sites, subject to replay
checking the original and relocated images and excluding RLD overlap.
Both units emit BLIB. Use the compilation unit to select the sites.

| Unit | Offsets | IFOX | CG370 |
| --- | --- | --- | --- |
| COMPBLIB | +04CE, +0CD2 | 41720710 | 41702710 |
| BLIB | +04B0, +0C8C | 41720710 | 41702710 |

Both forms load R7 with R2 plus X'710'. The first COMPBLIB instruction
straddles TXT cards 23 and 24. Preserve both cards and their columns.

Agent passed 57 offline NCC.2 tests and four 86-step placeholder plans.
Use `--replay-618 DIR614 DIR616 DIR617 DIR618` without --run to check
all 72 artifacts, then compiler ownership and the BLIB export sets.
Do not infer rebuilt compiler execution or march acceptance.

## Accepted aggregate replay — 22 December 2026

Operator replay on 9df0843d passed 57 tests, the JOB 606 image hash,
18 artifacts each for JOBs 614, 616, 617 and 618, and the aggregate
export inventory, RC 0. All 12 IT/NT and 12 ID/ND object pairs were
byte-identical. All 12 cross-path difference lists agreed. All 48 raw
comparisons had zero unexplained bytes. Retain the LEX and CGD CODE
qualifications and the reviewed LA and deck differences above.
The four library sites passed the relocation guards. BLIB (6944 bytes)
exports G!3 and COMPBLIB (7080 bytes) exports G!112 instead. All other
export slots agree. This accepts generation only. Rebuilt compiler
execution and convergence remain unproven.

## Post-repair NC2LIB verification — 22 December 2026

The owner approved targeted verification after [JOB 626](ncc2-visits-20261222.md).
Keep JOB 618 as the pre-repair baseline. Use the existing `--after-617`
selection with the original JOB 614, 616 and 617 directories in order.
The agent checked selection with simulated replay. Operator replay must
verify all 54 artifacts and the JOB 606 image. The template uses placeholder
INTIN. Only an explicitly authorized `--run` may submit one new NC2LIB.

Generate CGE, COMPBLIB and BLIB through IT, ID, NT and ND. Review CODE,
all raw differences, relocations, relocated bytes and aggregate exports
including G!112 versus G!3. Preserve the existing LA guards. If layout
changes, inspect the retained artifacts before changing any expectation
or considering a retry. Generation alone cannot establish convergence.

## NC2LIB JOB 627 — 22 December 2026 EST

Operator output on 378cfc4d shows 79 offline tests passed, JOBs 614,
616 and 617 replayed with 54 artifacts, and all 86 NC2LIB steps returned
0000 with no assembler diagnostics. Preserve `workarea/ncc2-compiler-wstyf727`.
CGE passed. The panel returned 1 before the aggregate export check.

In both IT-ID and NT-ND the second LA moved by 18 bytes. The owner
approved a separate comparison for the repaired source and offline replay.

| Unit | First LA | JOB 618 second LA | JOB 627 second LA | JOB 627 TXT record and columns |
| --- | --- | --- | --- | --- |
| COMPBLIB | +04CE | +0CD2 | +0CE4 | 60, 70–71 |
| BLIB | +04B0 | +0C8C | +0C9E | 59, 56–57 |

The agent checked all four supplied TXT pairs. IFOX 41720710 and direct
41702710 both compute R7 from R2 plus X'710'. Repaired comparisons require
both exact instructions without overlapping relocation and check every
original and relocated difference. JOB 618 retains its own offsets.

Run `tools/checks/run-ncc2-compiler --replay-627 DIR614 DIR616 DIR617 DIR627`
without submission. Require the exact repaired plan, job identity, report,
18 retained artifacts and aggregate inventory after the three prefix jobs.
Keep JOB 618 separate. Both replay selectors reject --run. Agent passed 81
offline NCC.2 tests and four compiler templates. No additional JES job is required.

## Owner acceptance of JOB 627 — 22 December 2026 EST

The owner supplied the WSL output on 8491e0908ef66b3250cb9dc13c71bb1815deac26
and explicitly accepted the repaired BLIB and COMPBLIB generation results.
All 81 tests passed. Both offline replays returned 0. Each checked the same
JOB 614, 616 and 617 prefix (54 artifacts) and its own 18 NC2LIB artifacts.

| NC2LIB job | BLIB bytes | COMPBLIB bytes | Raw comparisons with no unexplained bytes |
| --- | ---: | ---: | ---: |
| 618 | 6944 | 7080 | 48/48 including prefix |
| 627 | 6968 | 7104 | 48/48 including prefix |

Agent review of the transcript confirmed 12 matching cross-path difference
lists per replay. Both passed the relocation and relocated-image checks,
ten compiler sections and both export inventories. Each library grew by
24 bytes. Each exports 21 slots with G!3 in BLIB and G!112 in COMPBLIB
as the sole substitution. Retain the LEX 2066 and CGD 2005 CODE
qualifications. The original JOB 627 panel RC=1 remains part of the record.
Offline replay resolves its comparison failure. This accepts generation
only. Rebuilt compiler execution and convergence remain separate.

## Revision notes

- 2026-12-21 — ChatGPT Codex (GPT-6) recorded JOB 612 and the approved repair.
- 2026-12-21 — ChatGPT Codex (GPT-6) recorded JOB 613 acceptance, JOB 614 and replay safeguards.
- 2026-12-22 — ChatGPT Codex (GPT-6) recorded replay, failed workspace evidence and approved stack override.
- 2026-12-22 — ChatGPT Codex (GPT-6) recorded JOB 616 and guarded continuation.
- 2026-12-22 — ChatGPT Codex (GPT-6) recorded JOB 617 review and three-job replay support.
- 2026-12-22 — ChatGPT Codex (GPT-6) recorded JOB 618 and offline replay.
- 2026-12-22 — ChatGPT Codex (GPT-6) recorded accepted aggregate replay.
- 2026-12-22 — ChatGPT Codex (GPT-6) recorded owner acceptance of JOB 626 and targeted NC2LIB follow-up.
- 2026-12-22 — ChatGPT Codex (GPT-6) recorded JOB 627 and prepared offline replay.
- 2026-12-22 — ChatGPT Codex (GPT-6) recorded owner acceptance of JOB 627 and both NC2LIB replays.
