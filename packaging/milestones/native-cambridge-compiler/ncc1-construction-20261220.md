# NCC.1 — Private CBRCOMP construction and link verification

**Status** — PASS for private construction and static checks. The owner approved one NC1BUILD submission after [MAPSTORE jobs 595–596](ncc1-readiness-20261220.md).
**Prepared by** — ChatGPT Codex (GPT-6), 2026-12-20

The owner directed construction preparation following the map campaign.
The [execution contract](ncc0-execution-contract-20261218.md) and
[static section design](ncc0-static-sections-20261217.md) apply.
No step invokes either CBRCOMP. Both SYSLMOD allocations use temporary
datasets and DISP=(NEW,DELETE). No installation or persistent MVS writes.

## NC1BUILD

One 72-step job shares the table, Core Runtime and header inputs. All
steps must complete at RC 0. Require 22 successful interpreter completions
and check assembler summaries, raw records and both IEWL maps.

| Steps | Purpose |
| ---: | --- |
| 6 | Assemble private BCPLAPT, BCPLIO, BCPLMAIN, BCPLSECT, BCPLLEV and BCPLSTB. |
| 4 | Stage maintained LIBHDR and temporary HEADERS members SYNHDR, TRNHDR and CGHDR, the latter at FB80 BLKSIZE 80. |
| 22 | Compile each section with ICINT20G/RSTCOMP and /CLN/, then assemble each CODE stream separately with IFOX00. |
| 11 | Compile the same sections with /C/ into direct SYSGO. |
| 25 | Assemble and link CBR5HEX, then dump 22 compiler/library objects and the table as unmodified FB80 records represented in hex. |
| 4 | Mark and link LFOX and LDIR separately with NCAL,LIST,XREF,MAP and ENTRY BCPL. |

Use the maintained four source containers, split at the historical section
separators on both paths for independent trailer checks. Preserve SECTION.
The static master already omits the loader dependency. Compile BLIB with
the additional ABORT:112 declaration only for COMPBLIB. Both links include
BCPL, SYN, LEX, TRNA, TRNB, CGA through CGE, this single BLIB section,
the table and five private runtime objects. Read only BCPLMEM, BCPLBYTE,
BCPLRGS and BCPLREG from BOOT_OBJ. Generator C checks compiler procedures.
The later application requests remain /LN/ and /.

## Evidence and boundaries

Run `tools/checks/run-ncc1-construction` for offline preflight. Only
`--run` submits. Keep the revision, redacted JCL, plan, printer cursor,
submission log, JES receipt and report. On failure inspect the existing
job before considering a retry. Use `--replay` with the original campaign
directory to judge a captured report offline at the same revision.

Under NC1BUILD retain LFOX.map, LDIR.map and the ifox/ and direct/
directories with raw .obj files and inventory.json. The table is dumped
once and saved with both sets. Check the section inventory, externals,
table bounds and relocation targets, trailer owners, section lengths,
entry address and unresolved references. Record section-relative exports
and offsets from the link origin. Compare checked entry offsets, names
and frame sizes between paths. Preserve the report including listings
and dates for review. Do not infer byte equivalence from these checks.

The frame scan recognizes aligned CGENTRY names and CGSAVE sequences.
It requires a checked entry at each witness. Review listings and actual
global references before startup. A largest single frame does not bound
nested calls or workspace. Live addresses after registration, overlay
prevention, stack measurements, compiler execution and application
acceptance remain separate. Obtain owner approval before advancing.

Agent offline verification at preparation: 40 NCC.1 tests passed,
including a synthetic full report and negative controls. NC1BUILD
preflight and the nine existing startup build checks passed. No JES
submission or compiler construction result is claimed.

## Owner evidence — NC1BUILD JOB 597

The owner ran the 40 offline tests and preflight on Morkies, then submitted
at `6c2d9b7db92a02db717bb2d2e624e34a771c3d4f`. Reports are under
`workarea/ncc1-construction-ozzkjj49/NC1BUILD`. JES reported 20 DEC 26
15.04.40–15.05.59, CPU 76.27 s, SRB 0.54 s. All 72 steps returned
RC 0, including LFOX and LDIR. Zero statements flagged, severity zero.
The construction runner passed with RC 0. This makes 71 passing NCC.1
jobs. No agent inspection of private spool or object files is claimed.

| Section | Exports | Checked entries | Largest frame label as printed | Words |
| --- | ---: | ---: | --- | ---: |
| BCPL | 5 | 12 | COMP | 79 |
| SYN | 22 | 31 | FORMTRE | 485 |
| LEX | 9 | 13 | D | 14 |
| TRNA | 14 | 21 | COMPILE | 630 |
| TRNB | 32 | 32 | OUTSTRI | 271 |
| CGA | 17 | 22 | CG370 | 982 |
| CGB | 27 | 30 | CGSTART | 117 |
| CGC | 14 | 16 | CGSLCTS | 30 |
| CGD | 27 | 30 | DECKOUT | 42 |
| CGE | 26 | 28 | COMPILE | 33 |
| BLIB (COMPBLIB) | 21 | 24 | WRITED | 38 |
| Total per path | 214 | 259 | | |

The runner verified 23 raw decks including the shared table and matching
static owners, export offsets and detected checked frame inventories.
No byte-equivalence, live binding, cumulative stack or execution claim.
Both temporary load modules were deleted. Next inspect effective bindings
after registration with the transfer to COMPILE removed.

## Revision notes

- 2026-12-20 — ChatGPT Codex (GPT-6) recorded owner-reported JOB 597.
