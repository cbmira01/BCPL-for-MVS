# Global Number Registry

**Project:** BCPL for MVS 3.8 Reconstruction
**Effective date:** 2026-10-22
**Authority:** Official repository record of BCPL GLOBAL-number ownership.
**Status:** CO.5 owner-approved native coroutine G!289–300; historical and existing project slots inventoried; G!200–G!202 are assigned to System Extensions, and **G!203 / DEMOSVC belongs permanently to BCPLDEMO**, an **owner-confirmed supported reference System Extension** (initial allocation 22 October; continued-support decision 24 October 2026). G!203's installed package passed R.5 acceptance; allocation by itself does not imply deployment for other packages.

## Rules and interpretation

- A BCPL `GLOBAL` number identifies a 32-bit global-vector word. Native S/370 code addresses `G!N` at global-base byte offset `4*N`.
- The reconstructed runtimes presently allocate globals **G!0–G!699**; capacity is an implementation limit, not a license to reuse historical numbers. `G!0` contains vector-extent metadata.
- The **historical `LIBHDR`** table below reserves its names and positions, including services not implemented in the reconstructed runtime. Do not silently change original assignments.
- The historical **Cambridge compiler `CGHDR`** also declares globals. Compiler-internal slots matter when assembling the full compiler; do not treat unlisted gaps as universally available.
- **MR10-local interpreted-library** slots are catalogued separately. These overlap historical names; their allocation scope must not be confused with native Cambridge compatibility.
- One publicly assigned slot normally names one **optional-package dispatcher**, not every package opcode. Package-local opcodes live in each package's contract.
- A public GLOBAL declaration, IEWL inclusion of an object, and runtime global-vector registration are three distinct operations. These new allocations do **not** install implementations.
- When a slot is retired, keep a tombstone. Future allocations and any User/Site Library ranges require recorded collision review; unlisted does not automatically mean free.
- Collision checking for a real executable must inspect its **effective combined** source/header/registration set. No universal User/Site Library range is assigned yet.

**R.0 ownership decision E (approved):** This document allocates
public slots; the per-executable owner ledger must separately verify
actual application, BLIB, native and optional writers before any
optional registration. Preserve only verified historical precedence
and reject new optional overwrites transactionally. See
[owner ABI decisions A–H](../milestones/runtime-extensions/runtime-extensions-r0-owner-abi-decisions.md).

## Project-approved optional package allocations

| Global | Public name | Owner | Allocation | Implementation |
|---:|---|---|---|---|
| **200** | **`QSAMSVC`** | **BCPLQSAM**, MVS QSAM logical-record I/O | **Assigned** | Q.5 CLOSED (qualified); source-selected 163–176 PASS in DR.5; installed-only functional linkage remains unestablished by these receipts. See [Q.5 closure](../milestones/qsam/qsam-q5-closure-20261101.md). |
| **201** | **`TIMESVC`** (accepted published spelling) | **BCPLTIME**, raw System/370 and MVS time primitives | **Assigned** | T.0 JOB 5436 PASS; T.1 installed JOB 5455 / catalog JOB 5457; owner-accepted 00–162 panel, 162 PASS, 0 FAIL, 1 expected SKIP 083 |
| **202** | Public name to be chosen | **BCPLDEC**, decimal arithmetic | **Assigned** | Proposed; not implemented |
| **203** | **`DEMOSVC`** | **BCPLDEMO**, supported reference System Extension | **Permanently assigned** (22 Oct 2026); support reaffirmed 24 Oct 2026 | Installed MVS JOB 5108; accepted R.5 native regression 146–158 within 00–158 panel |

G!200 belongs exclusively to BCPLQSAM. Prior `TIMESVC:200` examples in design documents were illustrative and are superseded; the accepted public BCPLTIME dispatcher is **`TIMESVC:201`**, published via `EXT_SOURCE(TIMEHDR)` and linked through the installed BCPLTIME System Extension. BCPLDEC still has no approved public dispatcher spelling. See the [BCPLTIME T.0 closure](../milestones/bcpltime/bcpltime-t0-closure-20261024.md) and [T.1 acceptance](../milestones/bcpltime/bcpltime-t1-closure-20261024.md).

**G!203 / `DEMOSVC` belongs exclusively to BCPLDEMO.** Its fixed slot is deliberately permanent so the reference demonstrates real compile-time `GLOBAL` declarations, IEWL relocation of a `BCEX` dispatcher entry, and subsequent `BCPLREG` startup installation. See the [initial R.2 allocation](../archive/runtime-extensions/runtime-extensions-r2-bcpldemo-decision-20261022.md), [R.5 installed-mode acceptance](../milestones/runtime-extensions/runtime-extensions-r5-closure-20261024.md), and [permanent supported-reference decision](../milestones/runtime-extensions/bcpldemo-supported-reference-decision-20261024.md). Other applications and extensions must not reuse G!203. BCPLDEMO remains optional and does not bypass per-executable collision and missing-package validation.

## Native coroutine Core Runtime allocations — CO.5 owner approval

**Owner decision, 15 November 2026:** Native coroutine support owns
**G!289–G!300 permanently** in the Cambridge System/370 global
namespace. These are Core Runtime/Base Library positions, **not**
optional System Extension dispatcher numbers. They do not alter G!200–203.

| Global | Name | Owner / purpose |
| ---: | --- | --- |
| 289 | `CO3INIT` | BCPL initialization function |
| 290 | `CREATECO` | BCPL coroutine creation |
| 291 | `DELETECO` | BCPL coroutine deletion |
| 292 | `CALLCO` | BCPL parent-chain transfer |
| 293 | `COWAIT` | BCPL yield to parent |
| 294 | `RESUMECO` | BCPL coroutine resume |
| 295 | `CO3CURR` | BCPL current-coroutine state |
| 296 | `CO3ROOT` | BCPL root-coroutine state |
| 297 | `CO3LIST` | BCPL registered-worker list state |
| 298 | `CO2INIT` | IFOX initial worker context |
| 299 | `CHANGECO` | IFOX context transfer |
| 300 | `CO3DROP` | IFOX registry revocation before FREEVEC |

G!289–294 name exported BCPL procedures in the independently compiled
`BOOT_OBJ(COROUTIN)` object; G!295–297 are global-vector data/state words.
G!298–300 name IFOX entries from `BOOT_OBJ(BCPLCO)`. Compilation,
IEWL selection and per-application global registration remain separate
and all must agree; allocation itself does not establish installation.

**Qualified production scope:** one root and at most two known-live
registered worker descriptors; CREATECO(FN,1024), checked independent
S1 stacks, root-controlled inactive deletion, registry removal before
FREEVEC. The private 24-word descriptor is not a public layout contract.
Arbitrary freed/stale pointers, ABA-safe identity, real GETMAIN
exhaustion, exceptional cancellation, more workers, subtasks and
reentrancy are not approved.

G!299 had previously also been used in isolated R.0/R.2 dispatcher
test fixtures. Their original observations remain valid, but those
fixtures cannot be linked into an executable that also uses the
permanent native CHANGECO G!299 allocation. Preserve collision checks.

Authoritative BCPL declaration source:
`bootstrap-toolchain/library/coroutines.h`. Production bridge source:
`bootstrap-toolchain/asm/bcplco-production.asm`; the original
`bootstrap-toolchain/asm/bcplco.asm` remains the CO.2 test baseline.
See [CO.5 production promotion](../milestones/coroutines/co5-production-promotion-20261115.md).
The owner deferred updating `config/dspal.yaml`: manual staging
and fresh MVS installed-link verification are required in the interim.

## DEBUGINT relocation — CBR.0 owner approval

**Owner decision, 29 November 2026:** G!310 is permanently allocated to DEBUGINT in the native Cambridge Core Runtime. G!150 is reserved for historical FORMTREE and is not a retired reusable DEBUGINT slot. See the [CBR.0 audit and allocation evidence](../milestones/cambridge-compiler-bootstrap-restoration/cbr0-global-and-word-representation-audit-20261129.md).

| Global | Name | Owner | Allocation | Implementation |
|---:|---|---|---|---|
| 310 | DEBUGINT | Core Runtime (BCPLMAIN) | Owner-approved permanent allocation | Maintained Core Runtime displacement 1240 verified in [JOB 598](../milestones/native-cambridge-compiler/ncc1-bindings-20261220.md) |

Change native byte displacement 600 to 1240 and ownership index 150 to 310; reconcile all affected current declarations, fixtures, tooling and documentation. Preserve historical evidence and accepted diagnostic behavior. Do not install a second DEBUGINT alias at G!150 in the compiler-capable runtime. The lexical audit found no direct conflicting G!310 assignment; computed references, generated trailers and effective executable ownership remain verification gates. This allocation does not install a service or authorize execution.

## FLTOP — CBR.6 owner approval

**Owner decision, 9 December 2026:** G!311 is allocated to FLTOP, the CBR.6 floating-point helper wrapper over X46 (see the [CBR.6 helper ABI](../milestones/cambridge-compiler-bootstrap-restoration/cbr6-float-helper-abi-20261209.md)).

| Global | Name | Owner | Allocation | Implementation |
|---:|---|---|---|---|
| 311 | FLTOP | Compiler candidate (LEX READFLOAT) | Owner-approved for CBR.6 | Private candidate only; MVS verification pending |

This allocation does not install a service in the default compiler or runtime and does not authorize execution.

## Specific existing positions and conflicts

| Global | Evidence | Disposition |
|---:|---|---|
| 0 | `BCPLMAIN`: global-vector extent | Runtime metadata, not callable |
| 1 | `LIBHDR`: `START` | Historical global, application entry |
| 50 | No named `LIBHDR` declaration | Historical gap; preserve pending deliberate allocation |
| 57 | `LIBHDR`: OS/CMS marker comment | Historical data slot; representation unresolved |
| 73 | `LIBHDR`: explicitly spare | Historical spare, do not silently allocate |
| 94 | `LIBHDR`: `OPENBLOCKFILE` **and** `UPDATEBLOCKFILE` | **Duplicate historical assignment**; document, do not change evidence |
| 150 | Bootstrap `BCPLMAIN` startup DEBUGINT conflicts with historical full Cambridge compiler `FORMTREE:150` in `cambridge-compiler/source/bcpl.bcpl` and `synhdr.bcpl` | **Historical FORMTREE reserved; SYN FORMTREE measured at G!150 in NCC.1 JOB 598, DEBUGINT at G!310**; see [G!150 review](https://github.com/cbmira01/BCPL-for-MVS/blob/62df114afe16115b1216367b2d827aba790bc9d6/packaging/runtime-extensions-r0-g150-startup-ownership-review-20261021.md) |
| 299 | R.0 and R.2 independent dispatcher probes | Historical fixture-only use; **G!299 is now permanently assigned to native coroutine CHANGECO**. Do not co-link conflicting fixtures. |
| 699 | `HIGHMARK` in native regression 090 | Test-local assignment; not a permanent public package slot |

Historical `LIBHDR` also declares `FIRSTFREEGLOBAL=150`. That is **not** a current vacancy guarantee. The Cambridge compiler's `CGHDR` uses compiler globals in the 100s and above; the existing runtime has a G!150 diagnostic collision until the approved G!310 migration is implemented and verified.

## Historical runtime GLOBAL declarations (LIBHDR)

**Source authority:** [`richards-bcpltape/sys3/bcpl/libhdr`](../../richards-bcpltape/sys3/bcpl/libhdr).
This table reproduces all explicit named numeric GLOBAL declarations in that source, not a claim that all are installed and working.

| Global | Historical name(s) | Ownership |
|---:|---|---|
| 1 | `START` | Historical LIBHDR |
| 2 | `SETPM` | Historical LIBHDR |
| 3 | `ABORT` | Historical LIBHDR |
| 4 | `BACKTRACE` | Historical LIBHDR |
| 5 | `ERRORMESSAGE` | Historical LIBHDR |
| 6 | `SAVEAREA` | Historical LIBHDR |
| 7 | `UNLOADALL` | Historical LIBHDR |
| 8 | `LOADFORT` | Historical LIBHDR |
| 9 | `UNLOAD` | Historical LIBHDR |
| 10 | `LOAD` | Historical LIBHDR |
| 11 | `SELECTINPUT` | Historical LIBHDR |
| 12 | `SELECTOUTPUT` | Historical LIBHDR |
| 13 | `RDCH` | Historical LIBHDR |
| 14 | `WRCH` | Historical LIBHDR |
| 15 | `UNRDCH` | Historical LIBHDR. Candidate ICINT20 ordinary DD replay uses X40. |
| 16 | `INPUT` | Historical LIBHDR |
| 17 | `OUTPUT` | Historical LIBHDR |
| 18 | `INCONTROL` | Historical LIBHDR |
| 19 | `OUTCONTROL` | Historical LIBHDR |
| 20 | `TRIMINPUT` | Historical LIBHDR |
| 21 | `SETWINDOW` | Historical LIBHDR |
| 22 | `BINARYINPUT` | Historical LIBHDR |
| 23 | `READREC` | Historical LIBHDR |
| 24 | `WRITEREC` | Historical LIBHDR |
| 25 | `WRITESEG` | Historical LIBHDR |
| 26 | `SKIPREC` | Historical LIBHDR. Candidate ICINT20 ordinary DD uses X41. |
| 27 | `TIMEOFDAY` | Historical LIBHDR |
| 28 | `TIME` | Historical LIBHDR |
| 29 | `DATE` | Historical LIBHDR |
| 30 | `STOP` | Historical LIBHDR |
| 31 | `LEVEL` | Historical LIBHDR |
| 32 | `LONGJUMP` | Historical LIBHDR |
| 33 | `WRAPOUTPUT` | Historical LIBHDR |
| 34 | `BINWRCH` | Historical LIBHDR |
| 35 | `REWIND` | Historical LIBHDR |
| 36 | `FINDLOG` | Historical LIBHDR |
| 37 | `WRITETOLOG` | Historical LIBHDR |
| 38 | `FINDTERMINAL` | Historical LIBHDR |
| 39 | `FINDPARM` | Historical LIBHDR |
| 40 | `APTOVEC` | Historical LIBHDR |
| 41 | `FINDOUTPUT` | Historical LIBHDR |
| 42 | `FINDINPUT` | Historical LIBHDR |
| 43 | `FINDLIBRARY` | Historical LIBHDR |
| 44 | `INPUTMEMBER` | Historical LIBHDR |
| 45 | `PARMS` | Historical LIBHDR |
| 46 | `ENDREAD` | Historical LIBHDR |
| 47 | `ENDWRITE` | Historical LIBHDR |
| 48 | `CLOSELIBRARY` | Historical LIBHDR |
| 49 | `OUTPUTMEMBER` | Historical LIBHDR |
| 51 | `ENDTOINPUT` | Historical LIBHDR |
| 52 | `LOADPOINT` | Historical LIBHDR |
| 53 | `ENDPOINT` | Historical LIBHDR |
| 54 | `STACKBASE` | Historical LIBHDR |
| 55 | `STACKEND` | Historical LIBHDR |
| 56 | `STACKHWM` | Historical LIBHDR |
| 58 | `INPROGRAM` | Historical LIBHDR |
| 59 | `VALIDPOINTER` | Historical LIBHDR |
| 60 | `WRITES` | Historical LIBHDR |
| 61 | `COMPAREBYTES` | Historical LIBHDR |
| 62 | `WRITEN` | Historical LIBHDR |
| 63 | `NEWLINE` | Historical LIBHDR |
| 64 | `NEWPAGE` | Historical LIBHDR |
| 65 | `WRITEO` | Historical LIBHDR |
| 66 | `PACKSTRING` | Historical LIBHDR |
| 67 | `UNPACKSTRING` | Historical LIBHDR |
| 68 | `WRITED` | Historical LIBHDR |
| 69 | `WRITEARG` | Historical LIBHDR |
| 70 | `READN` | Historical LIBHDR |
| 71 | `TERMINATOR` | Historical LIBHDR |
| 72 | `SCANBLOCKFILE` | Historical LIBHDR |
| 74 | `WRITEX` | Historical LIBHDR |
| 75 | `WRITEHEX` | Historical LIBHDR |
| 76 | `WRITEF` | Historical LIBHDR |
| 77 | `WRITEOCT` | Historical LIBHDR |
| 78 | `MAPSTORE` | Historical LIBHDR |
| 79 | `USERPOSTMORTEM` | Historical LIBHDR |
| 80 | `CALLIFORT` | Historical LIBHDR |
| 81 | `CALLRFORT` | Historical LIBHDR |
| 82 | `SETBREAK` | Historical LIBHDR |
| 83 | `ISBREAK` | Historical LIBHDR |
| 84 | `ERRORRESET` | Historical LIBHDR |
| 85 | `GETBYTE` | Historical LIBHDR |
| 86 | `PUTBYTE` | Historical LIBHDR |
| 87 | `GETVEC` | Historical LIBHDR |
| 88 | `FREEVEC` | Historical LIBHDR |
| 89 | `RANDOM` | Historical LIBHDR |
| 90 | `MULDIV` | Historical LIBHDR |
| 91 | `RESULT2` | Historical LIBHDR |
| 92 | `BLOCKSIZE` | Historical LIBHDR |
| 93 | `CREATEBLOCKFILE` | Historical LIBHDR |
| 94 | `OPENBLOCKFILE` / `UPDATEBLOCKFILE` | Historical LIBHDR |
| 95 | `CLOSEBLOCKFILE` | Historical LIBHDR |
| 96 | `READBLOCK` | Historical LIBHDR |
| 97 | `WRITEBLOCK` | Historical LIBHDR |
| 98 | `WRNEXTBLOCK` | Historical LIBHDR |
| 99 | `MOVEBYTES` | Historical LIBHDR |

**G!94 is intentionally shown with both original names.** Resolve its ambiguity only through a separate documented historical-contract decision. G!50/G!57/G!73 appear in the special-cases table because they lack ordinary named declarations.

## Historical Cambridge compiler GLOBAL declarations (CGHDR)

**Source authority:** [`richards-bcpltape/bcplib/bcpl/cghdr`](../../richards-bcpltape/bcplib/bcpl/cghdr).
Every numeric `GLOBAL` declaration from this header is listed. `MANIFEST` constants are not global slots.

| Global | Compiler name | Ownership |
|---:|---|---|
| 110 | `PRSOURCE` | Compiler CGHDR |
| 129 | `QUIET` | Compiler CGHDR |
| 320 | `SYSOPT` | Compiler CGHDR |
| 321 | `SYSIPT` | Compiler CGHDR |
| 322 | `SYSPCH` | Compiler CGHDR |
| 323 | `CODESTREAM` | Compiler CGHDR |
| 326 | `DIAGNOSTICS` | Compiler CGHDR |
| 331 | `REPORTCOUNT` | Compiler CGHDR |
| 332 | `REPORTMAX` | Compiler CGHDR |
| 334 | `MEMBERNAMEING` | Compiler CGHDR |
| 336 | `SECTIONNAME` | Compiler CGHDR |
| 350 | `WORKBASE` | Compiler CGHDR |
| 351 | `WORKTOP` | Compiler CGHDR |
| 353 | `OBUFB` | Compiler CGHDR |
| 355 | `CGWORKVEC` | Compiler CGHDR |
| 370 | `GETBYTES` | Compiler CGHDR |
| 390 | `CODEGEN` | Compiler CGHDR |
| 401 | `BINING` | Compiler CGHDR |
| 403 | `LISTING` | Compiler CGHDR |
| 405 | `DECK` | Compiler CGHDR |
| 406 | `CGTRACE` | Compiler CGHDR |
| 407 | `LISTDECK` | Compiler CGHDR |
| 410 | `SEQNUMB` | Compiler CGHDR |
| 412 | `INCODE` | Compiler CGHDR |
| 415 | `COUNTFLAG` | Compiler CGHDR |
| 416 | `CALLCOUNTING` | Compiler CGHDR |
| 417 | `COUNTING` | Compiler CGHDR |
| 418 | `STINDRET` | Compiler CGHDR |
| 419 | `STKCKING` | Compiler CGHDR |
| 430 | `READOP` | Compiler CGHDR |
| 431 | `READN` | Compiler CGHDR |
| 432 | `READL` | Compiler CGHDR |
| 433 | `READGN` | Compiler CGHDR |
| 450 | `CG370` | Compiler CGHDR |
| 451 | `CGREPORT` | Compiler CGHDR |
| 452 | `CGMESSAGE` | Compiler CGHDR |
| 455 | `NEXTPARAM` | Compiler CGHDR |
| 456 | `INITSTACK` | Compiler CGHDR |
| 457 | `LOAD` | Compiler CGHDR |
| 460 | `LOSE` | Compiler CGHDR |
| 461 | `STACK` | Compiler CGHDR |
| 462 | `STORE` | Compiler CGHDR |
| 465 | `STORET` | Compiler CGHDR |
| 466 | `USING` | Compiler CGHDR |
| 467 | `NEXTR` | Compiler CGHDR |
| 468 | `FREEREG` | Compiler CGHDR |
| 470 | `TEMPV` | Compiler CGHDR |
| 471 | `TEMPT` | Compiler CGHDR |
| 472 | `SSP` | Compiler CGHDR |
| 475 | `ARG1` | Compiler CGHDR |
| 476 | `ARG2` | Compiler CGHDR |
| 477 | `LABV` | Compiler CGHDR |
| 478 | `PARAMNUMBER` | Compiler CGHDR |
| 480 | `ENDLAB` | Compiler CGHDR |
| 481 | `HLAB` | Compiler CGHDR |
| 482 | `FLAB` | Compiler CGHDR |
| 483 | `SLAB` | Compiler CGHDR |
| 487 | `MAXGN` | Compiler CGHDR |
| 488 | `MAXL` | Compiler CGHDR |
| 490 | `SCAN` | Compiler CGHDR |
| 491 | `OP` | Compiler CGHDR |
| 500 | `CGSWITCH` | Compiler CGHDR |
| 501 | `LABVECSWITCH` | Compiler CGHDR |
| 502 | `BINTREESWITCH` | Compiler CGHDR |
| 505 | `CASEK` | Compiler CGHDR |
| 506 | `CASEL` | Compiler CGHDR |
| 510 | `CGENTRY` | Compiler CGHDR |
| 511 | `CGSAVE` | Compiler CGHDR |
| 512 | `CGENDPROC` | Compiler CGHDR |
| 513 | `CGAPPLY` | Compiler CGHDR |
| 520 | `CGSTIND` | Compiler CGHDR |
| 521 | `CGMULT` | Compiler CGHDR |
| 522 | `CGPLUS` | Compiler CGHDR |
| 523 | `CGASSOP` | Compiler CGHDR |
| 525 | `CGRELOP` | Compiler CGHDR |
| 526 | `CONDITION` | Compiler CGHDR |
| 527 | `CGSHIFT` | Compiler CGHDR |
| 528 | `CGLOGOP` | Compiler CGHDR |
| 529 | `CGBYTEAP` | Compiler CGHDR |
| 530 | `CGSTRING` | Compiler CGHDR |
| 531 | `CGGLOBAL` | Compiler CGHDR |
| 532 | `GENDATA` | Compiler CGHDR |
| 535 | `DATA` | Compiler CGHDR |
| 536 | `SDATA` | Compiler CGHDR |
| 537 | `FDATA` | Compiler CGHDR |
| 538 | `HDATA` | Compiler CGHDR |
| 540 | `FREF` | Compiler CGHDR |
| 541 | `HREF` | Compiler CGHDR |
| 542 | `XREF` | Compiler CGHDR |
| 545 | `INITDATALISTS` | Compiler CGHDR |
| 546 | `MAP1` | Compiler CGHDR |
| 547 | `MAP2` | Compiler CGHDR |
| 550 | `DP` | Compiler CGHDR |
| 551 | `DATAP` | Compiler CGHDR |
| 552 | `DATALIST` | Compiler CGHDR |
| 553 | `XREFP` | Compiler CGHDR |
| 554 | `XREFLIST` | Compiler CGHDR |
| 555 | `SDATAP` | Compiler CGHDR |
| 556 | `SDATALIST` | Compiler CGHDR |
| 557 | `STRINGADDR` | Compiler CGHDR |
| 558 | `NEEDSP` | Compiler CGHDR |
| 559 | `NEEDSLIST` | Compiler CGHDR |
| 560 | `FDATAP` | Compiler CGHDR |
| 561 | `FDATALIST` | Compiler CGHDR |
| 562 | `HDATAP` | Compiler CGHDR |
| 563 | `HDATALIST` | Compiler CGHDR |
| 565 | `FREFP` | Compiler CGHDR |
| 566 | `FREFLIST` | Compiler CGHDR |
| 567 | `HREFP` | Compiler CGHDR |
| 568 | `HREFLIST` | Compiler CGHDR |
| 570 | `NAMING` | Compiler CGHDR |
| 571 | `NAMEL` | Compiler CGHDR |
| 572 | `NAMET` | Compiler CGHDR |
| 574 | `NAMES` | Compiler CGHDR |
| 578 | `BLOCKLABEL` | Compiler CGHDR |
| 579 | `PROCLABEL` | Compiler CGHDR |
| 580 | `COMPILE` | Compiler CGHDR |
| 581 | `MOVETOANYCR` | Compiler CGHDR |
| 582 | `MOVETOANYR` | Compiler CGHDR |
| 585 | `MOVETOR` | Compiler CGHDR |
| 586 | `CLASS` | Compiler CGHDR |
| 590 | `GENRHFK` | Compiler CGHDR |
| 591 | `GENRHF` | Compiler CGHDR |
| 592 | `GENRF` | Compiler CGHDR |
| 593 | `SETRTOK` | Compiler CGHDR |
| 600 | `GENRXA` | Compiler CGHDR |
| 601 | `ADJUSTADDR` | Compiler CGHDR |
| 602 | `GENRXL` | Compiler CGHDR |
| 603 | `GENSIA` | Compiler CGHDR |
| 605 | `GENRS` | Compiler CGHDR |
| 606 | `GENRR` | Compiler CGHDR |
| 607 | `JUMP` | Compiler CGHDR |
| 608 | `CONDJUMP` | Compiler CGHDR |
| 610 | `GENLAB` | Compiler CGHDR |
| 611 | `GENDCF` | Compiler CGHDR |
| 612 | `GENDCA` | Compiler CGHDR |
| 613 | `GENDCAX` | Compiler CGHDR |
| 615 | `GENDCH` | Compiler CGHDR |
| 616 | `GENDCAL2` | Compiler CGHDR |
| 617 | `GENDCX` | Compiler CGHDR |
| 618 | `CSECTN1` | Compiler CGHDR |
| 619 | `CSECTN2` | Compiler CGHDR |
| 620 | `CNOP` | Compiler CGHDR |
| 621 | `INSERTCOUNT` | Compiler CGHDR |
| 622 | `CGSTART` | Compiler CGHDR |
| 623 | `CGEND` | Compiler CGHDR |
| 624 | `CSECTFLAG` | Compiler CGHDR |
| 625 | `FNHREF` | Compiler CGHDR |
| 626 | `FNFREF` | Compiler CGHDR |
| 627 | `PUTHW` | Compiler CGHDR |
| 628 | `PUTFW` | Compiler CGHDR |
| 630 | `TXTV` | Compiler CGHDR |
| 631 | `TXTP` | Compiler CGHDR |
| 632 | `TP` | Compiler CGHDR |
| 633 | `LEFTHW` | Compiler CGHDR |
| 635 | `BASE` | Compiler CGHDR |
| 636 | `BASELAB` | Compiler CGHDR |
| 637 | `BASEADDR` | Compiler CGHDR |
| 638 | `BASEFRMLAB` | Compiler CGHDR |
| 639 | `BASEFRMADDR` | Compiler CGHDR |
| 640 | `BASEFRMSIZE` | Compiler CGHDR |
| 641 | `BASEOVRFLW` | Compiler CGHDR |
| 642 | `GENSTKCK1` | Compiler CGHDR |
| 643 | `GENSTKCK2` | Compiler CGHDR |
| 644 | `OPCODE` | Compiler CGHDR |
| 645 | `WRCARD` | Compiler CGHDR |
| 646 | `BINTOX` | Compiler CGHDR |
| 647 | `CARDWORD` | Compiler CGHDR |
| 648 | `DECKOUT` | Compiler CGHDR |
| 649 | `CW` | Compiler CGHDR |
| 650 | `USINGF` | Compiler CGHDR |
| 651 | `NEXTFR` | Compiler CGHDR |
| 652 | `FREEFREG` | Compiler CGHDR |
| 653 | `MOVETOFR` | Compiler CGHDR |
| 654 | `MOVETOANYFR` | Compiler CGHDR |
| 655 | `GENFRHF` | Compiler CGHDR |
| 660 | `CGFLOAT` | Compiler CGHDR |
| 661 | `FLOATL` | Compiler CGHDR |
| 662 | `CGFIX` | Compiler CGHDR |
| 663 | `FIXL` | Compiler CGHDR |
| 665 | `CGFSYM` | Compiler CGHDR |
| 666 | `CGFASYM` | Compiler CGHDR |
| 671 | `CGSLCTST` | Compiler CGHDR |
| 675 | `DISCARDREGS` | Compiler CGHDR |
| 676 | `DISCARDREG` | Compiler CGHDR |
| 677 | `DISCARDADDRESS` | Compiler CGHDR |
| 678 | `LOADADDRESS` | Compiler CGHDR |
| 679 | `MOVESTOR` | Compiler CGHDR |
| 680 | `MOVERTOR` | Compiler CGHDR |
| 681 | `STORER` | Compiler CGHDR |
| 682 | `PRINTREGLIST` | Compiler CGHDR |
| 684 | `DEBUG` | Compiler CGHDR |
| 685 | `REGLIST` | Compiler CGHDR |
| 688 | `LOOKFOR` | Compiler CGHDR |
| 690 | `LOCK` | Compiler CGHDR |
| 691 | `UNLOCK` | Compiler CGHDR |
| 692 | `LOCKED` | Compiler CGHDR |

These internal compiler assignments extend through G!692. Source headers inspected show no declarations for G!200, G!201, or G!202; that scoped negative finding does not prove that arbitrary other historical/application modules never used those numbers.

## Separate MR10 interpreted-library global declarations

**Source authority:** [`mr10-kit-compiler/library/GLOBALS.md`](../../mr10-kit-compiler/library/GLOBALS.md).
This is an independent, reconstruction-local numbering convention. It has numeric overlaps with historical `LIBHDR` and is **not** a second compatible namespace within the same native executable.

| Global | MR10-local name | Scope |
|---:|---|---|
| 87 | `GETVEC` | MR10 interpreted library |
| 88 | `FREEVEC` | MR10 interpreted library |
| 89 | `HEAPINIT` | MR10 interpreted library |
| 90 | `FREEHEAD` | MR10 interpreted library |
| 91 | `CREATECO` | MR10 interpreted library |
| 92 | `DELETECO` | MR10 interpreted library |
| 93 | `CALLCO` | MR10 interpreted library |
| 94 | `COWAIT` | MR10 interpreted library |
| 95 | `RESUMECO` | MR10 interpreted library |
| 96 | `SRAND` | MR10 interpreted library |
| 97 | `RAND` | MR10 interpreted library |
| 98 | `RANDRANGE` | MR10 interpreted library |
| 99 | `RANDSTATE` | MR10 interpreted library |
| 100 | `RANDSEED` | MR10 interpreted library |
| 101 | `ABS` | MR10 interpreted library |
| 102 | `MIN` | MR10 interpreted library |
| 103 | `MAX` | MR10 interpreted library |
| 104 | `SIGN` | MR10 interpreted library |
| 105 | `GCD` | MR10 interpreted library |
| 106 | `IPOW` | MR10 interpreted library |
| 107 | `STRLEN` | MR10 interpreted library |
| 108 | `STRCMP` | MR10 interpreted library |
| 109 | `STRCPY` | MR10 interpreted library |
| 110 | `STRCAT` | MR10 interpreted library |
| 111 | `STRCHR` | MR10 interpreted library |
| 112 | `MEMCPY` | MR10 interpreted library |
| 113 | `MEMSET` | MR10 interpreted library |
| 114 | `MEMCMP` | MR10 interpreted library |
| 115 | `VECCOPY` | MR10 interpreted library |
| 116 | `VECCLEAR` | MR10 interpreted library |
| 117 | `ATOI` | MR10 interpreted library |
| 118 | `ITOA` | MR10 interpreted library |
| 119 | `HEXTOI` | MR10 interpreted library |
| 120 | `ITOHEX` | MR10 interpreted library |
| 121 | `ISDIGIT` | MR10 interpreted library |
| 122 | `ISALPHA` | MR10 interpreted library |
| 123 | `ISSPACE` | MR10 interpreted library |
| 124 | `TOUPPER` | MR10 interpreted library |
| 125 | `TOLOWER` | MR10 interpreted library |
| 126 | `READLINE` | MR10 interpreted library |
| 127 | `WRITELINE` | MR10 interpreted library |

## Native compiler declarations and G!3 / G!112 (recorded 2026-12-25, BSL.0)

**Status:** inventory of facts already in the repository, added in the BSL.0 pull request so later allocations are checked against a record instead of a rescan. It allocates nothing and changes no meaning. Owner approval is the merge of that pull request.

The native Cambridge compiler is a separate load module with its own global vector. Its headers and master declare the numbers below (text scan of `GLOBAL` declarations by `tools/checks/scan_global_declarations.py`; computed references are not covered, and the historical `richards-bcpltape/` compiler sources declare further numbers in the same region). A number listed here is **not free** for any program that could link the compiler's sections; an application that never does may share it only under an explicit owner decision (BSL decision D4 chose not to).

| Source | Numbers | Declared global numbers |
| --- | ---: | --- |
| `native-cambridge-compiler/headers/cghdr` | 197 | 110, 129, 320-323, 326, 331-332, 334, 336, 350-351, 353, 355, 370, 390, 401, 403, 405-407, 410, 412, 415-419, 430-433, 450-452, 455-457, 460-462, 465-468, 470-472, 475-478, 480-483, 487-488, 490-491, 500-502, 505-506, 510-513, 520-523, 525-532, 535-538, 540-542, 545-547, 550-563, 565-568, 570-572, 574, 578-582, 585-586, 590-593, 600-603, 605-608, 610-613, 615-628, 630-633, 635-655, 660-663, 665-666, 671, 675-682, 684-685, 688, 690-692 |
| `native-cambridge-compiler/headers/synhdr` | 72 | 101-111, 115-118, 120-122, 125-138, 140-157, 161-166, 169, 174, 320, 324-326, 330-333, 335-337, 350-352 |
| `native-cambridge-compiler/headers/trnhdr` | 93 | 110, 129, 152, 200-211, 220-222, 230-237, 240-245, 250-255, 257-258, 260-276, 280-283, 285-302, 320, 324, 330-332, 336, 350-354, 360-361, 570 |
| `native-cambridge-compiler/source/bcpl` | 60 | 0-1, 100, 102, 110-112, 127-130, 133, 150, 152, 245, 260-261, 276, 282-283, 288, 301-302, 320, 322-325, 330-337, 350-355, 390, 401, 403, 405-407, 416-417, 419, 550, 566, 570-572, 574, 630, 632, 699 |

**G!3 and G!112 in the native compiler.** G!3 `ABORT` is supplied by the compiler's master (and by BLIB in an ordinary application). G!112 carries `STANDARDABORT` from COMPBLIB through the extra `ABORT:112` declaration placed after `LIBHDR`; the two are distinct at start and equal after the compiler's first-phase `F` (NCC.1 JOB 602). Exactly one of BLIB and COMPBLIB is linked. Sources: [NCC.0 core runtime](../milestones/native-cambridge-compiler/ncc0-core-runtime-20261217.md), [NCC.1 handlers](../milestones/native-cambridge-compiler/ncc1-handlers-20261220.md). Existing G!150 (FORMTREE) and G!310 (DEBUGINT) entries above are unchanged.

## BCPL Standard Library family ranges (owner approved 2026-12-25, BSL.0)

**Status:** owner approved these family ranges on 25 December 2026 (BSL decision D4, option B: strictly free numbers only). They **reserve ranges**; no routine export is published or installed, and no module exists. Individual routine numbers are assigned inside the family's range when each module contract is approved, and recorded here before any header or code uses them. The ranges were free of every registry row and every `GLOBAL` declaration found by `tools/checks/scan_global_declarations.py` and of the computed references searched (see the [BSL.0 contract draft](../milestones/bcpl-standard-library/bsl0-inventory-and-contract-draft-20261225.md), sections 6 and 7). The BSL.0 spike used G!338 to G!340 test-locally only.

| Family | Global numbers | Count | Owner | Status |
|---|---|---:|---|---|
| Conversion | 312-319 | 8 | BSL | range reserved |
| Strings | 338-349 | 12 | BSL | range reserved |
| Sorting and searching | 362-369 | 8 | BSL | range reserved |
| Collections | 371-389 | 19 | BSL | range reserved |
| Arrays | 391-400 | 10 | BSL | range reserved |
| Mathematics and bit basics | 434-449 | 16 | BSL | range reserved |
| BSL reserve | 420-429, 492-499 | 18 | BSL | held, unassigned |

An application and the native compiler are separate load modules, but these numbers do not overlap any compiler declaration, so the compiler may link BSL sections later without renumbering.

### BSL.1 routine numbers (strings and conversion)

Assigned inside the approved family ranges, in the order of `bcpl-standard-library/modules.yaml`, before any header or code is published (allocation control, rule 2). The first cohort fills both ranges exactly; a further routine needs a number from the reserve or a new approved range. Nothing is installed or promoted.

| Routine | Global | Family | Section | Status |
|---|---:|---|---|---|
| ITOA | 312 | Conversion | BSLCVT | assigned, not installed |
| ATOI | 313 | Conversion | BSLCVT | assigned, not installed |
| UTOA | 314 | Conversion | BSLCVT | assigned, not installed |
| ATOU | 315 | Conversion | BSLCVT | assigned, not installed |
| ITOH | 316 | Conversion | BSLCVT | assigned, not installed |
| HTOI | 317 | Conversion | BSLCVT | assigned, not installed |
| ITOB | 318 | Conversion | BSLCVT | assigned, not installed |
| BTOI | 319 | Conversion | BSLCVT | assigned, not installed |
| STRLEN | 338 | Strings | BSLSTR | assigned, not installed |
| STRCMP | 339 | Strings | BSLSTR | assigned, not installed |
| STRICMP | 340 | Strings | BSLSTR | assigned, not installed |
| STRCPY | 341 | Strings | BSLSTR | assigned, not installed |
| STRCAT | 342 | Strings | BSLSTR | assigned, not installed |
| STRCHR | 343 | Strings | BSLSTR | assigned, not installed |
| STRRCHR | 344 | Strings | BSLSTR | assigned, not installed |
| STRSTR | 345 | Strings | BSLSTR | assigned, not installed |
| STRSUB | 346 | Strings | BSLSTR | assigned, not installed |
| STRUPR | 347 | Strings | BSLSTR | assigned, not installed |
| STRLWR | 348 | Strings | BSLSTR | assigned, not installed |
| STRTRIM | 349 | Strings | BSLSTR | assigned, not installed |


### BSL.2 routine numbers (mathematics, bit basics and arrays)

Assigned inside the approved family ranges in the order of `bcpl-standard-library/modules.yaml`, before any header or code is published (allocation control, rule 2), after the owner confirmed rules M1 to M10 of the [BSL.2 opening record](../milestones/bcpl-standard-library/bsl2-opening-20261225.md). Both ranges are filled exactly; a further routine needs a reserve number or a new approved range. Nothing is installed or promoted.

| Routine | Global | Family | Section | Status |
|---|---:|---|---|---|
| IMIN | 434 | Mathematics | BSLMATH | assigned, not installed |
| IMAX | 435 | Mathematics | BSLMATH | assigned, not installed |
| ISIGN | 436 | Mathematics | BSLMATH | assigned, not installed |
| ICLAMP | 437 | Mathematics | BSLMATH | assigned, not installed |
| IGCD | 438 | Mathematics | BSLMATH | assigned, not installed |
| ILCM | 439 | Mathematics | BSLMATH | assigned, not installed |
| IPOW | 440 | Mathematics | BSLMATH | assigned, not installed |
| ISQRT | 441 | Mathematics | BSLMATH | assigned, not installed |
| UDIV | 442 | Mathematics | BSLMATH | assigned, not installed |
| UREM | 443 | Mathematics | BSLMATH | assigned, not installed |
| BITCOUNT | 444 | Bit basics | BSLMATH | assigned, not installed |
| BITCLZ | 445 | Bit basics | BSLMATH | assigned, not installed |
| BITROTL | 446 | Bit basics | BSLMATH | assigned, not installed |
| BITROTR | 447 | Bit basics | BSLMATH | assigned, not installed |
| BITSHL | 448 | Bit basics | BSLMATH | assigned, not installed |
| BITSHR | 449 | Bit basics | BSLMATH | assigned, not installed |
| VECFILL | 391 | Arrays | BSLARR | assigned, not installed |
| VECCOPY | 392 | Arrays | BSLARR | assigned, not installed |
| VECCMP | 393 | Arrays | BSLARR | assigned, not installed |
| VECFIND | 394 | Arrays | BSLARR | assigned, not installed |
| VECCOUNT | 395 | Arrays | BSLARR | assigned, not installed |
| VECREV | 396 | Arrays | BSLARR | assigned, not installed |
| VECSWAP | 397 | Arrays | BSLARR | assigned, not installed |
| VECSUM | 398 | Arrays | BSLARR | assigned, not installed |
| VECMIN | 399 | Arrays | BSLARR | assigned, not installed |
| VECMAX | 400 | Arrays | BSLARR | assigned, not installed |


### BSL.3 routine numbers (sorting, searching and collections)

Assigned inside the approved family ranges in the order of `bcpl-standard-library/modules.yaml`, before any header or code is published (allocation control, rule 2), after the owner confirmed rules S1 to S10 of the [BSL.3 opening record](../milestones/bcpl-standard-library/bsl3-opening-20261226.md). Both ranges are filled exactly (8 of 8 and 19 of 19); a further routine needs a reserve number or a new approved range. Nothing is installed or promoted.

| Routine | Global | Family | Section | Status |
|---|---:|---|---|---|
| VECSORT | 362 | Sorting and searching | BSLSORT | assigned, not installed |
| VECSORTD | 363 | Sorting and searching | BSLSORT | assigned, not installed |
| VECSORTBY | 364 | Sorting and searching | BSLSORT | assigned, not installed |
| VECISSORT | 365 | Sorting and searching | BSLSORT | assigned, not installed |
| VECBSRCH | 366 | Sorting and searching | BSLSORT | assigned, not installed |
| VECLOWER | 367 | Sorting and searching | BSLSORT | assigned, not installed |
| VECUPPER | 368 | Sorting and searching | BSLSORT | assigned, not installed |
| VECUNIQ | 369 | Sorting and searching | BSLSORT | assigned, not installed |
| XVNEW | 371 | Collections (dynamic vector) | BSLCOLL | assigned, not installed |
| XVFREE | 372 | Collections (dynamic vector) | BSLCOLL | assigned, not installed |
| XVPUSH | 373 | Collections (dynamic vector) | BSLCOLL | assigned, not installed |
| XVPOP | 374 | Collections (dynamic vector) | BSLCOLL | assigned, not installed |
| XVPEEK | 375 | Collections (dynamic vector) | BSLCOLL | assigned, not installed |
| XVGET | 376 | Collections (dynamic vector) | BSLCOLL | assigned, not installed |
| XVSET | 377 | Collections (dynamic vector) | BSLCOLL | assigned, not installed |
| XVSIZE | 378 | Collections (dynamic vector) | BSLCOLL | assigned, not installed |
| QNEW | 379 | Collections (queue) | BSLCOLL | assigned, not installed |
| QFREE | 380 | Collections (queue) | BSLCOLL | assigned, not installed |
| QPUT | 381 | Collections (queue) | BSLCOLL | assigned, not installed |
| QGET | 382 | Collections (queue) | BSLCOLL | assigned, not installed |
| QPEEK | 383 | Collections (queue) | BSLCOLL | assigned, not installed |
| QSIZE | 384 | Collections (queue) | BSLCOLL | assigned, not installed |
| LSTCONS | 385 | Collections (list) | BSLCOLL | assigned, not installed |
| LSTFREE | 386 | Collections (list) | BSLCOLL | assigned, not installed |
| LSTLEN | 387 | Collections (list) | BSLCOLL | assigned, not installed |
| LSTNTH | 388 | Collections (list) | BSLCOLL | assigned, not installed |
| LSTREV | 389 | Collections (list) | BSLCOLL | assigned, not installed |


## Allocation control

1. Compare the historical `LIBHDR` and compiler `CGHDR` tables, active native runtime symbols, any MR10-local symbols participating in the actual link, and existing project assignments.
2. For each new package, record its owner, public dispatcher spelling, slot number, compatibility, and status here **before** publishing a header or code that exports it.
3. Reject duplicate or unauthorized GLOBAL assignments. Never silently overwrite historical, runtime, compiler, or separately linked application globals.
4. The **Global Number Registry** assigns numbers; a future optional **Module Registration Table** (provisionally `BCPLREG`) selects and installs dispatcher addresses into each linked application.
5. Validate the target runtime's global-vector capacity, registration and missing-module behavior during Milestone Runtime Extensions **R.0–R.3**. A declared number alone is not usable service code.
6. Maintain retired assignments as tombstones; do not recycle slots without an explicit breaking-ABI decision. Document a User/Site Library allocation and collision policy before adopting one.

## Scope limitations and reference order

This is a source-grounded inventory of the preserved `LIBHDR`, `CGHDR`, the separate MR10-local map, the observed G!150 conflict, the three assigned System Extension slots, and the permanently assigned BCPLDEMO G!203 reference slot. It is **not an exhaustive scan** of arbitrary GLOBAL declarations in every application or historical fragment. An application's own GLOBAL exports may occupy additional slots.

- **Historical name/number evidence:** `richards-bcpltape/sys3/bcpl/libhdr`; `richards-bcpltape/bcplib/bcpl/cghdr`.
- **MR10-local library contract:** `mr10-kit-compiler/library/GLOBALS.md`.
- **Runtime implementation evidence:** `bootstrap-toolchain/asm/bcplmain.asm`; `cambridge-compiler/asm/bcplmain.asm`; `bootstrap-toolchain/regression/090-high-global-capacity/source.bcpl`.
- **Optional registration design:** [Milestone Runtime Extensions](../milestones/runtime-extensions/milestone-runtime-extensions.md).
- **Related terminology and I/O design:** [Runtime and Library Nomenclature](runtime-and-library-nomenclature.md); [Milestone QSAM](../milestones/qsam/milestone-qsam.md).

The **new slot allocations above are authoritative for this project** even though their implementation and optional registration mechanism have not been completed.

## Revision notes

- 2026-12-23 — ChatGPT Codex (GPT-6) reconciled G!150 and G!310 with NCC.1 JOB 598.
- 2026-12-25 — Claude Code (Claude Sonnet 5.5): added the native compiler declaration inventory and the G!3 / G!112 entry (BSL.0); no allocation.
- 2026-12-25 — Claude Code (Claude Sonnet 5.5): recorded the owner-approved BSL family ranges (73 numbers plus 18 reserve).
- 2026-12-25 — Claude Code (Claude Sonnet 5.5): assigned the BSL.1 routine numbers G!312-G!319 and G!338-G!349 inside the approved family ranges (no installation).
- 2026-12-25 — Claude Code (Claude Sonnet 5.5): assigned the BSL.2 routine numbers G!434-G!449 and G!391-G!400 inside the approved family ranges (no installation).
- 2026-12-26 — Claude Code (Claude Sonnet 5.5): assigned the BSL.3 routine numbers G!362-G!369 and G!371-G!389 inside the approved family ranges (no installation).
