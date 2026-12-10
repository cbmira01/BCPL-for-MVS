# CBR.7 — Round B evidence

**Project** — BCPL for MVS 3.8 Reconstruction

**Milestone** — [Cambridge Compiler Bootstrap Restoration](milestone-cambridge-compiler-bootstrap-restoration.md), march [CBR.7](cbr7-opening-20261210.md)

**Status** — Evidence record (10 December 2026 EST). No further job is authorized by this record.

**Prepared by** — Claude Code (Claude Sonnet 5.5), 10 December 2026; results are owner-reported from the bench

## Method

Direct SYSGO path only (round A showed both paths identical), same job-private CG370 (`cbr7` profile) and BCPLMAIN candidates as [round A](cbr7-round-a-evidence-20261210.md). `wrap.bcpl` presets entry counter words through the routine value; `frames.bcpl` rewrites the checked-entry frame word of one procedure before a second call from the same call site, so the callee frame base W is the value measured by the first call (`4*(@X-3)`). The stack limit used is `4*(STACKEND-64)`, the runtime's STKLIM. Runner: `tools/checks/run-cbr7-round-b`. Expected outcomes were written from the design note before the run.

## Job sequence (owner-reported)

| Job | Result |
| --- | --- |
| 2522 `CBR5CG`, 2523 `CBR7RB` | Candidate build RC 0000. 16 of 18 builds passed. The two wrap builds printed the expected counter words and ended RC 12 (below). |
| 2524 `CBR5CG`, 2525 `CBR7RB` | Probe changed to reset the counters before `MAPSTORE`. Every setup, link and run step as expected (RC 0000, and RC 0036 for the six malformed-frame builds). **PASS CBR7RB JOB 2525: 18 builds, 0 problems.** |

## What jobs 2523 and 2525 establish

- **Counter wrap (K, CK).** A counter preset to `-2` and called three times read `00000001`; preset `#X7FFFFFFF` and called twice read `80000001` (no overflow trap); preset `-1` and called once read `00000000`. The counter is therefore a 32-bit word that wraps modulo 2^32 (design decision D1). Entry words were `45EB0014` (K) and `45EB0050` (CK). After resetting the counters to 1, 2 and 3, `MAPSTORE` reported them (job 2525, per build).
- **Huge frame words (C, CK).** `#X7FFFFFF0` and `#X40000000` were rejected with the printed `STACK OVERFLOW` and RC 0000 on all four builds, never reaching the accepted path. The previous signed addition could wrap and pass such values (design decision D3).
- **Exact boundary (C, CK).** The frame word was set to the limit minus W, the same minus 4, and the same plus 4. The checker verified that each frame word equalled the printed limit minus the measured W plus the offset. Limit minus W minus 4 and limit minus W exactly were accepted; limit minus W plus 4 produced `STACK OVERFLOW`. This confirms, for these builds, that equality at the limit is accepted (the reconstruction's rule; the historical rule is not recoverable) and that the measured frame layout (linkage three words, first argument at word 3) predicts the edge exactly.
- **Malformed frame words (C, CK).** Zero, 6 and the most negative word ended in the form-failure return, step RC 0036, never reaching the accepted path. The output is lost on that path (no flush), so the evidence is the return code and the absence of an abend.

## Qualification found: wide counts in MAPSTORE

In job 2523 the `MAPSTORE` line carrying `-2147483647` was cut off after the next entry name and the program ended RC 12. RC 12 is the runtime's output-buffer-full stop (`IOWFULL`, STOP(12)): the output record is 132 bytes and `MAPSTORE` budgets 23 characters per entry from `PRINTWIDTH`, which the documentation-refactoring records already describe as unreliable in native code (it assumes a DCB layout). A count of 8 or more digits, or a negative count, can therefore overflow a line. The counters themselves were correct in that run. Counts above 2^24 need a very long run or a preset counter; the historical `MAPSTORE` is preserved and is not changed. This is recorded as a qualification and a candidate item for BLIB restoration (CBR.8), not as a CBR.7 failure.

## What it does not establish

- Coroutine workers (active limits, counts per activation, switching); the CBR.4 coroutine cases use a private BCPLAPT candidate that this march did not integrate.
- An independent oracle for code-site counts (P, CP). Entry counts are verified; sites execute and `MAPSTORE` prints them, but values are not compared with a derived expectation.
- The counter of an entry that is then rejected (design decision D2): the program ends at the rejection, so it cannot be read.
- Both generation paths for the round B cases (round A covered both for the entry sequences and counts).

## Revision notes

None.
