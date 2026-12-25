# BCPL Standard Library (BSL)

Status: **BSL.1 candidate.** Family ranges are approved; routine numbers for strings and conversion are assigned in the registry. See the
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
