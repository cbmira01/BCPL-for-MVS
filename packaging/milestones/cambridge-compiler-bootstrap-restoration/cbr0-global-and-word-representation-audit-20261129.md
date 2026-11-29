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

## Hosted audit results and owner allocation decision — 29 November 2026

[GitHub Actions run 46275020355](https://github.com/cbmira01/BCPL-for-MVS/actions/runs/46275020355), inventory job 141384207587, completed SUCCESS at `34962fcb906bb9e2365543c1a3aefda5c1ba3b9f`. Independently retrieved actual job log confirms self-test PASS, inventory and evidence-upload success. Artifact 15315404163, cbr0-dependency-audit, 592249 bytes, retained for 30 days. Downloaded ZIP SHA-256: `1fd4df3b367923f3d3bb8f3095332394577b819d5b758deb243987e24e4fd983`. Assistant inspected summary.json, coverage.jsonl and matches.jsonl locally: 2772 distinct tracked paths, 2767 scanned, 5 binary/non-UTF8 exclusions, 13706 category-match records (categories overlap).

| Category | Matching lines | Files |
| --- | ---: | ---: |
| Global declaration | 3125 | 830 |
| Global reference | 2704 | 489 |
| Global storage | 3110 | 942 |
| DEBUGINT/numeric candidates | 919 | 350 |
| Slot 310 candidate | 18 | 12 |
| X-class | 1748 | 126 |
| X-class candidate | 66 | 34 |
| Word representation | 2016 | 337 |

Reviewed all 18 slot310 matches: ten documentation lines and eight other lines (audit patterns/self-tests, checksum references); no direct conflicting compiler/runtime/deck assignment. Reviewed all 66 X-class candidate records: six source/deck lines correspond to the same intentional unsupported X38 ICINT13 MAPSTORE probe and its JCL copy (two comments and one executable instruction in each); remaining matches are documentation, probe tooling, literal output, EBCDIC byte escapes or unrelated tokens. No competing operational X38/X39 assignment was identified. Preserve `mr10-kit-compiler/tests/02-honors-thesis-and-mapstore/intcode-v13-mapstore.int`, `mr10-kit-compiler/jcl/icintv13-mapstore.jcl` and the associated negative-probe checks at their existing interpreter scope; do not run that unchanged probe as an ICINT20 unsupported-X38 test.

The five excluded paths are `richards-bcpltape/km10/docmemo`, `richards-bcpltape/mr10/b/novatcg`, `richards-bcpltape/mr10/print/manual`, `richards-bcpltape/mr10/text/charset`, and `richards-bcpltape/mr10/tripos/allspec`. Retrieved text for each was separately searched for direct 310/1240 and X38/X39 references, with none found. This is a supplementary text review, not raw-byte decoding or a semantic parser.

**Owner decision:** allocate G!310 permanently to DEBUGINT; reserve G!150 for FORMTREE. Record allocation in the Global Number Registry. Preserve existing installed baseline pending CBR.4 migration, including the accepted signed diagnostic fix. X38/X39 remain provisional until CBR.3 ABI/allocation approval. The 2016 word-representation candidates are inputs to CBR.1/2, not 2016 established defects or a completed semantic reconciliation. Review actual effective owners, computed references, generated decks, trailer entries and relevant machine-dependent library changes at the appropriate gates. No new MVS execution, implementation, promotion or march transition is authorized.

Direct Git retest on 29 November: `git ls-remote https://github.com/cbmira01/BCPL-for-MVS.git refs/heads/main` returned RC128, "Could not resolve host: github.com". The authenticated GitHub connection and hosted full-checkout workflow remain operational. Continue reporting changes to this access limitation to the owner.

**Next CBR.0 obligation:** candidate build, installation and promotion isolation, followed by independent verification/oracles and final reconciliation for owner acceptance. The separately named project charter remains unlocated.
