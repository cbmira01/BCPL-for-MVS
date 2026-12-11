# CBR.8 round B plan: native objects for the compiler components

**Prepared by** — Claude Code (Claude Sonnet 5.5), 2026-12-11; owner direction recorded below

**Status** — Decisions D9 to D11 approved by the owner (2026-12-11). Round B PASSED on the bench (job 3041); result recorded below. Not a closure.

## Owner direction

"Drop trailing blanks; proceed" (2026-12-11), after the round A result. This plan follows the CBR.8 [opening record](cbr8-opening-20261210.md) (stage 4) and design decisions D1 to D5, D6 and D7.

## What round A established

Round A ([plan and result](cbr8-round-a-plan-20261210.md) sections 9 to 11; [D8](cbr8-d8-trailing-blanks-20261211.md)) showed that, with ICINT20 trimming trailing blanks, the undemoted `bcpl`, `syn`, `trn` and `cg` containers compile on both interpreter-hosted images (seed and reduced), the CODE of seed and reduced is identical for all four, and the CODE of all four assembles with IFOX00. Round A kept every output job-private and compared nothing at object level.

## Aim of round B

Produce a complete inventory of native System/370 objects for the compiler components, on both generation paths, and the dependency list round C needs. Nothing is linked into a load module in this round and nothing is executed beyond the interpreter-hosted compiler.

Components (audit, section "component list"): `BCPL` (master), `SYN`, `LEX`, `TRNA`, `TRNB`, `CGA` to `CGE`, and the library `BLIB`. In the source they sit in five containers: `bcpl` (1 section), `syn` (`SYN`, `LEX`), `trn` (`TRNA`, `TRNB`), `cg` (`CGA` to `CGE`) and the historical `blib`.

## What the round does

One campaign job, one operator command, same machinery as round A (repository trimming ICINT20, job-private `&&HDRLIB` PDS, per-step markers, `dspal submit`):

1. Build the reduced image (profile `cbr8`, the restored compiler) with the CBR.5 CG370 candidate builder. The seed image is not rebuilt (D10).
2. For each of the five containers, compile twice with the interpreter-hosted compiler:
   - text path: `/LN/` to CODE, then IFOX00 to an object (`OBJECT,NODECK,NOLIST,NOXREF`);
   - direct path: `/M/` (multi-section) to a binary FB80 object deck on SYSGO.
3. Inventory each object set with IEWL (`NCAL,LIST,XREF,MAP`, no entry point, no load module kept): section names, lengths, and the list of external references and unresolved symbols. The runner parses the maps.
4. Agreement check between paths (D9): the section names and lengths and the external reference lists must be equal for each container.
5. The inventory is written to a record: component, section, length, path, externals. That is the input to round C.

Expected result: every step RC 0; the inventory lists ten compiler sections plus `BLIB`; both paths agree. Any difference is a finding, not a failure to hide.

## Decisions requested

| ID | Decision | Recommendation |
| --- | --- | --- |
| D9 | How the two generation paths are compared | Compare at the level of the IEWL map: section names, lengths and external reference lists must agree per container. Do not require byte-identical object decks, because IFOX00 and the compiler write different ID, date and ESD ordering fields. CBR.5 verified field-level equivalence on a small fixture; repeating that for all sections is a later option if the maps differ |
| D10 | Which image round B uses | The reduced image only. Round A showed identical CODE from seed and reduced for all four containers, so the seed adds cost and no evidence. The seed stays the control if a difference appears |
| D11 | The library scope in round B | Compile the historical `blib` container as a fifth component for the inventory. Other library objects (the installed `BOOT_OBJ` members `BCPLMAIN`, `BCPLIO`, `BLIB` and the rest) are not rebuilt in this round; round C links against them as installed, unchanged |

## Approval and runner

On 2026-12-11 the owner approved D9 to D11 as recommended on a decision card. The runner is `tools/checks/run-cbr8-round-b` (offline tests: `tools/checks/test_cbr8_round_b.py`). It reuses the round A helpers, so the campaign has the same structure: the repository ICINT20 (trailing-blank trim, D8), the job-private BLKSIZE=80 header PDS, markers per step and `dspal submit`.

Per container (`B` bcpl, `S` syn, `T` trn, `C` cg, `L` blib) the steps are `XT<K>` (text compile, `/LN/`), `XD<K>` (direct compile, `/M/`, object deck on SYSGO), `XA<K>` (IFOX00 of the text CODE), `LT<K>` and `LD<K>` (IEWL inventory of the text and direct objects: `NCAL,LET,LIST,XREF,MAP`, no entry, load module discarded). The runner parses the maps, prints the inventory (section, length, path, referenced symbols, symbols not defined in the object set) and writes `inventory.txt`. The run passes only if every compile and assembly is RC 0, every inventory link is RC 8 or lower, the expected sections are found, and the two paths agree on section names and lengths and on referenced symbols (D9).

An offline-only unknown remains: the exact IEWL map layout was taken from a stored sample (`CONTROL SECTION  ORIGIN  LENGTH`, then `LOCATION  REFERS TO SYMBOL  IN CONTROL SECTION`). If the real maps parse differently the run reports that plainly and the saved report can be re-checked with `--replay`, with no new job.

## Operator script (drafts for the owner)

```
cd ~/Source/Repos/BCPL-for-MVS
git pull --ff-only
tools/checks/run-cbr8-round-b 2>&1 | tee workarea/cbr8-round-b.log
```

This submits two jobs: one MR10-side job that builds the reduced CG370 candidate image, and the campaign job through `dspal`. Nothing writes `BOOT_*` or `CAMB_*` datasets and nothing is installed. If the run hits the JES-number timeout, attach with `tools/checks/run-cbr8-round-b --replay workarea/cbr8-round-b-XXXX --job N`. When pasting, send the whole log or `tail -120`.

## First run: job 3039 (parser repair)

Build 3038 RC 0000. Campaign job 3039 (22.53.24 to 22.54.48), owner-reported: `ASM`, `LKED`, staging, header copies, all ten compiles (`XT*`, `XD*`), all five assemblies (`XA*`) RC 0000; all ten inventory links (`LT*`, `LD*`) RC 0004 with `IEW0461` unresolved `BCPLMAIN`, plus `$LOAD$` in the master (`LTB`, `LDB`). The runner reported FAIL only because its map parser found no sections.

The real IEWL layout differs from the sample the parser was written against: the table is headed `CONTROL SECTION   ENTRY` with a `NAME ORIGIN LENGTH` column line; origins and lengths are variable-width hex (`SYN 00 2970`); the reference table pairs two `location symbol section` triples per line and marks unresolved symbols with the section `$UNRESOLVED`. The direct path carries a `NAME` card per section, so `LDS` printed one map for `SYN` and one for `LEX`; the text path (`IFOX00` object) has no `NAME` card and links as one module. The parser now merges all maps in a step and reads this layout. The saved report can be re-checked with `--replay`, with no new job.

## Replay of job 3039 (text path assembles only the first section)

The replay with the repaired parser (owner-reported) gave this inventory, section lengths in bytes (hex as printed by IEWL, shown in decimal):

| Container | Text path | Direct path |
| --- | --- | --- |
| bcpl | BCPL 6960 | BCPL 6960 |
| syn | SYN 10608 | SYN 10608, LEX 6048 |
| trn | TRNA 7496 | TRNA 7496, TRNB 9232 |
| cg | CGA 8088 | CGA 8088, CGB 7808, CGC 6896, CGD 6648, CGE 7408 |
| blib | BLIB 7088 | BLIB 7088 |

Only `BCPLMAIN` is unresolved in every set, plus `$LOAD$` in the master. Every section that both paths produced has an identical length, and the runner reported FAIL because the text path produced only the first section of each multi-section container.

**Cause (agent reading, not yet tested).** `/LN/` writes the assembler source of every section into one CODE stream, each section ending in `END` and followed by a ` NAME section(R)` line (`cg` lines 1479 and 1480). IFOX00 stops at the first `END`, so only the first section was assembled; the assembly step still ended RC 0 with no flagged statements. This also bounds what round A's `ASS`, `AST` and `ASC` steps proved: they assembled the first section of the `syn`, `trn` and `cg` CODE (the CODE comparison covered all sections). That is a qualification on the round A evidence, not a contradiction of it.

**Repair.** The text path now compiles, assembles and links one section at a time (the runner splits each container at its `.` separators and checks the section names), and the direct path stays one `/M/` compile per container. The text inventory for a container is the union of its section maps; D9 compares it with the direct map. This changes only the runner. D9 is unchanged.

## Result: job 3041 (PASS)

Build 3040 RC 0000. Campaign job 3041 (23.34.48 to 23.36.18), runner at `main` `6a47ef1`, owner-reported (relayed by the coordinator from the owner's full paste; the agent saw a truncated copy). Every compile (11 text, 5 direct) and all 11 assemblies are RC 0000; all 16 inventory links are RC 0004, with `IEW0461` for `BCPLMAIN` in every set and for `$LOAD$` in the master. The runner's verdict is PASS.

| Section | Container | Length (bytes) | Text path | Direct path |
| --- | --- | ---: | --- | --- |
| BCPL | bcpl | 6960 | yes | yes |
| SYN | syn | 10608 | yes | yes |
| LEX | syn | 6048 | yes | yes |
| TRNA | trn | 7496 | yes | yes |
| TRNB | trn | 9232 | yes | yes |
| CGA | cg | 8088 | yes | yes |
| CGB | cg | 7808 | yes | yes |
| CGC | cg | 6896 | yes | yes |
| CGD | cg | 6648 | yes | yes |
| CGE | cg | 7408 | yes | yes |
| BLIB (ordinary variant) | blib | 7088 | yes | yes |

All eleven sections appear on both paths with identical lengths and identical referenced symbols (D9). Both paths therefore produce the same section inventory for the compiler and the ordinary `BLIB`. Object bytes were not compared (D9). The generated objects are job-private and are not kept.

**What this does not show.** The `BLIB` here is the ordinary variant; the compiler image needs `COMPBLIB` (CBR.0 COMPBLIB architecture), which is built with one extra `GLOBAL $( ABORT:112 $)` declaration and is round C work. No load module was kept, nothing was run, and the 4,095-word per-section ceiling was not an issue for any component (all compiled).

**For round C.** Open inputs: the `$LOAD$` reference in the master, the runtime objects that define `BCPLMAIN`, and the library variant. See the [round C plan](cbr8-round-c-plan-20261211.md).

## Known issue carried into round C

The master begins with `NEEDS "$LOAD$"`. The compiler turns every `NEEDS` into an external reference on the ESD card, so the master's object will have an unresolved `$LOAD$` unless a module defines it. The audit found that the master calls the loader only under overlaying or load-and-go. The inventory in round B will show exactly which externals remain; how `$LOAD$` is resolved or declared not required is a round C decision, to be made with that evidence. No global or instruction allocation is proposed.

## Stays out of scope

Linking a load module (round C); running the native compiler; installing or promoting any object; the first-phase `F` and `A` assessment, READFLOAT restoration and compiler-dependent ABORT tests listed in D5 (they follow once the compiler objects exist); changes to installed `BOOT_*` or `CAMB_*` datasets.

## Revision notes

- 2026-12-11 — Claude Code (Claude Sonnet 5.5): created.
- 2026-12-11 — Claude Code (Claude Sonnet 5.5): recorded approval of D9 to D11 and added the runner and operator script.
- 2026-12-11 — Claude Code (Claude Sonnet 5.5): recorded the first run (job 3039) and the map parser repair.
- 2026-12-11 — Claude Code (Claude Sonnet 5.5): recorded the job 3039 replay and the per-section text path.
- 2026-12-11 — Claude Code (Claude Sonnet 5.5): recorded the round B result (job 3041).
