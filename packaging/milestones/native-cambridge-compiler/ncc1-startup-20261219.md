# NCC.1 — Startup registration and historical frame services: first candidate

**Status** — SOURCE CANDIDATE, host checks passed, 19 December 2026 EST.
NCC.1 remains open; target verification is pending.
**Prepared by** — ChatGPT (GPT-6.2), 2026-12-19; owner authorized the
recommended batch and commit/push, not JES, devices, permanent datasets or
CBRCOMP execution.

Base revision: NCC.1 opening at `192915260469f948c280e079574bd5b6243180cc`.
The [execution contract](ncc0-execution-contract-20261218.md) and
[static section decision](ncc0-static-sections-20261217.md) govern this
work. No installed runtime or test-registry identity was changed.

## Maintained candidate

| Item | Change |
| --- | --- |
| Source ownership | core-runtime/ and native-cambridge-compiler/ now contain the first maintained candidates. Historical compiler source/headers are unchanged except for the approved single NEEDS "$LOAD$" omission in the master. Historical BLIB and LIBHDR are exact copies. |
| BCPLMAIN | Preserve the production CBR.7 counting and checked-entry implementation. Select BCPLSECT before I/O initialization and optional RGINIT. Own G!310 for DEBUGINT instead of G!150. Set G!31/32 to BCPLLEVL/BCPLLJMP. Reload START from G!1 after initialization. |
| BCPLSECT / BCPLSTB | Import main-section trailer, explicit additional-section table, then exactly one Base Library. Keep BCPLREG separate. Verify the primary owns G!1; reject duplicate addresses/global exports, malformed displacements, missing in-bounds sentinel, invalid offsets and out-of-section/misaligned export addresses. Core reservations are checked against BCPLMAIN; G!76 retains BLIB precedence. RC 16 before START on rejection. |
| LEVEL / LONGJUMP | Native LEVL returns byte-addressed caller P; LJMP validates an active root-stack ancestor and restores its frame and base before transferring to the supplied label. Invalid P/label form goes to STOP(12). The label must be a valid generated label; arbitrary label authenticity and coroutine use are not claimed. |
| Legacy baseline | No production assembly, BOOT_OBJ, installed compiler or regression source changed. The existing G!150 bootstrap fixture declarations retain their old profile. |

The section-address table contains addresses, not independently trusted
physical lengths. The importer bounds its scan using the CG370 prefix end
displacement, but the underlying object section must first be shown to be
at least that long. A target-stage object-deck/IEWL-map check must confirm
actual section boundaries and trailer geometry before allowing generated
objects to execute. Malformed synthetic probes allocate the bytes they
claim; arbitrary corrupt addresses are not a supported input domain.

## Prepared first target panel (not submitted)

The host preparer `tools/checks/prepare-ncc1-startup.py` generates
review-only, password-redacted JCL, using installed ICINT20G/RSTCOMP and
read-only BOOT_SOURCE/BOOT_OBJ. Each job builds the three private runtime
objects. Only unchanged BCPLIO, BCPLMEM, BCPLBYTE, BCPLAPT, BCPLRGS and
BCPLREG are drawn from BOOT_OBJ; neither the installed BCPLMAIN nor its
BLIB is selected. A single positive job reuses the exact private objects
and, where applicable, the same Base Library object in six independent
link/run pairs. Each negative job is separate.

| Deck | Expected result (not observed) |
| --- | --- |
| NCC1POS | Empty table, separate section call returning 73, reversed physical link order, nested LEVEL/LONGJUMP with preserved local, ordinary BLIB bindings and compiler variant bindings. Six RC 0 runs, expected distinct pass lines; cross-section also requires DEBUGINT output 73. |
| NCC1DUP | Duplicate section address; startup RC 16. |
| NCC1OWN | Competing G!150 exports; startup RC 16. |
| NCC1OFF | Negative global offset; startup RC 16. |
| NCC1ALN | Misaligned global offset; startup RC 16. |
| NCC1SEN | No bounded sentinel; startup RC 16. |
| NCC1ZERO | G!0 export; startup RC 16. |
| NCC1CORE | Unconditional Core Runtime G!310 collision; startup RC 16. |
| NCC1MISS | Unresolved NCCMISS at link-edit, nonzero link RC (4 or 8 anticipated), no run step. |

For every positive and controlled runtime-rejection deck, all build/link
prerequisites must return zero. Verify compiler completion lines as well
as step RC, actual ESD/TXT/RLD/END cards, link map, and the observed
SYSPRINT/step RC; the forbidden START marker must be absent for every
rejection. The manifest is a planned oracle, not an MVS receipt. Prior to
any authorized target execution, stage compilation/link evidence before
permitting execution and provide the operator an evidence-collection
command that uses the established JES tools. No real job card is emitted
by this host preparer.

## Agent verification (host only)

- `python3 -B tools/checks/prepare-ncc1-startup.py`: PASS, nine JCL decks.
- `python3 -B -m unittest discover -s tools/checks -p 'test_ncc1_startup.py' -v`:
  five PASS; source provenance, preserved counter/checked entry, table
  layout, equal object selection/link-order reversal, negative oracles.
- `tools/tests/check-registry`: PASS, 16 suites, 320 owned tests,
  329 references; historical references PASS (10,918 in 437 files).
- `tools/tests/run-project-regressions --check`: PASS (selection only).

No MVS assembly, compilation, link-edit or job execution performed.
These tests do not establish runnable target code.

## Remaining gates

Owner approved the job-private startup panel on 19 December 2026; see the
[build/link evidence stage](ncc1-startup-build-20261219.md). Actual target evidence remains pending. Reconcile PARMS/FINDPARM, dynamic
root sizing, APTOVEC bounds, DATE, FINDLOG/WRITETOLOG and the CBR.4
stream/record/member behavior in maintained source. Confirm actual BLIB
and COMPBLIB G!3/G!112 ownership, optional registrar interaction, CBR.7
behavior and cleanup. Then integrate and qualify the candidate, before
seeking separate permission to construct and run CBRCOMP. No installation
or march closure is requested by this record.

## Revision notes

- 2026-12-19 — ChatGPT (GPT-6.2): recorded owner approval for the staged job-private panel and linked the build-only runner record. No target results yet.
