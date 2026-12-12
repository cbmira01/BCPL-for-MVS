# CBR.9 — Round A evidence: bootstrap compiler hosted by ICINT20G

**Project** — BCPL for MVS 3.8 Reconstruction

**Milestone** — [Cambridge Compiler Bootstrap Restoration](milestone-cambridge-compiler-bootstrap-restoration.md), march [CBR.9](cbr9-opening-20261212.md)

**Status** — Round A PASSED (owner-reported), 12 December 2026 EST. Nothing was installed or promoted.

**Prepared by** — Claude Code (Claude Sonnet 5.5), 12 December 2026; owner direction: D1 to D8 approved as recommended, resident bootstrap path to move to `ICINT20G` ([stage 2 audit](cbr9-stage2-audit-20261212.md), section 3)

## What was run

The installed, shim-free image `CAMB_INTCODE(CBR6COMP)` under `CAMB_LOAD(ICINT20G)`, selected by the opt-in `--host icint20g` mode of `tools/bootstrap/compile-mvs` (`CAMBRIDGE_HOST=icint20g`), with options by EXEC PARM. The incumbent `BOOT_INTCODE(CAMBCOMP)` under `ICINT19` with the BOOTHOST shim was the comparison. Output of the first run: `workarea/cbr9-round-a-20261212-163910/`.

## Owner-reported results

| Step | Revision | Result |
| --- | --- | --- |
| A0 | `cd94ead` | `ICINT20G` and `CBR6COMP` present: PASS. |
| A1 | `cd94ead` | Seven fixtures (00, 01, 03, 04, 20, 100, 140; there is no fixture 60) compiled on both hosts with no failure. CODE differs only in the header `DC` block and the `ENTRY TO` comment line; 14 or 16 changed lines each; no instruction line differs. |
| A2 | `cd94ead` | `bootstrap` suite, production profile, `CAMBRIDGE_HOST=icint20g`: 146 PASS, 3 FAIL (190, 191, 192), 1 SKIP (083), RC 1. |
| A2 rerun | `c4384a7` | Cases 190, 191, 192 only, same environment: 3 PASS, RC 0, after PR 71. |

Together: 149 of 149 required bootstrap cases pass on the ICINT20G host, 083 is the expected SKIP. The 146 and the 3 were run in two invocations, not as one uninterrupted campaign (see qualifications).

## Classification of the A1 differences (agent reading of the diffs)

- **Header date.** The incumbent header holds `*UNDATED*` (`E4D5C4C1 E3C5C45C`); `ICINT20G` emits the date, `12 DEC 26` (`F1F240C4 C5C340F2 F6`). This is the restored DATE service replacing the shim's fixed string.
- **Header padding.** `X'20'` in the incumbent, `X'40'` (EBCDIC blank) under `ICINT20G`.
- **`ENTRY TO` comment.** The incumbent line carries stray trailing bytes (visible in the diffs as garbage characters); the `ICINT20G` line is clean.
- The padded option text `/N////…` converted to EXEC PARM `/N/` gave no code differences on these seven fixtures.

The sample is small, and the CG370 changes since the incumbent was built (CBR.6 sign-mask fix, float handling) are not exercised by these fixtures, so A1 does not show their absence.

## Failures found and fixed

Cases 190 to 192 run through `tools/checks/run-bootstrap-compatibility.py`, which required the `COMP` step program to be `ICINT19`. The expected program now follows `CAMBRIDGE_HOST` (PR 71). The rerun passed. This was a test-runner check, not a compiler fault. Case 191 is documented as using the actual CAMBPARM DD; on the new host the same option text is passed by EXEC PARM, so it covers the equivalent path only.

## Qualifications recorded

1. Seven fixtures were compared by CODE; the other fixtures were exercised by the suite only, not by CODE comparison.
2. The suite result was assembled from two invocations (150 cases, then 3 cases).
3. The images tested are the installed `CBR6COMP` and `ICINT20G`; no candidate under the CBR.7/CBR.8 profile was tested, and `CAMBCOMP` was not replaced.
4. `compile-mvs` in the new host mode is opt-in; the default path is unchanged and still uses the shim.

## Next

Open owner decisions: which image becomes the resident compiler (installed `CBR6COMP`, or a rebuild from the CBR.7/CBR.8 profile in round B), and how the default compile path switches. Round B (unattended clean-room reconstruction, D3) follows.

## Revision notes

- None yet.
