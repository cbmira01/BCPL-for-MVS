# Cambridge Compiler Bootstrap Restoration

**Project:** BCPL for MVS 3.8 Reconstruction  
**Date:** 28 November 2026 EST  
**Review baseline:** `3db2daab9d2b016e2185e2340e05212bb675ec85`  
**Status:** [CLOSED (qualified)](milestone-formal-qualified-closure-20261213.md), 13 December 2026 EST — established 28 November 2026 by owner approval; CBR.0 CLOSED (qualified), 29 November 2026; CBR.1 CLOSED, 1 December 2026; CBR.2 CLOSED, 3 December 2026 EST; CBR.3 CLOSED, 5 December 2026 EST; CBR.4 CLOSED (qualified), 7 December 2026 EST; CBR.5 CLOSED (qualified), 8 December 2026 EST; CBR.6 CLOSED (qualified), 9 December 2026 EST; CBR.7 CLOSED (qualified), 10 December 2026 EST; [CBR.8 CLOSED (qualified)](cbr8-formal-qualified-closure-20261211.md), 11 December 2026 EST; [CBR.9 CLOSED (qualified)](cbr9-formal-qualified-closure-20261213.md), 13 December 2026 EST.

## 1. Objective

Restore the historical interpreter-hosted Cambridge Compiler and its supporting execution environment so that construction of the native-running Cambridge Compiler is a straightforward final step rather than a separate major development effort. Preserve the interpreter-hosted compiler as a development and verification environment. The two Cambridge execution environments should use common historical compiler source wherever practical. The MR10 Kit Compiler remains a separate, preserved bootstrap system.

## 2. Governing decisions and authorities

The [approved design discussion](../../architecture/cambridge-compiler-bootstrap-restoration-design-discussion-20261128.md) records decisions 1–17, including historical authorities, verification philosophy and exclusions. Its revised sequencing supersedes only the relevant portion of the [post-Documentation Refactoring direction](../../architecture/post-documentation-refactoring-development-direction-20261128.md).

Consult the [nomenclature](../../architecture/runtime-and-library-nomenclature.md), [Global Number Registry](../../architecture/global-number-registry.md), [runtime interface conventions](../../architecture/runtime-interface-conventions-and-contracts.md), [runtime contract](../../architecture/runtime-contract-v1.md), [CG370 notes](../../architecture/cg370-architecture-notes.md), [stack-check checkpoint](../../architecture/stack-check-contract.md), [compiler reference](../../../docs/product/Reference-for-BCPL-Compilers.md), [runtime and libraries reference](../../../docs/product/Reference-for-the-Cambridge-Runtime-and-Libraries.md), [language reference](../../../docs/product/Reference-for-the-BCPL-Language.md), and [System Extensions reference](../../../docs/product/Reference-for-System-Extensions.md) within their individual authority and evidence scopes. The canonical [reconstruction procedure](../../../docs/Rebuild-BCPL-for-MVS-from-source.md), [test suite contracts](../../../tests/README.md), and [DR.6 closure](../documentation-refactoring/dr6-formal-qualified-closure-and-milestone-completion-20261127.md) remain effective. Historical source, documented historical intent, reconstructed behavior and actual MVS evidence are distinct authorities. Preserve the historical archive and record gaps and inferences explicitly.

## 3. Approved march roadmap

The owner approved the proposed CBR.0–CBR.9 identifiers and sequencing on 28 November 2026 by directing: “Commit the documents, and open CBR0.” Every march requires owner acceptance before closure and before opening the next march. Prerequisites refer to accepted results, not merely the existence of implementation code. Investigation may identify a dependency requiring an owner-approved resequencing.

| March | Title | Prerequisites | Decisions | Status |
| --- | --- | --- | --- | --- |
| CBR.0 | Architecture and Dependency Reconciliation | Milestone establishment | 1–17 | CLOSED (qualified) |
| CBR.1 | ICINT20 and Word Representation | CBR.0 | 4, 8, 9, 11, 15 | CLOSED |
| CBR.2 | Interpreted Library and Host Service Restoration | CBR.1 | 4, 5, 11, 13, 14, 15 | CLOSED |
| CBR.3 | Historical Record I/O | CBR.2 | 10, 11, 15 | [CLOSED](cbr3-formal-closure-20261205.md) |
| CBR.4 | Native Runtime and Compiler Library Integration | CBR.3 | 1, 2, 4, 5, 13, 14 | [CLOSED (qualified)](cbr4-formal-qualified-closure-20261207.md) |
| CBR.5 | CG370 Sections, Dependencies and Object Generation | CBR.3–4 | 3, 10, 11, 16 | [CLOSED (qualified)](cbr5-formal-qualified-closure-20261208.md) |
| CBR.6 | Floating-Point Restoration | CBR.5 | 6, 7, 8 | [CLOSED (qualified)](cbr6-formal-qualified-closure-20261210.md) |
| CBR.7 | Checking and Counting | CBR.4–6 | 4, 12 | [CLOSED (qualified)](cbr7-formal-qualified-closure-20261210.md) |
| CBR.8 | Source Restoration and Native Compiler Construction | CBR.1–7 | 2, 7, 8, 14, 16, 17 | [CLOSED (qualified)](cbr8-formal-qualified-closure-20261211.md) |
| CBR.9 | Reconstruction, Regression and Acceptance | CBR.8 | 17 and all preceding decisions | [CLOSED (qualified)](cbr9-formal-qualified-closure-20261213.md) (13 December 2026) |

### CBR.0 — Architecture and Dependency Reconciliation

Inventory the effective compiler, interpreter, BLIB/BLIBI/ICLIB dependencies, globals and X-class instructions. Inventory every `make-demoted.py` transformation and identify the relevant historical sources and acceptance test. Investigate the current bootstrap build graph, textual INTCODE packing, historical parameters, compiler library/ABORT behavior, workspace, GET, record I/O, DATE, section dependencies, floating point and instrumentation. Establish an INTCODE X-class Instruction Registry before allocating instructions. Reconcile the Global Number Registry; propose a collision-checked DEBUGINT replacement and obtain approval before assignment. Identify candidate build/install isolation and independent oracles.

The owner approved the [CBR.0 global and word-representation audit](cbr0-global-and-word-representation-audit-20261129.md) on 29 November 2026. The hosted lexical inventory completed successfully at its recorded revision. The owner subsequently approved permanent DEBUGINT G!310, recorded in the [Global Number Registry](../../architecture/global-number-registry.md); G!150 is reserved for FORMTREE. Reconcile effective owners and generated decks before implementation/acceptance; X38/X39 were carried forward for the CBR.3 allocation review. Use the word-representation inventory in CBR.1/2.

The owner approved the [candidate build, installation and promotion isolation architecture](cbr0-candidate-isolation-architecture-20261129.md) on 29 November 2026: preserve MR10/ICINT19 and BOOT_INTCODE, use CAMB_OBJ/CAMB_LOAD and proposed CAMB_INTCODE for ICINT20 and restored Cambridge Compiler artifacts, retain BOOT_DEVOBJ for native runtime candidates, and require explicit dependency selection and separate promotion approval. Detailed staging and allocation remain owning-march gates. No manifest change or MVS operation is authorized.

The owner approved the [independent verification strategy](cbr0-independent-verification-strategy-20261129.md) on 29 November 2026. Require independent expected results, actual MVS evidence at the applicable boundary, explicit component provenance and focused permanent regressions in the owning marches; preserve the accepted DR.5 baseline and perform expanded full regression in CBR.9.

The [final CBR.0 reconciliation and qualified closure recommendation](cbr0-final-reconciliation-and-closure-recommendation-20261129.md) maps all seventeen decisions, the fourteen preceding approved records, acceptance criteria and outstanding owning-march obligations. Formal qualified closure was accepted by the owner on 29 November 2026; see the [formal closure record](cbr0-formal-qualified-closure-20261129.md). CBR.1 was subsequently opened by owner handoff on 29 November 2026; see the [opening and completion contract](cbr1-opening-and-icint20-completion-contract-20261129.md).

**Acceptance:** Approved dependency inventory, registry foundation, verification plan, and candidate isolation approach. No implementation architecture for unresolved choices, numeric allocation or MVS operation is silently authorized. Detailed design decisions may remain gated in their owning marches.

### CBR.1 — ICINT20 and Word Representation

The owner opened CBR.1 on 29 November 2026 and authorized commitment of the [ICINT20 completion and failure contract](cbr1-opening-and-icint20-completion-contract-20261129.md). Distinguish normal interpreted termination, detected loader/interpreter failure and detected fatal host failure; preserve exact signed application results and ICINT19 behavior. Detailed design and independent MVS verification remain required.

The owner authorized commitment and continuation of the [ICINT20 loader and storage design](cbr1-icint20-loader-and-storage-design-20261129.md) on 29 November 2026. The permanent fixtures and their runner are documented under [cambridge-compiler/tests/icint20](../../../cambridge-compiler/tests/icint20/README.md).

Apply the [owner-approved ICINT20 bootstrap architecture](cbr0-icint20-bootstrap-architecture-20261128.md): fixed assembly-time PROGVEC capacity, dynamically obtained storage, targeted critical-operation bounds checking, and independent bootstrap verification. No runtime PROGVEC sizing option is required.

Develop a separately built ICINT20 with 32-bit interpreted words, four-byte packed strings/bytes, ASCII internal characters, appropriate program and stack storage and applicable textual INTCODE compatibility. Inspect existing deck encodings, GETBYTE/PUTBYTE, pack order, character boundaries and program loading. Do not assume two-byte-packed decks execute unchanged. Establish the minimum compatible ICLIB/BLIBI and test fixtures needed for initial bring-up; investigate how to generate four-byte-compatible library and application decks using the preserved MR10 bootstrap, with any necessary target-dependent changes separately justified. Avoid circular build dependencies. Preserve original ICINT19, MR10 BLIB/BLIBI and executable phases.

**Acceptance:** ICINT20 independently assembles, loads and executes controlled INTCODE programs on MVS; independent word, byte, string, arithmetic, storage-boundary and textual loading tests pass. Measured stack/program capacity and format limits are documented; ICINT19 remains intact.

The owner accepted CBR.1 on 1 December 2026. See the [formal closure](cbr1-formal-closure-20261201.md) and [MVS verification review](cbr1-verification-review-20261201.md).

### CBR.2 — Interpreted Library and Host Service Restoration

See the [formal closure](cbr2-formal-closure-20261203.md) and the [opening and verification record](cbr2-opening-20261201.md).

Adapt machine-dependent BCPL library source following historical MR10 BLIB/BLIBI/ICLIB division, regenerate ICINT20-compatible BLIBI, and extend hand-written ICLIB as needed. Bring up the existing Cambridge compiler under ICINT20 with only justified adaptations. Apply the [owner-approved EXEC PARM architecture](cbr0-exec-parm-architecture-20261128.md): separate runtime directives from application parameters, publish PARMS:45 and supply FINDPARM:39 over the unconsumed string; preserve MR10 OPTIONS DD and fixed-capacity ICINT20. Apply the [owner-approved historical runtime services architecture](cbr0-historical-runtime-services-20261128.md) for DATE, WRAPOUTPUT, UNRDCH and SKIPREC; apply the [owner-approved member-input architecture](cbr0-member-input-architecture-20261128.md) for FINDINPUT DDNAME(MEMBER), preserving ordinary DDNAME access and nested GET. Do not introduce a BCPLTIME dependency. Replace bootstrap host shims incrementally, retaining them until equivalent services pass tests. Preserve internal ASCII and localize text/target conversion.

**Acceptance:** Independently generated BLIBI/ICLIB work with ICINT20; restored services pass focused MVS tests (including missing members, replay, stream restoration and parameters), and a candidate interpreter-hosted Cambridge Compiler emits usable CODE that is assembled, linked and executed. Any remaining shim is explicitly recorded and owned for resolution before CBR.8 acceptance.

### CBR.3 — Historical Record I/O

The owner accepted CBR.3 on 5 December 2026 EST. See the [formal closure](cbr3-formal-closure-20261205.md) and the [opening and verification record](cbr3-opening-20261203.md).

Apply the [owner-approved record-I/O architecture](cbr0-record-io-architecture-20261128.md): historical READREC:23 and WRITEREC:24 through hand-written ICLIB, X38/X39 as allocated in the [INTCODE X-class Instruction Registry](../../architecture/intcode-x-class-instruction-registry.md), and existing stream infrastructure. Prioritize FB80 and mixed raw-record/translated-character output; then establish supported variable-length records, segmentation and associated controls. Preserve raw binary bytes; no BCPLQSAM dependency. Resolve precise errors, EOF, lengths and capacity from evidence.

**Acceptance:** MVS tests demonstrate logical records, exact lengths, EOF, recoverable errors, arbitrary byte contents and independent dataset comparison, including FB80 object-deck-shaped records. X-class allocations are approved and recorded; ordinary character I/O remains correct.

### CBR.4 — Native Runtime and Compiler Library Integration

The owner opened CBR.4 on 5 December 2026 EST. See the [opening and initial inventory](cbr4-opening-20261205.md). The owner accepted the tested scope on 7 December 2026 EST. See the [qualified closure](cbr4-formal-qualified-closure-20261207.md) and the [MVS acceptance review](cbr4-opening-20261205.md#cbr4-acceptance-review).

Relocate callable DEBUGINT from G!150 to the owner-approved permanent G!310 registry allocation, reserving FORMTREE:150. Apply the [owner-approved COMPBLIB architecture](cbr0-compblib-architecture-20261128.md): separate BLIB and COMPBLIB build variants from common source, with ordinary BLIB behavior preserved. Prefer a common Core Runtime with library selection at link-edit time, subject to detailed implementation design. Reconcile STANDARDABORT:112, first-phase F, global initialization and the runtime ABEND dispatch contract before implementation. Apply the [owner-approved EXEC PARM architecture](cbr0-exec-parm-architecture-20261128.md) to native initialization and parameter services. Restore required native runtime services, including historical FINDPARM, DATE and the [owner-approved member-input architecture](cbr0-member-input-architecture-20261128.md) as applicable; apply the [owner-approved historical runtime services architecture](cbr0-historical-runtime-services-20261128.md), correcting the incompatible WRAPOUTPUT contract, preserving and verifying UNRDCH, and implementing SKIPREC. Apply the [owner-approved native stack architecture](cbr0-native-stack-architecture-20261128.md), including the project-specific nS directive, distinct from first-phase compiler Pnnn; measure safe limits. Restore native READREC and WRITEREC under the [owner-approved record-I/O architecture](cbr0-record-io-architecture-20261128.md). Preserve the accepted coroutine and BCEX/BCRG contracts.

**Acceptance:** Collision-free effective global ownership; targeted native MVS probes demonstrate compiler-library selection/error paths and ordinary BLIB preservation; parameter and stack contracts and native member input are evidenced. Compiler-dependent ABORT tests that require the complete compiler are also required at CBR.8; no native compiler execution is needed for milestone acceptance.

### CBR.5 — CG370 Sections, Dependencies and Object Generation

The owner opened CBR.5. The [MVS acceptance review](cbr5-opening.md#cbr5-acceptance-review) records the completed job-private checks. The owner accepted the tested scope on 8 December 2026 EST. See the [qualified closure](cbr5-formal-qualified-closure-20261208.md).

Apply the [owner-approved CG370 architecture](cbr0-cg370-architecture-20261128.md): preserve and exercise historical SECTION and NEEDS processing, audit ASCII-host/EBCDIC-target boundaries, and document static-build adaptations. Verify textual CODE via IFOX and direct binary SYSGO via IEWL, preserving generator L and N semantics. Inspect ESD, TXT, RLD and END records independently and verify binary transport. Test multiple sections, named control sections, external symbols, relocations, static linkage and unresolved-dependency diagnostics. Treat historical dependencies such as `$LOAD$` explicitly: defer dynamic load-and-go and overlays without silently stubbing reachable requirements. External source splitting remains acceptable for MR10 bootstrap generation.

**Acceptance:** Independently inspected textual and direct binary object outputs link and run representative native BCPL programs with matching expected results; section and external reference behavior and diagnostics are evidenced by IFOX/IEWL/JES. No byte-for-byte identity between independently produced assembler and CG370 decks is required where equivalent relocation/link behavior is demonstrated.

### CBR.6 — Floating-Point Restoration

The owner opened CBR.6 on 9 December 2026 EST. See the [opening record](cbr6-opening-20261209.md) and the [qualified closure](cbr6-formal-qualified-closure-20261210.md).

Apply the [owner-approved floating-point architecture](cbr0-floating-point-architecture-20261129.md): preserve historical READFLOAT parsing and arithmetic sequence, replace the fatal MR10 derivative stub with calls to narrowly scoped System/370 floating-point helpers, and preserve MR10 unchanged. Obtain separate approval for the precise helper ABI and any X-class allocation. Distinguish host-side literal conversion from generated target arithmetic. Remove the fatal demotion stub when replacement is verified.

**Acceptance:** Actual MVS native execution of compiled BCPL programs proves floating literals, arithmetic, comparisons, conversions, storage and procedure interfaces against independent expected results, including appropriate representable boundary and error cases; both supported object-generation paths are covered. Historical sources and accepted MR10 baseline remain intact.

### CBR.7 — Checking and Counting

Apply the [owner-approved checking and counting architecture](cbr0-checking-and-counting-architecture-20261129.md): real inline counter accumulation, common checked-entry enforcement, historical MAPSTORE reporting and permanent regression coverage of C, K, P, CK and CP. Distinguish generator P (counting instrumentation) from first-phase Pnnn (workspace). Correct incomplete native combined-instrumentation support before executing such output. Establish permanent regression cases for valid execution, actual counts, reporting and checked overflow with verified frame-size handling. Verify CP as an explicit combined profiling configuration; do not claim untested combinations. Preserve the current default until a separate approved change is supported by evidence.

**Acceptance:** MVS native probes prove C, K, P, CK and CP with appropriate independently expected results and diagnostics; combined checking/counting enforces stack bounds and preserves procedure entry invariants. Historical `/CK` is established as a supported configuration at the verified scope; changing default is separately approved.

### CBR.8 — Source Restoration and Native Compiler Construction

Reconcile the complete transformation inventory. Remove unjustified demotions, retire `bootstrap-host.bcpl` only after verified replacement of every required service, document justified remaining MR10-only transformations, and preserve historical source. Build the restored interpreter-hosted Cambridge Compiler and use it to compile its own source components into native System/370 object modules. Construct compiler-specific libraries as approved; resolve actual global and static external dependencies and link the native compiler with IEWL. Verify both generation paths on compiler components at appropriate scope; at least one complete static construction path must yield the native compiler load module. No execution of that load module is authorized by this march.

**Acceptance:** Source provenance and demotion audit; verified interpreter-hosted compiler error behavior including F; complete native compiler object inventory, IEWL map and successful static linkage with intended entry and no unresolved required symbols. Native compiler execution and self-compilation are explicitly unestablished.

### CBR.9 — Reconstruction, Regression and Acceptance

Integrate accepted changes into canonical unattended reconstruction, using existing tools and approved promotion boundaries. Reconstruct ICINT20, its libraries, the restored compiler and the native compiler load module. Run the applicable full existing production regression and all permanent new tests, including independent MR10/ICINT19 preservation and relevant installed/source-selected modes. Reconcile evidence, documentation and outstanding qualifications. Retain previous results and failures as historical records.

**Acceptance:** Authorized clean-room reconstruction and full supported regression pass, no unexplained failure or blocked required case, existing case 083 expected SKIP preserved unless separately resolved, all new required cases pass, and documented scope plus owner acceptance. The pre-milestone baseline is 219 PASS / 0 FAIL / 1 expected SKIP / 0 BLOCKED at its recorded revision; the expanded suite is not constrained to 219 passes. No release production or native compiler execution/self-compilation is implied.

## 4. Global acceptance and deferred scope

All five required results in decision 17 must hold: (1) ICINT20 and associated libraries reconstruct; (2) restored interpreter-hosted Cambridge Compiler constructs; (3) it compiles its own source into native object modules; (4) those modules statically link into a native compiler load module; (5) supported functionality is preserved by full regression. Canonical unattended reconstruction and independent target evidence are mandatory. No general historical feature completeness claim follows.

Native compiler execution and self-compilation, dynamic loading and overlays, historical load-and-go, additional target architectures, general library/extension expansion, hosted MVS integration, substantial release-driver development, public release production, Decimal Arithmetic, and unrelated historical postmortem/runtime work are excluded. Preserve published RC4 artifacts and prior qualifications, BCEX/BCRG, existing System Extensions, and Coroutine Support Library.

## 5. Governance

Prefer real BCPL, System/370 assembler and JCL verified using MVS, IFOX, IEWL and JES. Maintain independently testable component boundaries and proportional documentation updates under DR.6. Test before committing when possible. Obtain owner approval for major architecture choices, allocations, commits/pushes, destructive operations, installation/promotion and release production. Do not repeat accepted verification without scope change or demonstrated defect. The roadmap is approved and CBR.5 is closed (qualified). Opening does not authorize subsequent implementation marches, allocation decisions, MVS jobs, destructive operations or promotion.

## 6. Establishment review

A separately named official project charter could not be located in accessible repository or project sources during this review. The repository README, existing approved milestone/architecture records, and owner handoff established the basis of this roadmap; they are not represented as the missing charter. The owner subsequently authorized opening CBR.0. Locate and reconcile the charter if available during CBR.0, and report any remaining authority limitation before march acceptance. Repository documentation was reviewed at the recorded HEAD, with focused excerpts of the long references; detailed source-level audits are CBR.0 deliverables, not completed by this establishment record.

## 7. CBR.0 formal opening — 28 November 2026 EST

**Owner direction:** “Commit the documents, and open CBR0.”

**Disposition:** Cambridge Compiler Bootstrap Restoration OPEN; CBR.0 — Architecture and Dependency Reconciliation OPEN. CBR.1–CBR.9 remain NOT STARTED. (Establishment-time text; all marches are now closed. See the [milestone closure](milestone-formal-qualified-closure-20261213.md).)

Begin with read-only, source-grounded dependency reconciliation and the inventory of existing allocations, instructions and demotion transformations. Establish the X-class registry foundation before any new instruction allocation; no replacement DEBUGINT global or X38/X39 assignment is authorized. Bring unresolved architecture choices to the owner individually. Preserve all accepted baselines, qualifications and historical sources. No MVS submission, runtime or compiler implementation, destructive operation, installation, promotion, release production or native compiler execution is authorized by this opening.

## 8. CBR.0 formal qualified closure — 29 November 2026 EST

The owner authorized closure following the final reconciliation. See the [formal qualified closure record](cbr0-formal-qualified-closure-20261129.md). Cambridge Compiler Bootstrap Restoration remains OPEN; CBR.0 is CLOSED (qualified); CBR.1–CBR.9 remain NOT STARTED. CBR.1 was subsequently opened on 29 November 2026; see the [opening record](cbr1-opening-and-icint20-completion-contract-20261129.md). The preceding status is historical. All retained qualifications and owning-march verification gates remain effective.

## Revision notes

- 2026-12-09 — Claude Code (Claude Sonnet 5.5): recorded CBR.5 CLOSED (qualified) in the status line, milestone table and CBR.5 section, per owner acceptance.
