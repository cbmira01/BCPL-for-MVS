# NCC.1 — Live bindings before COMPILE

**Status** — PASS on MVS through registration. COMPILE remains unexecuted.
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

## Owner-reported NC1BOUND JOB 598 — 20 December 2026

At `19f4cbbbc1dafce86a0b9bf263edcba069addc9e` the owner reported a
passing preflight and 43 offline tests, approved this job and supplied
the Morkies console results. Evidence directory on Morkies is
`workarea/ncc1-bindings-o3i063dt`. The agent did not replay the spool.

All 51 steps including LBOUND and RBOUND returned zero. No assembler
flags, severity zero, panel RC 0. JES 19.15.33–19.16.17, CPU 41.48 s,
SRB 0.39 s. The runner verified all 214 live exports. Observed addresses
are hexadecimal and specific to this load.

| Section | Observed globals |
| --- | --- |
| BCPL | G!1 000A5D3C, G!3 000A5A4C |
| SYN | G!150 000A7BFC |
| LEX | G!120 000AA0FC |
| TRNA | G!245 000ABBD8 |
| TRNB | G!220 000AD59C |
| CGA | G!390 000AFA74 |
| CGB | G!500 000B1A8C |
| CGC | G!529 000B39CC |
| CGD | G!645 000B5524 |
| CGE | G!581 000B6FC4 |
| BLIB | G!76 000B8EE0, G!112 000B90D8 |
| BCPLMAIN | DEBUGINT G!310 000BE648 |

Root 16,384 words, clearance 64 words, guard intact. The transfer to
COMPILE was removed. [First native compilation](ncc1-first-20261220.md)
requires separate owner approval.

## Revision notes

- 2026-12-20 — ChatGPT Codex (GPT-6) recorded JOB 598 at owner direction.
