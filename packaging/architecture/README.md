# Architecture and contracts

- [Cambridge runtime and library nomenclature](runtime-and-library-nomenclature.md) — compiler, Core Runtime, historical BLIB Base Library, System Extensions, Standard Libraries and User/Site Libraries
- [Coroutine implementation milestone](../milestones/coroutines/milestone-implement-coroutine-support-for-native-compiler.md) — CO.0–CO.5 and [research gates](../milestones/coroutines/coroutine-research-and-design-gates.md).
- [Coroutine support design discussion](coroutine-design-discussion-20261103.md) — interpreter-hosted CHANGECO as behavioral reference and proposed native System/370 Core Runtime switching design
- [BSL scope and module design discussion](bsl-scope-and-module-design-20261103.md) — proposed Standard Library family catalog, modular linking and deferred design decisions; see the [proposed BSL milestone](../milestones/bcpl-standard-library/milestone-bcpl-standard-library.md)
- [Regression suite separation discussion](regression-suite-separation-20261103.md) — proposed independent bootstrap, extension and future BSL test reporting while preserving acceptance evidence
- [Diátaxis and semantic documentation refactoring discussion](documentation-refactoring-discussion-20261124.md) — proposed direction, not an approved implementation plan.
- [Hosted MVS integration discussion and deferred direction](hosted-mvs-integration-discussion-20261127.md) — owner-deferred GitHub Actions integration; feasibility, lifecycle, storage, security and operational control requirements.
- [Post-Documentation Refactoring development direction](post-documentation-refactoring-development-direction-20261128.md) — owner-approved priorities, deferred work and guarded-controller retirement direction.
- [Cambridge Compiler Bootstrap Restoration — approved design discussion](cambridge-compiler-bootstrap-restoration-design-discussion-20261128.md) — 17 owner-approved decisions; governing milestone and CBR.0 opening recorded separately.
- [Global Number Registry](global-number-registry.md) — historical and project global-vector assignments
- [INTCODE X-class Instruction Registry](intcode-x-class-instruction-registry.md) — retained X1–X37 semantics and owner-approved allocation control for interpreter services; no new instruction assigned.
- [Runtime contract v1](runtime-contract-v1.md) — native runtime interfaces and invariants
- [CG370 architecture notes](cg370-architecture-notes.md) — historical System/370 generator, code generation and bootstrap distinctions
- [MR10 and Cambridge runtime interface discussion](runtime-interface-conventions-and-contracts.md) — source-grounded architectural history
- [Stack-check contract](stack-check-contract.md) — accepted System/370 stack behavior

Milestone-specific contracts, including the [BCPLQSAM public interface](../milestones/qsam/bcplqsam-public-interface.md), live with the corresponding [milestone records](../milestones/README.md). Historical revisions remain accessible through Git history.
