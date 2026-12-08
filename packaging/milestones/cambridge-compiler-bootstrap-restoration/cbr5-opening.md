# CBR.5 — CG370 Sections, Dependencies and Object Generation

**Project** — BCPL for MVS 3.8 Reconstruction

**Milestone** — [Cambridge Compiler Bootstrap Restoration](milestone-cambridge-compiler-bootstrap-restoration.md)

**Status** — OPEN by owner direction. First MVS test proposed for review.

GitHub `main` and the local checkout both resolved to
[`2d9c7c76169bdb7511657bb0309ebe7c014bf6ba`](https://github.com/cbmira01/BCPL-for-MVS/commit/2d9c7c76169bdb7511657bb0309ebe7c014bf6ba)
at opening. This is the [CBR.4 qualified closure](cbr4-formal-qualified-closure-20261207.md).
The [CBR.3 closure](cbr3-formal-closure-20261205.md) verifies ICINT20 raw
FB80 transport alongside translated text and records the textual CODE
control. CBR.4 verifies native whole FB80 records on ordinary sequential
DDs using usable root-stack vectors. Native V/VB, segmentation and other
vector storage classes require separate evidence.

The [approved CBR.0 CG370 architecture](cbr0-cg370-architecture-20261128.md),
[demotion inventory](cbr0-source-demotion-inventory-20261128.md),
[Global Number Registry](../../architecture/global-number-registry.md)
and [nomenclature](../../architecture/runtime-and-library-nomenclature.md)
govern this opening. No separate charter surfaced in the tracked tree or
available project sources. The milestone's establishment review records
the same gap. Use the repository README, approved milestone and architecture
records, and owner directions as the available project authorities.

## Historical processing

| Stage | Source trace |
| --- | --- |
| SYN | `FORMTREE` accepts an optional leading SECTION followed by zero or more NEEDS directives. `RSPROG` requires a string and builds the tree nodes. For SECTION, it also saves a host-text name, capped at eight bytes, for compiler messages and NAME cards. The string tree operand follows its own path. [SYN](../../../richards-bcpltape/bcplib/bcpl/syn#L123) |
| TRN | The translator walks those leading nodes, emits each operator and its length-prefixed string operand, then emits STACK and the program body. `OUTSTRING` calls `OUTC`, which writes `CHARCODE` values into OCODE. [TRN directives](../../../richards-bcpltape/bcplib/bcpl/trn#L106) · [String encoding](../../../richards-bcpltape/bcplib/bcpl/trn#L1010) |
| CG370 | `CGSTART` reads the OCODE operands, chooses named CSECT or private code, and invokes `CGNEEDS` first for the implicit BCPLMAIN and then for each explicit NEEDS. `CGNEEDS` emits EXTRN when listing and retains packed names. The recovered `GENDCAX` has one call site, the BCPLMAIN module prefix. `XREF` resolves the packed name against the declaration list and records the relocation. Local fullword references use a separate fixup list. `DECKOUT` serializes ESD, TXT, RLD and END. [CG370 prefix](../../../richards-bcpltape/bcplib/bcpl/cg#L57) · [CGSTART and CGNEEDS](../../../richards-bcpltape/bcplib/bcpl/cg#L877) · [DECKOUT](../../../richards-bcpltape/bcplib/bcpl/cg#L1490) |
| Compiler master | `COMP` repeatedly forms a tree, translates it, and generates code for one section until source EOF. Each section has its own generator state. Prove consecutive object-module boundaries and output-stream behavior in MVS. [Master](../../../richards-bcpltape/bcplib/bcpl/bcpl#L265) · [DOCMEMO Appendix B.3](../../../richards-bcpltape/km10/docmemo#L1499) |

The MR10 bootstrap generator splits SYN/LEX, TRNA/TRNB and CGA–CGE at
their source separators and strips SECTION from those units, the master
and BLIB. It drops the master's leading `NEEDS "$LOAD$"`. These changes
apply to the source fed to MR10. The resulting Cambridge derivatives
retain the directive handling in SYN, TRN and CG370 for their own input.
Keep the splits on the MR10 path. For the ICINT20 test, use the CBR.3
compiler INTIN construction based on the CBR.2 four-byte TRNB, regenerated
BLIBI (the interpreted Base Library), and candidate ICLIB with the
record-I/O bindings. The resident derivative has a two-byte TRNB; CGA's
`PK370` already packs four bytes per target word and performs no character
conversion. [Bootstrap generator](../../../bootstrap-toolchain/bootstrap-cambridge/make-demoted.py)
· [CBR.2 candidate evidence](cbr2-opening-20261201.md#verification-result-for-owner-acceptance)

Historical MAKELIB derived `$LOAD$` from the historical machine-code
library and included it with the compiler root. The resident demoted
Cambridge bootstrap loads the compiler units together as INTCODE.
The master still contains overlay and load-and-go branches. Its
overlay test uses the unset state of `CODEGEN`; the load-and-go switch is
generator G. Omitting the directive leaves those source branches in place.
For native compiler construction, CBR.8 must reconcile actual loader
references and globals with the static source and IEWL map. Preserve the
historical archive and use no substitute loader. Dynamic loading,
overlays and load-and-go are excluded. Actual compiler first-phase F
verification and native compiler construction belong to CBR.8.
[MAKELIB](../../../richards-bcpltape/bcplib/jcl/makelib#L29)
· [Master overlay test](../../../richards-bcpltape/bcplib/bcpl/bcpl#L112)
· [CBR.8](milestone-cambridge-compiler-bootstrap-restoration.md#cbr8--source-restoration-and-native-compiler-construction)

## Host text and target bytes

| Field or path | Boundary to verify |
| --- | --- |
| BCPL source, compiler messages, textual CODE and NAME cards | ICINT20 text input maps MVS EBCDIC to internal ASCII. Text output through WRCH maps ASCII to MVS EBCDIC. The SYN copy of SECTIONNAME is host text. CGSTART, CGNEEDS and GENDCAX currently print their operand bytes with WRCH; the named listing needs host characters at that point even when the OCODE name already holds target bytes. [ICINT20 text I/O](../../../cambridge-compiler/asm/icintv20.asm#L1493) · [CGSTART](../../../richards-bcpltape/bcplib/bcpl/cg#L929) |
| OCODE names and application literals | The demoted master's CODE370 supplies ASCII-to-EBCDIC through CHARCODE, preserving zero and logical newline 10. TRN uses it for SECTION, NEEDS and string operands. SYN also applies CHARCODE to character constants. Treat these values as already encoded. The historical first-phase A switch can override CHARCODE with CODEA and stays outside the first test. [CODE370](../../../bootstrap-toolchain/bootstrap-cambridge/make-demoted.py#L237) · [TRN](../../../richards-bcpltape/bcplib/bcpl/trn) |
| Generated object bytes | Translate host literals at their target-field boundary. Audit the implicit BCPLMAIN name and its matching XREF key together, along with CSECT and external-name padding, card identifiers, sequence digits, and the compiler's module-header name. For example, the ESD tag requires `02 C5 E2 C4`; directly packing the ICINT20 literals gives `02 45 53 44`. Historical CGA copies the three DATE words directly into the target header, but ICINT20 DATE returns a length byte and 11 ASCII characters. Preserve numeric fields and packed instruction bytes. [CG370 prefix](../../../richards-bcpltape/bcplib/bcpl/cg#L57) · [Card fields](../../../richards-bcpltape/bcplib/bcpl/cg#L1454) · [ICINT20 DATE](../../../cambridge-compiler/asm/icintv20.asm#L3152) |
| FB80 transport | CBR.3 `WRITEREC` at G!24 copies the 80 bytes as supplied. It is the transport for pre-encoded object records. `WRNAMECARD` uses normal text output to the same DD. Keep this distinction and the native compiler's EBCDIC character representation when choosing conversion code. No new global or X-class assignment is proposed. [CBR.3 record writer](../../../cambridge-compiler/tests/cbr3/record-io.asmfrag) · [Global Number Registry](../../architecture/global-number-registry.md) |

## First MVS test proposal

Use one named section and the implicit BCPLMAIN external. Use the
historical START G!1, WRCH G!14, WRITES G!60 and NEWLINE G!63 through
LIBHDR. Write character `A`, string `"0"` and a newline, then call FINISH.
The expected application output is exactly one `A0` line and RC0.
The module prefix provides a real external relocation to BCPLMAIN. The
START trailer provides a local fullword relocation. This keeps an
extra dependency, a second section and NAME cards out of the first case.
The existing native BCPLMAIN imports the entry module's global trailer
and the selected BLIB explicitly. [Core Runtime startup](../../../bootstrap-toolchain/asm/bcplmain.asm#L130)

Batch both arms in one JES job. Build ICINT20 privately once, reuse the
same compiler INTIN and BCPL input in both compiler steps, and use
temporary datasets for the compiler, CODE, the two object decks and the
two linked load modules. Read existing approved inputs as needed. Use
the same explicit Core Runtime and Base Library inputs, named entry
and IEWL options on both arms.

| Arm | Generator options and verification |
| --- | --- |
| Textual CODE | Use `/LN/` with CODE allocated and SYSGO omitted. Require successful compilation and usable CODE with no SYSGO allocation. Assemble the emitted CODE through IFOX with ESD/RLD listing and an FB80 object output. Preserve the generated named CSECT in that input. |
| Direct SYSGO | Use the default generator field with CODE omitted and a temporary sequential FB80 SYSGO. Verify a nonempty object deck and the expected SYSPRINT behavior. Pass the original dataset as IEWL input. |
| Both | Before link-edit, use a separate MVS FB80 reader to report each deck's record bytes in hex. Check those bytes against independent object-record and program expectations. Use IEWL MAP/XREF to verify BCPLMAIN resolution and the entry, then execute both load modules and check the same independent output and RC. Retain both decks' hex, assembler and linkage editor diagnostics, and native output. |

Generator L enables listing and allocated CODE independently enables
it. Without CODE, listings go to SYSPRINT. Generator N clears DECK;
BINING can still run internal fixups and deck construction. Include a
later L-without-CODE case to isolate the SYSPRINT fallback. Keep these
generator options distinct from first-phase options.

| Record | Independent checks |
| --- | --- |
| ESD | EBCDIC tag and name fields, record length and entry boundaries, named SD and BCPLMAIN ER types, assigned IDs, section length and padding. |
| TXT | ESD ID, addresses, byte counts and bounds. Reconstruct the payload and check representative instructions, target literal bytes, counted module name and date against independent expectations. Keep binary bytes intact through MVS transport. |
| RLD | Decode reference and position IDs, flags, width and offsets. Verify BCPLMAIN resolves at the prefix address constant and START uses a local relocation at the global trailer. Decode IFOX's own record representation independently. |
| END | Verify record tag, placement, valid entry fields or their absence, and no records after END in this one-module case. Specify the same named ENTRY to IEWL on both arms and verify its map. |

## Remaining coverage in order

1. Finish the named case and the L/N controls. Then compile an unnamed
   section. Confirm IFOX private code and the direct PC ESD entry,
   and verify the IEWL entry convention for private code.
2. Feed two named sections through one source member. Verify ordered
   CSECT and object-module boundaries, distinct ESD/TXT/RLD/END groups
   and correct IEWL input assembly. Inspect per-section output stream
   reuse and verify which section supplies START. Decide how to exercise
   multiple application global trailers only after reviewing startup.
3. Add explicit NEEDS with a named provider and inspect EXTRN and ER.
   A declaration does not prove a relocation. Separately exercise the
   implicit BCPLMAIN relocation and a real secondary cross-section
   reference at the historical scope. Review the supported static
   mechanism before choosing how to generate that second reference.
4. Use generator M with named and private cases. Check the translated
   ` NAME name(R)` record after each eligible END, its absence after a
   private section, and the intended effect on temporary IEWL members.
5. Use NCAL and omit a provider for an actual relocation. Require an
   unresolved-symbol diagnostic from IEWL and suppress execution.
   Observe and report the result for an unused NEEDS separately.

Preserve ICINT19, the MR10 libraries, resident BOOT_INTCODE(CAMBCOMP)
and the verified textual CODE path. Pool related cases and save exact
JCL, input provenance, JES reports, summaries and record evidence.
Print each job number, PASS/FAIL, and relevant diagnostics. The owner
reviews the conversion boundary and first test proposal before a
CG370 implementation or candidate is staged, committed, pushed or
promoted.

## Textual CODE control and first object job

On 7 December 2026, Morkies ran the unchanged CBR.3 textual CODE
control. Jobs 2472 and 2475 compiled with RC0. Job 2473 passed the
missing-member oracle with expected GO RC8. Jobs 2474 and 2476 passed
the native IFOX, IEWL and execution checks at RC0. The private compiler
INTIN SHA-256 was
`fc124245a19886fd1d8ca17fe69b1666e0b8189394d09a9ae2e3ccb9347cac80`.
Reports are in `workarea/cbr3-fb80-gdv5afyn` and
`workarea/cbr2-panel-hkcn69lu` on Morkies.

Use [run-cbr5-object](../../../tools/checks/run-cbr5-object) to submit
the two arms together, first with that private INTIN. This first run
measures what the existing compiler emits for a named section through
each path. The source audit predicts encoding failures. Preserve both
arms' evidence before changing the compiler. The runner will also take
a replacement private INTIN for the subsequent comparison. The
[BCPL program](../../../cambridge-compiler/tests/cbr5/named.bcpl) selects
the tested section and output. The separate
[FB80 reader](../../../cambridge-compiler/tests/cbr5/dump-fb80.asm)
emits hex from both object datasets and leaves them intact for IEWL.
The host checker follows IBM's [object deck format](https://www.ibm.com/docs/en/hla-and-tf/1.6.0?topic=output-object-deck)
and checks the module prefix, date, name and START trailer against
BCPL and MVS expectations. The paired job awaits MVS evidence.

## Job 2477 and private CG370 candidate

Job 2477 ran both compiler steps at RC0. IFOX rejected the textual
CODE with IFO016 (invalid name field). The MVS FB80 reader recovered
six direct cards; all four record types had ASCII identifiers. For
example, ESD arrived as `02 45 53 44` and IEWL rejected the direct deck
at RC12 with IEW0222, IEW0123 and IEW0143. This establishes that those
ASCII bytes were written to the FB80 dataset. No application ran.
The reports and direct deck are in `workarea/cbr5-object-y2wnd8n2`
on Morkies.

The job-private candidate keeps generator names in host ASCII after
reading their target-encoded OCODE operands. CGSTART can then print
SECTION and NEEDS through the normal ICINT20 text path and compare
external-reference keys in one representation. CGA encodes a copy of
the counted date and the module header name for the target. CGD
encodes ESD names, deck identifiers, blanks and sequence fields as
EBCDIC. Existing instruction and numeric fields, application literal
encoding, driver options and raw FB80 transport are used as before.
The NAME card still follows normal character I/O.

The runner's `--rebuild-cg370` option builds CGA, CGB and CGD together
using the CAMBBLD MR10 compile steps with private inputs and temporary
outputs. It identifies the corresponding baseline INTCODE modules by
their historical global bindings and checks the exported global set
of each replacement. The rebuilt INTIN and build reports are saved
before the paired object job runs. MVS verification is pending.

## Jobs 2478–2479 and unnamed-section coverage

Job 2478 rebuilt the three private CG370 sections and matched their
global exports. The resulting INTIN SHA-256 was
`3a697b0ca0249148a9aae21ebc79b88d7775616d57648c4a5253cb0f07fb6c21`.
In job 2479, both compiler, IFOX, IEWL and native execution paths
returned RC0. Both linked programs printed `A0`. Independent inspection
passed the direct deck, including one ESD, three TXT, one RLD and one
END record. The textual deck failed the prefix oracle before the rest
of its fields were checked. Reports and both FB80 decks are in
`workarea/cbr5-object-1rru6scq` on Morkies.

The prefix check now accepts the two equivalent encodings of
`L 4,12` using R15 for the IFOX path. It still requires the historical
CG370 encoding on the direct path. The STM, BCR and both relocation
checks remain mandatory. Replay job 2479 from the saved reports to
identify the observed bytes and finish the independent check.

The next case uses the same BCPL body with SECTION omitted. It
checks the private-code ESD on both paths. IEWL selects the initial
section of each input without an explicit ENTRY control statement.
Generator M must leave the private direct deck without a NAME card.
Two named compile steps in the same job isolate the listing switch.
With CODE and SYSGO omitted, only `/LN/` should list its CSECT on
SYSPRINT. Reuse job 2478's saved compiler INTIN for the batch.

## Jobs 2479–2480 and IEWL entry selection

Replaying job 2479 passed both named object decks and both application
runs. IFOX put R15 in the RX index field (prefix
`90ECD00C584F000C07F4`), while direct CG370 used the base field
(`90ECD00C5840F00C07F4`).

Job 2480 passed independent inspection of both unnamed PC decks and
the L/N control. The textual link returned RC0, then RUNT abended
S0C1 with a PSW instruction address of 4. JES skipped the direct link
and run. The report directory is `workarea/cbr5-object-s82jbuqm`.

With no explicit ENTRY, IEWL can use the first END that supplies an
entry point before applying its first-section default. The generated
private deck leaves the field blank, and the installed Core Runtime
assembly sources include explicit END entries. That makes the default
entry choice for this input unreliable. See the IBM [Linkage Editor
User's Guide](https://bitsavers.org/pdf/ibm/370/MVS/GC26-4061-1_MVS_370_Linkage_Editor_Users_Guide_Dec85.pdf#page=127).

The private execution checks now use temporary link-input copies with
an explicit END entry at offset zero of PC ESDID 1. The raw object
records remain independently inspected, including the generator's
original END and private NAME suppression. The FB80 reader prints the
patched END fields so the checker can verify the sole change to the
link copy. Both IEWL steps precede native execution. The direct
execution step may run after a textual abend if its own inputs passed.

The same JES job compiles two named sections from one source stream
with generator L and M. Each declares the other with NEEDS. The
checker expects ordered CSECT and EXTRN lines, separate ESD/TXT/RLD/END
groups, and an EBCDIC NAME card after each END. It also verifies that
each additional declaration has no relocation. This batch inspects
the multi-section listing and direct object output. Link-edit
behavior for that multi-section input remains a later check.

## Job 2481 and static-link evidence

Job 2481 passed all 17 steps at RC0. Both raw unnamed decks had one
PC definition and the expected BCPLMAIN and START relocations. Both
temporary link copies selected PC ESDID 1 at offset zero, and both
linked applications printed `A0`. The L/N listing control and the
two-section L/M case passed, including separate record groups,
matching EXTRN and ER declarations, and the two translated NAME
cards. Reports and FB80 bytes are in `workarea/cbr5-object-9092b7xc`
on Morkies.

The [static link batch](../../../tools/checks/run-cbr5-static) compiles
two named sections with distinct START routines in one direct FB80
stream. The [IFOX entry bridge](../../../cambridge-compiler/tests/cbr5/static-entries.asm)
contains a V relocation for each section. Two IEWL links select the
bridge's two entry labels and must resolve both V constants. The
executions independently expect `A0` and `B1`. On entry, BCPLMAIN
imports the selected application's START trailer. The experiment
requires no merged application global table.

The same batch places a declaration-only `NEEDS "CBR5GAP"` in a
separate input and records IEWL's treatment. A second link-only test
includes the bridge with CBR5APP but omits the actual V target
CBR5TWO. It requires an unresolved-symbol diagnostic. This exercises
a real secondary external relocation without assigning new behavior
to the historical NEEDS syntax. The candidate INTIN from job 2478
is reused. MVS results are pending.

## Job 2482 and NAME member selection

Job 2482 assembled, link-edited and ran both positive static entries
at RC0. Independent inspection passed all three Cambridge object
streams and both V relocations in the IFOX bridge. Both link-only
tests returned RC4. IEWL identified CBR5GAP in the declaration-only
case and CBR5TWO when the bridge's actual relocation target was
omitted. Neither link-only case had an execution step.

The host verifier rejected the XREF row it expected for CBR5TWO.
The saved report is in `workarea/cbr5-static-jfs5hauo`. The revised
replay verifies the exact FB80 relocations independently, the
definitions and the two selected entry addresses in the IEWL maps,
and the two distinct execution outputs. It retains the full XREF
reports. Acceptance of the replay is pending.

The NAME member batch gives IEWL the two original compiler-produced
NAME cards. The SYSLIN input places the runtime includes and explicit
ENTRY before each named object deck. IEWL must produce two members
in a single temporary load PDS, then JES must load CBR5APP and CBR5TWO
by name and obtain `A0` and `B1`. The job independently checks the
two original FB80 streams. See the IBM
[Linkage Editor User's Guide](https://bitsavers.org/pdf/ibm/370/MVS/GC26-4061-1_MVS_370_Linkage_Editor_Users_Guide_Dec85.pdf#page=129)
for NAME-delimited input. MVS results are pending.

## Jobs 2482–2483 verification and historical limits

The saved job 2482 replay passed. The IEWL maps selected bridge
offsets 0 and 6, and the applications printed `A0` and `B1`.
IEW0461 and RC4 occurred both for the declaration-only CBR5GAP and
for the actual missing CBR5TWO relocation target. Independent RLD
inspection distinguishes those cases.

Job 2483 passed at RC0 throughout. IEWL used the compiler's
`NAME CBR5APP(R)` and `NAME CBR5TWO(R)` records. JES found both
members in the temporary load PDS and ran them by name. The
reports and FB80 captures are in `workarea/cbr5-static-m45eqgd9`
on Morkies.

The last planned evidence batch addresses the limits called out by
CBR.0. [run-cbr5-limits](../../../tools/checks/run-cbr5-limits) exercises
an overlength section and dependency name, three distinct explicit
NEEDS declarations plus a repeat, and the transition to a second ESD
card. It compares CG370's listing and direct object records, and
observes IFOX's treatment of the repeated EXTRN. Two other inputs
put generated text below and above CG370's ceiling of 4,095 words.
The below-limit listing must assemble. The above-limit case must
return RC8 and report CG370 diagnostic 317. The candidate INTIN
from job 2478 is reused. Results are pending and CBR.5 remains open.

## Job 2484 and revised size inputs

Job 2484 compiled both dependency arms at RC0 and captured the direct
FB80 deck. IFOX rejected the repeated CBR5RPT1 with IFO196 and RC8.
The SMALL and LARGE compiles both returned RC8 before reporting a
section length. ASSMALL was bypassed. These two results do not
establish the code-size threshold. The saved report is in
`workarea/cbr5-limits-5ilai3zm`.

Replay the dependency subpanel from that report to check the
captured ESD, listing and IFOX diagnostic independently. The new
batch adds a distinct-only EXTRN control and uses single-record
string literals in small blocks for the size cases. This controls
physical source-record continuation and parser recursion separately
from generated section length. It also prints syntax, translation and
generator diagnostics so an early error can be distinguished from
CG370 diagnostic 317. Results are pending.

## Job 2485 and isolated size checks

The job 2484 replay passed the independent eight-byte name,
repeated NEEDS and second ESD checks. The replay also identified
the original multiline-string syntax error in its size inputs.
IFOX's IFO196 and RC8 for the repeated EXTRN are now established
as the expected textual result.

In job 2485, the revised single-record input compiled the SMALL
section to 2,890 words at RC0. The larger input abended S322 before
reporting a section length or diagnostic 317. JES bypassed the
remaining IFOX and FB80 inspection steps. The report is in
`workarea/cbr5-limits-20yl802w` on Morkies.

The runner now submits the dependency and below-limit checks before
an independent above-limit job, and saves both reports separately.
Both size cases use the same listing options and inputs near the
historical ceiling, chosen from the measured size of the 140-literal
input. The above-limit job has a one-minute step limit and prints
SYN and TRN phase measurements along with CG370 diagnostics.
Acceptance still requires IFOX to assemble the below-limit output
and CG370 to report diagnostic 317 and RC8 after measuring the
above-limit section.

## CBR.5 acceptance review

Morkies verified the final limits batch at `83c4cdb6`. Job 2486
confirmed eight-byte section and dependency names, two ESD cards,
and IFOX's RC8 with IFO196 for repeated EXTRN. The distinct EXTRN
control assembled at RC0. CG370 produced 4,018 words for SMALL and
IFOX assembled the listing at RC0. Job 2487 measured 4,202 words for
LARGE and stopped with CG370 diagnostic 317 and RC8. Both results
bracket the historical 4,095-word check. The reports are in
`workarea/cbr5-limits-bfg7s2df/dependencies-and-below` and
`workarea/cbr5-limits-bfg7s2df/above-limit`.

| Scope | MVS evidence |
| --- | --- |
| Compiler provenance | Job 2478 rebuilt CGA, CGB and CGD with preserved global exports. The job-private INTIN for the acceptance runs had SHA-256 `3a697b0ca0249148a9aae21ebc79b88d7775616d57648c4a5253cb0f07fb6c21`. |
| Named and private objects | Job 2479 passed both named paths, and job 2481 passed both private paths. Independent checks decoded ESD, TXT, RLD and END and verified EBCDIC headers, dates and literal bytes. Both linked programs printed `A0` in each job. Private execution used temporary link copies with explicit PC entries. |
| Output switches and section boundaries | Job 2481 verified the L/N listing control, two sections in one source stream, their declarations and separate record groups, and NAME emission for named sections with suppression for private code. |
| Static linking and unresolved references | Job 2482 verified the two V relocations in the IFOX bridge, the IEWL entry offsets and outputs `A0` and `B1`. Under NCAL, both a declaration-only ER and an actual missing relocation target produced IEW0461 and RC4 in their respective link-only cases. |
| NAME member behavior | Job 2483 verified that IEWL used the compiler's NAME cards and that JES ran the two resulting temporary load members by name. |
| Historical limits | Jobs 2484 and 2486 established name clipping, duplicate declaration emission, ESD continuation and IFOX duplicate rejection. Jobs 2486–2487 verified the below-limit and above-limit cases. |

The evidence meets the CBR.5 criteria at the job-private scope.
The textual and direct object paths produce equivalent results
for the tested applications. Further native compiler construction,
source reconciliation, the static `$LOAD$` dependency audit and
actual compiler first-phase F belong to CBR.8. Assess the historical
first-phase A option alongside that representation reconciliation.
Dynamic loading, overlays, and load-and-go remain outside this
milestone. Promotion of the job-private candidate remains a separate
decision. CBR.5 awaits owner acceptance and formal closure.
