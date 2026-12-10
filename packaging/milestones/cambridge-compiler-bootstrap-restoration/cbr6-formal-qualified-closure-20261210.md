# CBR.6 — Floating-Point Restoration

**CLOSED (qualified) by owner acceptance, 9 December 2026 EST.**
[Cambridge Compiler Bootstrap Restoration](milestone-cambridge-compiler-bootstrap-restoration.md)
remains open. CBR.7 — Checking and Counting awaits its own owner opening.

**Prepared by** — Claude Code (Claude Sonnet 5.5), 10 December 2026; owner acceptance recorded below

## Owner acceptance

On 9 December 2026 EST the owner wrote "let's accept the closure, accept READFLOAT, and accept CG370 promotion." This record applies the first two. The third needs a destination and install plan the owner has not yet seen; see Promotion below.

## Accepted evidence

| MVS jobs | Accepted evidence |
| --- | --- |
| 2488 | Round A1: 1,495 of 1,495 hardware probe records match the independent host model (ABS, ADD, CMP, DIV, FIX, FLOAT, MUL, NEG, SUB). FIX truncates toward zero. See the [A1 record](cbr6-round-a1-evidence-20261209.md). |
| 2489–2492 | Round A2: native floating programs through CG370 on textual CODE and direct SYSGO. The most-negative-word constant defect was found and fixed in the job-private candidate; job 2492 matched the model on both paths. See the [A2 record](cbr6-round-a2-evidence-20261209.md). |
| 2493–2494 | Round B: helper-based READFLOAT (FLTOP, X46, G!311). 59 of 59 literals bit-exact with the model on both paths, paths identical, five bad literals rejected with message 33 and RC 8. See the [round B record](cbr6-round-b-evidence-20261210.md) and the [helper ABI](cbr6-float-helper-abi-20261209.md). |

## Accepted decisions

- X46 and global G!311 FLTOP are allocated (registries updated in PR 13).
- The helper-based READFLOAT replaces the fatal `CAEREPORT(-33)` stub for the ICINT20-hosted compiler, which provides X46. The stub is retained wherever the compiler is hosted by ICINT19, which has no X46; there the helper variant cannot run.

## Qualifications and downstream obligations

- Evidence applies to the job-private candidate compiler and ICINT20. **Installing either into a permanent dataset has not happened** and needs a plan the owner approves (Promotion below).
- Literals at or above 2^31 (`3000000000.0`, `4294967296.5`) are report-only: the helper agrees with the model, but historical intent is undetermined.
- Exponent overflow, underflow, divide by zero and unnormalized operands were exercised through the helper's literal conversion and the model, not through native generated arithmetic.
- The historical READFLOAT expressions are not restored; CBR.8 owns that.
- `PUTFW(#XAAAAAAAA)` (a literal at or above 2^31 in checked-entry code) is flagged for CBR.7.
- The decimal INTCODE writer cannot represent −2^31; the CG370 candidate works around it for one constant. The underlying writer is not changed.
- Resident `BOOT_INTCODE(CAMBCOMP)`, ICINT19 and the MR10 libraries are unchanged.

## Promotion

Performed afterwards as an additive install, by owner direction: see the [additive install record](cbr6-additive-install-20261210.md) (job 2509). The paragraph below describes the original constraints. The accepted design isolates candidates (CAMB_OBJ, CAMB_LOAD, proposed CAMB_INTCODE) from preserved production members and requires an exact artifact and destination list, provenance and a recovery qualification before any permanent write. A coherent installed set needs the X46-capable ICINT20 load module, the candidate compiler image and a way to select them; the existing `compile-mvs` hardcodes ICINT19.

## Revision notes

- 2026-12-10 — Claude Code (Claude Sonnet 5.5): drafted this record from the owner's acceptance.
- 2026-12-10 — Claude Code (Claude Sonnet 5.5): Promotion section now points to the additive install evidence.
