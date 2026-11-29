# ICINT20 candidate source

CBR.1 — ICINT20 and Word Representation. The owner authorized commitment of the initial representation increment. Source `icintv20.asm` derives from preserved ICINT19 blob `da1b3241c01c2704e0ca017b84fe0d159ecd299c` at baseline `3f420a40da74e86e6f05a9a1065676660a837b79`.

Changes: separate ICINT20 entry/CSECT; four-byte MSB-first STC packing; checked direct IC/STC byte services; X37 argument-frame guard; recoverable invalid DD-name lengths before STRING37 copying. The generic INTERROR path is temporary. Loader capacity and decimal validation, relocation integrity, completion RCs, conditional startup allocation, cleanup, call frames and MAPSTORE are not yet implemented. No IFOX or MVS execution is claimed. Do not execute, stage or promote this incomplete source. MR10 and accepted datasets are unchanged.

See [loader design](../../packaging/milestones/cambridge-compiler-bootstrap-restoration/cbr1-icint20-loader-and-storage-design-20261129.md), [completion contract](../../packaging/milestones/cambridge-compiler-bootstrap-restoration/cbr1-opening-and-icint20-completion-contract-20261129.md), and [independent fixtures](../tests/icint20/README.md). Offline unique-anchor, new-label and new-record checks passed; assembler addressing remains unverified.
