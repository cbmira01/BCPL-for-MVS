# BCPL Standard Library (BSL)

Status: **candidate modules for BSL.1 to BSL.3.** Family ranges are approved; routine numbers for strings, conversion, mathematics, arrays, sorting and collections are assigned in the registry. See the
[BSL opening record](../packaging/milestones/bcpl-standard-library/bsl-opening-proposal-20261225.md) and the
[BSL.0 inventory and contract draft](../packaging/milestones/bcpl-standard-library/bsl0-inventory-and-contract-draft-20261225.md).

Planned layout (decision D8): `include/` headers (`GET` files), `src/` one source per module, `modules.yaml` the module
manifest. Nothing here may name `HERC02` or this bench's datasets (decision D10).

## BSL.1 contents (strings and conversion, candidate)

- `include/` GET headers: `BSLCHR` (character tests, no globals), `BSLSTR`, `BSLCVT`.
- `src/` library sections `BSLSTR` and `BSLCVT`; `modules.yaml` lists their exports and globals.
- `tests/` test applications and `apps.yaml`; `tools/checks/run-bsl1-round-a` builds and runs them
  on the bench (one Y). Candidate only: nothing is installed or promoted.
- Using a section: link it with a per-application table (`tools/checks/bsl_table.py` writes it on the
  host; by hand it is the few `EXTRN` and `DC A(section)` lines shown there).

## BSL.2 contents (mathematics, bit operations and arrays, candidate)

- `include/` GET headers `BSLMATH` (10 integer routines and 6 bit routines, G!434 to G!449) and `BSLARR` (10 word vector routines, G!391 to G!400); both fill their approved ranges exactly.
- `src/` library sections `BSLMATH` and `BSLARR`; `modules.yaml` entries carry `march: 2`.
- `tests/` `BSLTM1` to `BSLTM5` (math and bits, 283 cases), `BSLTA1` to `BSLTA7` (arrays, 101 cases) and `BSLTHDR` (one program that includes every BSL header and links all four sections); the cases are split because the compiler workspace (about 13,400 words for tree, names and OCODE) is exhausted by one large program. `apps.yaml` entries carry `march: 2`.
- `tools/checks/check_bsl_names.py` rejects reserved words (`ABS` is one), LIBHDR names and duplicate names or numbers; `tools/checks/run-bsl2-round-a` and `run-bsl2-round-b` are the owner's bench scripts; suite 023 `bsl-math-arrays`.
- Candidate only: nothing is installed or promoted.

## BSL.3 contents (sorting, searching and collections, candidate)

- `include/` GET headers `BSLSORT` (8 routines, G!362 to G!369) and `BSLCOLL` (19 routines, G!371 to G!389: dynamic vector and stack `XV*`, queue `Q*`, singly linked list `LST*`); both fill their approved ranges exactly. A new result code `BSLNOMEM` (4) reports that `GETVEC` returned 0; the failed call leaves the collection as it was.
- `src/` library sections `BSLSORT` (in-place heapsort, not stable, no allocation) and `BSLCOLL`; `modules.yaml` entries carry `march: 3`. A stack is a dynamic vector used with `XVPUSH` and `XVPOP`; ownership and the failure rules are in the `BSLCOLL` header.
- `tests/` `BSLTS1` to `BSLTS6` (sorting and searching), `BSLTC1` to `BSLTC4` (dynamic vector, queue, list, storage failure), `BSLTX1` and `BSLTX2` (cross-family) and `BSLTH3` (every BSL header together); `apps.yaml` entries carry `march: 3`. `BSLTC4` takes all free storage with `GETVEC` and releases it again.
- `tools/checks/run-bsl3-round-a` and `run-bsl3-round-b` are the owner's bench scripts; suite 024 `bsl-sorting-collections`.
- Candidate only: nothing is installed or promoted. The BCPL has not been compiled or run when this record was written.

## BSL.4 contents (integration and acceptance, candidate)

- `docs/product/Reference-for-the-BCPL-Standard-Library.md` is the library manual: conventions, use on MVS, a reference row for each of the 73 routines, four examples and the limitations. `tools/checks/check_bsl_consistency.py` checks that every routine has its row and that every example in the manual equals its file in `examples/`.
- `examples/` four programs (`ex1` to `ex4`) with the output each must print (`.expected`); they are tested in suite 025.
- `tests/` `BSLTI1` and `BSLTI2` (two workflows that use all six sections, 35 and 29 cases) and `tsel.bcpl` (the selective-link program: its `MASK` line is set per subset by the build). `spike/bslspkx.bcpl` is reused as the second exporter of G!338 to G!340 in the duplicate-export job.
- `tools/checks/run-bsl4-build` builds five private jobs: `BSL4A` and `BSL4B` (workflows and examples, direct and text path), `BSL4C` and `BSL4D` (selective link of all 63 non-empty subsets of the six sections) and `BSL4E` (duplicate export, whose run step must end RC 16). `run-bsl4-round-a` is the owner's bench script for round A; `run-bsl4-closing-gate` is the closing gate (evidence kept, clean rebuild, full regression); suite 025 `bsl-integration`.
- Candidate only: nothing is installed or promoted. The distribution proposal is a record, not a manifest change.

