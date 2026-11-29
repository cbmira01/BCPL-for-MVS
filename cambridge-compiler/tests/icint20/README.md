# CBR.1 — Independent ICINT20 fixtures

Hand-written textual INTCODE, no compiler, ICLIB or BLIBI. Initial private inputs, not accepted target results. See [design](../../../packaging/milestones/cambridge-compiler-bootstrap-restoration/cbr1-icint20-loader-and-storage-design-20261129.md).

| Fixture | Independent expected completion |
| --- | --- |
| [packing.int](packing.int) | SUCCESS RC0 result 0 |
| [bytes.int](bytes.int) | SUCCESS RC0 result 0 |
| [relocation.int](relocation.int) | SUCCESS RC0 result 0 |
| [exit-zero.int](exit-zero.int) | SUCCESS RC0 result 0 |
| [stop-negative.int](stop-negative.int) | PROGRAM RC8 result -1 |
| [stop-minimum.int](stop-minimum.int) | PROGRAM RC8 result -2147483648 |
| [unsupported.int](unsupported.int) | INTERPRETER EXECUTION RC12 unsupported X0 |
| [bad-global.int](bad-global.int) | INTERPRETER LOAD RC12 global index 700 |
| [bad-global-operand.int](bad-global-operand.int) | INTERPRETER LOAD RC12 global index 700 |
| [bad-label.int](bad-label.int) | INTERPRETER LOAD RC12 label 501 |
| [unresolved-label.int](unresolved-label.int) | INTERPRETER LOAD RC12 unresolved label at Z |
| [unresolved-eof.int](unresolved-eof.int) | INTERPRETER LOAD RC12 unresolved label at EOF |
| [duplicate-label.int](duplicate-label.int) | INTERPRETER LOAD RC12 duplicate label |
| [bad-byte.int](bad-byte.int) | INTERPRETER LOAD RC12 byte 256 |
| [numeric-overflow.int](numeric-overflow.int) | INTERPRETER LOAD RC12 decimal overflow |
| [missing-operand.int](missing-operand.int) | INTERPRETER LOAD RC12 missing digits |

Fault cases have no application result. Packing checks explicit hexadecimal word values as signed decimal, lengths 0,1,3,4,7,8, slash continuation and C-to-D alignment. Byte checks fixed words 11223344 and 55667788 (hex), offsets 0,1,2,3,4,7, PUTBYTE 511 and -1 store FF and preserve neighboring bytes. X37 third argument explicitly at P+4. Relocation checks forward/backward DL, G!699/G!698 and reused segment-local label. X10 yields -1 on equality and F jumps only on zero; X30 result 1,2,3 indicates assertion failure respectively. Offline ASCII/record length <=71 and packing-oracle checks passed; no target execution. Add remaining length-255, exact bounds, recursion/APTOVEC, STRING37, MAPSTORE and host-failure tests. Require actual IFOX/IEWL/GO and complete SYSPRINT, including pre-execution failures.
