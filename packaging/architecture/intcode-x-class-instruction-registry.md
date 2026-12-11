# INTCODE X-class Instruction Registry

**Project:** BCPL for MVS 3.8 Reconstruction  
**Milestone:** Cambridge Compiler Bootstrap Restoration  
**March:** CBR.0 — Architecture and Dependency Reconciliation  
**Date:** 28 November 2026 EST  
**Review baseline:** `12336b3d9802dacd8416b08190ad9d6d6c0e078f`  
**Status:** Owner-approved governing registry, 28 November 2026 EST. Existing assignments are recorded, not newly allocated. CBR.2 allocated X40 on 2 December 2026.

## 1. Scope and authority

The X-class is INTCODE machine function 7 (execute operation). Its effective operand D selects an operation. X-class instruction numbers are independent of BCPL GLOBAL numbers, OCODE operators, System/370 opcodes and BCEX/BCRG package-local opcodes.

The historical basic machine defines X1–X23. The historical interpreter appendix and hand-written ICLIB define the existing implementation-dependent X24–X37. The registry preserves these meanings for the project; ICINT19 remains the independent accepted interpreter baseline. ICINT20 may change implementation details needed for its word representation and host interfaces without repurposing these assignments. Behavior changes must be documented and verified, not inferred from an allocation.

Authoritative source references (relative to the repository location `packaging/architecture/intcode-x-class-instruction-registry.md`):

- [Historical INTCODE specification and interpreter appendix](../../richards-bcpltape/mr10/text/intcode).
- [Historical bootstrap design](../../richards-bcpltape/mr10/text/bstrbcpl).
- [ICINT19 assembler](../../mr10-kit-compiler/asm/icintv19.asm), especially OP7, X1–X37, ICGETBY, ICPUTBY and INTERROR.
- [Canonical hand-written ICLIB](../../mr10-kit-compiler/source/iclib.int).
- [Global Number Registry](global-number-registry.md).
- [Approved CBR design discussion](cambridge-compiler-bootstrap-restoration-design-discussion-20261128.md), decisions 9–11.
- [Governing CBR milestone](../milestones/cambridge-compiler-bootstrap-restoration/milestone-cambridge-compiler-bootstrap-restoration.md).

## 2. Basic machine instructions — historical, retained

A and B are the interpreted accumulators; P is the interpreted frame pointer; C is the interpreted sequence control register; D is the effective instruction operand. `M[n]` denotes the interpreted word at address n. Unless explicitly described otherwise, the interpreter resumes instruction fetch. The table identifies operation semantics, not every exceptional case or internal register side effect.

| X-class | Operation | Effect |
| --- | --- | --- |
| X1 | Indirect load | A := M[A] |
| X2 | Negate | A := −A |
| X3 | Complement | A := bitwise NOT A |
| X4 | Return | C := M[P+1]; P := M[P]; A retains the function result |
| X5 | Multiply | A := B × A |
| X6 | Divide | A := B / A (integer quotient) |
| X7 | Remainder | A := B REM A |
| X8 | Add | A := B + A |
| X9 | Subtract | A := B − A |
| X10 | Equal | A := B = A |
| X11 | Not equal | A := B not equal to A |
| X12 | Less than | A := B < A |
| X13 | Greater than or equal | A := B >= A |
| X14 | Greater than | A := B > A |
| X15 | Less than or equal | A := B <= A |
| X16 | Left shift | A := B LSHIFT A; zero-filled |
| X17 | Right shift | A := B RSHIFT A; zero-filled |
| X18 | Logical AND | A := B LOGAND A |
| X19 | Logical OR | A := B LOGOR A |
| X20 | Not equivalent | A := B NEQV A (exclusive OR) |
| X21 | Equivalent | A := B EQV A (complement of exclusive OR) |
| X22 | Finish | Terminate interpreted execution with result zero |
| X23 | SWITCHON | Select C from the switch table beginning at C, using A as selector; default target if no match |

ICINT19 comparison operations return −1 for true and 0 for false. The X23 table layout is count, default target, then case-value/target pairs. Numeric overflow, division exceptions, shift-count boundaries, malformed tables and invalid addresses require separate behavioral verification; the registry does not certify them.

## 3. Existing implementation-dependent instructions — historical, retained

These assignments are used by hand-written ICLIB. The documented inputs refer to interpreted registers and stack cells, not host System/370 registers. A dash in the result column means no BCPL value is specified by this registry, not a preservation promise for every register. Wrappers may perform X4 after the service; operations that replace P/C or terminate execution have their own control transfer.

| X-class | ICLIB service | BCPL GLOBAL (MR10 ICLIB) | Input | Result / effect |
| --- | --- | ---: | --- | --- |
| X24 | SELECTINPUT | 11 | A = stream | Select current input |
| X25 | SELECTOUTPUT | 12 | A = stream | Select current output |
| X26 | RDCH | 13 | Current input | A = translated ASCII character, or −1 at end of stream |
| X27 | WRCH | 14 | A = character | Translate ASCII to host text encoding and write to selected output |
| X28 | FINDINPUT | 42 | A = interpreted counted string address | A = host input stream handle or failure result |
| X29 | FINDOUTPUT | 41 | A = interpreted counted string address | A = host output stream handle or failure result |
| X30 | STOP | 30 | A = interpreted stop value | Terminate interpreted execution with A as result |
| X31 | LEVEL | 31 | P = current ICLIB call frame | A = M[P] (caller frame pointer) |
| X32 | LONGJUMP | 32 | A = target P; B = target C | P := A; C := B; resume fetch at target |
| X33 | ENDREAD | 46 | Current input | Close selected input |
| X34 | ENDWRITE | 47 | Current output | Close selected output |
| X35 | APTOVEC | 40 | A = procedure entry; B = vector upper bound | Construct new frame at D := P+B+1; M[D..D+3] := M[P], M[P+1], P, B; P := D; C := A |
| X36 | GETBYTE | 85 | A = word address; B = byte index | A = unsigned byte |
| X37 | PUTBYTE | 86 | A = word address; B = byte index; M[P+4] = byte | Store byte at indexed location |

The operand ordering follows actual ICLIB: `LIP3 LIP2` sets B from the second BCPL argument and A from the first. X37 obtains its third argument from M[P+4]. X35 and X32 do not have a trailing X4 in the canonical wrappers. The canonical CHANGECO global 6 wrapper also uses X32; it does not have its own X-class assignment. The experimental `ICLIBC` candidate changes coroutine frame handling without introducing an X-class number; it is not the canonical ICLIB.

### ICINT19 representation and behavior qualifications

- X36/X37 address two interpreted bytes per fullword-backed word; the byte offset uses index/2, with bytes in the low halfword. X-class numbers do not prescribe the underlying packing. ICINT20's four-byte packing, including assembler C directives, string conversion and all affected library routines, must be verified together.
- X26/X27 and X28/X29 currently perform character encoding conversion at the host interface. ICINT20 must preserve ASCII internal text and distinguish raw binary operations from these text services.
- X30 propagates the interpreted result to the interpreter's return path. ICINT19's outer MVS main routine currently returns RC=0; do not interpret X30 as a guarantee that the MVS step RC equals A.
- X32/X35 are control-transfer mechanisms; their allocation does not imply that all stack, coroutine, bounds or exceptional behavior has been verified.
- X0 and every number greater than 37 fall through OP7 to INTERROR in ICINT19, which records diagnostics and exits interpreted execution with −1. This is not a claim of a nonzero JES step RC.

## 4. Project instructions and unallocated numbers

| Number | Status | Use / qualification |
| --- | --- | --- |
| X0 | Unsupported in ICINT19; no assignment | Do not allocate casually or treat as a no-op |
| X38 | Allocated to the CBR.3 ICINT20 candidate | Historical READREC (GLOBAL 23), verified for FB80, V and VB |
| X39 | Allocated to the CBR.3 ICINT20 candidate | Historical WRITEREC (GLOBAL 24), verified for FB80, V and VB |
| X40 | Assigned by owner to ICINT20 ordinary DD UNRDCH | See CBR.2 allocation below |
| X41 | Assigned to ICINT20 ordinary DD SKIPREC | See allocation below |
| X42 | ICINT20 DATE formatting | See entry below |
| X43 | ICINT20 WRAPOUTPUT candidate | See entry below |
| X44 | Allocated to the CBR.3 ICINT20 candidate | Historical SETWINDOW (GLOBAL 21), verified in jobs 2357, 2359 and 2360 |
| X45 | Allocated to the CBR.3 ICINT20 candidate | Historical WRITESEG (GLOBAL 25), verified in jobs 2357, 2359 and 2360 |
| X46 | Allocated to the CBR.6 ICINT20 candidate; in the repository interpreter source since CBR.8 (owner approved 2026-12-11, source only, not installed) | FLTOP (GLOBAL 311) floating-point helper; see [CBR.6 helper ABI](../milestones/cambridge-compiler-bootstrap-restoration/cbr6-float-helper-abi-20261209.md) |
| X47 and above | Unassigned in inspected dispatchers | No advance reservation or blanket availability guarantee |

The CBR.3 entries preserve historical globals 23 and 24. X38 takes the
vector address in A and returns the record length or EOF in A. X39
takes the vector address in A and the signed byte count in B. See the
approved FB80 contract and evidence below.

## 5. Allocation and implementation control — approved governing rules

1. Retain the historical meanings of X1–X37. Never repurpose an assigned operation or silently alter its ABI. Preserve ICINT19, original kit decks and canonical MR10 ICLIB.
2. Introduce an implementation-dependent operation only for a demonstrated machine or host service that cannot reasonably be supplied in ordinary BCPL. Prefer a maintained BCPL library when practical. Do not preallocate floating-point or other speculative services.
3. Before assigning a number, inspect this registry, historical and active interpreter dispatchers, hand-written INTCODE, relevant generated decks, compiler emission paths and tests. Record exact evidence scope and unresolved limitations. An unsupported number in one version is not alone evidence of availability everywhere.
4. Document owner/service, proposed number, applicable interpreter versions, interpreted A/B/P/C and stack operands, units, return value, changes to registers/stream state, error and termination behavior, encoding/packing, BCPL wrapper and GLOBAL linkage, source paths, compatibility impact and independent test oracle. Obtain owner approval of the number and contract before implementation; record the decision here and any linked Global Number Registry update.
5. Distinguish assigned, implemented, independently verified, and promoted status. An allocation is not acceptance of code; keep evidence linked by source revision. Check IFOX and IEWL, actual JES/interpreter results and independent semantic oracles as applicable. Explicitly verify unsupported-operation rejection at the accepted scope.
6. Use separately named ICINT20 candidates and corresponding ICLIB/BLIBI until promotion is separately authorized. Verify preserved X1–X37 behavior, changed representation-dependent services, and unaffected MR10/ICINT19 baselines. Record any retired instruction as a tombstone; require an explicit compatibility decision for reuse.

## 6. Reconciliation evidence and limits

Read-only inspection at the review baseline:

- Historical INTCODE description and appendix: basic X1–X23 and implementation-dependent X24–X37 agree with the current operation names and wrappers.
- ICINT19 OP7: all 37 entries confirmed, with corresponding handler inspection; no dispatch above X37.
- Retained assembler variants `icintv12.asm` through `icintv19.asm` and `icintv14-trace.asm`: direct `BE Xn` dispatch scan found X1–X37 in each, with no higher direct branch target. This is a dispatch-shape scan, not a semantic audit of all historical variants.
- Canonical `iclib.int` and experimental `iclib-co0-candidate.int`: inspected in full; no new instruction allocation.
- `syni.int`, `trni.int`, `cgi.int` and `blibi.int`: scan for whitespace-delimited direct Xn tokens found none greater than 37. Compact/modified forms, all archive fragments, all application decks and computed operation values were not exhaustively scanned. The subsequent [CBR.0 lexical audit](../milestones/cambridge-compiler-bootstrap-restoration/cbr0-global-and-word-representation-audit-20261129.md) scanned the tracked tree at its recorded revision, including continuation joining for recognized decks. X38 is used intentionally as an unsupported instruction in the ICINT13 MAPSTORE negative probe and its JCL copy; preserve that version-specific test and its tooling. No competing operational X38/X39 assignment was identified in the inspected scope. The CBR.3 FB80 entry below records the subsequent ABI approval and generated-deck/effective-dispatch review. Preserve unsupported-instruction verification for ICINT20 using an actually unassigned opcode at the time of verification. No claim of complete semantic vacancy.
- No MVS job, compiler invocation, assembly, link-edit, live regression or installation was performed for this registry. Existing acceptance evidence is preserved at its original scope. No code, global allocation, interpreter implementation or march status is changed.

## CBR.2 allocation, 2 December 2026

At `a892ca1f`, the historical MR10 kit ICINT cases end at 37, as do
the direct dispatch branches in ICINT12–19, the v14 trace variant and
ICINT20. MR10 kit CG emits F.X through OPCODE, whose successful results
are 1–23. A tracked-tree direct X40 text search including tests found
registry prose, hexadecimal data and unrelated names. A separate scan
of 57 tracked .int/.intcode files and tape syni/trni/cgi/blibi/iclib
decks, joining slash continuations and allowing IPGL modifiers and
leading zeroes, found no literal X40 operand. No competing assignment
was found. Computed effective operands, binary media and untracked
generated decks (including job 2149 on Morkies) were outside that scan.

Owner-approved X40 takes no interpreted register or stack operands.
Candidate ICLIB G!15 dispatches ordinary DD UNRDCH to X40 and returns
with X4. X40 preserves A/B/P, resumes normal fetch, returns no value
and issues no I/O. For a selected stream with a previous X26 result it
queues that internal ASCII character, newline or signed EOF for one
RDCH. Repeated requests coalesce. No selection or no previous read
leaves state alone. Closing the stream discards its state. Parameter
replay stays in ICLIB. X38/X39 remain provisional for CBR.3.

Verified under job-private ICINT20 at `a77d9652` on 2 December 2026.
Jobs 2150 and 2152 passed ordinary DD replay. Job 2153 verified X0
rejection. See the CBR.2 opening record for scope. Promotion is pending.

## X41 allocation, 2 December 2026

The owner approved ordinary DD SKIPREC and delegated future necessary
X-class assignments subject to registry checks. At `1a211e92` the tree
scan for X41 (including IPGL modifiers and leading zeroes) found the
proposal, registry range and S/370 LA hexadecimal opcode. A separate
scan joining slash continuations in the 57 tracked INTCODE decks found
no match. The historical kit ICINT and retained ICINT12–19 dispatchers,
ICINT20 dispatcher and MR10 CG OPCODE emission path have no competing
assignment. This lexical audit excludes binary media, computed effective
operands and untracked decks. The runner checks the saved job 2157 deck
before submission.

Candidate ICLIB G!26 uses X41 on ordinary input. No operands, stack
access or returned value. A/B/P are preserved and fetch resumes normally.
X41 discards the selected stream's replay history and spaces past one
physical record, including its synthetic newline. A pending synthetic
newline alone finishes the record. After a consumed newline the next
record is current. No selection or EOF requires no input. The operation
uses descriptor positions independently of text encoding. GET uses the
existing input and EOF paths. FINDPARM's single record is exhausted in
ICLIB. Jobs 2161 and 2162 at `b508db1e` verified the job-private
candidate with results 26 and 27. Promotion is pending.

## X42 allocation

At `fd028773`, no X42 operand was found in the 57 tracked INTCODE
decks after joining continuations. The active ICINT20 dispatcher ends
at X41. Historical dispatchers and compiler emission retain their
previously audited ranges. Other lexical matches are native output
text or the hexadecimal S/370 STC opcode. Computed operands and
untracked decks are outside this scan.

Candidate G!29 passes the address of a private three-word buffer in A.
X42 formats MVS TIME DEC into that counted ASCII buffer and returns its
address in A. Invalid destination ranges take the byte-address fault
path. The same buffer is reused by later DATE calls. The date conversion
uses the 1900/2000 century window. Job 2165 established the input word
for 3 December 2026. Target verification of the formatter is pending.

## X43 allocation

At `0e2b09b2`, no X43 operand appeared in the 57 tracked INTCODE decks
after continuation joining. The prior dispatcher ends at X42. The
other tracked lexical match is the hexadecimal S/370 IC opcode.
Computed operands and untracked decks are outside the scan.

G!33 passes the requested state in A. X43 treats zero as FALSE and
nonzero as TRUE and returns the old BCPL Boolean in A. The candidate
starts with wrapping enabled and uses one state per interpreter run.
With wrapping disabled, ordinary text output drops characters past
record width. Newline and close still flush. INTCODE output keeps
its own token handling. This candidate policy awaits MVS verification
and historical reconciliation.


## CBR.3 private FB80 allocation

On 4 December 2026 EST the owner approved the FB80 operand, result,
bounds and error contracts in the [CBR.3 opening record](../milestones/cambridge-compiler-bootstrap-restoration/cbr3-opening-20261203.md)
and the provisional numbers subject to the remaining deck audit.
The three saved CBR.2 compiler inputs, BLIBI and the Cambridge ICLIB
showed no competing assignments. The composed candidate payload
contained exactly the two intended wrappers. Job 2302 at `f83684fe`
verified FB80 through the private dispatch. The allocation applies to
that candidate. The default ICINT20 dispatcher and ICINT13 MAPSTORE
negative test retain their existing behavior.

## CBR.3 private segmentation allocation

The owner approved the segmentation contract in the
[CBR.3 opening record](../milestones/cambridge-compiler-bootstrap-restoration/cbr3-opening-20261203.md).
X44 takes the requested window in A. X45 takes the vector address
in A and the signed byte count in B. Both are procedures with
no BCPL result. X44 updates the selected input's window.
X45 stages raw bytes on the selected output. Rejected requests
preserve pending state. The private wrappers are
`21 LIP2 X44 X4 G21L21` and `25 LIP3 LIP2 X45 X4 G25L25`.

The tracked literal scan and saved CBR.2 compiler, BLIBI and ICLIB
audit found no competing uses. The generated FB80, V/VB and compiler
INTIN inputs each contained exactly the four intended wrappers.
Jobs 2357, 2359 and 2360 at `5959faa6` passed segmentation with
independent record and EOF verification. Jobs 2353–2356 verified
ordinary FB80 and rejection paths. Jobs 2361–2365 verified the
textual compiler path at the same revision. These are private
ICINT20 allocations.

## CBR.6 floating-point helper allocation

The owner approved X46 and wrapper G!311 `FLTOP` for CBR.6 (option B1)
on 9 December 2026. The selector, operand, result and status contract is
in the [CBR.6 helper ABI](../milestones/cambridge-compiler-bootstrap-restoration/cbr6-float-helper-abi-20261209.md).
The allocation applies to the private ICINT20 candidate only; the default
dispatcher keeps its behavior. The audit before use requires no X46
operand and no G!311 binding in the candidate compiler INTIN
(`tools/checks/run-cbr6-literals` fails if either is found). MVS
verification is pending.
