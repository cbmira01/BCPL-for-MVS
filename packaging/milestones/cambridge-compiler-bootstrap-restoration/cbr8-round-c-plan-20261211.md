# CBR.8 round C plan: dependency resolution and IEWL link

**Prepared by** — Claude Code (Claude Sonnet 5.5), 2026-12-11; owner direction recorded below

**Status** — D12 to D14 APPROVED by the owner on 2026-12-11 (decision card). Runner `tools/checks/run-cbr8-round-c` written; not yet run. No MVS job is run until the owner runs the script below. The native compiler load module is not to be executed (CBR.8 scope).

## Owner direction

"Drop trailing blanks; proceed" (2026-12-11), after round A, and approval of D9 to D11 for round B, which then passed ([round B result](cbr8-round-b-plan-20261211.md)). This plan follows the CBR.8 [opening record](cbr8-opening-20261210.md), stage 5.

## Aim

Resolve the compiler's actual external dependencies and link the native compiler load module with IEWL: intended entry point, a complete map, and no unresolved required symbols. The module is job-private (`&&` dataset) and is never executed or installed.

## What round B left open

1. `BCPLMAIN` is unresolved in every object set. It is the Core Runtime entry module and comes from the installed `BOOT_OBJ`, as in the CBR.5 and CBR.7 native links.
2. The master has an unresolved `$LOAD$` (from `NEEDS "$LOAD$"`).
3. Round B's `BLIB` is the ordinary variant. The compiler image needs `COMPBLIB`.

## Proposed link set

Compiler sections `BCPL`, `SYN`, `LEX`, `TRNA`, `TRNB`, `CGA` to `CGE` (the text-path objects of round B, rebuilt in the same job), the `COMPBLIB` variant (built in the job as in CBR.4: the `blib` source compiled with one extra `GLOBAL $( ABORT:112 $)` card after the `LIBHDR` DD), and the installed runtime objects `BCPLMAIN`, `BCPLIO`, `BCPLBYTE`, `BCPLAPT`, `BCPLMEM`, `BCPLRGS`, `BCPLREG` from `BOOT_OBJ`, read only. The installed `BLIB` is not included (D13). The direct-path objects are linked as a second module in the same job and the two maps are compared, which closes D4's "second path" if it links.

## Decisions requested

| ID | Decision | Recommendation |
| --- | --- | --- |
| D12 | The `$LOAD$` dependency in the static build | Omit `NEEDS "$LOAD$"` from the master for the static native build, as a documented residual transformation (the audit's row 3 stays, with justification). The master calls `LOADSEG`, `UNLOAD` and `LOADCODE` only under `OVERLAYING` or `LOADGO`, which the static native compiler does not use. Do not fabricate a loader or add a silent stub, as the CBR.0 CG370 architecture requires. Record the qualification that overlays and load-and-go are unavailable in the native compiler. The link then must show no `$LOAD$` reference |
| D13 | Library variant | Link `COMPBLIB`, built job-privately in the round, and exclude the installed `BLIB`; do not link both (CBR.0 COMPBLIB architecture). Round B's ordinary `BLIB` stays an inventory item only |
| D14 | Entry point, module name and scope | Job-private `&&` load module named `CBRCOMP`, entry per the CBR.5 and CBR.7 native link convention (checked against its map), `NCAL,LIST,XREF,MAP`. Load module not run and not kept. A failed or partial link is a result to report, not a reason to change the link set without asking |

## Expected evidence

An IEWL map with entry point, section list (11 compiler sections plus runtime objects), total length, and zero `IEW0461` and unresolved entries; a symbol-ownership check that `G!3` stays the compiler's `ABORT` and `G!112` is bound to `STANDARDABORT` by `COMPBLIB` (the CBR.4 contract, checked by map and exports, not by running); and the same for the direct-path module.

## Stays out of scope

Running or installing the module; self-compilation; promotion; dynamic loading; allocation of globals or X-class instructions (none proposed).

## Runner and operator script

`tools/checks/run-cbr8-round-c` (offline tests: `tools/checks/test_cbr8_round_c.py`). It submits two jobs through the repository tools: the MR10 build of the reduced image, then campaign job `CBR8RDC`. It writes no BOOT or CAMB dataset and installs nothing. In `CBR8RDC` the master is compiled without `NEEDS "$LOAD$"` (D12) and the `blib` source is compiled as COMPBLIB with `GLOBAL $( ABORT:112 $)` after the LIBHDR DD (D13), on both paths. Text path: `/LN/` per section plus IFOX00. Direct path: `/` per container (no NAME cards, so one module). Each path is linked once (`LNKT`, `LNKD`) with `INCLUDE OBJ(...)` of BCPLMAIN, BCPLIO, BCPLBYTE, BCPLAPT, BCPLMEM, BCPLRGS and BCPLREG, `ENTRY BCPL`, `NAME CBRCOMP(R)`, PARM `NCAL,LIST,XREF,MAP`, SYSLMOD `DISP=(NEW,DELETE)` (D14).

Pass criteria: every compile and assembly RC 0; both links RC 4 or lower with no `IEW0461` and no `$UNRESOLVED`; the 11 compiler sections and `BCPLMAIN` in each module; text and direct modules agree in section names and lengths. The entry address is compared with the origin of section `BCPL` and reported, so the entry convention is confirmed from the map rather than assumed.

Operator (submits jobs, writes only `workarea/`):

```sh
cd ~/Source/Repos/BCPL-for-MVS && git pull --ff-only origin main
tools/checks/run-cbr8-round-c 2>&1 | tee workarea/cbr8-round-c.log
echo "round C rc=$?"
```

Deferred: the `G!3`/`G!112` ownership check by map and exports is not part of this runner and stays an obligation of the evidence record.

## Revision notes

- 2026-12-11 — Claude Code (Claude Sonnet 5.5): D12 to D14 recorded as approved; runner and operator script added.

- 2026-12-11 — Claude Code (Claude Sonnet 5.5): created.
