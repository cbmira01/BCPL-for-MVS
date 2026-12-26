# BSL.4 — Distribution proposal for the library payload

**Status** — **PROPOSAL, not approved, nothing built.** Written under [BSL.4 rule I9](bsl4-opening-20261226.md); it recommends and does not decide. Release inclusion, any manifest change, any tape layout and any installation are separate owner decisions (rules I8 and I10). No manifest, `config/dspal.yaml` or dataset was changed by this record.
**Prepared by** — Claude Code (Claude Sonnet 5.5), 2026-12-26; owner direction: BSL.4 rules I8 and I9 confirmed 26 December 2026. Owner approval of this proposal: none yet.

## What is being proposed for

The six BSL sections (73 routines), the seven GET header members, the manual and four tested examples, so that a recipient of a release that carries the native Cambridge compiler can use the library **on MVS alone**. Release rules that already hold: tapes carry only the MR10 kit compiler and the native Cambridge compiler with its library (the bootstrap compiler never goes on tape), nothing a recipient runs names `HERC02` or this bench (D10), and rights are preserve-first with no new grant.

## Payload parts and sizes

| Part | Contents | Size |
| --- | --- | --- |
| Headers | `BSLCHR`, `BSLSTR`, `BSLCVT`, `BSLMATH`, `BSLARR`, `BSLSORT`, `BSLCOLL` (80-byte records, 80-byte blocks, because `GET "HEADERS(...)"` needs such a library) | 262 records |
| Sources | `BSLSTR`, `BSLCVT`, `BSLMATH`, `BSLARR`, `BSLSORT`, `BSLCOLL` (member names are the section names) | 1035 records |
| Objects | the six section object decks built by the native compiler | not measured; binary FB80 relocatable decks, which must use the binary-safe path and never CP037 text conversion |
| Examples and sample JCL | `EX1` to `EX4` sources and their expected output, and a sample compile, table, link and run job with symbolic data set names and no job card | about 166 records of examples; JCL to be written |
| Manual | the guide as plain text members (a rendering of `docs/Guide-to-the-BCPL-Standard-Library.md`) | about 24 KB |

The tests, the host table generator and the bench scripts stay in the repository; they are not payload.

## Options

| Option | What a recipient gets | For | Against |
| --- | --- | --- | --- |
| **A. Source only** | Headers, sources, examples, sample JCL, manual | Smallest, all text, no binary-handling risk; the recipient proves the compile with the tape's own compiler | Every recipient must compile six sections before first use; a compile failure on a different region size is theirs to debug |
| **B. Source and objects** (recommended) | A as above, plus the six object decks | Ready to link on day one; the sources remain for audit and for rebuilding; the objects were produced by the shipped compiler | One more dataset on the binary-safe path; object decks must be rebuilt for each release candidate and checked against the tested ones |
| **C. Objects only** | Headers, objects, manual | Smallest runtime payload | No source to audit or to adapt; weakest for a reconstruction project that preserves evidence |

## Recommendation

**Option B**, as one new manifest group `bsl` with four datasets under the existing `{HLQ}.BCPL.` template style: `{HLQ}.BCPL.BSL.HEADERS` (PDS, FB 80/80), `{HLQ}.BCPL.BSL.SOURCE` (PDS, FB 80/800), `{HLQ}.BCPL.BSL.OBJ` (PDS of object decks, FB 80/800, binary-safe), and `{HLQ}.BCPL.BSL.SAMPLE` (examples, expected outputs, sample JCL and the manual as text members). Profiles: **`native-only` and `combined` include `bsl`; `mr10-only` does not**, because the library needs the native compiler and runtime. The library's own link list uses the native runtime objects (`NCCLIB`, `NCCAPT`, `NCCIO`, `NCCMAIN`, `NCCSEC`, `NCCLEV` and the four `BCPL*` boot objects); the release must therefore carry those runtime objects under names the sample JCL can reference, and the sample JCL must say so.

## What the manifest and tooling need

1. **Schema.** The manifest has no `bsl` group; adding one is a schema review, not a data edit. The validator today refuses `native_compiler: included` together with `cambridge_source: included` ("separate approved selection"), which the NCC closure already listed as a release obligation; a release that carries the native compiler and the library must resolve that first. Frozen RC1 to RC4 manifests stay untouched.
2. **Generator for the sample data sets.** `installer_pds`-style members can be generated from the committed files; the object PDS needs the same binary-safe unload path as the other object libraries and a check that each deck equals the tested one.
3. **Site independence (D10).** Sample JCL uses `{HLQ}`-style symbols or `<...>` placeholders, has no job card and names no volume; a check like the one in `tools/checks/check_bsl_consistency.py` (no `HERC02`) must also run over the generated members.
4. **Verification on the release host**, not on the bench's development datasets: install from tape into a clean HLQ, link the four examples against the installed objects, and compare their output with the `.expected` files. This is installed-object verification, a stage beyond everything BSL.0 to BSL.4 proves.

## Open questions that are not BSL's to answer

- **`COMPBLIB` or `BLIB`.** The NCC closure left open which library the distribution carries. BSL's tests link the application with the same runtime list the NCC jobs use, so BSL does not constrain the answer, but the sample JCL must name whichever the release chooses.
- **Where the manual lives on the tape.** The product manuals under `docs/product/` follow the documentation refactoring; this guide sits in `docs/` as a candidate. Whether it is folded into a product manual or shipped as its own text member is a documentation decision.
- **Rights.** The BSL is new project work and not a historical Cambridge source. The release question is the same as for the rest of the project (unresolved, preserve-first, no new grant); nothing here changes it.
- **Builds from MVS alone.** The NCC closure's open item (submitting builds without the host tools) applies: the section table is written by hand in the manual, and a tape-resident sample member for it is part of option B.

## What this proposal does not do

It does not edit a manifest, open the release milestone, allocate a volume serial, change `config/dspal.yaml`, build objects for a tape, or install anything. Round A and round B of BSL.4 do not depend on it.

## Revision notes

- 2026-12-26 — Claude Code (Claude Sonnet 5.5): created.
