# CBR.0 — Member-input architecture

**Project:** BCPL for MVS 3.8 Reconstruction  
**Milestone:** Cambridge Compiler Bootstrap Restoration  
**March:** CBR.0 — Architecture and Dependency Reconciliation  
**Date:** 28 November 2026 EST  
**Review baseline:** `a6a1f05c9609d441263710c7e99004d946f3c092`  
**Status:** Owner-approved architecture; implementation remains gated in CBR.2 and CBR.4.

## 1. Historical contract and dependency

Refines decision 13 of the [approved design discussion](../../architecture/cambridge-compiler-bootstrap-restoration-design-discussion-20261128.md) and [governing milestone](milestone-cambridge-compiler-bootstrap-restoration.md).

[DOCMEMO](../../../richards-bcpltape/km10/docmemo), Appendix A.2 lines 413–428, defines FINDINPUT:42 over DDNAME or DDNAME(MEMBER), returning an opened stream descriptor or zero. INPUTMEMBER:44 takes DDNAME and MEMBER separately and explicitly permits simultaneously open input streams for different members of one PDS. Appendix C.3 identifies DCBKMEM, the member name field for BPAM access. The missing original runtime assembler prevents claims about its exact implementation.

Historical [SYN](../../../richards-bcpltape/bcplib/bcpl/syn), lines 94–95, 883–904 and 1037–1052, owns nested GET state: parent SOURCESTREAM, LINECOUNT and CH are saved before FINDINPUT and SELECTINPUT; an included stream is closed at period or EOF and its parent restored. The runtime need not maintain a second GET stack. Preserve the compiler's existing nesting limit and diagnostics unless separately justified.

The [source-demotion inventory](cbr0-source-demotion-inventory-20261128.md) records nine member-qualified GET substitutions: HEADERS(SYNHDR) twice, HEADERS(TRNHDR) twice and HEADERS(CGHDR) five times. Remove these substitutions only on compiling hosts with verified member access; retain them on MR10/ICINT19 paths where needed.

## 2. Present behavior and evidence

- [ICINT19](../../../mr10-kit-compiler/asm/icintv19.asm) MAKENAME limits a name to eight characters, DYNFIND identifies live streams by direction and DDNAME, and each ordinary stream owns a DCB and record buffer. No member selection exists.
- Native [BCPLIO](../../../bootstrap-toolchain/asm/bcplio.asm) IONORM validates a single DDNAME; IOFINDIN/DIFIND use fixed and dynamic streams, HACTIVE keys on DDNAME and direction, and DDVERIFY uses RDJFCB. Current descriptors cannot distinguish different members of one PDS.
- [M4.2.2 JOB 7875](../../archive/core-runtime/probes/m42-pds-open/README.md) returned a handle for a read-only PDS without member selection. No GET was attempted. It is not evidence of successful PDS member data transfer or missing-member recovery. The [M4.2 scoped closure](../bcplio-dynamic-stream/Milestone-BCPLIO-dynamic-stream-M4.2-plan.md) does not establish recovery from arbitrary MVS OPEN abends.

## 3. Approved architecture

Implement private PDS member-input mechanisms in ICINT20 and native BCPLIO, exposed through historical FINDINPUT. Investigate BPAM member access using BLDL and FIND before choosing the final mechanism; verify against actual MVS 3.8J macro expansion, execution and dataset bytes. Do not claim that the access-method choice has already been verified.

Preserve ordinary DDNAME/QSAM access and its accepted identity/selection behavior. Parse the counted string with the correct execution-environment encoding, validate and normalize DDNAME and MEMBER independently, and handle malformed or missing names without disturbing an existing selected stream. Ensure distinct member-qualified identities and independent stream position, record buffer, EOF and UNRDCH state. Design for reuse by INPUTMEMBER:44 without duplicating access-method code; the timing of public G!44 exposure remains subject to demonstrated dependency and owning-march design. Resolve repeat-open semantics explicitly, especially same-member nested inclusion, without silently changing ordinary DDNAME behavior.

Use already allocated, read-only PDS DDs. No dynamic dataset allocation, PDS modification or optional BCPLQSAM dependency is required. Define recoverable lookup/open errors, ownership, closure and cleanup without promising recovery from every host abend. Coordinate logical-record handling with CBR.3.

## 4. Verification gates

In CBR.2 and CBR.4, as applicable, use isolated MVS fixtures and real BCPL probes: ordinary DDNAME regression; two distinct members of the same PDS with interleaved reads and independent positions; EOF and UNRDCH isolation; malformed name, missing DD and missing member; same-member repeat-open behavior; closure/reopen, selected parent preservation and cleanup. Compile a real nested-GET program, check actual compiler diagnostics for missing members, and compile historical member-qualified source on a capable compiling host. Preserve MR10/ICINT19 and the accepted baseline. Do not remove GET-name demotions merely because ICINT20 exists.

No implementation, MVS submission, new global or X-class allocation, installation, promotion or march transition is authorized by this record.
