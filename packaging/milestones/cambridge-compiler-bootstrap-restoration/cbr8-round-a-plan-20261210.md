# CBR.8 — Round A plan and operator script

**Project** — BCPL for MVS 3.8 Reconstruction

**Milestone** — [Cambridge Compiler Bootstrap Restoration](milestone-cambridge-compiler-bootstrap-restoration.md), march [CBR.8](cbr8-opening-20261210.md)

**Status** — Prepared; not run. Running it needs the owner's authorization of the MVS jobs listed in section 3. This record authorizes none.

**Prepared by** — Claude Code (Claude Sonnet 5.5), 10 December 2026; owner direction: "I approve D1, D6, and D7. Proceed" (10 December 2026 EST)

## 1. A second correction to the audit

The [stage 2 audit](cbr8-stage2-audit-20261210.md) called rows 5 and 10 removable. Reading the build path again shows that overstates it:

- The interpreted compiler **image** is always compiled by MR10 under ICINT19, because only MR10 produces INTCODE. ICINT19 has no member GET, so row 5 (`GET "HEADERS(x)"` mapped to DDNAMEs) cannot be removed from the image build. It can be removed only if MR10's compiler is itself run under ICINT20 with the candidate library, which no march has tried.
- Row 10 (TRNB `WRBYTE` width) is already off in the image: the CBR.2 baseline uses the four-byte TRNB.
- The demotions that MR10's dialect forces (rows 1, 2, 4, 6, 9 and the SECTION and `NEEDS` handling) are not removable from the image at all. Their removal is meaningful only for the *source the restored compiler compiles*, which is the undemoted historical source.

What round A can test, with proven machinery, is therefore: the two demotions whose reasons are about runtime or MR10 limits (row 11 `PK370`; row 7, the word-table split, was also tried and is now settled, see section 5), and the whole undemoted compiler source compiled by the interpreted compiler. Row 5 stays as is until the owner decides whether MR10 under ICINT20 is worth trying. Design note D1 and D7 are otherwise unchanged.

## 2. What round A runs

Two private MR10 build jobs, then one ICINT20 campaign job. Everything is job-private and written to `workarea/`.

| Part | What | Expected result (set before the run) |
| --- | --- | --- |
| Seed image | Baseline plus the CBR.7 CG370 candidate (`cbr7`). Same compiler as the CBR.7 evidence | MR10 steps RC 0 |
| Reduced image | `cbr8`: seed with CGA keeping the historical `PACKSTRING` (row 11). LEX is no longer changed (section 5) | MR10 steps RC 0 |
| Undemoted compiles | Each image compiles the unmodified historical `bcpl`, `syn` (SYN and LEX), `trn` (TRNA and TRNB) and `cg` (CGA to CGE) files as textual CODE (`/LN/`), headers through `GET "HEADERS(...)"` from `BOOT_SOURCE`, 60,001-word PROGVEC | Eight compiles, RC 0 |
| Object comparison | `IEBCOMPR` of seed CODE against reduced CODE for each container | RC 0 for all four. Any difference is a finding about row 11 |
| Assembly | IFOX of each seed CODE | RC 0 (severity reported) |
| Shim removed | Seed image with the module exporting G!29, G!33 and G!39 (BOOTHOST) dropped compiles `bcpl`; `IEBCOMPR` against the seed result | Compile RC 0 and identical CODE. A failure names a missing replacement service |
| Error behavior | Seed image: (E1) syntax error, (E2) `GET "HEADERS(NOSUCH)"` missing member, (E3) option `F` with the syntax error | **Observed, not asserted.** The audit found no independent oracle; the first run records actual RC and messages. They become expected values only after the owner accepts them |

Everything except the error probes has a PASS or FAIL rule in the runner.

Known limits: a compile can end in an abend that leaves later `IEBCOMPR` steps with a missing dataset (a JCL error, shown as a failed step); the `TIME=10` and 60,001-word PROGVEC choices come from earlier panels and are not known to be enough for the 2,255-line `cg` file. A resource failure is itself a result.

## 3. Operator script (WSL, from `~/Source/Repos/BCPL-for-MVS`)

Jobs submitted: two MR10 builds (job name CBR5CG) and one campaign job (CBR8RDA). All go through `dspal`. Nothing is installed.

Offline and read-only first (no MVS):

```sh
git fetch origin && git merge --ff-only origin/main
python3 tools/checks/test_cbr8_round_a.py
tools/checks/run-cbr8-round-a --prepare-only; echo "prepare rc=$?"
```

The bench round (submits three jobs; needs the owner's go-ahead):

```sh
tools/checks/run-cbr8-round-a 2>&1 | tee workarea/cbr8-round-a.log; echo "round A rc=${PIPESTATUS[0]}"
```

Then paste `workarea/cbr8-round-a.log`. A saved campaign directory can be re-checked without a new job with `tools/checks/run-cbr8-round-a --replay workarea/cbr8-round-a-XXXXXXXX`.

## 4. After round A

Results go in an evidence record. Decide, with the owner: which of rows 7 and 11 are removed; whether the shim can leave the manifests (D3 step 2); the error expectations to lock; and whether to try row 5 with MR10 under ICINT20. Round B (native objects, both generation paths, compiler libraries) and round C (IEWL) follow in that order.

## 5. First attempt, 11 December 2026 (owner-reported)

The owner ran the script on the bench. Job 3001 (seed build) passed: every step RC 0000. Job 3002 (reduced build) failed at `C03CMP`, the MR10 compile of the LEX unit with the historical unsplit reserved-word tables: `SYNTAX ERROR NEAR LINE 290: STRING TOO LONG`, then `ERROR IN COMMAND`, `'*/' MISSING` and `'$)' EXPECTED`, execution code 8. The runner stopped there, so no campaign job (CBR8RDA) was submitted and no Cambridge-compiler result exists yet.

**Finding (row 7).** MR10 rejects the unsplit literals; the split is a real MR10 limit, not a guess. The audit's reasoning was incomplete: the decoded lengths (152 and 179) are under 255, but the literals as written span 9 and 11 source lines with continuation syntax, and measure 248 and 299 characters raw (counted with `*`, newlines and indentation). MR10 evidently counts something closer to the raw text. The first literal at 248 is also rejected, so the exact counting rule was not isolated. The split stays on the MR10 seed path (retained with justification). The reduced image no longer changes LEX; it differs from the seed only in row 11.

**Repair.** Profile `cbr8` is now the `cbr7` candidate with CGA keeping `PACKSTRING` and nothing else changed; the runner and its test were updated. The seed build already passed in job 3001 and is unchanged.

## Revision notes

- 2026-12-11 — Claude Code (Claude Sonnet 5.5): added section 5 (first attempt, row 7 finding) and narrowed the reduced image to row 11.
