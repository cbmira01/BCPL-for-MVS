# NCC.2 — Equivalence with the restored compiler

**Status** — Opened 20 December 2026 EST. [CLOSED (qualified)](ncc2-closure-20261223.md) on 23 December 2026 EST.
**Prepared by** — ChatGPT Codex (GPT-6), 2026-12-20, owner approval recorded below

The owner approved the recommendations below and authorized committing and pushing records.
Starting revision on main is c029c6bc5f53336a266438425dd45e001b9adc47.
The [milestone](milestone-native-cambridge-compiler.md) remains open.
[NCC.0](ncc0-closure-20261219.md) and [NCC.1](ncc1-closure-20261220.md) remain closed.
The [approved execution contract](ncc0-execution-contract-20261218.md) governs.
No JES submission, production change, installation or code push is authorized by this opening.

## Inherited evidence

In the [CBR.9 ledger](../cambridge-compiler-bootstrap-restoration/cbr9-formal-qualified-closure-20261213.md),
rows 1 and 2 have native evidence from jobs 598 and 601–602 for bindings,
F selection and controlled ABORT. Row 3 retains the permanent static omission
of NEEDS "$LOAD$". JOB 602 exercised the overlay decision. Automatic ABEND
dispatch and general loader tracing remain outside those results.
Resolve rows 4 and 10 here. Preserve all other ledger dispositions, including
wide MAPSTORE counts, option A and report-only large literals.
DEBUGINT, ownership and the three retained checks remain with NCC.3.

## Approved comparison matrix

| Compiler | Text path | Direct path |
| --- | --- | --- |
| Installed RSTCOMP under ICINT20G | CODE assembled by IFOX | Binary FB80 SYSGO |
| Job-private CBRCOMP | CODE assembled by IFOX | Binary FB80 SYSGO |

For each applicable fixture compare down both columns and across both rows.
Record exclusions explicitly. Freeze source bytes and transformations, headers,
options, date input, selected Core Runtime objects, library and link order.
Match options between compilers and identify path-specific switches separately.
Use the [CBR.8 section split](../cambridge-compiler-bootstrap-restoration/cbr8-round-b-plan-20261211.md)
to avoid losing sections after the first END. Check complete section inventories.
Keep BOOT_OBJ and installed artifacts unchanged.

Preserve original CODE, listings, binary decks, maps and execution reports.
Record revision, input identities, job and step IDs, RCs, assembler severity,
expected and observed results and failures. Link and execute applicable
applications independently against predetermined output and RC expectations.
Keep compiler-source generation distinct from NCC.4 stage convergence,
which still requires identical date inputs and byte-identical ordered decks.

## Offline comparator and first tests

Decode ESD, TXT, RLD and END without text conversion of binary payloads.
Resolve identifiers to section and external names. Compare lengths, defined
byte coverage, entry, relocation targets, positions, widths and signs.
Apply relocations at common origins and compare machine bytes again.
Retain both raw and decoded differences, including packing and metadata.
For each difference record the pair, section, hexadecimal offset (or record
and column for metadata), both values, explanation and disposition.
An unexplained difference blocks acceptance.

Use [NCCEMPTY](ncc1-first-20261220.md) as the first reference. Expect
120 defined bytes, differences at X'05' and X'06' in the load at X'04',
and matching positive four-byte relocations at X'0C' and X'74'.
Preserve historical CG370. Report the two encodings individually.
No general instruction exemption applies. Distinguish constructed offline
fixtures from replay of the owner's original decks. Add negative tests for
altered payload, missing bytes, changed entry, relocation target, position,
width or sign, and malformed records. Check renumbered IDs and repacked
records separately from changes to executable content.

## Campaign order and permanent coverage

1. Verify the comparator offline, then exercise NCCEMPTY and small programs
   through the matrix. Batch compatible private jobs after separate approval.
2. Expand to regression programs covering integers, packed strings, EBCDIC
   boundaries, section names, dependencies, branches, procedures, globals
   and static storage. Derive expected bytes and behavior independently.
   Use the CBR.6 integer model for floating literals, arithmetic, FLOAT and FIX.
   Separate interpreted X46 evidence from native results.
3. Compare all ten compiler sections from bcpl, syn, trn and cg, COMPBLIB
   and applicable BLIB inputs. Select exactly one library per link.
4. Check K entry counts, C frame layout and overflow, and CK counting before
   checking. Keep procedure entries separate from code-site visits.
5. Exercise P and CP independently on both generation paths. Start with
   single-section fixtures because MAPSTORE sees the primary extent.
   Before application execution map emitted sites from listings and decoded
   objects to edges or blocks. Freeze hand-derived visits for each site.
   Adjust fixtures lacking a distinct required site before accepting coverage.
   Compare raw words and MAPSTORE separately, distinguish instrumentation
   calls and verify functional results with counting disabled.
6. Register permanent coverage with one suite owner per identity under the
   [RTR contract](../regression-test-registry/rtr0-contract.md). Validate the
   registry and coordinator. Review all differences and qualifications with
   the owner before closure.

| Fixture | Independent visits |
| --- | --- |
| Zero trips | Body 0, exit 1 |
| 1 through 4 | Body 4, even 2, odd 2, exit 1 |
| Two outer trips of three | Outer body 2, inner body 6 |
| Exit on third trip | Before test 3, remaining body 2, destination 1 |

No NCC.2 target evidence or acceptance is claimed at opening.


## Permanent coverage

The owner approved [suite 017](ncc2-registry-20261222.md) and its
18 identities on 22 December. The owner accepted all 18 outcomes on 23 December.

## Revision notes
- 2026-12-22 — ChatGPT Codex (GPT-6) corrected transposed C and K labels against the [approved interface](ncc0-compiler-interface-20261218.md) and both BCPL drivers. No option semantics changed.
- 2026-12-22 — ChatGPT Codex (GPT-6) linked the permanent suite record.
- 2026-12-23 — ChatGPT Codex (GPT-6) recorded suite 017 acceptance and NCC.2 closure.
