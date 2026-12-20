# NCC.1 — Live bindings before COMPILE

**Status** — Prepared. Await separate owner approval for NC1BOUND.
**Prepared by** — ChatGPT Codex (GPT-6), 2026-12-20

The owner requested the next campaign after [JOB 597](ncc1-construction-20261220.md).
Its load modules were deleted. Reconstruct the checked IFOX path alone
from maintained inputs with ICINT20G/RSTCOMP, /CLN/ and COMPBLIB.
Use the new job's raw decks and IEWL map for address expectations.
Leave production datasets and the maintained BCPLMAIN unchanged.

## Execution boundary

NC1BOUND has 51 steps. RBOUND runs the BCPL entry prefix and private
startup in temporary NC1TEST. After RGINIT, the private BCPLMAIN copy
loads the intended G!1 target and calls [NC1SNAP](../../../native-cambridge-compiler/tests/ncc1/bind.asm)
in place of the branch to COMPILE. It keeps the assembler base and goes
through STOPENT and normal cleanup. No compiler option parsing, SYSIN
compilation or code generation by NC1TEST. The /LN/ argument exercises
startup delivery only. No normal compiler load module is produced.

Run `tools/checks/run-ncc1-bindings` without arguments for preparation.
Only --run submits. Use --replay with the campaign directory for offline
review. Keep the printer cursor, submission receipt, plan, redacted JCL,
JES summary and report, LBOUND.map, ifox/ raw decks and bindings.json.
Inspect the original job before considering any retry.

## Required evidence

- All step RCs zero, clean assembler summary, eleven interpreter CODE 0
  completions and resolved IEWL map with ENTRY BCPL.
- Twelve raw objects including the table. Check the table, section
  trailers, 214 exports and 259 detected checked entries. Counts are
  compared with JOB 597. This does not compare bytes across jobs.
- One header and 70 ordered rows of ten global words. Derive relocation
  from the observed primary base and map origin. For every exported slot
  compare the observed word with relocation plus section origin plus
  trailer offset. Check the [ten witnesses](ncc0-static-sections-20261217.md),
  selected G!1, distinct G!3 and G!112 and G!310 against DEBUGINT's
  assembler address within BCPLMAIN. MR10 assignments are unaffected.
- Require positive bound CODEGEN and unchanged LOAD and UNLOAD markers.
  Test actual overlay behavior only when COMPILE is separately authorized.
- Check G!0, G!52–55, R7 against G!45, the default 16384 usable words,
  64 clearance words, guard and marker limit. Compiler high water,
  workspace margins, F behavior and startup without instrumentation remain
  open. A passing result cannot by itself authorize compiler execution.

Agent offline evidence: 43 NCC.1 tests passed including synthetic
snapshot, relocation, stack, missing-row and branch replacement checks.
No assembler or target execution evidence yet for this probe.
