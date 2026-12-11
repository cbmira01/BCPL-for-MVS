# CBR.8 round B plan: native objects for the compiler components

**Prepared by** — Claude Code (Claude Sonnet 5.5), 2026-12-11; owner direction recorded below

**Status** — PROPOSED. Decisions D9 to D11 await owner approval. No MVS job is authorized by this plan, and no runner exists yet.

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

## Known issue carried into round C

The master begins with `NEEDS "$LOAD$"`. The compiler turns every `NEEDS` into an external reference on the ESD card, so the master's object will have an unresolved `$LOAD$` unless a module defines it. The audit found that the master calls the loader only under overlaying or load-and-go. The inventory in round B will show exactly which externals remain; how `$LOAD$` is resolved or declared not required is a round C decision, to be made with that evidence. No global or instruction allocation is proposed.

## Stays out of scope

Linking a load module (round C); running the native compiler; installing or promoting any object; the first-phase `F` and `A` assessment, READFLOAT restoration and compiler-dependent ABORT tests listed in D5 (they follow once the compiler objects exist); changes to installed `BOOT_*` or `CAMB_*` datasets.

## Revision notes

- 2026-12-11 — Claude Code (Claude Sonnet 5.5): created.
