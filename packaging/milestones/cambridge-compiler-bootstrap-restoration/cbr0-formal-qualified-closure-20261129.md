# CBR.0 — Formal qualified closure

**Project:** BCPL for MVS 3.8 Reconstruction  
**Milestone:** Cambridge Compiler Bootstrap Restoration  
**Date:** 29 November 2026 EST  
**Acceptance baseline:** `122eb0195eb5828803d9c4e72de4d559c2647f10`  
**Disposition:** CBR.0 CLOSED (qualified); milestone OPEN; CBR.1–CBR.9 NOT STARTED.

## Owner acceptance

Following the [final architectural reconciliation and qualified closure recommendation](cbr0-final-reconciliation-and-closure-recommendation-20261129.md), the owner directed: “Close cbr0 and give me a handful prompt to open cbr1”. This accepts the architectural reconciliation and retained qualifications and authorizes formal closure. CBR.1 is deliberately left NOT STARTED for explicit opening in the next handoff; no implementation or operational authorization is implied.

## Accepted scope

The dependency and source-demotion inventories, Global Number Registry and INTCODE X-class Instruction Registry foundation, scoped full-tree lexical audit, candidate isolation architecture, independent verification strategy and reconciliation of all seventeen governing decisions and fourteen preceding CBR.0 records satisfy the architectural acceptance criteria. The [governing milestone](milestone-cambridge-compiler-bootstrap-restoration.md) and approved refinements remain authoritative. No resequencing is required.

All owning-march obligations and cross-cutting qualifications in the final reconciliation remain effective. In particular:

- The lexical audit is not a complete semantic ownership proof; generated decks, computed references and actual executable bindings require owning-march verification. DEBUGINT G!310 is permanently allocated; G!150 is reserved for FORMTREE; X38/X39 remain provisional until CBR.3.
- Historical source gaps and the separately named unlocated project charter remain qualified. Existing approved repository authorities and owner decisions govern.
- Candidate allocation, staging, recovery and promotion remain subject to the approved isolation gates. Exact incumbent binary rollback is not guaranteed.
- Preserve the accepted MR10/ICINT19 and BOOT_INTCODE environments, native regression baseline and published RC4 artifacts. No new implementation or target-system acceptance is asserted.
- Direct Git was retried during closure on 29 November 2026; github.com DNS resolution failed, RC128. Authenticated GitHub access remains functional. No DNS configuration change was made.

## Transition readiness

The next march is **CBR.1 — ICINT20 and Word Representation**. Begin after its formal opening with the [ICINT20 bootstrap architecture](cbr0-icint20-bootstrap-architecture-20261128.md), [representation audit](cbr0-global-and-word-representation-audit-20261129.md), [source-demotion inventory](cbr0-source-demotion-inventory-20261128.md), [candidate isolation](cbr0-candidate-isolation-architecture-20261129.md) and [independent verification strategy](cbr0-independent-verification-strategy-20261129.md). Inspect the preserved ICINT19 baseline; reconcile relevant representation dependencies; establish detailed storage/loading design and independent hand-written INTCODE fixtures before implementing or staging the first candidate. Obtain the appropriate approvals for design, commits, MVS operations and installation.

No MVS operation, allocation, implementation, promotion, release production or native compiler execution/self-compilation is authorized by this closure.
