# CBR.1 — Independent ICINT20 fixtures

The hand-written fixtures run without a compiler, ICLIB or BLIBI. See [design](../../../packaging/milestones/cambridge-compiler-bootstrap-restoration/cbr1-icint20-loader-and-storage-design-20261129.md).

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

Fault cases have no application result. Packing checks explicit hexadecimal word values as signed decimal, lengths 0,1,3,4,7,8, slash continuation and C-to-D alignment. Byte checks fixed words 11223344 and 55667788 (hex), offsets 0,1,2,3,4,7, PUTBYTE 511 and -1 store FF and preserve neighboring bytes. X37 third argument explicitly at P+4. Relocation checks forward/backward DL, G!699/G!698 and reused segment-local label. X10 yields -1 on equality and F jumps only on zero; X30 result 1,2,3 indicates assertion failure respectively. MVS jobs 1905–1920 passed these sixteen fixtures.

The two BCPL probes build under ICINT19 with the preserved MR10 compiler and
run the generated modules under ICINT20 with ICLIB. Jobs 1945–1946 verified
four-byte PACKSTRING, in-place packing and a 255-character string. Jobs
1949–1950 verified that a generated runtime subtraction produces
−2147483648. Job 1947 exposed a separate MR10 compiler defect: the direct
`#X80000000` literal emitted malformed OCODE and became zero in INTCODE.

Run all 42 fixtures in one batch from the checkout with the MVS reader up:

```sh
tools/checks/run-icint20-panel
```

Pass `--generated-only` to run only the two BCPL probes. The table compares
JES GO and ICINT20 completion, including deliberate RC8 and RC12 outcomes.
Free words are reported at load time. Each batch uses its own directory
under `workarea/` for JCL, generated decks and JES reports.

The panel also checks every contracted signed X30 result, store/frame/APTOVEC
and byte bounds, 255-byte packing, recursion, STRING37 and missing-DD
recovery. The high-frame MAPSTORE case checks the saved local value 12345.

The runner generates three loader decks from ICINT20's PROGCNT. A 59,996-word
load leaves four words free and executes. A 59,997-word load leaves too little
startup frame space, and a 60,001-word input exceeds the loader limit.
Both failures must return LOAD RC12 before execution. Three other cases
reproduce the earlier allocation and CLOSE failure injections using private
assembly copies and expect HOST RC16.

## Demoted Cambridge compiler storage panel

> **Historical (CBR.9):** this panel measures the shim-carrying `BOOT_INTCODE(CAMBCOMP)` image, which the clean rebuild no longer produces. It is kept as dated measurement tooling and needs that member to have been built by an earlier revision.

With the rebuilt `BOOT_INTCODE(CAMBCOMP)`, its matching `BOOT_SOURCE`
members and installed `MR10_LOAD(ICINT19)` available, run:

```sh
tools/checks/run-icint20-bootstrap-panel
```

One table covers three source workloads. Each candidate job assembles private
ICINT20 instrumentation, loads the existing CAMBCOMP member read-only, and
appends four-byte PACKSTRING (G!66) and OCODE WRBYTE (G!361) modules.
WRBYTE advances to the next word after four bytes, matching CG370's
continuous byte reads. The private deck also supplies an empty packed string at PARMS (G!45) for the
startup banner. Compiler options still come from CAMBPARM. Candidate
textual assembler output is compared to the corresponding ICINT19 baseline.
The panel keeps reports and temporary files under `workarea/`.

The peak frame column measures the greatest observed P offset from STACKBASE.
The OP1 extent column measures one plus the greatest workspace word offset
written by an ordinary INTCODE store. Zero means no such store was observed.
These figures describe observed use on these workloads. Frame slots written
by host helpers, other access paths, and unused reserved capacity are outside
the OP1 measurement.

Use `tools/checks/run-icint20-bootstrap-panel --sections` to compile the
resident demoted `BOOT_SOURCE(LEX)` and `BOOT_SOURCE(TRNB)` members on both
interpreters. Both jobs read the same source member and compare the generated
assembler. The words above the OP1 extent are calculated from the load-time
free words and the measured ordinary stores.

Add `--expanded-progvec` for the capacity experiment. Each job builds its
interpreter in temporary datasets with a 60,001-word PROGVEC and a 384K GO
region. Both runs must report the requested capacity. The ordinary batch still
uses the installed ICINT19 baseline and the fixed 60,000-word ICINT20
capacity in a 384K GO region.

Run the eight remaining demoted compiler sections in one batch:

```sh
tools/checks/run-icint20-bootstrap-panel --expanded-progvec \
  --section BCPL --section SYN --section TRNA \
  --section CGA --section CGB --section CGC --section CGD --section CGE
```

These members, plus LEX and TRNB, are the compiler sections in
`config/dspal.yaml` and `bootstrap-toolchain/jcl/cambbld.jcl`. Add
`--section BOOTHOST` to measure the bootstrap host companion in the same run.
Both jobs for a section read the same resident source, headers and CAMBPARM.

The table reports each compiler's **unused / size** in words and compares
the textual assembler for every pair. The Cambridge compiler prints its
translation workspace remainder (`TRNUNUSED`) and workspace size. Use `--progvec-words N` in place of `--expanded-progvec` to select an
exact capacity, and repeat `--section` to select the workloads. Both trial interpreters are assembled privately and
must report the requested size. Retain both JES reports for each pair.

The OP1 extent tracks ordinary stores. For LEX and TRNB, adding 20,000
PROGVEC words moved the highest observed store up by 20,000 as the compiler
placed workspace relative to the top. Use the compiler's workspace figures
and successful compiles to establish headroom.

| PROGVEC words | Workload | ICINT19 job and outcome | ICINT20 job and outcome |
| ---: | --- | --- | --- |
| 40,001 | LEX | 1993, translation ran out of workspace | 1994, passed with 1,301 unused workspace words |
| 40,001 | TRNB | 1995, ran out of workspace | 1996, ran out of workspace |
| 60,001 | LEX | 1998, passed | 1999, passed with matching assembler |
| 60,001 | TRNB | 2000, passed | 2001, passed with matching assembler |

The 60,001-word LEX and TRNB reports are in
`workarea/icint20-bootstrap-w6hp0jny` in the WSL checkout that ran the jobs.
To recover the original workspace figures there:

```sh
grep -i 'unused words of workspace' workarea/icint20-bootstrap-w6hp0jny/*.report
```

At 60,001 words, jobs 2005–2018 produced matching assembler for SYN, TRNA
and CGA–CGE. CGA had the smallest successful ICINT20 translation remainder,
16,493 words out of 30,546. LEX and TRNB had 21,301 and 18,862 unused words,
respectively. BCPL jobs 2003 and 2004 both returned application result 8
after rejecting the same continued string at lines 80–81. Both printed
workspace figures before reporting compilation failure.

The demotion generator emits two complete strings for that diagnostic.
After job 2024 put the corrected BCPL source into BOOT_SOURCE, jobs
2026 (ICINT19) and 2027 (ICINT20) compiled it at 60,000 words and produced
matching assembler. The reported unused/size figures were 18,461/29,654
and 21,565/30,545, respectively.

CBR.1 selected 60,000 words for ICINT20. To verify all ten compiler sections
at that exact capacity, with the corrected resident BCPL source:

```sh
tools/checks/run-icint20-bootstrap-panel --progvec-words 60000 \
  --section BCPL --section SYN --section LEX --section TRNA --section TRNB \
  --section CGA --section CGB --section CGC --section CGD --section CGE
```

The exact-capacity panel passed on MVS at commit `36f8e5ce` with matching
assembler for all ten sections. ICINT20 loaded 26,455 program words and
reported 33,545 free words at load for every section. CGA had the smallest
translation workspace remainder, 16,492 of 30,545 words.

| Section | ICINT19 job | ICINT19 unused / size | ICINT20 job | ICINT20 unused / size |
| --- | ---: | ---: | ---: | ---: |
| BCPL | 2029 | 18,461 / 29,654 | 2030 | 21,565 / 30,545 |
| SYN | 2031 | 13,858 / 29,654 | 2032 | 17,674 / 30,545 |
| LEX | 2033 | 18,509 / 29,654 | 2034 | 21,300 / 30,545 |
| TRNA | 2035 | 16,228 / 29,654 | 2036 | 19,505 / 30,545 |
| TRNB | 2037 | 15,483 / 29,654 | 2038 | 18,861 / 30,545 |
| CGA | 2039 | 12,928 / 29,654 | 2040 | 16,492 / 30,545 |
| CGB | 2041 | 13,529 / 29,654 | 2042 | 16,855 / 30,545 |
| CGC | 2043 | 14,863 / 29,654 | 2044 | 17,927 / 30,545 |
| CGD | 2045 | 14,993 / 29,654 | 2046 | 18,056 / 30,545 |
| CGE | 2047 | 14,382 / 29,654 | 2048 | 17,722 / 30,545 |

The WSL checkout retains the JES reports in
`workarea/icint20-bootstrap-oia931ph`.

At the fixed capacity, the ICINT20 fixture panel passed 18/18 in jobs
2050, 2052 and 2053–2068. This repeated the expected success, program return
and interpreter failure cases. The WSL run kept its artifacts under
`workarea/icint20-panel-ua41klug`.

The canonical MR10 regression panel passed 12/12 in jobs 2069–2080 using
ICINT19 and canonical ICLIB. Each payload reported a 40,001-word PROGVEC,
matched its expected regression output and returned interpreted CODE=0.

The preserved ICINT13 unsupported-X38 probe ran as MVS job 2081. IFOX,
IEWL and GO each returned RC0. ICINT13 printed `INTCODE ERROR AT C = 33`,
returned interpreted `CODE=-1` and emitted a complete MAPSTORE with
`D=38`. The original host checker failed because it expected the literal
text `X38`; the interpreter reports the operand in the saved D register.
