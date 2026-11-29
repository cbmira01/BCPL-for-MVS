# CBR.0 — Global allocation and word-representation audit

**Project:** BCPL for MVS 3.8 Reconstruction  
**Milestone:** Cambridge Compiler Bootstrap Restoration  
**March:** CBR.0 — Architecture and Dependency Reconciliation  
**Date:** 29 November 2026 EST  
**Review baseline:** `fc25f9acb14376dfb93768dbc48eb2993fa252d9`  
**Status:** Owner-approved offline audit approach; hosted results and semantic reconciliation outstanding.

## Scope

The owner approved an isolated full-checkout audit, following the DR.5 offline verification approach, and requested updates on direct Git access. Direct Git was retested on 29 November and failed DNS resolution of github.com (RC128); the authenticated GitHub connection remains functional. Prior GitHub code search returned no results even for known references. Neither is a repository-wide vacancy proof.

Consult the [Global Number Registry](../../architecture/global-number-registry.md), [INTCODE X-class Instruction Registry](../../architecture/intcode-x-class-instruction-registry.md), [ICINT20 architecture](cbr0-icint20-bootstrap-architecture-20261128.md), [source-demotion inventory](cbr0-source-demotion-inventory-20261128.md) and governing milestone. G!310 remains the preferred DEBUGINT replacement subject to reconciliation and approval of the allocation; G!150 must be available for FORMTREE in the native compiler. Native direct offsets 600/1240 and owner-table indices 150/310, declarations, fixture and tooling dependencies all require review. Preserve historical evidence and accepted DEBUGINT behavior. Preserve MR10-local and optional package scopes; do not treat distinct executable namespaces as universal collisions.

Preserve original MR10 decks. Regenerate the ICINT20-compatible BLIBI from maintained adapted BCPL, preserve ASCII-compatible WRITEF, restore four-byte PACKSTRING and audit ICLIB and textual deck assumptions, including explicit constants and continuation records. X38/X39 remain unallocated.

## Offline evidence tool

The [audit scanner](../../../tools/checks/audit-cbr0.py) reads the exact HEAD tree using Git blob reads (not working-tree transformations). It accounts for every tree entry and scans regular UTF-8 text, including historical, archived, source, fixture, tooling, documentation and tracked deck files. Nonregular and binary/non-UTF-8 entries are individually recorded. Lexical candidates include numeric declarations/references, native storage displacements, DEBUGINT and candidate G!310, X-class operations, and word-representation terms. Recognized textual decks have slash continuations joined for matching; line numbers identify the start of the joined logical line. The scanner is intentionally overinclusive; review matches in context. It is not a BCPL/INTCODE assembler or semantic parser, and cannot prove vacancy or detect all computed references. Some deck formats are not recognized as such, but are still scanned as text. Generated/untracked decks, actual exported trailers and effective runtime ownership require additional evidence. Review exclusions.

The [read-only workflow](../../../.github/workflows/cbr0-dependency-audit.yml) runs on changes to its own audit sources or explicit dispatch. It uses pinned actions, no persisted credentials, read-only contents, bounded execution, and no MVS, release or installation operations. Reports are summary.json, coverage.jsonl and matches.jsonl, retained as a 30-day artifact. Candidate source/deck hits are also printed in the job log. Success means completion of the inventory, not successful allocation or semantic verification.

Assistant-local synthetic test: scanner self-test and end-to-end Git-tree fixture passed (five tracked entries: three scanned, one binary, one symlink). A false positive for hexadecimal #X3900 in the initial X-class matcher was corrected before the passing run. Hosted results have not yet been obtained. Audit tool blob verified against the tested source before main update.

No new global/opcode, production implementation, MVS operation, installation, promotion or march transition is authorized.
