# CBR.0 — Native stack architecture

**Project:** BCPL for MVS 3.8 Reconstruction  
**Milestone:** Cambridge Compiler Bootstrap Restoration  
**March:** CBR.0 — Architecture and Dependency Reconciliation  
**Date:** 28 November 2026 EST  
**Review baseline:** `8cf1becfbafbbaf5165952ea3e994b47262cf421`  
**Status:** Owner-approved architecture; implementation remains gated in CBR.4.

## 1. Governing scope

Refines decision 4 of the [approved design discussion](../../architecture/cambridge-compiler-bootstrap-restoration-design-discussion-20261128.md), the [governing milestone](milestone-cambridge-compiler-bootstrap-restoration.md) and [EXEC PARM architecture](cbr0-exec-parm-architecture-20261128.md). The owner explicitly approved nS and subsequently authorized documentation commitment. The [ICINT20 architecture](cbr0-icint20-bootstrap-architecture-20261128.md) remains unchanged.

## 2. Historical versus current storage

[DOCMEMO](../../../richards-bcpltape/km10/docmemo), Appendix A.8 and C.1, describes obtaining available region storage, returning a portion for operating-system and I/O requirements, allocating the global vector and devoting the remainder to stack. Historical nK reserves non-stack storage and affects stack capacity indirectly; nI controls marker initialization extent. Neither is a direct stack-size setting.

Current [BCPLMAIN](../../../bootstrap-toolchain/asm/bcplmain.asm) obtains 68,592 bytes using conditional GETMAIN: 2,800 bytes for G!0–699, 65,536 bytes for usable root stack, and 256 bytes for provisional clearance. STKLIM and APLIMIT are safe byte-address limits; STACKBASE:54 and STACKEND:55 are BCPL word pointers, with STACKEND including the clearance. [BCPLAPT](../../../bootstrap-toolchain/asm/bcplapt.asm) currently has the fixed APMAXN=16380 ceiling and also checks APLIMIT.

The [compiler master](../../../richards-bcpltape/bcplib/bcpl/bcpl), lines 108 and 402–408, calculates STACKSIZE=STACKEND-STACKBASE and WORKSPACESIZE=STACKSIZE-FREESTACKSIZE, defaults FREESTACKSIZE to 3000 words, and calls APTOVEC(COMP,WORKSPACESIZE) if the workspace is at least 5000 words; otherwise STOP(8). APTOVEC supplies a vector with maximum subscript N, i.e. N+1 words. Compiler workspace and call/linkage requirements must not cross the active safe limit. First-phase Pnnn is not runtime stack allocation or generator P instrumentation.

## 3. Approved architecture

- Retain conditional GETMAIN rather than reconstruct historical whole-region allocation. Preserve the 64 KiB default usable native root stack.
- Adopt **nS**, a project-specific native runtime directive (not historical): n is the usable root stack capacity in KiB (1024 bytes per unit). For example, EXEC PARM `'$256S$P3000/CK'` requests a 256 KiB usable root stack and passes P3000/CK to the application. REGION remains an independent MVS allocation constraint.
- Decode and validate before allocating; derive allocation length, stack limits, marker initialization count, high-water metadata and release length from the actual requested capacity. Keep clearance distinct from usable stack; preserve existing 256-byte clearance as the initial baseline, subject to evidence.
- Remove the fixed APMAXN capacity ceiling in favor of safe active-stack-derived checks and overflow-safe size/address arithmetic. Preserve the historical APTOVEC interface and all required frame/linkage space.
- Preserve G!54/G!55 extent semantics, STKLIM/APLIMIT distinction and existing coroutine worker allocation and context-switch contracts. Do not change ICINT20 fixed assembly-time PROGVEC sizing or MR10.
- Determine allowed capacities, rejection behavior, allocation-failure handling and diagnostic contract through CBR.4 design and MVS evidence. No implementation or capacity beyond the current accepted default is claimed.

## 4. Reconciliation and verification

Current BCPLMAIN source binds independent BCPLAPT at G!40 and initializes APLIMIT, contrary to the older [runtime contract](../../architecture/runtime-contract-v1.md) description of an internal implementation and B-APT-01. Reconcile the documentation against current accepted build/install evidence rather than asserting a deployment change from source alone. Check the current generated object and IEWL map.

Verify default and larger root allocations, malformed/out-of-range requests, insufficient REGION/GETMAIN failures, exact published bounds and marker state, successful APTOVEC above the old ceiling, boundary failure before writes/callee entry, checked recursion, cleanup, and root/worker switching with different bounds. Reconcile Regression 093's fixed-capacity assumption and preserve its overflow intent; retain Regression 120 and coroutine coverage. Measure compiler workspace, high-water usage and headroom when compiler execution is available. Reconcile historical STACKSIZE including clearance with the safe working limit, without silently changing Pnnn or published extent semantics.

No implementation, MVS submission, installation, promotion or march transition is authorized.
