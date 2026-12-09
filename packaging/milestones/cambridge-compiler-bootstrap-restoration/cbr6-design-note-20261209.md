# CBR.6 — Stage 1 design note: floating-point helper and verification plan

**Project** — BCPL for MVS 3.8 Reconstruction

**Milestone** — [Cambridge Compiler Bootstrap Restoration](milestone-cambridge-compiler-bootstrap-restoration.md)

**March** — CBR.6 — Floating-Point Restoration ([opening](cbr6-opening-20261209.md))

**Status** — PROPOSAL for owner decision. Source review only; no MVS evidence. No allocation, implementation or job is authorized by this note.

**Prepared by** — Claude Code (Claude Sonnet 5.5), 9 December 2026; owner direction recorded in the [opening](cbr6-opening-20261209.md)

## 1. Two separate problems

CBR.6 covers two different things, which need different evidence.

| Problem | Where it runs | What is wrong today |
| --- | --- | --- |
| **A. Generated target arithmetic** | Native applications produced by CG370 | CG370 already emits floating-point code. Nothing has proven it on MVS. No helper is involved. |
| **B. Host-side literal conversion** | READFLOAT inside the interpreted compiler (ICINT20) | `make-demoted.py` replaces the body with `CAEREPORT(-33)`, so any floating literal is a fatal compile error. MR10 cannot compile `FLOAT` and `#` operators, so the original body cannot be used there. |

Problem A needs no allocation and can start now. Problem B needs the helper ABI decided in section 4.

## 2. Source findings (CG370, `cg` and `cghdr`)

All lines are from the historical `richards-bcpltape/bcplib/bcpl/cg` and `cghdr`.

- **FLOAT (CGFLOAT, 1694–1709)** loads the integer, takes `LPR` into the next register and keeps the sign with `N` against X'80000000'. It stores the pair at `FWSP(R13)` and ORs X'4E' into the first byte, so the doubleword reads X'4E000000' with the sign, followed by the magnitude. `SDR R,R` zeroes the target and `AD R,FWSP(R13)` normalizes the sum into a long register. This is the usual unnormalized-double integer conversion. `LPR` of X'80000000' leaves X'80000000', which is read as magnitude 2^31, so FLOAT of the most negative integer should come out exact.
- **FIX (CGFIX, 1711–1722)** adds the constant X'4F08000000000000' (2^55, emitted at 805–807 with `CNOP(0,8)`) using `AD` (X'6A', normalizing), stores the long result at `FWSP` and loads the low word from `FWSP+4`. After normalization the integer part lies in that low word. My first reading was that FIX floors. A digit-level analysis of the guard-digit add says otherwise: the units digit of the sum is the guard digit, so the aligned operand loses every bit below the units digit before the add or subtract, and the result **truncates toward zero** (FIX(2.5) = 2, FIX(-2.5) = -2, FIX(-0.5) = 0). This is still a hypothesis. The host model in `tools/checks/cbr6_hfp.py` encodes it and round A1 tests it on the hardware.
- **Large or out-of-range FIX.** The low-word extraction gives wraparound with no error for |x| of 2^31 or more.
- **Precision.** FLOAT leaves a long register value, but later operators are short (`AER`, `SER`, `MER`, `DER`, `LE`, `STE`). Each short operation uses the high half and truncates without rounding. Converting a magnitude above 2^24 therefore loses low bits at the first short store or operation.
- **Workspace.** `FWSP` is 96 bytes from R13 (`cghdr` 177). `AD` and `STD` operands need doubleword alignment at that address. The CBR.0 architecture requires alignment, extent and overlap with the MVS save area, the BCPLMAIN `USERSAVE` storage and coroutine contexts to be checked. This is an unproven risk and the first thing round A must test.
- **Constants.** Numeric constants load through `LE` from the full-word constant pool (`MOVETOFR`, `FDATA`). The comparison codes (`C.FEQ` to `C.FGE`) and `FNEG`/`FABS` use `LCER`/`LPER`. All are already in CG370.

## 3. READFLOAT behavior to specify (LEX 1074–1099)

The historical routine has these properties, which the oracle must reproduce rather than "improve":

1. Digits accumulate as integers in `DECVAL` before READFLOAT (READNUMBER). A long mantissa wraps silently at 32 bits.
2. Each fractional digit does `DECVAL := DECVAL #* 10.0 #+ FLOAT N` and decrements `EXP`. Every operation truncates to short precision, so literals are **not correctly rounded**. For example 0.1 comes out as 10 divided by 100 with truncation at each step, which can differ from the correctly truncated value X'40199999'.
3. The exponent is read with READNUMBER, so an exponent of any size loops `EXP` times (`E99999999` is effectively a hang) and silent wrap is possible.
4. A malformed exponent (`1.5E`, `1.5E+`) is not diagnosed in the routine.

The CBR.6 acceptance asks for supported boundary and error behavior to be defined separately from the historical happy path. I propose that stage 3 keep the historical sequence for ordinary literals and add explicit, owner-approved limits (exponent magnitude cap and a diagnostic) only for the pathological cases, recorded as documented deviations.

## 4. Helper options for problem B

The approved architecture calls for "actual System/370 floating-point instructions" in a "narrowly scoped helper" with the ABI and any X-class allocation approved separately.

| Option | Description | Allocations | Fit to approved architecture |
| --- | --- | --- | --- |
| **B1 (recommended)** | One ICINT20 X-class instruction, proposed **X46** (X42–X45 are already allocated; X46 is the first number the registry lists as unassigned, subject to the collision audit). A = selector (FLOAT, add, multiply, divide), B = first operand, second operand at `M[P+4]` following the X37 precedent. Result in A. ICINT20 executes the real `AER`/`MER`/`DER` short ops (and the `FLOAT` conversion) on the host. A BCPL wrapper in the candidate ICLIB or BLIBI reaches it. | One X-class, one global for the wrapper (to be selected from the Global Number Registry). | Matches. Real hardware, short truncation per operation. |
| B2 | Four X-class instructions (X46–X49), one per operation, one global each. | Four plus up to four. | Matches, but widens the allocation without benefit. |
| B3 | Pure-BCPL integer emulation of the hex float operations inside the LEX derivative (no ICINT20 change, no allocation). | None. | **Departs** from the approved instruction-based design and needs an owner decision. Its merit is that no interpreter or library changes. Cost: 24×24-bit multiply and division need multi-word integer arithmetic, and it is not the hardware semantics being restored. |

My recommendation is B1. It follows the approved text, keeps one narrow ABI, and the hardware result for each helper call is what the original register-resident code produced one operation at a time. I would **not** pursue B3 unless the owner wants to avoid touching ICINT20.

Approvals needed from the owner: (1) the option, (2) permission to allocate X46 and a wrapper global after the collision audit (I will present the audit result in the stage 3 PR before assigning), and (3) the ICINT20/ICLIB candidate naming per the registry's rule that candidates are separately named until promotion.

## 5. Independent oracle and case matrix

Expected values are **not** derived from CG370 or from the helper.

1. A host reference model of System/370 short hexadecimal floating point (truncating add, multiply, divide; floor-style FIX as the hypothesis is tested) written for the repository's offline checks. It is validated, before it is trusted, by round A **assembler probes** that run the same operations with real `AER`, `MER`, `DER`, `AD` and `STE` on MVS and report the bits.
2. Literal expectations for round B come from running the historical READFLOAT operation sequence through that validated model, not from the helper.

Case families, each with an expected result and a negative or boundary partner:

| Family | Examples |
| --- | --- |
| Constants | 1.0 = X'41100000', 0.5 = X'40800000', 10.0 = X'41A00000', -1.0 = X'C1100000', 0.0 = X'00000000'; fractional, exponent and signed-exponent literals; `1E0`, `1.5E-3` |
| FLOAT | 0, 1, -1, 16, 2^24 ± 1, 2^31−1, −2^31 |
| FIX | 0.99, 2.5, -2.5, -0.5, 2^30, a value at or above 2^31 (wrap); truncation toward zero versus floor is decided by round A1 |
| Arithmetic | `#+`, `#-`, `#*`, `#/`, `#-` negation, `ABS`, chained expressions, division by zero (hardware exception behavior to observe and record) |
| Comparisons | all six operators, equal, near-equal, negative, zero |
| Storage | global, local, vector element, assignment through pointer, passing and returning floats from procedures, many live values (register pressure past the available floating registers) |
| Generation paths | every case through both textual CODE (IFOX) and direct SYSGO (IEWL) |
| Workspace | FLOAT and FIX with coroutine context and nested calls, to test `FWSP` alignment and overlap |
| Regression | integer arithmetic programs and the MR10/ICINT19 baselines unchanged |

## 6. Round plan (revised)

- **Round A needs no helper and no allocation.** It is split by dependency. A1 (assembler oracle probe, one job) runs first and validates the host model. A2 (native BCPL floating programs through CG370, both generation paths) uses the validated model for its expected values.
- **Round A scope notes.** It can be prepared now, in parallel with the decision on section 4: assembler oracle probes, native floating programs through both generation paths, workspace/alignment probes, and the reference-model validation. The owner gets one consolidated bench script, and I will signal it explicitly when it is ready.
- Stage 3 (implementation) waits for the section 4 approval and round A results.
- Round B tests literal conversion against the validated model, boundary and error cases, and integer and MR10 regression.

## 7. Qualifications

- Findings in section 2 are from source reading only. The FIX floor behavior, the `FWSP` alignment and the truncation claims are hypotheses until round A reports.
- X46 and the wrapper global are proposals. Neither is allocated, and the registry collision audit has not been performed for them.
- No statement here claims native compiler execution or self-compilation.

## Revision notes

- 9 December 2026 — Claude Code (Claude Sonnet 5.5): FIX analysis changed from floor to truncation toward zero (hypothesis); round A split into A1 and A2.
- 9 December 2026 — Claude Code (Claude Sonnet 5.5): corrected the proposed instruction from X42 to X46. The registry already allocates X42 (DATE) and X43 (WRAPOUTPUT), and X44–X45 to the CBR.3 candidate.
