# CBR.6 — FLTOP helper ABI (X46, G!311)

**Project** — BCPL for MVS 3.8 Reconstruction

**March** — CBR.6 — Floating-Point Restoration ([design note](cbr6-design-note-20261209.md))

**Status** — Candidate ABI, private to the CBR.6 ICINT20 candidate and the `cbr6float` compiler candidate. Implemented and checked offline only; not yet run on MVS.

**Prepared by** — Claude Code (Claude Sonnet 5.5), 9 December 2026; allocation approved by the owner in this march ("I approve the recommended; proceed")

## Purpose

The interpreter-hosted compiler cannot execute floating-point instructions, but READFLOAT must convert decimal literals. Option B1 adds one X-class instruction, X46, and one wrapper global, G!311 `FLTOP`. The default compiler is unchanged and keeps the fatal READFLOAT stub.

## Wrapper and calling convention

ICLIB entry: `311 LIP3 LIP2 X46 X4 G311L311`. BCPL call: `FLTOP(sel, x, y)`; `sel` is in A, `x` in B, `y` at M[P+4]. The result is returned in A. The stack pointer P is range checked.

| `sel` | Operation | Result |
| ---: | --- | --- |
| 1 | FLOAT | integer x as short hexadecimal floating point, truncated (the CGFLOAT sequence) |
| 2 | ADD | x + y |
| 3 | MUL | x × y |
| 4 | DIV | x ÷ y |
| 5 | STATUS | sticky status word, then cleared |

An unknown selector sets the invalid bit and returns 0. ADD, MUL and DIV accept normalized or zero operands; an unnormalized nonzero operand sets the invalid bit and returns 0.

## Status bits

1 overflow (result clamped to the largest magnitude, sign kept), 2 divide by zero (result 0), 4 invalid operand or selector, 8 underflow flushed to true zero.

## Exact range method

Both operands move to exponent X'40' and the hardware operation runs there, so no program interrupt can occur. The helper then adds k to the result exponent (MUL k = ex + ey − 128; DIV k = ex − ey; ADD k = the larger exponent − 64) and range checks it. In ADD an exponent gap above seven digits returns the larger operand unchanged. Truncating AE, ME and DE semantics are those the hardware gives, validated by round A1. A Python model of the method matched the hardware-order model on 120,000 random cases with no mismatch.

## READFLOAT use

`READFLOAT` (compiler candidate only) builds DECVAL as `FLTOP(1, int)`, then `DECVAL*10.0 + digit` per fraction digit, scales by repeated ×10.0 or ÷10.0, and raises message 33 ("Error in number") when the exponent exceeds ±200 or the final status has overflow, divide-by-zero or invalid bits. Behavior for 61 literals and five error literals is modelled by `tools/checks/cbr6_hfp.py` and compared on MVS by `tools/checks/run-cbr6-literals`.

## Revision notes

None.
