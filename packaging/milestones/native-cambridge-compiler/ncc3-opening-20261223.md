# NCC.3 — Carried checks and qualifications

**OPEN** by owner direction on 23 December 2026 EST at `05e08e7c4d74e539b45f0ff46aa38c9b949bac2c`.
Prepared by ChatGPT Codex (GPT-6). The owner approved NCC.3 decisions D1–D7 together.
These identifiers are local to this opening. The [execution contract](ncc0-execution-contract-20261218.md)
and [NCC.2 closure](ncc2-closure-20261223.md) remain in force.

## Batch A — decisions and coverage

- D1. Promote the distinct obligations of all three retained checks. Retire duplicate execution of the shared-vector caller/helper under a second owner. Preserve historical runners and evidence.
- D2. Extend 014 native-checking. Reserve 018 native-section-contract and 019 core-runtime-diagnostics for registration after verification. The [registry](../../../tests/registry/suites.yaml) still has 17 suites, 338 owners and 347 ordered references. Each identity has one owner. Count independent assertions separately from job setup and repeated references.
- D3. Add measured 4,094, 4,095 and 4,096-word sections to the historical bracket. Predict acceptance through 4,095. Measure generated words independently of the requested size and distinguish compiler rejection from parser exhaustion.
- D4. Run all 18 Round B builds through IFOX00 and direct SYSGO, 36 builds in total.
- D5. Verify the diagnostic contract below. Measure overflow before fixing its expected behavior.
- D6. Resolve rows 1 and 2 within the evidence below. Retain the other dispositions.
- D7. Use maintained Core Runtime objects in job-private links. Preserve candidate tests, sources and reports. Record compiler, runtime, library, section table and link order for each run.

| Retained check | Existing coverage | Permanent addition |
| --- | --- | --- |
| [run-cbr5-limits](../../../tools/checks/run-cbr5-limits) | 015-0006/0007 inspect named decks. 017-0005 exercises NEEDS. Neither tests overflow or duplicate names. | 018. Check eight-byte truncation of SECTION and NEEDS, repeated ordered EXTRNs, two ESD cards, IFO196 RC8 versus distinct RC0. Keep 4,018 accepted and 4,202 rejected with CG370 317 RC8 alongside D3. |
| [run-cbr5-static](../../../tools/checks/run-cbr5-static) | 015 builds sections separately. NCC.1 exercised startup and rejected links. 017-0005 owns the linked helper returning 22 and −8. | 018. Split multiple sections from one compilation, check explicit bridge relocations and IEWL entry offsets 0/6, outputs A0/B1 and execution via both NAME members. Require independent RLD evidence for declaration-only CBR5GAP versus missing target CBR5TWO despite identical IEW0461 RC4 in JOB 2482. |
| [run-cbr7-round-b](../../../tools/checks/run-cbr7-round-b) | 014-0001 through 0012 cover ordinary entries, overflow and layout. 017-0011 through 0018 cover compiler equivalence and visits. 016 nr-wrap concerns output records. | 014. Per path verify K/CK counter wrap modulo 2^32 (2), C/CK huge frames 7FFFFFF0 and 40000000 hex (4), remaining space −4/equal/+4 (6), zero/6/most negative (6). Check controlled overflow above the limit, equality accepted and malformed RC36. Inspect each report even at RC0. |

Historical baselines are [CBR.5 JOBs 2482–2487](../cambridge-compiler-bootstrap-restoration/cbr5-opening.md)
and [CBR.7 JOB 2525](../cambridge-compiler-bootstrap-restoration/cbr7-round-b-evidence-20261210.md).
Keep CBR.7 counting and checking changes when replacing private candidate generation.
Check the active assembled source and listings before execution. Do not rely on installed stubs.

## DEBUGINT and ownership

[Bootstrap BCPLMAIN](../../../bootstrap-toolchain/asm/bcplmain.asm) uses displacement 600.
[Core BCPLMAIN](../../../core-runtime/asm/bcplmain.asm) uses 1240. The routine from DEBUGINT XC
through DBGARET matches across those sources at opening. Preserve the negative conversion
save and restore of R7. The 16 December DR.5 verifier checks the two-card change
0fde1b7c to cedf8dd4 and later baseline e2b3a0a9 offline. 016-0014 retains its
CBR.4 candidate relocation and formatting test. Neither substitutes for 019.

[JOB 598](ncc1-bindings-20261220.md) measured 214 live exports after initialization.
SYN FORMTREE G!150 was 000A7BFC and BCPLMAIN DEBUGINT G!310 was 000BE648.
Compare symbols and live addresses per load. Never hard-code those values or add a G!150 alias.
Use an ordinary BLIB probe with a callable G!150 witness and a separate COMPBLIB compiler binding check.

019 should compare exact EBCDIC primary records around 0, 1, 42, 2147483647, −1,
−42 and −2147483648, including adjacent calls, minus signs, no extra zeroes or newline.
Select secondary output and bracket the call with ordinary writes. Verify both streams,
continued selection, caller locals, arguments, return control and independent global calls.
No expression value is specified. [BCPLIO](../../../core-runtime/asm/bcplio.asm) IODIAG appends
to primary without PUT. Measure exact fit, insufficient room and full buffer, including
IOSTATUS, subsequent writes and flush. Distinguish private R15 status from BCPL behavior.

## Qualification ledger

Apply these updates to the [CBR.9 ledger](../cambridge-compiler-bootstrap-restoration/cbr9-formal-qualified-closure-20261213.md)
without changing its historical record.

- Rows 1 and 2 resolved for controlled native execution. [JOB 602](ncc1-handlers-20261220.md) measured distinct initial G!3 ABORT and G!112 STANDARDABORT, equality after F and controlled STOP(16)/STOP(100). JOB 601 separately showed syntax STOP(8) with and without F. Preserve MR10 semantics. Automatic ABEND dispatch remains outside this evidence.
- Rows 4 and 10 remain resolved within NCC.2. Rows 5, 7, 13 and 15 remain closed.
- Retain 3 static omission of $LOAD$, 6 TRIMINPUT after trim resolution, 8 wide MAPSTORE, 9 option A without CODE comparison, 11 report-only large literals, 12 PUTFW sentinel evidence, 14 expected MR10 probe failure and 16 restored BLIB provenance.
- Preserve only the accepted CODE spellings at NC2FLOAT 122, LEX 2066 and CGD 2005. Keep reconstructed equality semantics, rejected-entry count visibility, coroutine checking/counting and historical JOB 2518 explicitly qualified. Compiler convergence stays with NCC.4.

## Execution order

B covers limits and static linkage. C covers both Round B paths. D covers diagnostics
and live ownership. E registers verified cases and checks parity offline. F runs affected
suites through the coordinator. G reviews evidence for a separate owner decision.
Capture raw decks, listings, maps, JES receipts, step codes, severity and dispositions
outside Git. Each target campaign requires separate permission. No installation,
new MVS acceptance, closure or NCC.4 opening follows from this record.
