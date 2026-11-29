# CBR.0 — Checking and counting architecture

**Project:** BCPL for MVS 3.8 Reconstruction  
**Milestone:** Cambridge Compiler Bootstrap Restoration  
**March:** CBR.0 — Architecture and Dependency Reconciliation  
**Date:** 29 November 2026 EST  
**Review baseline:** `198f6d81999ab4a7024ba6f637fbb595214f8aea`  
**Status:** Owner-approved architecture; implementation gated in CBR.7.

## 1. Historical contract and existing evidence

Refines decision 12 of the [approved design discussion](../../architecture/cambridge-compiler-bootstrap-restoration-design-discussion-20261128.md) and the [governing milestone](milestone-cambridge-compiler-bootstrap-restoration.md). Historical [compiler master](../../../richards-bcpltape/bcplib/bcpl/bcpl) distinguishes generator P (call counting plus code-site profiling) from first-phase Pnnn (workspace). [CG370](../../../richards-bcpltape/bcplib/bcpl/cg) CGSAVE, CGENTRY, CGAPPLY, GENSTKCK1/2 and INSERTCOUNT, together with [CGHDR](../../../richards-bcpltape/bcplib/bcpl/cghdr), establish these forms:

| Generator option | R11-relative entry | Inline metadata |
| --- | --- | --- |
| C | S.STKCK +60 | Full frame size in bytes |
| K | S.COUNT +20 | Zero-initialized procedure counter |
| P | S.COUNT +20 | Procedure and selected additional code-site counters |
| CK | S.STKCKCOUNT +80 | Counter followed by full frame size in bytes |
| CP | S.STKCKCOUNT +80 and S.COUNT +20 | Checked procedure entries and additional code-site counters |

The historical [BCPLCLG](../../../richards-bcpltape/sys1/userproc/bcplclg) defaults to /CK; the present bootstrap default is /N. N suppresses direct binary output, not instrumentation. COUNTFLAG controls code-site insertion; do not equate the sites with every source statement.

Retain the scope of the earlier coroutine records: [CK-B native checked-stack cases 49–52](../coroutines/co1-ck-b-native-checked-stack-production-baseline-20261112.md) reported 4/4 PASS for +60; [CK-C JOB 5342](../coroutines/co1-ck-c-jes-5342-compile-only-result-20261112.md) reported two +80 entries with /CKN; [CK-D JOB 5343](../coroutines/co1-ck-d-counting-jes-5343-compile-only-result-20261112.md) reported two +80 and five +20 sites with /CPN. These are owner-reported prior evidence at their stated scopes, not newly inspected JES logs or proof of native counting. See the [earlier design investigation](../coroutines/co1-ck-d-shared-checked-entry-and-counting-investigation-20261112.md).

## 2. Current deficiency and approved design

Current [BCPLMAIN](../../../bootstrap-toolchain/asm/bcplmain.asm) CNTIMPL (+20) skips the counter without incrementing. STKCIMP (+80) skips only one fullword and neither checks the frame nor establishes R5, leaving the frame-size word as the next instruction. Do not execute combined-mode output against that stub. STKIMPL (+60) establishes R5, validates inline frame size, checks STKLIM, restores saved R4 and advances R14. Reuse the common checked-entry logic for +80 rather than duplicate the bounds arithmetic. Reconcile full frame size, pre-check STM stores, overflow-safe arithmetic and active root/worker limits with the [native stack architecture](cbr0-native-stack-architecture-20261128.md) and accepted coroutine/BCPLAPT contract.

Implement actual inline counter accumulation in CNTIMPL and combined STKCIMP. Preserve registers, argument values, live arithmetic/condition state as required by generated code, and the correct continuation past all inline words. The old proposed skip-and-branch seam alone does not implement counting. Define exact counter overflow, rejected checked-entry accounting, storage writability and alignment in detailed CBR.7 design; the missing historical machine-code body precludes claims of exact historical behavior. Check root entry, recursion, nested calls, argument handling, coroutine activation/switch/return and ordinary code-site entry. Verify safe limits and continuation independently.

## 3. Historical reporting

Historical [BLIB MAPSTORE](../../../richards-bcpltape/bcplib/bcpl/blib), lines 243–346, recognizes the BAL instruction encoding for +20 and +80 procedure entries and reads adjacent counter words; its profile-site scan recognizes +20 with the next word as count. [DOCMEMO](../../../richards-bcpltape/km10/docmemo), A.3 G78 and B.1 register conventions, corroborates reporting of entry counts and R14 as instrumentation work register. Preserve in-image counters and historical MAPSTORE reporting instead of creating a separate profiler database. Audit current reconstructed BLIB, G52/G53 program extent, statically linked sections and safe scan bounds, including false pattern matches and actual named entry points. Do not assume the recovered main-program extent covers every statically linked section or reinstate deferred dynamic loading merely to report counters.

## 4. Acceptance and isolation

Establish permanent native regression coverage of C, K, P, CK and CP with actual IFOX/IEWL/GO/JES evidence, independently predicted procedure and code-site counts, reported MAPSTORE counts, valid stack entry and controlled overflow. Check complete metadata on both object-generation paths, stack frame invariants, active coroutine limits and unaffected uninstrumented behavior. Compare raw inline count words independently of MAPSTORE output. Preserve prior accepted evidence; do not rerun merely to re-create console summaries. Retain /N as current default; historical /CK becomes supported only after verified, and default changes require separate approval.

No implementation, new allocation, MVS submission, installation, promotion or march transition is authorized by this record.
