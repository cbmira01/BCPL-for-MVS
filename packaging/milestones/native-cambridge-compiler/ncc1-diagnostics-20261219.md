# NCC.1 — DATE and controlled ABORT

**Status** — Owner-reported private panel PASS, jobs 575–582. NCC.1 remains open.
**Prepared by** — ChatGPT Codex (GPT-6), 2026-12-19. Owner directed NCC.1 continuation.

The [execution contract](ncc0-execution-contract-20261218.md) requires
separate evidence for the compiler and standard handlers. This panel
isolates them before the first native compiler run. The existing
[stream panel](ncc1-io-20261219.md) remains accepted at a1707d59.

## Runtime and probes

BCPLMAIN installs G!29 DATE and BCPLSECT reserves it. The conversion
comes from the CBR.4 native-date.asmfrag with local labels renamed.
CG370 copies three words from the returned address. Compare both text
and all 12 bytes including the count. Only the four synthetic jobs
substitute a packed word for TIME DEC in the temporary assembler input.
CG370 dereferences DATE without testing for zero. A zero return for
invalid day 366 is only a service test.

Run `tools/checks/run-ncc1-diagnostics` without arguments for preparation.
Only --run submits. Use --replay with the retained directory to check
matching plans and receipts offline. All jobs use private runtime
objects and read-only bootstrap inputs. Require 12 ordered results per
job, both compiler codes zero, the selected entry and runtime sections
in the marked map, and exact diagnostic markers. Only RTEST may be nonzero.

| Job | Expected observation | RTEST RC |
| --- | --- | ---: |
| NC1DAT0 | Live DATE agrees with JES date and packed EBCDIC words | 0 |
| NC1DAT1 | Day 60 of 1900 is 1 March | 0 |
| NC1DAT2 | Day 60 of 2000 is 29 February | 0 |
| NC1DAT3 | Day 366 of 2000 is 31 December | 0 |
| NC1DAT4 | Day 366 of 2001 returns zero | 0 |
| NC1ABRTC | Distinct G!3 and G!112, compiler user completion code 37 | 16 |
| NC1ABRTF | Distinct handlers, then G!3 assigned G!112, standard user code 37 | 100 |
| NC1ABRTB | Ordinary BLIB user code 37 | 100 |

The two COMPBLIB probes append the unchanged ABORT definition from the
maintained master to a small START. They select the handler explicitly.
The ordinary probe reuses CBR.4 blib.bcpl. As in CBR.4 the standard
paths suppress MAPSTORE in the probe alone. No automatic ABEND dispatch,
full postmortem, actual F parsing, syntax failure or CBRCOMP execution
is established. Review any live date mismatch against midnight rollover.

## Remaining decisions and evidence

IOINIT unconditionally opens SYSPRINT. The master uses WRITETOLOG (G!37)
on missing SYSPRINT. BLIB also calls FINDLOG (G!36). Neither binding
is provided here. Decide the fallback destination and missing-DD behavior
before changing startup. WRTIME also requires G!28 TIME when timing is
enabled. Keep the 100-byte EXEC PARM limit, coroutine limits, compiler
frames and high-water measurements, actual bindings, all section
witnesses, GET recovery and both compilation paths open.

## Offline checks

The agent prepared eight decks and ran 24 NCC.1 unit tests including
synthetic receipts, corrupted output, missing map entries and wrong RCs.
Existing PARM and I/O deck preparation passed without target submission.

## Owner-reported MVS results

The owner ran `tools/checks/run-ncc1-diagnostics --run` at
`c808711990813d46b1f43407c29b9160f755e5fd` on Morkies.
Reports remain in `workarea/ncc1-diagnostics-4v0idib4`.
JES printed 20 DEC 26, 00.48.55 through 00.49.33. The agent checked
the supplied console transcript against the panel expectations.
The saved spool was not independently replayed.

| JOB | Probe | Observed text or result | Packed words | RTEST RC |
| --- | --- | --- | --- | ---: |
| 575 | NC1DAT0 | 20 DEC 26 matched JES | 0B4040F2 F040C4C5 C340F2F6 | 0 |
| 576 | NC1DAT1 | 1 MAR 00 | 0B404040 F140D4C1 D940F0F0 | 0 |
| 577 | NC1DAT2 | 29 FEB 00 | 0B4040F2 F940C6C5 C240F0F0 | 0 |
| 578 | NC1DAT3 | 31 DEC 00 | 0B4040F3 F140C4C5 C340F0F0 | 0 |
| 579 | NC1DAT4 | DATE UNAVAILABLE | None | 0 |
| 580 | NC1ABRTC | Distinct handlers, compiler error for user code 37 | — | 16 |
| 581 | NC1ABRTF | Distinct handlers, then standard selected, STEP ABEND USER CODE 37 | — | 100 |
| 582 | NC1ABRTB | BLIB FORMAT 42, STEP ABEND USER CODE 37 | — | 100 |

All eight jobs passed with 93 zero and three expected nonzero results
across 96 steps. All assembler summaries showed zero flagged statements
and severity zero. Panel RC 0. The probes used SYSPRINT. Actual compiler
F parsing, missing SYSPRINT and CBRCOMP execution remain unverified.

## Revision notes

- 2026-12-19 — ChatGPT Codex (GPT-6) recorded the approved campaign results.
