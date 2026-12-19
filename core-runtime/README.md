# Core Runtime and historical Base Library — NCC candidate

The NCC.0 source ownership decision establishes this location for the
shared Core Runtime and Base Library source. This first NCC.1 candidate
does not change the existing bootstrap build, BOOT_OBJ or dataset manifest.

- `asm/bcplmain.asm` derives from production
  `bootstrap-toolchain/asm/bcplmain.asm` at 19291526. It retains the
  CBR.7 stack/count implementation and selects a separate static importer.
  It decodes EXEC PARM and supplies START, G!45 and the BCPLIO input list.
- `asm/bcplapt.asm` checks the active limit before writing a call frame.
- `asm/bcplsect.asm` imports the primary section, a link-selected table of
  additional sections, then one selected BLIB; the optional BCPLREG
  mechanism remains separate.
- `asm/bcpllevel.asm` implements the historical native byte-P LEVEL and
  activation-chain LONGJUMP contract at G!31/32. It is not interpreter X31/32.
- `asm/bcplstb-empty.asm` is the ordinary empty section table; link one table.
- `source/blib` and `headers/libhdr` derive byte-for-byte from
  `richards-bcpltape/bcplib/bcpl/blib` and `richards-bcpltape/sys3/bcpl/libhdr`.
  Historical copyright and redistribution qualifications remain unchanged.
  The compiler variant adds the historical ABORT:112 declaration after
  LIBHDR; it is not a second maintained BLIB body.

For now the isolated probes explicitly link accepted BOOT_OBJ BCPLIO,
BCPLMEM, BCPLBYTE, BCPLRGS and BCPLREG. They do NOT link its
BCPLMAIN, BCPLAPT or BLIB. PARMS and active stack checks await target
verification. BCPLIO reconciliation, DATE, record
I/O, other historical services, coroutine behavior and effective compiler
bindings remain gates before CBRCOMP. This is not an installable release.
