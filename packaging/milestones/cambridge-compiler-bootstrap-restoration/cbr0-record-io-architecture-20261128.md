# CBR.0 — Historical record-I/O architecture

**Project:** BCPL for MVS 3.8 Reconstruction  
**Milestone:** Cambridge Compiler Bootstrap Restoration  
**March:** CBR.0 — Architecture and Dependency Reconciliation  
**Date:** 28 November 2026 EST  
**Review baseline:** `8c01cff692079c0d80ee3cfcf846d5238f6a25fe`  
**Status:** Owner-approved architecture; X38/X39 remain unallocated; implementation gated in CBR.3/4.

## 1. Historical authority

Refines decision 10 of the [approved design discussion](../../architecture/cambridge-compiler-bootstrap-restoration-design-discussion-20261128.md) and the [governing milestone](milestone-cambridge-compiler-bootstrap-restoration.md). [DOCMEMO](../../../richards-bcpltape/km10/docmemo), Appendix A.2 lines 286–358, and historical LIBHDR establish these interfaces.

| Global | Service | Recovered contract |
| --- | --- | --- |
| 21 | SETWINDOW(N) | Set selected input maximum transfer size in bytes, rounded up to a multiple of four; default LRECL or block size for U/spanned records |
| 23 | N := READREC(V) | Next logical record or segment, packed four bytes per word beginning at V!0; positive count for completed nonempty record, negative count if more remains, -1 at exhaustion |
| 24 | WRITEREC(V,N) | Output ABS(N) bytes from packed vector; terminate logical record, with applicable control-character handling |
| 25 | WRITESEG(V,N) | Output ABS(N) bytes without terminating the logical record |

The vectors are not counted strings. UNRDCH affects RDCH, not READREC. DOCMEMO also specifies first-access-dependent trimming (RDCH versus READREC), TRIMINPUT, BINARYINPUT and INCONTROL/OUTCONTROL. These historical controls inform later detailed design; this record does not claim complete support. The distinction between EOF and a hypothetical one-byte partial segment, zero-length records, mixed character/record cursor semantics and error handling requires explicit reconciliation.

## 2. Compiler and historical callers

[CGD WRCARD](../../../richards-bcpltape/bcplib/bcpl/cg), lines 1454–1461, selects SYSPCH, executes WRITEREC(V,80), and reselects CODESTREAM. WRNAMECARD (lines 1476–1481) instead uses WRITEF on the same SYSPCH to emit a textual NAME card. [Compiler master](../../../richards-bcpltape/bcplib/bcpl/bcpl), lines 341–345, opens SYSPCH through FINDOUTPUT("SYSGO"). Historical [DATEMOD](../../../richards-bcpltape/km10/bcpltest/datemod), lines 41–60, reads and copies object records and recognizes exact EBCDIC TXT/header words. These establish byte-preservation and mixed-operation requirements, not a complete record-format specification.

## 3. Approved architecture

Implement READREC and WRITEREC privately within the Core Runtime stream infrastructure, maintaining selected stream identity and logical-record state. CBR.3 implements the interpreted path; CBR.4 restores native counterparts required by the constructed native Cambridge Compiler. Record transfer must preserve raw bytes (including EBCDIC target object bytes), with no ASCII/EBCDIC translation of payload. RDCH and WRCH retain their execution-environment character semantics on the same stream. In ICINT20 the text boundary performs translation; CG370 is responsible for constructing target-encoded binary data before WRITEREC, not for translating an already formed deck.

Prioritize FB80, including raw object cards and translated textual NAME cards. Then establish variable-length records, segmentation and related historical stream controls at approved scope. Investigate exact capacity, format, control-character, padding, newline, cursor, replay and failure behavior, including errors without overloading the historical EOF/segment count contract. Historical READREC lacks an explicit vector capacity argument: enforce justified storage checks and document caller responsibility without inventing a new public signature. Use the existing BCPLQSAM QSAM implementation and target evidence as technical references only, particularly separate move-mode DCB/buffer registers, RDW validation and EODAD/SYNAD. No BCPLQSAM dependency, BCEX registration or public API substitution.

## 4. Provisional INTCODE interface

Subject to the [INTCODE X-class Instruction Registry](../../architecture/intcode-x-class-instruction-registry.md) and its whole-tree/generated-deck vacancy audit and formal allocation/ABI gate:

| Candidate | Global | Operand proposal | Result proposal |
| --- | --- | --- | --- |
| X38 | READREC:23 | A = interpreted vector word address | A = historical signed byte count/EOF |
| X39 | WRITEREC:24 | A = interpreted vector word address; B = signed byte count | No BCPL function result specified |

Proposed ICINT20-compatible hand-written ICLIB entries (not changes to canonical MR10 ICLIB):

```text
23 LIP2 X38 X4 G23L23
24 LIP3 LIP2 X39 X4 G24L24
```

These follow the existing ICLIB argument order. Both preserve historical GLOBAL numbers; X38 and X39 are still unallocated and no new instruction is reserved. Before implementation, complete the registry audit, reconcile exact machine/stream effects, bounds and errors, and obtain owner approval of the final opcode/ABI allocation. Preserve X1–X37, MR10/ICINT19 and canonical MR10 ICLIB.

## 5. Independent verification

Use actual MVS datasets and real BCPL programs in isolated candidate builds. Establish exact arbitrary-byte input/output including zero, EBCDIC spaces, embedded newline-valued bytes and high-bit bytes, FB80 count and record boundaries, EOF, recoverable errors, guard words, mixed raw-record/translated-character operations, stream switching, and variable records/segments at approved scope. Compare independently produced or inspected dataset bytes, not merely a self-consistent round trip. Inspect compiler-generated direct binary ESD/TXT/RLD/END and NAME records, link via IEWL and execute representative native applications in CBR.5; preserve IFOX textual CODE and ordinary character I/O regression.

No implementation, new opcode allocation, MVS submission, installation, promotion or march transition is authorized by this record.
