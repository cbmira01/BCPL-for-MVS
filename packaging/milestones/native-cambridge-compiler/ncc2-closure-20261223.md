# NCC.2 — Equivalence with the restored compiler

**Status** — CLOSED (qualified) by owner direction on 23 December 2026 EST.
**Prepared by** — ChatGPT Codex (GPT-6), 2026-12-23 EST. Owner decision recorded below.

After supplying the coordinator results and job inventory, the owner directed
closure of NCC.2. Suite 017 is accepted. The [Native Cambridge Compiler
milestone](milestone-native-cambridge-compiler.md) remains OPEN. NCC.3 has
not been opened.

## Permanent suite acceptance

The owner ran [017 native-compiler-equivalence](ncc2-registry-20261222.md)
on MVS at GitHub main `12f3d03f74af248014b5d06e28db3f9e1aa4c4ca`.
Registry RC 0, 17 suites, 338 owners, 347 references and 10,925 historical
references across 439 files. Preflight RC 0. All 18 requested identities
were planned and passed, with zero FAIL and zero NOT_RUN. Coordinator
PASS, RC 0, elapsed 16m 15s. The agent reconciled the operator transcript
and summary extract against the suite plan. Original JES evidence remains
on the operator's WSL checkout.

- Coordinator: `workarea/project-regressions/20261223T112340Z-53650-ktbusz2d/summary.json`
- Adapter: `workarea/native-compiler-equivalence/run-5900rvco/`

| JES JOB | Job name | Suite 017 local number | Evidence |
| ---: | --- | --- | --- |
| 628 | NC2CGB | Prerequisite | Fresh private compiler image |
| 629 | NC2ENTRY | 0001 | NCCEMPTY and START listing |
| 630 | NC2WORDS | 0002 | Packed EBCDIC, integers and procedures |
| 631 | NC2FLOAT | 0003 | Floating literals, arithmetic, FIX and FLOAT |
| 632 | NC2STORE | 0004 | Global and static storage, indirect calls |
| 633 | NC2SECTS | 0005 | Caller, helper and NEEDS |
| 634 | NC2CHARS | 0006 | Source character translations |
| 635 | NC2FRONT | 0007 | BCPL, SYN and LEX |
| 636 | NC2TRANS | 0008 | TRNA, TRNB and CGA |
| 637 | NC2GEN | 0009 | CGB, CGC and CGD |
| 638 | NC2LIB | 0010 | CGE, COMPBLIB, BLIB and aggregate exports |
| 639 | NC2CHK | 0011 | C frames |
| 640 | NC2COUNT | 0012 | K entry counts |
| 641 | NC2BOTH | 0013 | CK frames and entry counts |
| 642 | NC2OVC | 0014 | C overflow rejection |
| 643 | NC2OVCK | 0015 | CK rejected entry counted |
| 644 | NC2SITES | 0016–0018 shared | OFF, P and CP generation and site mapping |
| 645 | NC2RUN | 0016–0018 shared | Twelve executions, functional results, raw counters and MAPSTORE |

## Disposition against the [execution contract](ncc0-execution-contract-20261218.md)

The [opening matrix](ncc2-opening-20261220.md) covers interpreted and
native compilation through both IFOX00 and direct SYSGO. Preserve the
original failures and repairs, including JOBs 625–627, with the linked
[registration evidence](ncc2-registry-20261222.md).

- [CBR.9](../cambridge-compiler-bootstrap-restoration/cbr9-formal-qualified-closure-20261213.md)
  row 4 is resolved for the compared corpus. Raw records, decoded sections,
  relocations and relocated images were checked. Keep the specific RX and
  LA encodings and record-packing dispositions in the campaign records.
- Row 10 is resolved by [frozen site predictions](ncc2-sites-20261222.md)
  and [execution](ncc2-visits-20261222.md), now permanent in 017-0016
  through 017-0018. Thirty words in each of eight instrumented executions
  give 240 observations. OFF supplies four independent baselines.
- Retain three CODE spelling qualifications: [NC2FLOAT record 122](ncc2-apps-20261221.md),
  [LEX record 2066 and CGD record 2005](ncc2-compiler-20261221.md).
  The restored X'80000000' and native F'-2147483648' assemble to the same
  aligned fullword at the reviewed sites. No other difference is excused.

NCC.3 owns the retained CBR checks and DEBUGINT verification, including
measured global ownership. NCC.4 retains stage convergence. This closure
does not certify self-compilation, installation, release or equivalence
outside the accepted corpus.
