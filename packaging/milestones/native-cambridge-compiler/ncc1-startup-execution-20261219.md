# NCC.1 — Startup execution

**Status** — Build evidence received. Native probe results pending.
**Prepared by** — ChatGPT (GPT-6.3 Astra), 2026-12-19. Owner approved the
job-private startup campaign and directed continuation.

## Operator evidence

The owner returned the [build panel](ncc1-startup-build-20261219.md)
at 101d8994289de2fe2fe0ebc0843d17b0379112ae, directory
`workarea/ncc1-startup-build-hcoml2ua`, panel RC 0.
All nine jobs reported zero flagged statements and assembler severity 0.

| JOB | Evidence |
| --- | --- |
| 526 | NCC1POS six private links and object checks passed |
| 527–533 | NCC1DUP, NCC1OWN, NCC1OFF, NCC1ALN, NCC1SEN, NCC1ZERO and NCC1CORE each built and linked at RC 0 |
| 534 | NCC1MISS expected unresolved external at IEWL RC 4, no executable probe |

This establishes construction. Runtime behavior remains open.

## Operator procedure

Run `tools/checks/run-ncc1-startup workarea/ncc1-startup-build-hcoml2ua --run`.
Omit --run for offline preparation. The runner validates all nine original
receipts, reconstructs inventories from the saved JES hex in scratch space
and compares saved binary files before sending anything. Keep BOOT_OBJ
unchanged from the build. Its six installed inputs are read-only and
were not individually captured as private binary objects.

The runner uses one private job per run so each rejection is isolated.
NCC1X01 through NCC1X06 expect RC 0 and the original exact probe markers,
including diagnostic 73 in both link orders. NCC1X07 through NCC1X13
follow jobs 527–533 in order and require startup RC 16 with no success
marker. Stop at the first failed verdict. Preserve all evidence.

IFOX assembles a transport utility with the original object bytes as
hexadecimal constants. RESTORE writes the concatenated decks in the
verified link order. VERIFY rereads and compares every FB80 card and
checks EOF. The pre-run checks use the original verified map, ordered
objects, QSAM comparison and current IEWL RC 0. The current map is
available for comparison only once the job report arrives. A changed
map or entry fails acceptance. The runner cannot prevent execution
based on a changed current map alone. No permanent output or CBRCOMP.

Use --replay with the execution report directory and the same build
argument for offline review of a complete panel. Do not resubmit on
an ambiguous submission. Agent verification covered 18 focused host
tests including synthetic binary roundtrip, all 13 deck shapes and
positive and rejection verdicts. IFOX assembly of the transport and
native execution require the owner bench.
