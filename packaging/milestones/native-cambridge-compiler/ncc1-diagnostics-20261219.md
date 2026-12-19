# NCC.1 — DATE and controlled ABORT

**Status** — Offline preparation complete. Owner approved the eight private jobs. Results pending.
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
