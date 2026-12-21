# NCC.1 — First native run

**Status** — CLOSED by owner direction on 20 December 2026 EST.
**Prepared by** — ChatGPT Codex (GPT-6), 2026-12-20

The owner approved formal closure after JOB 603. The [Native Cambridge Compiler](milestone-native-cambridge-compiler.md)
milestone stays open. NCC.2 requires a separate opening decision.

## Acceptance against the [execution contract](ncc0-execution-contract-20261218.md)

The owner ran the jobs on MVS 3.8J. Each linked record identifies the
scope of its evidence. These runs span multiple revisions. Preserve the
original workareas and replay at the corresponding revision.

| Requirement | MVS evidence and disposition |
| --- | --- |
| Ordinary and compiler startup | PASS. [Build](ncc1-startup-build-20261219.md) and [execution](ncc1-startup-execution-20261219.md), jobs 526–547, covered empty and two-section startup in both orders, BLIB and COMPBLIB, rejected registrations and unresolved linkage. [PARM](ncc1-parm-20261219.md) and [I/O](ncc1-io-20261219.md), jobs 548–574, covered stack, GET and FB80 probes. |
| Bindings and static execution | PASS. [Construction](ncc1-construction-20261220.md) and [live bindings](ncc1-bindings-20261220.md), jobs 597–598, verified 214 exports, ten witnesses and G!1 COMPILE, G!150 FORMTREE, G!310 DEBUGINT and G!390 CODEGEN. JOB 602 confirmed the static path through the master's overlay decision. No general loader tracing is claimed. |
| F and controlled ABORT | PASS. [JOB 602](ncc1-handlers-20261220.md) verified distinct G!3 and G!112 initially and equality after F. Controlled dispatch produced STOP(16) and STOP(100) with the expected diagnostics. [JOB 601](ncc1-interface-20261220.md) separately verified syntax STOP(8) with and without F. Automatic ABEND dispatch remains outside this evidence. |
| Native compilation and interface | PASS. [Jobs 599–600](ncc1-first-20261220.md) compiled NCCEMPTY through /LN/ with IFOX and direct / SYSGO. Both linked independently and printed NCC1 EMPTY TABLE PASS. JOB 601 passed all eight interface cases, including GET resumption, missing inputs and output, and option diagnostics. |

## Limits of acceptance

- [JOB 603](ncc1-workspace-20261220.md) confirmed the 5,000 upper-bound threshold.
  JOB 602 measured 14,637 words before dispatch, leaving 1,747 of 16,384 usable
  words for that instrumented workload. The 64 clearance words stay reserved.
  TRNUNUSED does not establish the minimum across phases. Keep the defaults.
- Retain the [diagnostics](ncc1-diagnostics-20261219.md), [logging](ncc1-logging-20261219.md),
  [limits](ncc1-limits-20261219.md) and [MAPSTORE](ncc1-readiness-20261220.md)
  qualifications from jobs 575–587 and 589–596. A primary map cannot establish
  coverage of all static sections. Preserve the earlier JOB 524 and 525
  investigations and JOB 588 JCL rejection alongside the successful retries.
- The owner accepted functional equivalence for NCCEMPTY. The 120-byte sections
  differ in two bytes of one equivalent instruction encoding. Relocations match.
  Preserve historical CG370. Restored versus native comparison and stage
  convergence remain separate questions. No production installation occurred.

## Handoff

NCC.2 — Equivalence with the restored compiler remains unopened.
Start with matched inputs and options, retain raw output, explain differences
by section and offset, and derive independent P and CP expectations before
execution. See the contract for both output paths and the complete fixture set.
