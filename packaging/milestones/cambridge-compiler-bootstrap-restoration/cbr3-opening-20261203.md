# CBR.3 — Historical Record I/O

**OPEN by owner direction, 3 December 2026 EST.** GitHub main and the checked-out revision both identify the CBR.2 formal closure at `8508c3accf346518be8a7ee653107db23b41bb92`. This opens the interpreted march. On 4 December 2026 EST the owner approved the FB80 contract and provisional instructions subject to the saved-deck audit. The recorded audit satisfied that condition before job 2302.

## Authority and caller evidence

The [governing milestone](milestone-cambridge-compiler-bootstrap-restoration.md), [CBR.2 closure](cbr2-formal-closure-20261203.md), [record-I/O architecture](cbr0-record-io-architecture-20261128.md), [Global Number Registry](../../architecture/global-number-registry.md) and [INTCODE X-class Instruction Registry](../../architecture/intcode-x-class-instruction-registry.md) govern this work. The separate charter qualification from CBR.0 still applies.

| Evidence at the opening revision | Consequence |
| --- | --- |
| Historical sys3/bcpl/libhdr and km10/docmemo Appendix A.2 | G!23 reads the selected input into V!0 onward. Four bytes occupy each word. Complete counts are positive, partial counts negative, EOF is −1. G!24 writes ABS(N) bytes to selected output and ends the logical record. G!21 SETWINDOW and G!25 WRITESEG are distinct. |
| bcplib/bcpl/bcpl lines 338–347 and cg lines 1454–1481 | WRCARD sets words 18 and 19, selects SYSPCH (SYSGO), writes 80 bytes and restores CODESTREAM. WRNAMECARD selects the same SYSPCH and calls WRITEF with a leading space and trailing newline. Raw output takes target bytes as supplied. Ordinary text converts characters and pads the final card with EBCDIC spaces. |
| km10/bcpltest/datemod lines 41–60 | The copy loop consumes the returned count, tests −1, recognizes TXT word 02E3E7E3 and inspects words 8–10 for the header. Date-patching requires target-encoded bytes. This caller establishes exact bytes, not automatic text conversion in WRITEREC. |
| bcplib/bcpl/editmain lines 82–113 | Another count-driven copy loop inspects and patches particular EBCDIC bytes. |
| DOCMEMO Appendices A.2 and A.4 | UNRDCH replay applies to RDCH alone. First access affects trimming. The historical system reports missing selection and overlong records, with wrapping and an installation error limit. The narrower FB80 behavior proposed below requires explicit acceptance. |

## Audit at opening

* Examined 2,846 tracked paths. A UTF-8 text scan covered 2,841 files. Five binary or non-UTF-8 files were outside the text scan. Reviewed textual candidate matches against source, tests, tools, registries and milestone records. S/370 hex constants and OCODE numbers live in different namespaces.
* Scanned 57 tracked INTCODE decks (including extensionless kit compiler decks), joining slash continuations and checking direct and IPGL-modified decimal forms with leading zeros. Also checked JCL text for embedded decks. One executable X38 occurs at line 41 of the ICINT13 MAPSTORE negative fixture and in its JCL copy at line 2036. That job depends on X38 being invalid under v13. No executable literal X39 turned up. The ICINT20 unsupported and MAPSTORE-high fixtures use X0.
* Regenerated the three capacity decks via run-icint20-panel (cap-exact, cap-reserve and cap-overflow) and checked them the same way. Built an unsubmitted current ICINT20 job via run-intcode's deck builder and checked its composed MAPSTORE-high plus Cambridge ICLIB payload. Regenerated the bootstrap source via prepare-bootstrap and confirmed WRCARD survives in both demoted CGD variants. Regenerated BCPL source is distinct from compiled INTCODE.
* The kit bcplkit/icint ends its host cases at 37. The retained assembler versions and active ICINT20 are separate dispatchers. ICINT20 OP7 compares effective D with 1–37 and 40–43, otherwise branches to INTERROR. In particular 38 and 39 fall through. The MR10 CG F.X emission sites call OPCODE, whose historical operation table returns 1–23. Candidate cambridge-compiler/source/iclib.int lacks G23/G24 entry definitions. No competing G23L/G24L definition surfaced in the recognized decks.
* Computed operands and load-time combinations are outside a literal scan. The saved CBR.2 compiler, regenerated BLIBI, probe decks and submitted JCL in Morkies workarea were unavailable in this checkout. Before registering the numbers, examine those effective inputs and their component order for X38/X39 and G23/G24 definitions. Record paths, digests and hits. Repeat for the actual assembled candidate job's INTIN before submission, distinguishing the two intended wrappers. The job runner checks the accepted CBR.2 compiler jobs, the saved BLIBI and the composed candidate INTIN before submitting the candidate. It saves the digests and any hits.

## Approved FB80 contract

First target: selected ordinary sequential PS, RECFM=FB, LRECL=80, no carriage control, at a logical record boundary. A block may hold several cards. Verify effective DCB geometry before a GET/PUT into an 80-byte area. Current generic discovery chiefly establishes DD existence. Its descriptors have 80-byte buffers, GROK assigns length 80, and a member-read failure can reach GENIEOF. Those paths alone cannot certify geometry or distinguish every error from exhaustion.

| Proposed ICINT20 instruction | Operands and normal completion |
| --- | --- |
| X38, G!23 READREC(V) | A contains the interpreted word address V. Copy exactly 80 bytes, MSB first, into 20 words. Return 80 in A. Consume one logical record. On EODAD latch exhaustion, return −1 and leave V intact, including on repeated calls. No synthetic newline, translation, trimming or replay byte enters V. |
| X39, G!24 WRITEREC(V,N) | A contains V and B contains the signed byte count. For this first slice accept +80 and −80. Issue exactly one raw record and return to fetch with A and B preserved. The procedure promises no BCPL value. A logical newline means one record boundary and adds no payload byte. |

Proposed ICLIB bodies are `23 LIP2 X38 X4 G23L23` and `24 LIP3 LIP2 X39 X4 G24L24`. The latter loads N before V. Neither instruction takes further stack operands, changes P, branches in interpreted code, or changes stream selection. B survives both instructions. Normal fetch advances C as usual and the wrapper's X4 performs the return.

**Bounds.** Validate the complete interval before fetching or writing a record, including on an EOF call. Use the established ICBYADR allocation check for V and final byte offset 79, before address shifts or copies. For X39 check N against +80 and −80 directly so the minimum signed word cannot overflow an ABS operation. Invalid storage takes the existing BYTE_ADDRESS interpreter fault. The caller owns a contiguous 20-word object. The interpreter can verify its containing allocation only.

**Cursor and errors.** At a clean boundary the next RDCH/READREC or WRCH/WRITEREC begins the next record. Maintain position per descriptor across selection. Clear stale replay after a successful raw read. For the first slice reject a partially consumed character input record, pending character output, synthetic FINDPARM input, member I/O and unsupported geometry. Issue a diagnostic naming service, DD where available, and reason. For an invalid write length, missing output or pending output, discard only the requested operation, retain the cursor and pending bytes, and allow a valid next call. Verify recovery on one DD with an 81-byte request followed by a valid 80-byte card. These recoverable writes have no BCPL return value. For a read with no usable stream or at an ambiguous cursor, terminate with an explicit interpreter execution fault. Reserve −1 for confirmed EOF. A host I/O failure is a host failure with service/DD diagnostics, never a fabricated EOF or a retried PUT. The candidate uses the existing MVS access-method error path. SYNAD recovery remains unverified. Do not expose a new public status global.

## Independent FB80 target evidence

The proposed [BCPL probe](../../../cambridge-compiler/tests/cbr3/fb80.bcpl) reads an independently written TXT-shaped record and a byte ramp. It checks both counts and all 160 bytes, with guards immediately around the 20-word vector. It calls READREC twice at EOF and checks the destination. The output sequence is a raw TXT card, WRITEF's textual NAME TEST(R) card, then a raw ramp using −80. The [assembler fixture](../../../cambridge-compiler/tests/cbr3/fb80data.asm) writes the input and a separate expected file. The NAME oracle uses an assembler CL80 constant, including column one and EBCDIC blank padding. Use a separate MVS reader to compare all 80 columns of each output record with EXPECT, in order, and check EOF on both files. Report the record and first differing byte or unexpected EOF. Use blocked FB80 temporary datasets for CARDS, EXPECT and SYSGO.

Before acceptance add focused jobs for invalid lengths (0, ±79, ±81 and minimum signed word), last legal and one-word-over spans, wrong selection/geometry, recovery, stream switching, and ordinary character I/O. Check the accepted CBR.2 textual CODE route. Keep ICINT20 assembly/load, ICLIB, regenerated BLIBI, program decks and test data job-private. Preserve ICINT19, canonical MR10 libraries and resident BOOT_INTCODE(CAMBCOMP). Use the existing submit/wait/report tooling and deliver a single Morkies invocation with per-job JES number, PASS/FAIL and failure diagnostics when the candidate is ready. Use `tools/checks/run-cbr3-fb80` on Morkies. The default inputs are the accepted CBR.2 panel JCL and the saved BLIBI from job 2130. The runner builds real BCPL, then submits the FB80 job with independent writer and verifier steps. It saves the exact JCL, printer reports and step summaries under `workarea/cbr3-fb80-*`. See the initial MVS result below.

## Decisions after the first FB80 run

Resolve V/VB payload length and RDW ownership, zero payload, tail bytes of partial words, maximum safe buffer size, windows and four-byte rounding, and the apparent −1 ambiguity for a one-byte partial segment. Determine whether rounding excludes that case. For VS/VBS distinguish QSAM spanned-record reconstruction from SETWINDOW slicing and WRITESEG accumulation. Define short fixed writes, padding, partial line interoperation, replay/newline state, trimming, carriage controls, RDW validation and recovery after a segment error before extending the ABI's supported cases. CBR.4 owns native counterparts and CBR.5 owns actual compiler object decks, link-edit and execution.

## First Morkies run

At `60ba19ec` the three accepted CBR.2 compiler INTIN payloads had
identical SHA256 `a20bb154f7a685e63eac69265f61e6c207249f7066044565348be2051e94979d`.
The regenerated BLIBI had SHA256
`dd9a7d95475840ba8a15bc4aa8a37ac0727b29827bf0725535764b74995c15c9`.
Both scans and the Cambridge ICLIB scan found zero opcode or global
binding collisions. MR10 job 2300 saved `fb80.intcode` in
`workarea/cbr3-fb80-qnrytttz`. The runner passed the parsed job number
as text to the printer report formatter and stopped before submitting
the FB80 job. Reuse the saved deck with `--probe-deck`.

The composed candidate INTIN passed its audit at `f9cfa59f` with SHA256
`18db34d8d64041565d090f0b32171318b6ca671ad4eecafff0bbff86f65bdfa9`.
The only matches were the intended READREC and WRITEREC wrappers.
MVS job 2301 in `workarea/cbr3-fb80-avzel5vf` failed JCL conversion
before any step executed. The generated JCL used overlength temporary
data set names for the verifier. The runner now shortens and checks the
names and prints JES converter diagnostics from the saved report.


## FB80 job 2302

Job 2302 at `f83684fe` passed. The fixture writer, IFOX, IEWL and
independent verifier returned RC0. GO returned the expected RC8 with
interpreted result 23. The invalid 81-byte write emitted its diagnostic,
and the verifier confirmed all 240 output bytes and EOF. Evidence is in
`workarea/cbr3-fb80-37ciipl6`. The X-class registry records the private
allocation.

The next probe rebuilds from BCPL and checks diagnostics for lengths
0, ±79, ±81 and the minimum signed word, plus recovery after a missing
output selection and a raw write during a pending NAME card. It also
reads an independently generated textual card after two raw input
records. The independent output oracle still expects the same three
cards. These checks await MVS verification.

Jobs 2303 and 2304 at `efc75121` passed the expanded probe.
Job 2303 rebuilt the source under MR10. Job 2304 returned GO RC8
with interpreted result 23 and VERIFY RC0. All six invalid length
diagnostics appeared, along with the missing-selection and pending
text diagnostics. The probe read translated text after two raw records,
and the independent verifier confirmed the original three output cards.
Reports are in `workarea/cbr3-fb80-qxto66lj`.

Run `tools/checks/run-cbr3-fb80 --bounds` for the next target check.
Two additional jobs place the record vector at STACKEND − 20 and
exercise the full read/write sequence at that address. Each then
passes STACKEND − 19 to one opcode. The READREC overrun is attempted
after confirmed EOF to test the address check on that path. The
WRITEREC overrun is attempted with length 80 on the selected output.
Each job requires BYTE_ADDRESS for the intended X operand and
independent verification of the three valid output cards. These
bounds checks await MVS verification.

Jobs 2305–2308 at `8bec1414` passed the build, FB80 run and both
bounds cases. READREC and WRITEREC accepted the last legal span and
reported BYTE_ADDRESS for the next starting word, with D=38 and D=39
respectively. Both fault jobs preserved the three valid output records
and EOF. A fresh build and rerun passed again in jobs 2309–2312.
Reports are in `workarea/cbr3-fb80-p8k19kc9` and
`workarea/cbr3-fb80-a444dkfz`.

The next probe alternates between two live FB80 inputs and checks
their independent positions. It also checks WRITEREC recovery after
selecting an FB81 output. The `--geometry` run adds an FB81 input
case and requires READREC to report RECORD_READ with operand D=38.
The independent verifier still requires the same three valid output
cards and EOF. These stream and geometry checks await MVS verification.

Jobs 2313–2315 at `87097e21` passed. The probe preserved each FB80
input's position across selection, recovered after rejecting FB81
output, and reported RECORD_READ with D=38 for FB81 input. The
independent verifier confirmed the valid output cards and EOF in
both target jobs. Reports are in `workarea/cbr3-fb80-aeose0kx`.

Run `tools/checks/run-cbr3-fb80 --text-code-only` to replay the CBR.2
compiler panel using the audited compiler INTIN and the private CBR.3
ICINT20 build. Append the two approved ICLIB entries as a separate
INTCODE module. The panel checks nested GET, the missing-member
diagnostic, and two textual CODE compile, assemble, link and run
cases. This regression awaits MVS verification.

The private candidate passed the textual CODE panel at `452ac61a`.

| Job | Verified result |
| --- | --- |
| 2321 | Nested GET compiled and saved textual CODE at RC0. |
| 2322 | Missing-member diagnostic matched and GO returned the expected RC8. |
| 2323 | Nested GET output assembled, linked and ran at RC0 and printed A. |
| 2324 | Standalone probe compiled and saved textual CODE at RC0. |
| 2325 | Standalone output assembled, linked and ran at RC0 and printed A. |

The candidate compiler INTIN had SHA256
`ac5b534e3744b3c20ea73658fcfaed0e32518bbf272afbfcaab3c32f9a4b54f4`.
The compiler audit is in `workarea/cbr3-fb80-rwvwj_ut` and the
target reports are in `workarea/cbr2-panel-jl2p5lfq`. Run
`tools/checks/run-cbr3-fb80 --bounds --geometry` to exercise the
buffer limits with the current stream-switching and FB81 fixtures
in a single build and run.

## Proposed V/VB contract for review

Use the existing X38/X39 calling conventions for ordinary sequential
V and VB with no carriage control. Accept one complete record at a
record boundary. Use the RDW validation pattern already exercised by
BCPLQSAM as a technical reference. Keep the RDW in the private host
buffer and copy just the validated payload to or from the BCPL vector.
Limit payload to effective LRECL minus four and use a bounded private
buffer with geometry checked before transfer.

READREC returns the exact payload length and leaves bytes beyond that
length intact. Confirmed EOF returns −1. I propose using zero for an
empty record if independent MVS fixtures establish that the target
accepts an RDW-only record. WRITEREC uses the magnitude of the signed
count, checks it before arithmetic or copying, and diagnoses invalid
lengths without advancing output. Treat an invalid RDW as a read fault.

Test independently supplied V and VB data with uneven lengths, embedded
zero and high-bit bytes, the largest supported record, EOF, and an
RDW-only record on each format. Inspect the output RDWs and payload
bytes independently. Preserve the verified FB80 and textual CODE
paths in the same candidate.

After whole-record V/VB, review SETWINDOW and WRITESEG separately.
A positive window rounded to a multiple of four gives a non-final
piece at least four bytes long when it fills the window, so its
negative count cannot collide with −1. Confirm the historical
behavior for invalid windows and a short final piece before extending
the public contract. Keep QSAM spanned records separate from BCPL
windowing and confirm stream behavior at partial-record boundaries
before implementing the related controls.

## Combined FB80 regression and V/VB fixtures

Jobs 2326–2330 at `fb379be9` passed in one run. The independent
verifier confirmed the three valid records and EOF in each target job.
The two bounds jobs reported BYTE_ADDRESS on the intended opcode, and
the FB81 input job reported RECORD_READ. The build and reports are in
`workarea/cbr3-fb80-ul_12rig`.

The [Q.3 closure](../qsam/qsam-q3-closure-20261030.md) records V and VB
success with RDW-only records and payloads up to 1020 bytes. CBR.3 can
reuse the independent IFOX writer and verifier from Q.3. Run
`tools/checks/run-cbr3-fb80 --vvb-fixtures-only` to exercise the exact
writer-to-verifier fixture pair in two private MVS jobs. Each checks
seven payload lengths (0, 1, 12, 1020, 1020, 0, 1), the RDWs, all
payload bytes and EOF. This run establishes the fixtures for testing
the historical interpreter services. The V/VB interpreter path still
awaits implementation and its own target verification.

At `f115793d`, job 2331 passed the standalone V fixture with RC0 on
all six steps. The VB lookup timed out after submission with the
nine-character JOB name CBR3VBRDW. The runner now uses CBR3BRDW and
validates JES names before submission. Retry VB by itself with
`tools/checks/run-cbr3-fb80 --vvb-fixtures-only VB`. Reports for the
first attempt are in `workarea/cbr3-fb80-l1nd83ll`.

The VB fixture passed in job 2333 at `2fa24c25`, with RC0 for all
six steps and the independent seven-record verifier marker. Reports
are in `workarea/cbr3-fb80-298ys6wv`. Jobs 2331 and 2333 establish
that both target formats can carry an RDW-only record.

The next private ICINT20 candidate supports whole records on ordinary
V/VB DDs with effective LRECL 4–1024 and effective BLKSIZE from
LRECL+4 through 32760. It uses a 1024-byte QSAM stage, returns 0 for
empty records and −1 for EOF, and copies only the exact payload.
An invalid RDW faults before any BCPL payload copy. WRITEREC checks
the signed count against the selected stream's payload capacity.
The legacy 80-byte character path rejects variable-record transfers
before using its fixed buffer. V/VB character I/O and segmentation
require separate design and tests.

Run `tools/checks/run-cbr3-fb80 --vvb-only` to compile the BCPL
probe and run it between the independent Q.3 assembler writer and
verifier for both formats. The probe checks record lengths, untouched
tail bytes, guard words, invalid write lengths and repeated EOF.
The verifier checks every valid output byte and RDW. The interpreter
candidate's assembly and execution await MVS verification.

At `c60268ed` the MR10 build passed in job 2334 and saved
`workarea/cbr3-fb80-a80wrm58/vvb.intcode`. JES assigned job 2335
to the first V interpreter test. Report retrieval then stopped when
the slash in the report label was used as a path separator. The
runner now writes safe artifact names. The result of job 2335 remains
unconfirmed and the saved INTCODE can be used for the retry.

At `95b5fa14`, jobs 2336 and 2337 assembled and linked at RC0.
Both rejected an RDW while reading QVDATA and ended with RECORD_READ
and RC12. The independent output verifiers were bypassed. Reports
are in `workarea/cbr3-fb80-_wyw7apw`. The next run prints the two
RDW halfwords and effective payload limit when validation fails.
The stage header is initialized to all ones immediately before GET
to distinguish an untouched header from one returned by QSAM.

Jobs 2338 and 2339 at `2a81693e` both reported RDW length 5,
control 0, and maximum payload 0. QSAM returned the correct RDW for
the one-byte record after the RDW-only record. The candidate was
reading the live DCB LRECL as the maximum on every call, so the
previous record's length of four produced a zero-byte limit.
The next candidate snapshots effective LRECL in the dynamic
descriptor after successful OPEN and uses that value for raw
record validation. Reports are in `workarea/cbr3-fb80-afa7ibnp`.

## Whole-record V/VB verified

Jobs 2340–2346 at `7152b372` passed. The V and VB jobs each logged
three expected invalid-length diagnostics, returned result 27, and
passed independent verification of all seven RDWs, payloads and EOF.
The fresh FB80 build and the four target cases also passed, including
both buffer boundaries and the FB81 rejection. Reports are in
`workarea/cbr3-fb80-rrtcjeyv` and `workarea/cbr3-fb80-suwdo_26`.
Rerun `tools/checks/run-cbr3-fb80 --text-code-only` to check the
compiler path with this newer interpreter.

## Proposed segmentation contract for review

DOCMEMO Appendix A.2 and historical LIBHDR assign SETWINDOW to G!21
and WRITESEG to G!25. SETWINDOW rounds up to a four-byte boundary.
WRITESEG appends bytes without terminating the logical record.
Apply these controls to the verified FB80, V and VB record paths.

- SETWINDOW sets the selected input's READREC byte limit. Default
  to one whole logical payload. Accept 1–1020, round up to a
  multiple of four, and reject other values or changes during a
  partial record with a diagnostic that preserves the prior state.
- READREC copies up to the window, returns a negative count while
  bytes remain, and a positive count for the last nonempty piece.
  Empty V/VB records still return 0 and confirmed EOF returns −1.
  A non-final piece fills the positive four-byte-aligned window,
  so it cannot produce −1. A one-byte final piece returns +1.
  Each input retains its own cursor and unread bytes across
  SELECTINPUT. SKIPREC discards that suffix and leaves the next
  logical record available. If no suffix is pending, SKIPREC
  consumes the next record. Reject character reads with a raw
  suffix pending so neither path silently loses data.
- WRITESEG stages the magnitude of its byte count on the selected
  output. WRITEREC appends its bytes and commits one record. Validate
  the cumulative size before staging or writing. A rejected call
  preserves the pending bytes. FB80 requires a total of exactly 80
  at commit. V/VB accepts totals from 0 to the effective payload
  capacity. Each output retains its own prefix across SELECTOUTPUT.
  An unfinished raw record on close is diagnosed and discarded.
  Verified FB80 text output still works between complete raw
  records. A pending raw segment and character output must be
  resolved before switching modes on the same stream.
- Maintain pending buffers per stream, allocated when needed and
  released on close. Add job-private cases for rounding, exact
  window lengths, short final pieces, skip, interleaved input and
  output, invalid lengths, and incomplete close. Check the final
  records byte for byte with independent MVS fixtures.

Physical VS/VBS spanning, variable character I/O, TRIMINPUT,
BINARYINPUT and carriage controls remain separate scope decisions.
The next implementation requires approval of this contract and a
fresh dispatch and INTCODE audit before any new X-class allocation.

## Approved segmentation candidate

The owner approved the segmentation contract on 4 December 2026 EST.
The first implementation uses provisional X44 and X45 for G!21
SETWINDOW and G!25 WRITESEG. At `93e0b0a6` the inspected historical,
active and private dispatchers ended at or below X43. A literal scan
of 104 tracked INTCODE decks, extensionless MR10 decks and JCL,
including continued tokens, found no X44/X45 or G21/G25 bindings.
This scan does not resolve computed operands. The runner audits
the saved compiler INTIN and BLIBI on Morkies before it submits
jobs. The candidate INTIN must contain exactly the four intended
record wrappers. Final opcode allocation awaits target evidence.

Use `tools/checks/run-cbr3-fb80 --segments --bounds --geometry` for
FB80 and `tools/checks/run-cbr3-fb80 --vvb-only --segments` for V
and VB. These jobs rebuild their BCPL probes. The independent
assembler verifiers still compare the completed records and EOF.
The segment probes check four-byte window rounding, separate input
positions, suffix discard through SKIPREC, short final segments,
prefix preservation after a rejected length, and diagnosis on
close of a staged prefix. Physical spanning and variable character
I/O remain separate. Local JCL generation passed, and the candidate
awaits IFOX and MVS execution.

At `18740fa2` job 2347 compiled the FB80 probe at RC0. The saved
CBR.2 jobs and BLIBI passed the expanded audit, and the emitted
candidate INTIN contained exactly the four intended wrappers.
Jobs 2348–2352 then failed IFOX with one IFO209 at statement 384
before the interpreter could execute. The revised generator moves
the two copied DCB templates out of the directly addressed stream
data and loads their addresses through the reachable literal pool.
This gives the added dispatch and stream code room without changing
the interpreter's base-register convention. The target build is
pending. The previous report batch is in `workarea/cbr3-fb80-wkta4lgh`.

## Segmentation and textual CODE verified

At `5959faa6`, the relocated candidate assembled and linked at RC0.
The saved CBR.2 inputs, BLIBI and ICLIB passed the expanded audit.
The FB80, V/VB and compiler INTIN inputs contained exactly the
four record wrappers. Their SHA256 values were, respectively:

- `8183ac8c8a87ed7f71d58d560c75b1dfc2b0f1e19f18f484f6012ece4608a259`
- `2519669597b73e49c88b0ad6f8b198a4896bb8af72e473add10265b46a6181de`
- `fc124245a19886fd1d8ca17fe69b1666e0b8189394d09a9ae2e3ccb9347cac80`

| Jobs | Result | Reports |
| --- | --- | --- |
| 2353–2356 | Ordinary FB80, both buffer boundaries and FB81 input rejection passed. | `workarea/cbr3-fb80-ut6z2gba` |
| 2357 | FB80 segmentation, independent stream positions, skip and invalid request recovery passed. The independent verifier matched the three output records and EOF. | `workarea/cbr3-fb80-ut6z2gba` |
| 2358–2360 | The V/VB probe compiled at RC0. Both segmentation jobs reported the expected rejected length and unfinished-record diagnostics. The independent verifier matched all seven RDWs, payloads and EOF. | `workarea/cbr3-fb80-6k3xm956` |
| 2361–2365 | Nested GET, the expected missing-member diagnostic, and two textual CODE compile–assemble–link–run cases passed. | `workarea/cbr2-panel-ljw5qozh` |

## Whole-record V/VB confirmation and acceptance review

Jobs 2366 (V) and 2367 (VB) passed on `74d9c77f` using the
probe from job 2358 without requesting segmentation. That revision
changed only documentation from the candidate verified in jobs
2353–2365. Both jobs assembled and linked cleanly, issued the three
expected invalid-length diagnostics, and returned GO RC8 with
interpreted result 27. The independent verifier returned RC0 after
checking all seven RDWs, all payload bytes and EOF. The candidate
INTIN SHA256 matched the segmented V/VB run. Reports are in
`workarea/cbr3-fb80-l_d_jjp6`.

The evidence supports acceptance of the private ICINT20 candidate
for whole and segmented FB80, V and VB records, the recorded
X38/X39/X44/X45 assignments, and preservation of ordinary FB80
character I/O and textual CODE. The approved V/VB ceiling is 1020
payload bytes. The tested SKIPREC suffix-discard case is FB80.
The V/VB unfinished-close case verifies the discard diagnostic and
the independent byte check on the separate, completed output stream.

Physical VS/VBS spanning, variable character I/O, TRIMINPUT,
BINARYINPUT, carriage controls and SYNAD recovery remain outside the
verified scope. The owner accepted closure on 5 December 2026 EST.
See the [formal closure](cbr3-formal-closure-20261205.md). Candidate promotion is a separate decision.
