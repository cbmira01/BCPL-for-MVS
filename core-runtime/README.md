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
- `source/blib` and `headers/libhdr` derive from
  `richards-bcpltape/bcplib/bcpl/blib` and `richards-bcpltape/sys3/bcpl/libhdr`.
  LIBHDR is unchanged. BLIB adapts PRINTWIDTH to the fixed FB132 primary
  stream and keeps the absent-stream minimum of 72. Stream handles cannot
  be dereferenced as historical DCB addresses.
  MAPSTORE recognizes both exact module-prefix loads for R4 from
  R15+12, with R15 as the CG370 base or the IFOX index. The remaining
  module header checks are unchanged.
  Historical copyright and redistribution qualifications remain unchanged.
  The compiler variant adds the historical ABORT:112 declaration after
  LIBHDR; it is not a second maintained BLIB body.

- `asm/bcplio.asm` reconciles production BCPLIO with the CBR.4 member,
  replay, SKIPREC, WRAPOUTPUT and whole FB80 services. The native
  READREC and WRITEREC scope is sequential FB80 with root-stack vectors.

NCC.1 private links still use BOOT_OBJ BCPLMEM, BCPLBYTE, BCPLRGS and
BCPLREG. Startup and PARM evidence predates this BCPLIO change. See the
[stream panel](../packaging/milestones/native-cambridge-compiler/ncc1-io-20261219.md)
for jobs 565–574 and the limits of that evidence. No installation or compiler execution is implied.
