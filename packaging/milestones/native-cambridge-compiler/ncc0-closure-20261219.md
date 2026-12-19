# NCC.0 — Execution contract and plan

**Status** — CLOSED by owner acceptance, 19 December 2026 EST. Native Cambridge Compiler remains OPEN. NCC.1 has not opened.
**Prepared by** — ChatGPT Codex (GPT-6), 2026-12-19; owner direction/approval recorded below

The owner approved the [execution contract and acceptance matrix](ncc0-execution-contract-20261218.md) reviewed at ed30f702f8514b6e74689f7316aeaf89bfcc3127 and approved closure of NCC.0. This completes the planning gate. The contract governs D1–D9 and the NCC.0 through NCC.5 order. It supersedes preliminary recommendations where they differ.

## Exit evidence

| Requirement | Accepted record |
| --- | --- |
| Baseline and carried qualifications | [Opening](ncc0-opening-20261217.md) and [17 December clean-room evidence](../../operations/clean-room-rebuild-20261217.md). Preserve the 8826/8827 replay qualification, uninterrupted RTR.3 and later 312 PASS plus one expected SKIP separately. |
| Source and runtime ownership | [NCC and CORE organization](ncc0-source-ownership-20261217.md) and [shared Core Runtime](ncc0-core-runtime-20261217.md). One assembled runtime with separate BLIB and COMPBLIB links. |
| Entry and bindings | [Static section table](ncc0-static-sections-20261217.md) and contract D9. Verify actual exports and effective bindings. No new global allocation. |
| I/O and options | [Historical DD names and EXEC PARM](ncc0-compiler-interface-20261218.md). Preserve textual CODE and binary SYSGO. |
| Verification | Approved comparisons, independent P/CP expectations, three retained checks and permanent registry coverage in the contract. Require identical date inputs and byte-identical stage objects. Only documented non-executable linkage-editor metadata may differ in the load comparison. |

The contract review at ed30f702 recorded 70 passing offline unit tests, both CBR.7 self-tests, registry and coordinator validation. No Actions workflow ran for that revision. No new target evidence was required for planning. The temporary 19-section CBRCOMP links remain construction evidence only. Compiler execution, native compilation, self-compilation and convergence remain unproven.

## Next action

Await separate owner opening of NCC.1 — First native run. Start with isolated runtime reconciliation and the small cross-section probe before CBRCOMP. Verify the additional nine trailers, G!150 FORMTREE, G!310 DEBUGINT, G!390 CODEGEN, G!3/G!112 selection, PARMS, stack and I/O. Retain later CBR.7 fixes and protect BOOT_OBJ. No target operation, installation, release, additional commit or march opening is authorized by this closure.
