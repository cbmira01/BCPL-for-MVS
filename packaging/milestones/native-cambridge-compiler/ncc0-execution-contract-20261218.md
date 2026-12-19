# NCC.0 — Execution contract and plan

**Status** — APPROVED by the owner on 19 December 2026 EST. [NCC.0 closed](ncc0-closure-20261219.md).
**Prepared by** — ChatGPT Codex (GPT-6), 2026-12-18; owner direction/approval recorded below

This record consolidates the [opening](ncc0-opening-20261217.md) and subsequent decisions. On 18 December the owner retained D6, D8 and D9. On 19 December the owner accepted the full contract, including the matrix and comparison rules. No march transition, JES submission, installation, device operation, release or tape production is authorized.

## Decision register

| Decision | Current disposition |
| --- | --- |
| D1 | The owner opened Native Cambridge Compiler and NCC.0 on 17 December. |
| D2 | Cambridge first. BSL.0 waits for separate owner direction. |
| D3 | Approved scope below retains the five carried CBR.9 rows, library selection, DEBUGINT and all three outstanding checks. Keep NCC.0 through NCC.5 in order. Verify startup dependencies before executing CBRCOMP. |
| D4 | Approved for stage 1 and stage 2 objects. Require identical date inputs and byte-identical raw decks. Cross-path, restored-compiler and load-module comparisons below are approved. |
| D5 | Owner direction requires routine application development and self-reconstruction entirely on MVS. Keep repository bootstrap recovery. |
| D6 | Retain PM, $IOS$ and EDITMAIN as historical evidence only. Revisit only on a demonstrated dependency. |
| D7 | Approved shared Core Runtime objects. Build BLIB and COMPBLIB from common maintained source and select exactly one per link. Detailed release inventory remains separate. |
| D8 | Preserve distinct coverage of all three checks in permanent regression. Document exact replacement coverage before retiring any redundant assertion. |
| D9 | Prove effective ownership against existing assignments. No new allocations. Record verified bindings in the appropriate registry context after evidence. |

## Evidence boundary

The [17 December baseline](../../operations/clean-room-rebuild-20261217.md) records owner verification at 8fdde790. Rebuild RC 0, 312 PASS, one expected bootstrap 083 SKIP, zero failures or blocks across 14 supported selections. All eight native-compiler-build cases passed. Keep the replay of jobs 8826 and 8827 and uninterrupted [RTR.3](../regression-test-registry/rtr3-closure-20261216.md) separate. Do not repeat the rebuild, full campaign or parity campaigns without demonstrated cause and separate approval.

The [CBR.9 ledger](../cambridge-compiler-bootstrap-restoration/cbr9-formal-qualified-closure-20261213.md) remains authoritative. Rows 1–3 concern native execution, binding and static loading. Rows 4 and 10 concern bytes and code-site counts. Preserve rows 5–9 and 11–16 as reconciled in the opening. The temporary CBRCOMP links established construction only. No execution or fixed point is claimed.

## Execution sequence

1. Freeze the revision, source transformations, headers, options, date, library selection, runtime objects and link order. Distinguish the reduced image used by CBR.8 from installed RSTCOMP under ICINT20G. Keep the MR10 Kit Compiler and demoted Bootstrap toolchain separate.
2. Follow [source ownership](ncc0-source-ownership-20261217.md) and the [shared Core Runtime decision](ncc0-core-runtime-20261217.md). Reconcile production BCPLMAIN, BCPLIO and BCPLAPT with private CBR.4 behavior, excluding probe-only assertions and retaining CBR.7 fixes. Preserve BOOT_OBJ. Establish a job-private candidate before any promotion.
3. Use ENTRY BCPL. Preserve SECTION and NEEDS through compilation except the documented static omission of NEEDS "$LOAD$" from the prepared master. Check unresolved references, the [nine-address section table](ncc0-static-sections-20261217.md) and actual per-section exports. Import the entry and additional sections, then the selected library. Verify final addresses after runtime and optional extension registration. Prevent START on rejected initialization.
4. BCPLMAIN owns the global vector, stack, entry and termination. Verify G!0–699 and the default 16,384 usable root words plus 64 clearance words. The published extent minus default P3000 gives APTOVEC upper bound 13,448, requiring 13,449 words. Check the 5,000 minimum, active safe limit, actual frames, guard, high-water usage and cleanup. Never count clearance as workspace. Measure compiler inputs before choosing a larger default.
5. Follow the [DD and EXEC PARM contract](ncc0-compiler-interface-20261218.md). Verify G!45, START argument and G!39 agree after directive removal. BCPLIO owns selection, replay, member access, record boundaries and cleanup. Preserve FB80 binary SYSGO independently of CODE text. Verify FINISH, STOP and rejected startup through step RC and diagnostics.

## Approved acceptance matrix

All target rows are future work subject to separate authorization. A later row depends on the earlier evidence it uses.

| March | Exercise | Criterion |
| --- | --- | --- |
| NCC.1 | Before CBRCOMP, run a private ordinary application and compiler-style probe with identical runtime objects | Empty table preserves ordinary entry. A two-section call works in either physical order. Reject duplicate owners, invalid offsets, missing sentinel and unresolved symbols at the expected boundary. Exercise PARM, GET, stack limits and FB80 readback. |
| NCC.1 | Check actual compiler bindings and startup | G!1 COMPILE, G!150 FORMTREE, G!310 DEBUGINT, G!390 CODEGEN. Confirm all ten section witnesses and no overlay request. Preserve MR10's separate G!112 meaning. |
| NCC.1 | Exercise F and controlled ABORT | G!3 initially addresses compiler ABORT and differs from G!112 STANDARDABORT. After F they agree. Compare handler diagnostics and historical STOP(16) and STOP(100) targets separately from syntax STOP(8). No assumption of automatic ABEND dispatch. |
| NCC.1 | Compile a minimal program with /LN/ and then / | Assemble CODE through IFOX. Link each path independently and verify application output and RC. Exercise missing SYSIN, missing SYSGO, invalid options, header success and failure, and resumption. |
| NCC.2 | Compare representative programs and compiler inputs | Apply the comparison rules below. Include packed strings, section names, EBCDIC boundaries, floating literals and arithmetic against independent expectations. Distinguish native results from interpreter X46 evidence. |
| NCC.2 | Verify C, K, CK, P and CP | Check entry counts, frame layout and overflow separately from code-site execution. Require the independent P/CP cases below on both generation paths. |
| NCC.3 | Resolve retained checks, DEBUGINT and ownership | Verify signed diagnostic output, destination and side effects independently of the offline verifier repair. Record measured bindings and permanent coverage. Preserve any residual qualifications explicitly. |
| NCC.4 | Self-compile | Seed CBRCOMP produces stage 1 objects. Link CBRCOMP1 and repeat with identical inputs for stage 2. Link CBRCOMP2. Require byte equality and execute both generations against independent expected results. |
| NCC.5 | Verify MVS-only reconstruction and use | Install, compile an application, modify a controlled source copy, rebuild and verify using maintained source, headers, assembly, libraries, JCL and procedures. No routine Python, WSL, GitHub, emulator tooling, ICINT20G or RSTCOMP dependency. Obtain separate authority for target changes and campaigns. |

## Comparison rules

- **Approved IFOX versus direct SYSGO.** Preserve both raw decks. Decode ESD, TXT, RLD and END. Match section identities, lengths, defined bytes, external targets, relocation positions, widths, signs and entry. Compare machine bytes at common origins. Explain differences in record packing or identifier numbering. A matching IEWL map alone is insufficient.
- **Approved restored versus native.** Match inputs and options and compare generated sections and executable behavior. Identify every difference by section and offset. Leave unexplained differences open. Keep this result separate from convergence.
- **Approved stage comparison.** Compare ordered FB80 records byte for byte including sequence and date fields. Preserve both originals. Unequal date inputs invalidate the comparison. With equal inputs any differing byte fails. Report the first differing member, record and byte.
- **Approved load comparison.** Require equal executable content, entry and relocation semantics under identical link inputs. Permit only individually identified and documented non-executable linkage-editor metadata differences. No blanket exclusion.

## Independent code-site checks

[CG370](../../../richards-bcpltape/bcplib/bcpl/cg) requests counters after conditional jumps and at labels. INSERTCOUNT emits an aligned call and a counter word when the next eligible instruction is emitted. Source statements and emitted sites need not correspond one to one.

Before execution, map each emitted site to a control-flow edge or block using the listing and decoded object. Derive visits by hand from the fixture inputs. Compare raw counter words and MAPSTORE separately. Check P and CP independently against the same paths and compare functional results with counting disabled. Do not infer expected counts from the observed trace.

| Fixture | Expected visits for the indicated blocks |
| --- | --- |
| Pre-test loop, zero trips | Body 0, exit 1 |
| Four iterations with an even/odd branch over 1 through 4 | Body 4, even 2, odd 2, exit 1 |
| Two outer iterations of three inner iterations | Outer body 2, inner body 6 |
| Exit on the third iteration before the remaining body | Before exit test 3, remaining body 2, exit destination 1 |

Count entry and instrumentation calls separately. If a block has no distinct counter, document the actual placement and adjust the fixture to exercise the desired edge before accepting coverage.

## Permanent coverage and evidence

Apply the [registry contract](../regression-test-registry/rtr0-contract.md). Assign one suite owner per identity, preserve historical aliases and ordered references, and validate the YAML inventory and coordinator. No suite number or test identity is assigned here.

| Retained check | Distinct obligations to map in NCC.3 |
| --- | --- |
| run-cbr5-limits | Names, repeated and distinct dependencies, section size boundaries and rejection |
| run-cbr5-static | Multiple sections, bridge entry behavior, declaration-only NEEDS and unresolved references. Keep the shared-vector cross-call separate. |
| run-cbr7-round-b | Counter wrap, huge, boundary and malformed frame words. Reconcile private candidates with the maintained runtime. |

For each run retain revision, input identities, job and step IDs, RCs, assembler severity, maps, raw artifacts, expected and observed results and failures. Keep host verification, construction, execution and installation evidence separate. Preserve the six promoted suites and the supported production baseline. A future release or tape remains separately governed.

NCC.1 requires separate owner opening.

## Revision notes
- 2026-12-19 — ChatGPT Codex (GPT-6) recorded owner acceptance without changing the criteria.
