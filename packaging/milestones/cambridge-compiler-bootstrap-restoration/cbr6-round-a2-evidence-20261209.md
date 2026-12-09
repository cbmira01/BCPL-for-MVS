# CBR.6 — Round A2 evidence: native floating-point programs through CG370

**Project** — BCPL for MVS 3.8 Reconstruction

**Milestone** — [Cambridge Compiler Bootstrap Restoration](milestone-cambridge-compiler-bootstrap-restoration.md)

**March** — CBR.6 — Floating-Point Restoration ([opening](cbr6-opening-20261209.md), [design note](cbr6-design-note-20261209.md), [round A1](cbr6-round-a1-evidence-20261209.md))

**Status** — Evidence record. Round A2 PASS at its stated scope, with a CG370 candidate fix. Not an acceptance of CBR.6.

**Prepared by** — Claude Code (Claude Sonnet 5.5), 9 December 2026; target output reported by the owner

## What ran

`tools/checks/run-cbr6-native` compiles [`float-ops.bcpl`](../../../cambridge-compiler/tests/cbr6/float-ops.bcpl) and [`float-expr.bcpl`](../../../cambridge-compiler/tests/cbr6/float-expr.bcpl) with the job-private CBR.5 CG370 candidate, once through textual CODE (IFOX) and once through direct SYSGO. It links each with the existing native runtime and runs all four load modules. The programs take raw hexadecimal operands from tables and print each result. Every record is compared with the round A1 host model.

## Owner-reported target evidence

| Job | Result |
| --- | --- |
| 2489 (`CBR5CG`) | Candidate rebuild passed. `CBR6NAT` then failed offline-visible JCL: an overlong record (BCPL `//` comments over 71 columns in inline SYSIN). Fixed in PR 11. |
| 2490 (`CBR6NAT`) | Ran. FLOAT of negative integers lost the sign and IFO255 appeared. Defect diagnosed below. |
| 2491 (`CBR5CG`) | Candidate rebuilt with the `cbr6` profile (PR 12). Passed. |
| 2492 (`CBR6NAT`) | All steps passed. Both programs, on both the textual CODE and direct SYSGO paths, matched the model on every record, with completion markers seen. |

## The defect found and its cause

CGFLOAT builds the sign mask with the literal `#X80000000`. The MR10 bootstrap compile of that source lost the constant: the decimal INTCODE writer cannot represent −2^31, so the candidate's constant pool lacked the mask (read-only grep of the saved job report) and its value became 0. The textual listing path also printed −2^31 as garbage through the historical `WRITEN` (statement 490 in the report). With a zero mask every negative FLOAT lost its sign.

The fix is confined to the job-private candidate (`tools/checks/cbr5-compiler.py`, profile `cbr6`): CGD writes the mask through an expression that avoids the unrepresentable decimal, and the GENDCF listing path prints the value as `X'80000000'`. The installed compiler and the accepted CBR.5 baseline are unchanged. **Promotion of the CG370 candidate is not approved** and remains the owner's decision.

## What this establishes

- Generated native code executes the hardware add, subtract, multiply, divide, compare, negate, absolute value, FLOAT and FIX sequences with results identical to the validated model, through both generation paths, for the tested operands.
- The `FWSP` workspace used by CGFLOAT and CGFIX ran without alignment faults.
- Caution: historical decimal and number writers (`WRN`, `WRITEN`, GENDCF listing) fail on −2^31. One further literal of this kind remains, `PUTFW(#XAAAAAAAA)` (above 2^31) in checked-entry code; it is outside CBR.6 and flagged for CBR.7.

## What it does not establish

- Floating literals (READFLOAT) are not touched: the fatal stub remains the default. Round B addresses them.
- Exponent overflow, underflow, divide by zero and unnormalized operands in native code were not in the tables.

## Revision notes

None.
