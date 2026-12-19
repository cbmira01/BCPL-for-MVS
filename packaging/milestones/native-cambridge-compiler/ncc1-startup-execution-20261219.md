# NCC.1 — Startup execution

**Status** — Startup panel PASS on MVS. NCC.1 remains OPEN.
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
positive and rejection verdicts. Target evidence follows.

## Operator evidence from native execution

On 19 December 2026 the owner ran b18cd7b9d0c8960fa49140f0e5c599a1cc927a3b
using the build directory above. The returned console log records panel
RC 0 and 13 PASS verdicts in workarea/ncc1-exec-wd0ocb2p. Every ASLOAD,
LKLOAD, RESTORE, VERIFY, marker and candidate link step returned zero.
All replay maps passed the runner's post-run comparison.

| JOB | Probe | Observed |
| --- | --- | --- |
| 535 | Empty table | RC 0, empty-table marker |
| 536–537 | FORMTREE G!150 and DEBUGINT G!310 in both physical orders | RC 0, cross-section marker and 73 each |
| 538 | Nested LEVEL and LONGJUMP | RC 0, target frame and local preserved |
| 539–540 | BLIB and COMPBLIB | RC 0, both binding markers |
| 541–547 | Duplicate section, competing export, negative offset, misalignment, missing sentinel, G!0 and G!310 collisions respectively | Each RBAD RC 16, no recognized START marker |

These fixtures establish startup behavior for the tested profiles.
Compiler F/ABORT, the full compiler table and CBRCOMP execution remain
open. Next reconcile EXEC PARM delivery through G!45, START and G!39
with root-stack sizing and active APTOVEC limits under the
[execution contract](ncc0-execution-contract-20261218.md).
Preserve both evidence directories. No repeat campaign required.

## Revision notes

- 2026-12-19 — ChatGPT (GPT-6.3 Astra) recorded operator jobs 535–547.
