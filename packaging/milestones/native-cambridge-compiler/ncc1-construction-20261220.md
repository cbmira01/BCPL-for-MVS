# NCC.1 — Private CBRCOMP construction and link verification

**Status** — Prepared after [MAPSTORE jobs 595–596](ncc1-readiness-20261220.md). Awaiting separate owner authorization for JES.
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
