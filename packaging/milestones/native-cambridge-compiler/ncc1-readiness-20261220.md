# NCC.1 — First native execution readiness

**Status** — OPEN. The owner requested continuation after the review. No new target authorization.
**Prepared by** — ChatGPT Codex (GPT-6), 2026-12-20

The [execution contract](ncc0-execution-contract-20261218.md) governs.
At bae542bc the owner had reported 68 passing jobs (526–587 and
589–594). JOB 588 failed JCL processing before execution. Keep the
[limits](ncc1-limits-20261219.md), [I/O](ncc1-io-20261219.md),
[diagnostic](ncc1-diagnostics-20261219.md) and [logging](ncc1-logging-20261219.md)
qualifications. The candidate has changed since those runs. Replay older
evidence at its recorded revision. CBRCOMP has never run.

## Diagnostic findings

[BCPLIO](../../../core-runtime/asm/bcplio.asm) returns the word address
of IOCTL1 for an active SYSPRINT. Historical PRINTWIDTH shifted that
handle again and read DCB fields. The maintained [BLIB](../../../core-runtime/source/blib)
now uses the primary FB132 width when present and retains 72 when absent.
Both library selections use the same change. No historical source, public
global, bootstrap object or stream interface changed.

Correction to the preliminary review: [BCPLMAIN](../../../core-runtime/asm/bcplmain.asm)
explicitly reserves MSVLOAD at G!6 word 29 and MSVFREE at word 48.
The first is an empty load list. MEMBIND publishes the second, a byte
address. [BCPLMEM](../../../bootstrap-toolchain/asm/bcplmem.asm) stores
the payload word address, total byte length including the 12-byte header,
and next byte address. No loader restoration follows. INPROGRAM and
MAPSTORE can see the primary extent. An empty load list does not make
additional statically registered sections visible to those routines.
Do not infer full backtrace coverage or use MAPSTORE as the live binding oracle.

The earlier standard-handler probes suppressed MAPSTORE. Run
`tools/checks/run-ncc1-map` without arguments for offline preparation.
Only after separate authorization, --run submits two job-private jobs.
Use --replay with the saved panel directory for offline verification.

| Job | Required target result |
| --- | --- |
| NC1MAPB | Ordinary BLIB. Check the empty load list, GETVEC(7) header and release, primary entry and pointer tests, MAPSTORE return and FINISH RC 0. |
| NC1MAPF | COMPBLIB. Select the standard handler in the probe, report user code 37, execute real MAPSTORE and STOP(100). No compiler F parsing or automatic ABEND dispatch claimed. |

Both require clean assembly, successful interpreted compilations and
link checks, six entries on a full global row, the expected G!112
distinction, numeric stack report and a primary map. Inspect the retained
reports for unexpected diagnostics. Neither measures compiler stack use.

## Construction checks and remaining work

`tools/checks/check-ncc1-compiler` checks maintained container order, GET
names, card widths, static omission of NEEDS and the nine-address table.
For future evidence, --objects DIR expects ifox/ and direct/ beneath DIR,
each with one raw binary FB80 file per section named BCPL.obj, SYN.obj,
LEX.obj, TRNA.obj, TRNB.obj, CGA.obj through CGE.obj, BLIB.obj (COMPBLIB)
and BCPLSTB.obj. Separate at END boundaries without character conversion.
It checks static witnesses and export conflicts against core reservations,
BCPLMAIN as sole compiler external, table relocations and LD bounds, and
agreement of exported owners. It does not identify every global call,
compare executable semantics or inspect live addresses.

Agent offline checks passed: 37 NCC.1 unit tests including synthetic
objects and map records, two private deck preparations and compiler input
inventory. No generated compiler objects were available for this review.

1. Verify these diagnostics and integrate the final runtime selections.
   Preserve the clean-room baseline and BOOT_OBJ. No general rerun planned.
2. After approval, freeze ICINT20G/RSTCOMP, maintained headers, dates,
   options, libraries and link order. Build checked compiler sections on
   both paths, one IFOX assembly per section. Keep COMPBLIB alone, ENTRY
   BCPL and the approved [table](ncc0-static-sections-20261217.md).
   Review raw objects, actual global references, listings, frames and IEWL maps.
3. Verify relocated addresses after registration before COMPILE, including
   all ten witnesses, distinct G!3 and G!112, and G!310 DEBUGINT. Require
   positive G!390 and detect attempted LOAD/UNLOAD. Keep MR10 G!112 MEMCPY.
   Stop before compiler entry pending separate approval.
4. Default extent 16448 minus P3000 gives upper bound 13448, consuming
   13449 words. Check minimum 5000, APTOVEC linkage, active limit, guard,
   high water and workspace margins. Exclude 64 clearance words. A larger
   root alone increases workspace with P fixed. CG370 DECKOUT uses local
   VEC 19 and WRITEREC(V,80). Confirm its actual usable root span.
5. Follow the [DD contract](ncc0-compiler-interface-20261218.md) for /LN/
   then /, independent application links and runs, raw semantic comparison,
   GET resumption and failure, stream restoration, cleanup, options, missing
   DDs and real F selection. Separate syntax RC 8 from controlled 16 and 100.
