# CBR.2 — Interpreted Library and Host Service Restoration

**Date of opening:** 1 December 2026 EST

**Baseline:** `b0649fd096b8752f7db5cb1b4fa49910161b33f4`

**Status:** CLOSED by [owner acceptance](cbr2-formal-closure-20261203.md).

The [CBR.1 closure](cbr1-formal-closure-20261201.md) established private ICINT20 execution with 32-bit words, four-byte MSB-first packing, internal ASCII and a fixed 60,000-word PROGVEC.

Begin with the preserved MR10 bootstrap path. Generate compatible BLIBI from BCPL source, adapt hand-written ICLIB where required, and verify global ownership and library behavior under private ICINT20. Use independently expected results and retain JES reports under the [verification strategy](cbr0-independent-verification-strategy-20261129.md).

| Area | MVS evidence |
| --- | --- |
| [EXEC PARM](cbr0-exec-parm-architecture-20261128.md) | Verify the unconsumed string in PARMS (G!45) and at START, FINDPARM (G!39) through newline, EOF and replay, malformed and unsupported directives, and preservation of MR10 OPTIONS DD. |
| [Historical runtime services](cbr0-historical-runtime-services-20261128.md) | Exercise DATE, WRAPOUTPUT, UNRDCH and SKIPREC with real BCPL probes. |
| [Member input](cbr0-member-input-architecture-20261128.md) | Exercise ordinary DDNAME and DDNAME(MEMBER), missing-member recovery, independent streams and nested GET with parent restoration. |
| Candidate compiler | Assemble and link the CODE emitted under ICINT20 using IFOX and IEWL, then execute the application and compare its output with an independently established result. |

Keep DATE, WRAPOUTPUT, FINDPARM via CAMBPARM, replay and its stream wrappers, and SKIPREC shims until equivalent services pass focused tests. Track any remaining shim for resolution before CBR.8 acceptance.

Discuss the supported runtime directives and failure contract, and the PDS member access and repeat-open behavior, before implementing those choices. Follow the [candidate isolation architecture](cbr0-candidate-isolation-architecture-20261129.md). Preserve ICINT19, the MR10 libraries and resident BOOT_INTCODE(CAMBCOMP). Historical record I/O and the X38/X39 gate belong to CBR.3.

The owner approved initial support for the historical `$0T$` prefix.
Zero requests disabled timeout interception. The first private startup
test compares START's argument with G!45 and reads every byte of
`ABC/CK` after prefix removal. Plain text and an empty directive field
use the same delivery path. Invalid prefixes terminate at initialization
with RC88. FINDPARM stream verification follows startup verification.

Morkies jobs 2127 and 2129 passed the opening probes. Job 2130 generated
private BLIBI from the adapted MR10 library source. Job 2131 loaded it.
Job 2133 returned 66 after both PACKSTRING checks. Job 2135 returned
67 after checking UNPACKSTRING and its destination boundary.

## EXEC PARM startup verification on MVS, 2 December 2026

Jobs 2136 and 2137 stopped at assembly with RC8. The listing for 2137
showed 14 IFO209 addressability errors. Moving the 176-byte GENJFCB
work area beyond the directly addressed tables restored addressability.
GENEXL supplies its address to RDJFCB.

All five job-private runs assembled and linked with RC0. Job 2138
reported zero flagged statements. The probe checked the START argument
against G!45 and verified the length and six ASCII bytes of `ABC/CK`.

| Job | EXEC PARM | GO RC | ICINT20 result |
| --- | --- | ---: | --- |
| 2138 | `$0T$ABC/CK` | 0 | SUCCESS, result 0 |
| 2139 | `ABC/CK` | 0 | SUCCESS, result 0 |
| 2140 | `$$ABC/CK` | 0 | SUCCESS, result 0 |
| 2141 | `$1T$ABC/CK` | 88 | HOST, INITIALIZATION, INVALID_PARM |
| 2142 | `$0T` | 88 | HOST, INITIALIZATION, INVALID_PARM |

FINDPARM stream verification at G!39 remains pending.

## FINDPARM stream verification on MVS

Job 2143 built the BCPL probe at revision `40f8620`. Jobs 2144 (text)
and 2145 (empty) each returned RESULT=39 and GO RC8 after successful
assembly and linkage. The checks covered stream switching, the terminal
newline, repeated EOF and reopening. Parameter-stream UNRDCH is the next
candidate increment and requires a fresh MVS run.

Job 2146 built the parameter replay probe at `3e6cc0f`. Jobs 2147
(text) and 2148 (empty) passed with RESULT=39. Ordinary DD replay
requires separate evidence. The BCPL probe `unrddd.bcpl` expects
SYSIN beginning with AB and SECOND beginning with XY. It schedules
one replay on each stream, checks both values and the next characters,
and closes the first stream while the second still has replay pending.
Its success result is 15.

Job 2149 built unrddd through MR10 and took the intentional seed return.
Run its saved deck first with job-private ICINT20 and candidate ICLIB.
The independent newline/EOF probe unrdedge reads 80 ASCII A characters,
replays newline once after two unread calls and checks EOF and repeated
EOF after unread. Its success result is 16. Both positive jobs require
IFOX/IEWL RC0 and GO RC8. The unsupported X0 control requires GO RC12.

## Ordinary DD replay verification on MVS, 2 December 2026

Morkies reports for revision `a77d9652` are in
`workarea/cbr2-x40-o7dk_d2y`.

| Job | Observed result |
| --- | --- |
| 2150 | Job 2149's saved deck passed with RESULT=15. SYSIN and SECOND replayed independently, including closing SYSIN with X pending on SECOND. |
| 2151 | MR10 built unrdedge and completed its ICINT19 seed run. Every step returned RC0. |
| 2152 | RESULT=16. Two unread calls queued one newline replay. EOF reads after unread returned −1. |
| 2153 | X0 produced INTERPRETER / EXECUTION / RC12 / UNSUPPORTED_INSTRUCTION. |

Jobs 2150, 2152 and 2153 assembled and linked with RC0 and zero
flagged assembler statements. The positive probes returned GO RC8.

The next FINDPARM run checks the combined candidate. With text PARM it
queues Z on SYSIN while the parameter stream has A pending, replays A,
then closes and reopens the parameter stream before checking Z and W.
With empty PARM the uninterrupted SYSIN sequence is XYZW.

Jobs 2154–2156 at `582e6078` verified the combined candidate. Job 2154
built FINDPARM. Jobs 2155 (text) and 2156 (empty) returned RESULT=39.
Morkies reports are in `workarea/cbr2-findparm-BefYs4`.

## SKIPREC at G!26

DOCMEMO specifies spacing past the current logical record. SYN uses
SKIPREC after a top-level period. The bootstrap shim scans RDCH until
newline or EOF. In ICINT20 the DD record position and length are host
descriptor fields. A translated data byte can have the same ASCII value
as the synthetic newline, so a character scan cannot reliably implement
the record boundary. For ordinary DDs propose an operandless ICINT20
service (X41 subject to owner approval and registry checks). It would
discard replay and advance through the selected record boundary. A
pending synthetic newline completes that boundary without skipping
the next record. After a consumed newline the next record is current.
At EOF the stream stays at EOF. Other streams retain their state.
FINDPARM can handle its single logical record in ICLIB. Mixed historical
record I/O belongs to CBR.3.

The first probe, skiprec.bcpl, exercises mid-record replay, replay of
a synthetic newline, EOF and independent streams. Its private ICINT20
fixture calls for SYSIN records A, B, C and SECOND beginning XY. The
target success result is 26. The initial MR10 build only saves its deck
and exercises the guarded ICINT19 seed return. Target execution awaits
the approved service.

Job 2157 built skiprec at `1a211e92` with every step RC0. Saved deck:
`workarea/cbr2-skiprec-npYEKW/skiprec.intcode`. The owner approved X41.
The first private run uses that deck and expects RESULT=26. A second
BCPL probe, skipedge, expects RESULT=27 after checking initial skip,
skip after a consumed newline, FINDPARM exhaustion with replay, another
stream's pending replay and skipping beyond the final record. Both
require IFOX/IEWL RC0 and GO RC8. Target verification is pending.

Jobs 2158 and 2160 stopped in IFOX with 14 IFO209 errors each. Job 2159
built skipedge with RC0. After relocation of GUSED, jobs 2161 and 2162
at `b508db1e` assembled with zero flagged statements, linked at RC0
and returned GO RC8, RESULT=26 and 27 respectively. Reports are in
`workarea/cbr2-x41-igu5v3wh`.

## Remaining work and combined MVS verification

Use `tools/checks/run-cbr2-panel` as the entry point for the remaining
work. Its first two independent jobs establish host evidence. A pass
currently covers only the jobs listed below. Extend this command as
the services and compiler become ready. CBR.2 stays open.

| Area | Next evidence | Acceptance still required |
| --- | --- | --- |
| DATE G!29 | CBDATE prints the raw TIME DEC R1 in hex alongside the job-summary date. | Verify decoded calendar day, padding, month, year and the 11 ASCII bytes, including calendar boundaries. Verify EBCDIC header bytes in CG370 textual and binary paths. |
| WRAPOUTPUT G!33 | Reconcile disabled wrapping, initial state and scope with the compiler's save/set/restore calls. | Verify previous-state return and actual output records across the width boundary, newline and close. |
| FINDINPUT G!42 | CBMEMBER opens SYS1.MACLIB read-only, uses BLDL and FIND on TIME, then checks the missing-member BLDL return. RC4/8/12/16 identify open/lookup/position/missing checks. | Read actual FB80 bytes, interleave two members, test same-member repeat open, malformed/missing input, replay, cleanup and nested GET with parent restoration. Discuss repeat-open semantics before implementation. |
| Candidate compiler and libraries | Use job-private ICINT20, candidate ICLIB and generated BLIBI with the verified services. | Compile member-qualified source, assemble and link the emitted CODE, run the application and compare output. Record remaining shims and affected baseline regressions. |

The first date job captures the machine word independently of the DATE
formatter. A printed word alone does not verify its calendar encoding.
The first member job verifies directory lookup and positioning. Actual
member data transfer and BCPL stream integration follow separately.

The six-area panel at `fd028773` passed combined regression. Jobs
2168 and 2170 stopped at the unbound DATE and WRAPOUTPUT calls. Job
2172 created the temporary PDS successfully and returned RESULT=3
at the member-open assertion. Nested GET and compiler execution were
blocked on the private decks. The DATE candidate is ready for a
focused MVS run using `tools/checks/run-cbr2-panel --date-only`.

Job 2193 failed IFOX addressability before execution. Job 2194 at
`31742b3f` reused job 2192's deck, assembled and linked at RC0, and
passed the live-date byte comparison with GO RC8 and RESULT=29.
Reports are in `workarea/cbr2-panel-p4gwmqca`.

The DATE panel now also runs six job-private copies with injected
TIME DEC words for year rollover, the non-leap 1900 century, and
28 February through 1 March of leap year 2000. The live job still
uses TIME DEC. Boundary and CG370 header results are pending.

At `0e2b09b2`, jobs 2209–2215 all passed the DATE panel with ASM/LKED
RC0 and GO RC8. This covers the live date and six calendar boundaries.
Reports are in `workarea/cbr2-panel-cd58baut`. CG370 headers remain open.

The WRAPOUTPUT candidate is ready for its focused MVS probe. It starts
enabled and applies one state per run to ordinary text output. With
wrapping disabled it truncates at record width. Job 2169's saved deck
can be reused through the panel's WRAPOUTPUT selection.

Job 2216 at `e13d0071` passed WRAPOUTPUT with ASM/LKED RC0 and GO
RC8, RESULT=33. Reports are in `workarea/cbr2-panel-621fb2uq`. The
candidate wrapping and truncation behavior is verified at FB80.
Historical reconciliation remains open.

The next member host probe creates the job-private PDS, positions
to FIRST using BLDL/FIND, and compares the BPAM READ/CHECK result
against the complete FB80 record (AB followed by 78 blanks). It
also checks missing-member lookup. GO RC20 identifies a read or
record comparison failure. This probe precedes ICINT20 integration.

Job 2217 at `be021fac` verified the single-member FB80 transfer.
All four setup steps, ASM, LKED and GO returned RC0. The assembly
listing had zero flagged statements. Reports are in
`workarea/cbr2-panel-behznoh7`.

The host probe now keeps FIRST open while a second DCB on the same
DD opens and reads SECOND. FIRST must then resume at its second
record. The fixture adds CD as a second record only for this host
probe. The existing BCPL member fixture retains its single record.
GO RC24/28/32/36 identifies SECOND open, lookup, position or read
failure. RC40 identifies a FIRST resume failure.

Job 2218 at `d12eb8ba` passed the interleaved host reads with every
step RC0. Reports are in `workarea/cbr2-panel-38byefc2`.

The ICINT20 candidate now routes qualified FINDINPUT requests to
BPAM. This first increment admits FB80 members with 80-byte blocks.
Each qualified open gets an independent DCB, including repeated
opens of a member. The existing character and close paths own
position, replay and cleanup. Larger blocks and nested GET are
pending. Job 2171's saved membercheck deck is the first target test.

Job 2219 allocated all temporary members and assembled and linked with
RC0. GO RC8, RESULT=3 stopped at the first paired member-open assertion.
The qualified-name parser now spells the EX templates as one-byte MVC
instructions, giving EX an explicitly zero encoded length field before
it inserts count minus one. The same saved deck exercises the correction.

Job 2220 reproduced RESULT=3 after the MVC template correction.
Job 2221 at `4f3774f9` returned diagnostic RESULT=104 (RDJFCB).
The parser used EX with register zero, so the instruction length
was unchanged and the DD name contained only its first character.
Use nonzero EX registers for both name copies. Target verification
is pending.

Job 2222 still stopped with RESULT=3. Job 2223 at `c0e2df79`
showed RDJFCB RC0 on call 2 and rejection at the JFCB organization
guard. The fixture now supplies DSORG, RECFM, LRECL and BLKSIZE
on the consuming MEMLIB DD as well as on the creating SYSUT2 DD.
This tests the candidate's explicit geometry path. Allocations
that rely on cataloged data set attributes still need verification.

Job 2224 at `a1f6b056` passed the ICINT20 member probe with the
explicit PO/FB80 input DD (ASM/LKED RC0, GO RC8, RESULT=42).
Reports are in `workarea/cbr2-panel-p_lmqdg8`.

The BCPL probe now opens FIRST twice at once. The second handle
must differ from both existing member handles, start at the first
byte, and close without disturbing the original FIRST stream's
pending replay. Rebuild the probe deck to exercise this addition.
Nested GET and allocations without explicit geometry remain open.

Job 2225 built the expanded member probe. Job 2226 at `c7f89c1a`
passed with ASM/LKED RC0 and GO RC8, RESULT=42. The simultaneous
same-member opens started independently and closing the second
preserved replay on the original. Reports are in
`workarea/cbr2-panel-138qgzly`.

The next panel run uses read-only copies of the ten Cambridge
compiler units from BOOT_INTCODE, candidate ICLIB, and the private
BLIBI produced in job 2130. The input deck omits BOOTHOST and the
bundled MR10 libraries. EXEC PARM supplies the compiler's option
terminator. This is a first attempt at both compiler probes on the
combined candidate. Result verification is pending.

At `a074d7fb`, jobs 2227–2236 recovered the ten compiler units.
Jobs 2237–2239 assembled and linked with RC0, then returned GO RC8
with interpreted RESULT=8. The positive runs bypassed SVCODE.
Reports are in `workarea/cbr2-panel-dg7ou29v`. Both compiler checks
remain open. Failed compiler probes now print the runtime report
tail. The missing-member oracle expects SYN's message naming
MEMLIB(MISSING), since SYN reports compiler error 88 in words.

The reports from jobs 2237 and 2239 reached CG370 and both reported
error 314 at OCODE address 10 (OP=10882). Job 2238 reported
`Input MEMLIB(MISSING) not provided for GET` and returned RESULT=8,
as expected for the missing-member probe.

The resident TRNB derivative advances WRBYTE after two bytes per
word for ICINT19. CGA reads the resulting OCODE as a contiguous
byte stream. Generate a private TRNB derivative retaining Cambridge's
BYTESPERWORD=4 for ICINT20 and rebuild only that unit with MR10. Use
it in place of the resident TRNB in the private compiler deck.
The default demotion still generates the ICINT19 derivative.
The positive compiler runs await MVS verification.

Job 2241 built the four-byte TRNB at `57bc331a`. Job 2243 passed
the missing-member oracle. Positive jobs 2242 and 2244 assembled
and linked with RC0, then stopped in ICINT20 with GO RC12 and
`UNSUPPORTED_INSTRUCTION`. Both bypassed SVCODE. Reports are in
`workarea/cbr2-panel-l39mjy2z`. The faulting instruction and operand
are needed to identify the failing call. CBR.2 remains open.

Jobs 2245 and 2247 loaded G!24 (zero) immediately before a call
with an 80-byte count and branched to address zero. This matches
CGD WRCARD calling WRITEREC(V,80) for binary SYSGO. Job 2246 passed
the missing-member check again. Use EXEC PARM '/N/' to match the
resident bootstrap option record. Second-phase N disables binary
SYSGO while retaining textual CODE for assembly, linkage and
execution. Historical WRITEREC is a CBR.3 dependency. The positive
textual CODE runs await verification.

With /N/, jobs 2248 and 2251 completed the nested GET and standalone
compiles, including SVCODE, at RC0. Job 2249 passed the missing-member
check. Jobs 2250 and 2252 assembled the saved CODE at RC0. Both used
the helper's historical MIXED runtime profile and stopped at LKED RC8.
The summary does not identify the unresolved symbols. Use the clean-room
OBJ profile for these native runs. The two saved assembler files in
`workarea/cbr2-panel-ru9mab5b` can be retested with --native-only.
Both programs must link and run at RC0 and print A.

At `fc0f8d33`, jobs 2253 and 2254 assembled, linked with BOOT_OBJ,
and executed the saved CODE with RC0 throughout. Job 2254 printed A,
completing the standalone candidate compiler check with job 2251.
Job 2253 missed the nested GET output check. Reports are in
`workarea/cbr2-panel-5n9zhuun`.

The nested fixture passed the integer 65 to native WRCH. On this target
the literal 'A' is EBCDIC 193. The revised probe tests OUTER, INNER and
AFTER individually and emits the character literal 'A' on success or
'F' on failure. Recompile the fixture to verify nested GET on MVS.

## Six CBR.2 panel checks

All six checks have passed on Morkies across the runs below.

| Check | MVS evidence |
| --- | --- |
| 1 DATE | Job 2209 passed the live DATE check. Jobs 2210–2215 passed all six boundary cases. |
| 2 WRAPOUTPUT | Job 2216 verified the expected FB80 output records. |
| 3 PDS member input | Job 2226 passed the expanded stream probe, including independent opens of the same member. |
| 4 Nested GET | Job 2255 compiled the nested source and saved CODE. Job 2256 passed the missing-member check at GO RC8. Job 2257 assembled, linked and ran at RC0 and printed A, verifying the constants before, inside and after the child GET. |
| 5 Candidate compiler | Job 2258 compiled the standalone program under ICINT20 and saved CODE. Job 2259 assembled, linked and ran it at RC0 and printed A. |
| 6 Combined regression | The panel at fd028773 passed two generated ICINT20 cases, both FINDPARM inputs and all 12 canonical MR10 regressions. |

Jobs 2255–2259 used revision `f97cbe49`. Their reports are in
`workarea/cbr2-panel-j1_fgnmq`. CBR.2 is open. A full-panel run
can reuse the saved four-byte TRNB compiler deck and regenerated BLIBI.

The consolidated run at `9eeb5d8c` passed checks 2–6 and live DATE
(job 2260). Jobs 2261–2266 each returned interpreted RESULT=29 but
failed the required ASM RC0 with IFO220, severity 4. The boundary
generator inserted the hexadecimal DTTEST constant after DTH12, a
halfword. The L instruction needs DTTEST aligned on a fullword.
The generator now inserts DS 0F before DTTEST in each private copy.
Reports are in `workarea/cbr2-panel-06vd6oc8`. Verification of the
corrected boundary jobs is pending.

## Verification result for owner acceptance

At `c264e342`, live DATE job 2293 and boundary jobs 2294–2299 all
passed. Each had zero flagged assembler statements, ASM and LKED RC0,
and the expected GO RC8 with interpreted result 29. The six injected
TIME words produced their expected date strings. Morkies saved the reports
in `workarea/cbr2-panel-acbgyh9q`.

Together with checks 2–6 in `workarea/cbr2-panel-06vd6oc8`, the rerun
completes verification of all six panel checks. The only executable
change between those runs was fullword alignment in the DATE test
generator. The original consolidated run retains its DATE failure.

The job-private compiler used candidate ICLIB, regenerated BLIBI and
the four-byte TRNB. It exercised the restored host services without
loading BOOTHOST. The preserved resident bootstrap still uses its own
BOOTHOST shims. CBR.8 owns checking the final compiler image for
residual shims before acceptance. PDS input evidence covers the
explicit PO/FB80 allocation used in the probes. Compiler evidence
covers textual CODE through native execution. CBR.3 owns historical
record I/O and the X38/X39 allocation gate. Binary object output and
its DATE header remain outside this panel's evidence.

CBR.2 is ready for owner acceptance of this scope. Formal closure and
opening the next march require owner direction under the governing milestone.
