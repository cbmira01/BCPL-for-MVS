# NCC.2 — Compiler and library generation

**Status** — Prepared for separate JES authorization. NCC.2 remains open.
**Prepared by** — ChatGPT Codex (GPT-6), 2026-12-21, owner direction recorded below

The owner directed continuation and authorized commit and push on
a25386abfd0eff5f20f380afa0492216b6764f0f. This implements item 3 in the
[opening](ncc2-opening-20261220.md). No MVS result claimed.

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
