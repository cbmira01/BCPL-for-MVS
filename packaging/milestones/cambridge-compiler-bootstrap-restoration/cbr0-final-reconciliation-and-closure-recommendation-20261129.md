# CBR.0 — Final architectural reconciliation and closure recommendation

**Project:** BCPL for MVS 3.8 Reconstruction  
**Date:** 29 November 2026 EST  
**Review baseline:** `389b6561cb45eb16e642430dd27d40577c57fc2d`  
**Disposition:** Qualified closure recommended; owner acceptance and transition not yet authorized.

## 1. Review scope and governing authorities

Reconciled the [governing milestone](milestone-cambridge-compiler-bootstrap-restoration.md), its 17 [approved architectural decisions](../../architecture/cambridge-compiler-bootstrap-restoration-design-discussion-20261128.md), and all fourteen preceding CBR.0 records at the review baseline. The [Global Number Registry](../../architecture/global-number-registry.md), [INTCODE X-class Instruction Registry](../../architecture/intcode-x-class-instruction-registry.md), [nomenclature](../../architecture/runtime-and-library-nomenclature.md), applicable test contracts, and DR.6 documentation policy retain their respective authority. This is a documentation and architectural reconciliation, not a fresh semantic audit or target acceptance campaign.

## 2. Decision reconciliation

| Decision | Approved controlling refinement(s) | Owning implementation/verification marches |
| --- | --- | --- |
| 1 — DEBUGINT relocation | [Global and word-representation audit](cbr0-global-and-word-representation-audit-20261129.md); permanent G!310, G!150 reserved for FORMTREE | CBR.4, CBR.8 |
| 2 — Compiler-specific ABORT and COMPBLIB | [Separate library variants and ABORT](cbr0-compblib-architecture-20261128.md) | CBR.2, CBR.4, CBR.8 |
| 3 — Both native object-generation pathways | [CG370 architecture](cbr0-cg370-architecture-20261128.md) | CBR.5, CBR.8 |
| 4 — Configurable stack and workspace | [ICINT20](cbr0-icint20-bootstrap-architecture-20261128.md), [native stack](cbr0-native-stack-architecture-20261128.md), [EXEC PARM](cbr0-exec-parm-architecture-20261128.md) | CBR.1, CBR.2, CBR.4, CBR.7 |
| 5 — Historical parameter handling | [EXEC PARM](cbr0-exec-parm-architecture-20261128.md) | CBR.2, CBR.4, CBR.8 |
| 6 — Floating-point support | [Narrow System/370 floating-point helpers](cbr0-floating-point-architecture-20261129.md) | CBR.6, CBR.8 |
| 7 — Reduction of source demotion | [Source demotion inventory](cbr0-source-demotion-inventory-20261128.md), floating-point and CG370 records | CBR.1/2, CBR.5/6, CBR.8 |
| 8 — Minimize MR10 compiler changes | ICINT20, source demotion and floating-point records; preserve MR10 independently | CBR.1/2, CBR.6, CBR.8 |
| 9 — ICINT20 | ICINT20 architecture: fixed assembly-time PROGVEC capacity, dynamic acquisition, four-byte packing and critical bounds checks | CBR.1 |
| 10 — Historical record I/O and allocation registries | [Record I/O](cbr0-record-io-architecture-20261128.md), global/word audit and X-class registry | CBR.3/4, CBR.5 |
| 11 — Internal ASCII representation | ICINT20, record I/O, CG370 and source demotion records | CBR.1/2/3/5 |
| 12 — Historical checking and counting options | [Checking and counting](cbr0-checking-and-counting-architecture-20261129.md) | CBR.7 |
| 13 — Historical GET and PDS member support | [Member input](cbr0-member-input-architecture-20261128.md) | CBR.2, CBR.4, CBR.8 |
| 14 — Elimination of bootstrap host shims | [Historical runtime services](cbr0-historical-runtime-services-20261128.md), EXEC PARM, member input, source demotion records | CBR.2/4/8 |
| 15 — Historical BLIBI reconstruction | ICINT20, source demotion and global/word audit records | CBR.1/2/3 |
| 16 — SECTION and NEEDS | CG370 and source demotion records | CBR.5, CBR.8 |
| 17 — Native compiler construction readiness | Governing milestone, [candidate isolation](cbr0-candidate-isolation-architecture-20261129.md), [independent verification](cbr0-independent-verification-strategy-20261129.md) | CBR.8/9 |

The approved refinements are compatible with the existing sequence. No new march identifier or resequencing is proposed. Distinguish ICINT20 fixed PROGVEC capacity, native nS stack capacity, first-phase Pnnn workspace and generator P counting; they are not interchangeable. The interpreted STANDARDABORT prerequisite belongs to CBR.2, while native library selection and runtime ABEND dispatch belong to CBR.4; compiler-dependent F verification is completed in CBR.8. The later owner-approved refinements control over earlier proposals or descriptions of the installed baseline.

## 3. CBR.0 acceptance reconciliation

| Required outcome | Disposition |
| --- | --- |
| Dependency and source-demotion inventory | Satisfied at architectural scope: 13 transformation categories and associated bootstrap dependencies, dispositions and independent tests; semantic and execution checks remain assigned below. |
| Allocation registry foundation | Satisfied: X-class registry established, global registry reconciled, G!310 permanently approved. X38/X39 remain provisional. |
| Full-tree lexical inventory | Satisfied at recorded scope: Actions run 46275020355 accounted for 2,772 tracked paths, scanned 2,767 text files, and separately inspected five historical exclusions. No direct conflicting G!310 assignment or competing operational X38/X39 use identified. Intentional ICINT13 X38 negative probe retained. The 2,016 representation candidates are not established defects. |
| Candidate build/install isolation | Satisfied architecturally by owner-approved CAMB_INTCODE addition, CAMB_OBJ/CAMB_LOAD use, BOOT_DEVOBJ native candidates, preserved MR10/ICINT19 and BOOT_INTCODE, explicit selection and promotion gates. |
| Independent verification plan | Satisfied architecturally; accepted per-march oracles, evidence and regression policy. |
| Final reconciliation and owner acceptance | Review completed at architectural scope; formal owner acceptance remains pending. |

No implementation or target verification result is implied by these dispositions. The hosted lexical audit is accepted evidence at its recorded revision, not rerun for this document.

## 4. Remaining obligations and qualifications

| Owning march | Required work before the applicable acceptance gate |
| --- | --- |
| CBR.1 | Reconcile relevant word-representation candidates before implementing affected code; establish fixed PROGVEC capacity, safe bounds, actual completion/diagnostic contract, four-byte loading/packing, controlled independent tests and compatible minimal library. Determine candidate allocation/staging details. Investigate unexplained LEX literal splitting with CBR.2. Preserve original MR10 and ICINT19. |
| CBR.2 | Complete representation-dependent BLIBI/ICLIB audit and regeneration, appropriate interpreted STANDARDABORT, internal ASCII text boundaries, parameter handling, DATE, Boolean WRAPOUTPUT, per-stream replay, SKIPREC and nested GET. Verify BPAM feasibility and repeat-open/error semantics rather than assume them. Keep justified host shims until replacements are verified. |
| CBR.3 | Approve exact READREC/WRITEREC semantics, ABI and opcode allocation after generated-deck/effective-dispatch reconciliation. Verify FB80, mixed raw/text and variable records/segments at approved scope. Preserve ICINT13 X38 negative test and choose an actually unassigned opcode for ICINT20 negative testing. |
| CBR.4 | Reconcile actual G!310/G!150 and G!3/G!112 ownership, computed references, displacements, generated trailers and executable bindings. Restore native runtime services and historical record I/O; establish COMPBLIB selection, ABEND dispatch, nS limits, APTOVEC and coroutine safety. Verify actual BCPLAPT binding and reconcile stale runtime-contract/B-APT-01 description against installed evidence. Correct incompatible WRAPOUTPUT and reconcile Regression 109 without losing valid record-boundary coverage. |
| CBR.5 | Verify actual SECTION/NEEDS and both generation paths, target encoding, options L/N, record layouts, relocations and static external references. Document justified static-build handling of unavailable $LOAD$; no fictitious loader. |
| CBR.6 | Approve floating helper ABI and any new X-class allocation; determine rounding/intermediate precision, exception behavior and host/target representation against native System/370 evidence. Preserve original MR10 and remove fatal derivative stub only after verified replacement. |
| CBR.7 | Determine exact counter/overflow and rejected-entry semantics, frame metadata and storage writability. Verify actual inline counts, MAPSTORE, C/K/P/CK/CP and coroutine boundaries. Keep /N default absent separate approval. |
| CBR.8 | Complete demotion/source provenance reconciliation and shim retirement. Restore original Cambridge expressions for native compilation where appropriate; no interpreted helper dependency in the constructed native load module. Resolve effective global/static ownership, verify interpreted F/error behavior and complete native object inventory and IEWL static linkage; no native compiler execution. |
| CBR.9 | Integrate authorized promotion and canonical unattended reconstruction, verify installed inventories and full expanded supported regression. Preserve 219 PASS / 0 FAIL / 1 expected SKIP (native 083) / 0 BLOCKED baseline and the separate historical MR10 failure at their recorded scopes. Maintain applicable documentation and recovery qualifications. |

Cross-cutting qualifications: historical BCPLMAIN assembler and COMPBLIB object are missing; exact historical implementations cannot be asserted. Generated/untracked decks and computed references were not exhaustively covered by the lexical audit; owning marches must reconcile effective ownership before affected implementation/allocation/acceptance. Persistent candidate artifacts require explicit selection and write authorization; exact incumbent binary rollback is not guaranteed under the existing recovery policy. No new public release, hosted MVS integration, native compiler execution or self-compilation is within scope.

The separately named project charter remains unlocated. A fresh recursive GitHub tree inventory at the review baseline returned 3,236 entries without truncation and no path containing “charter”; a title search of accessible Project/Library sources did not locate it. This is not proof that no charter exists. The existing approved repository authorities and owner decisions govern this qualified review.

Direct Git was actually retried on 29 November 2026: git ls-remote failed DNS resolution of github.com, RC128. Authenticated GitHub access is functional. No resolver settings were changed in this review. The isolated hosted checkout remains available for appropriate offline verification, not MVS execution.

## 5. Closure recommendation and transition

Recommend formal **CBR.0 CLOSED (qualified)**, subject to explicit owner approval of the retained qualifications. The architectural acceptance criteria are met at their stated scope; the remaining issues are detailed design and verification gates of their owning marches, not silently accepted implementation defects. No further CBR.0 MVS campaign is proposed.

After owner acceptance and separate authorization to open **CBR.1 — ICINT20 and Word Representation**, begin with the preserved ICINT19 source/deck baseline, the representation inventory and targeted storage/loading design. Establish exact candidate storage layout and independent hand-written INTCODE fixtures before implementing or staging the first ICINT20 candidate. Use private IFOX/IEWL/GO jobs when authorized. No modification of accepted MR10/ICINT19 or BOOT_INTCODE is implied.

Until that authorization: CBR.0 OPEN; CBR.1–CBR.9 NOT STARTED. No code, allocation, MVS submission, installation, promotion or release production is authorized by this record.
