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
