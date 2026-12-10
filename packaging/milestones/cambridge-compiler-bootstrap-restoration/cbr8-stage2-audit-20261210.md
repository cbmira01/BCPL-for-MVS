# CBR.8 — Stage 2 offline audit

**Project** — BCPL for MVS 3.8 Reconstruction

**Milestone** — [Cambridge Compiler Bootstrap Restoration](milestone-cambridge-compiler-bootstrap-restoration.md), march [CBR.8](cbr8-opening-20261210.md)

**Status** — Offline audit; proposals await owner review. No MVS job, allocation, installation or promotion is authorized by this record.

**Prepared by** — Claude Code (Claude Sonnet 5.5), 10 December 2026; owner direction: "D1 thru D5 approved, start the audit" (10 December 2026 EST)

Evidence here is the agent's offline reading and host-only checks (`cmp`, `grep`) at `main` `7c7a18f`. Nothing was executed on the bench.

## 1. Correction to design note D1

The [design note](cbr8-design-note-20261210.md) described the fixed point as an INTCODE comparison. That is wrong. The Cambridge compiler's back end is CG370, which emits System/370 code, not INTCODE. INTCODE for the interpreter-hosted compiler comes only from the MR10 Kit Compiler, and MR10 cannot parse the Cambridge dialect. That is why dialect demotions exist at all.

The intent of D1 is unchanged and the check is moved to where it can work: **native-object level.** Two interpreter-hosted compilers, the current seed (demoted, built by MR10) and a second built with every justified demotion removed, each compile the same *undemoted* historical source. Their native objects must be identical apart from fields that legitimately differ (the object header date). Every demotion row must be classified as one of three kinds: (a) needed by MR10's dialect, so it stays on the MR10 seed path only; (b) removable now that CBR.1 to CBR.7 restored the capability, and removed from the interpreted compiler build; (c) retained with justification. Owner confirmation of this wording is requested in section 6 (D1 refinement).

## 2. Provenance checks (host-only)

| Check | Result |
| --- | --- |
| `source/syn` and `source/trn` in the generator against `richards-bcpltape/bcplib/bcpl/syn` and `trn` | Byte-identical (`cmp`) |
| `~=` counts: SYN 1, TRN 1, CG 5, BLIB 2, master 0 | Match inventory row 4 |
| `GET "HEADERS(...)"` counts: SYN 2, TRN 2, CG 5 | Match inventory row 5 |
| Historical sections | `BCPL` (with `NEEDS "$LOAD$"`), `SYN`, `LEX`, `TRNA`, `TRNB`, `CGA` to `CGE`, plus library `BLIB`; also `PM`, `$IOS$` and `EDITMAIN`, which the compiler build does not use |
| Generator guards | Every transformation fails loudly if its source anchor count changes |

## 3. Transformation ledger

Row numbers are those of the [CBR.0 inventory](cbr0-source-demotion-inventory-20261128.md). "Seed" means the MR10-built compiler. Dispositions are proposals for rounds A and B, not results.

| Row | Transformation | Proposed disposition | Evidence needed |
| --- | --- | --- | --- |
| 1 | Split SYN/LEX, TRNA/TRNB, CGA to CGE into separate units | Keep for the seed (MR10 cannot take multi-section files). Restored path compiles the unsplit historical containers | CBR.5 multi-section CSECT behavior is closed; round B repeats it on the compiler's own source |
| 2 | Strip leading `SECTION` wrappers | As row 1 | As row 1 |
| 3 | Omit `NEEDS "$LOAD$"` | Retain with justification for the interpreted image. For static native construction, determine what the `$LOAD$` symbol provides. The master calls `LOADSEG`, `UNLOAD` and `LOADCODE` only under `OVERLAYING` or `LOADGO`, so dynamic loading is probably unreachable, but that is a reading, not a proof | Round C: link map shows whether `$LOAD$` resolves; any required symbol is a construction finding |
| 4 | `~=` to ` NE ` (9 sites) | Seed only. Restored source keeps `~=` | Compile equivalent source in round A |
| 5 | `HEADERS(xHDR)` GET names to DDNAMEs | Removable on the interpreted ICINT20 path (CBR.2 and CBR.3 restored PDS member GET). Test in round A | Nested GET with the original names through the restored compiler |
| 6 | `'*C'` and `'*E'` to 13 and 27 (SYN 1, LEX 3) | Seed only; undemoted source compiled by the restored compiler | Native object for the literals; independent byte expectations |
| 7 | LEX reserved-word tables split into 4 and 6 `D(...)` calls | **Open.** The inventory shows the strings (152 and 179 chars) are under the 255 limit, so the reason is unproven. Round A tests the unsplit LEX under the MR10 seed build | Independent MR10 literal tests; keyword recognition equality |
| 8 | READFLOAT stub or `FLTOP` helper | The generator already carries the CBR.6 `FLTOP` (G!311, X46) variant, which is the approved default for the ICINT20 compiler. The historical `#`-operator body cannot be compiled by MR10, so the helper stays on the seed path. The restored compiler, which parses `#`, compiles the historical body natively | Native floating literal behavior on the compiler's own source; CBR.6 float tests are the oracle |
| 9 | `ABS EVALCONST(...)` rewrite | Seed only | Constant-folding boundaries |
| 10 | TRNB `WRBYTE` two-byte host width | **Already removable.** The generator has an `--icint20-trnb` mode (CBR.1) that leaves it out. Make that the default for the ICINT20 path | CBR.1 jobs plus round A OCODE reader/writer equivalence |
| 11 | CGA `PK370` replaces `PACKSTRING` | Removable only if the ICINT20 runtime's `PACKSTRING` is four bytes per word with the right padding and return value. Needs an explicit test; CBR.1 and CBR.2 evidence concerns decks and the library, not this call | Independent packed words and object header fields |
| 12 | `CODE370` ASCII to EBCDIC `CHARCODE` | Retain with justification (host is ASCII, target is EBCDIC). Needs a written specification for duplicates and unmapped codes, and for option A (CODEA) | Round A/B character-literal tests against independent EBCDIC values |
| 13 | Banner comments and 80-column guard | Keep, update stale wording | Deterministic generation |

### Transformations in the generator that the inventory does not list

1. **Master stack diagnostic string.** `demote_master` rewrites a continued string literal in the "Try increasing stack with P compiler option" diagnostic into two `WRITES` calls. The inventory describes only the LEX continuation. Probably the same row 7 question (a continued literal); treat it as a row 7 sibling and test with it.
2. **Helper variants.** `helper_readfloat` and `icint20_trnb` options exist in `write_unit` (CBR.6 and CBR.1) beyond the 13 rows. They are the means by which rows 8 and 10 are already partly restored.
3. **Applying `demote()` to the master and to every unit after sectioning.** Idempotent for the master (no `~=`) but redundant; record it so the ledger is complete.
4. **Diagnostic derivatives.** `instrument_cg` adds seven listing-only insertion sites. These are diagnostic, not demotions; not part of the restored build.

## 4. `bootstrap-host.bcpl` service matrix

The file is still compiled into the compiler image: `cambbld.jcl` step for `BOOTHOST` and the final INTCODE concatenation; also `config/dspal.yaml` (`BOOTHOST`), `source-selection.json`, `tools/bootstrap/prepare-bootstrap`, `tools/reconstruction/verify.py`, `tools/checks/check-native-bootstrap-jcl.py` and `run-icint20-bootstrap-panel`.

| Service | Historical call sites | Shim behavior | Replacement evidence on record | Gap to close in round A |
| --- | --- | --- | --- | --- |
| DATE (G!29) | `cg` line 63 | Fixed packed `  *UNDATED*` | CBR.2 live DATE boundary jobs 2293 to 2299; CBR.4 native DATE tests | Build with the shim absent and compare object header |
| WRAPOUTPUT (G!33) | master lines 119, 412 | Remembers a flag | CBR.4 native WRAPOUTPUT and regression 109. Neither `iclib.int` file contains it | Where the interpreted compiler gets it is not documented; test explicitly |
| FINDPARM (G!39) | master line 139 | Opens `CAMBPARM`, wraps RDCH, SELECTINPUT and ENDREAD | Candidate `cambridge-compiler/source/iclib.int` (CBR.2), jobs 2154 to 2156, CBR.4 EXEC PARM tests | Compiler's own option parsing with the shim absent |
| UNRDCH (G!15) | master lines 145, 157, 159, 202, 283 | One-character replay | Candidate ICLIB supports the parameter stream; CBR.4 per-stream UNRDCH | Same |
| SKIPREC (G!26) | `syn` line 891 | Reads to logical newline or EOF | CBR.2 SKIPREC probe; CBR.4 native SKIPREC | Same |

Under D3 the shim is retired in two steps: first a build and test pass without it in round A, then removal from the manifests. The file stays in the tree until CBR.9.

## 5. Compiler component and dependency list (for round B and C)

Ten compiler modules: `BCPL` (master), `SYN`, `LEX`, `TRNA`, `TRNB`, `CGA`, `CGB`, `CGC`, `CGD`, `CGE`; all use `LIBHDR` and the matching `HEADERS(...)` header. The base library `BLIB` is built separately (demoted as `blib` for the seed; BLIBI/ICLIB are what the interpreter runs). The master expects `STANDARDABORT` from the "non-standard BLIB" and refers to globals 102, 110, 111, 112. The CBR.4 COMPBLIB and ABORT architecture governs that selection; this audit did not re-derive it. Global ownership and X-class allocations are unchanged; no new allocation is proposed.

Open points for the stage 3 and 4 bundles, none resolved here: what `$LOAD$` resolves to; the `LOAD` name collision between the master's loader call and CG370's internal `LOAD`; whether a ten-module native compiler fits the CG370 4,095-word ceiling per section; and the static layout of the global vector.

## 6. Owner decisions requested

| ID | Question | Recommendation |
| --- | --- | --- |
| D1 refinement | Accept the correction in section 1: native-object-level comparison between the seed compiler and a reduced-demotion compiler, in place of an INTCODE fixed point | Yes |
| D6 | Row 7 and the unlisted master string split: test the unsplit forms in round A, and keep the splits unless that passes | Yes |
| D7 | Round A scope: (a) build the reduced-demotion compiler (rows 5, 10, and 11 if its test passes, with the FLTOP variant) under ICINT20, (b) run it without `BOOTHOST`, (c) the unsplit LEX test, (d) first-phase F and ABORT error cases, (e) compile the undemoted compiler source with seed and with the new compiler and compare objects. One consolidated WSL script, written in the next stage. | Yes |

## 7. Evidence limits

- Host-only. No script was run beyond `cmp` and `grep`; the generator was read, not executed.
- Dispositions and "removable" statements are proposals until round A. The `$LOAD$` and `WRAPOUTPUT` points are explicitly unresolved.
- No target (MVS) evidence exists yet in CBR.8.

## Revision notes

- None yet.
