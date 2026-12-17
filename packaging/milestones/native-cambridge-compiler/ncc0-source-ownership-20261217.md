# NCC.0 — Source ownership and MVS dataset organization

**Status** — Organization approved on 17 December 2026. Runtime selection remains under review.
**Prepared by** — ChatGPT Codex (GPT-6), 2026-12-17; owner direction/approval recorded below

After the [opening](ncc0-opening-20261217.md) at f79041d5, the owner approved a distinct native-cambridge-compiler/ directory, a shared core-runtime/ directory and the NCC and CORE dataset qualifiers. These decisions govern the intended layout. This record moves no sources, changes no dataset and authorizes no target activity.

## Maintained sources and proposed PDS mapping

Paths below are relative to the repository root. Suffixes omit the installation prefix. Individual member mappings, geometry and allocation remain subject to the build contract.

| Authoritative location once migrated | Contents | Dataset suffix |
| --- | --- | --- |
| native-cambridge-compiler/source/ | BCPL, SYN, TRN, CG | NCC.SOURCE |
| native-cambridge-compiler/headers/ | SYNHDR, TRNHDR, CGHDR | NCC.HEADERS |
| native-cambridge-compiler/jcl/ | Compiler construction and self-rebuild | NCC.JCL |
| native-cambridge-compiler/procs/ | Application procedures | NCC.PROCLIB |
| native-cambridge-compiler/examples/ | Example programs | NCC.EXAMPLES |
| core-runtime/asm/ | Shared Core Runtime assembly | CORE.ASM |
| core-runtime/source/ | Historical Base Library maintained source | CORE.SOURCE |
| core-runtime/headers/ | Public LIBHDR | CORE.HEADERS |
| core-runtime/jcl/ | Assembly and library construction | CORE.JCL |
| Generated on MVS | Compiler objects and executable | NCC.OBJ, NCC.LOAD |
| Generated on MVS | Runtime and library objects | CORE.OBJ |

Under the [project terminology](../../architecture/runtime-and-library-nomenclature.md), sharing a directory leaves the Core Runtime and Base Library distinct. Keep one maintained source per component and make variant selection explicit in JCL. Provide the native build with all inputs on MVS. Keep stage outputs separate until compared and accepted.

## Current authority and migration constraints

- Preserve richards-bcpltape/ as evidence. The [development manifest](../../../config/dspal.yaml) maps CAMB_SOURCE to historical materials. Preserve the [historical distribution selection](../../distribution/compiler-source/README.md) and tape decisions. The new qualifiers do not rename existing tape datasets.
- Keep mr10-kit-compiler/, bootstrap-toolchain/ and cambridge-compiler/ available for their established roles. Existing paths and MR10, BOOT and CAMBRIDG datasets remain in use pending verified migration.
- The four compiler inputs, BLIB and four headers fit FB80 in Git (maximum 79 bytes, no tabs). Verify EBCDIC fidelity and member access separately. CBR.8 staged HEADERS at BLKSIZE 80 for the interpreter. That does not settle native geometry.
- [BLIBBLD](../../../bootstrap-toolchain/jcl/blibbld.jcl) uses demoted BOOT_SOURCE(BLIB). [Round C](../../../tools/checks/run-cbr8-round-c) uses historical BLIB with ABORT:112 concatenated after LIBHDR. Compare transformations, exports and behavior before consolidating. Keep COMPBLIB separate from ordinary BLIB at link time. Make the static master's omission of NEEDS "$LOAD$" reproducible without host preprocessing.

## Proposed runtime qualification sequence

1. Compare the exact seven runtime inputs of round C with the [private CBR.4 integration](../../../tools/checks/run-cbr4-integration). That harness generates BCPLMAIN, BCPLIO and BCPLAPT together and adds test instrumentation. Separate functional changes from probe assertions. Preserve later CBR.7 fixes. Review BCPLBYTE, BCPLMEM, BCPLRGS and BCPLREG interfaces before reuse.
2. Propose a job-private link for a small BCPL probe before CBRCOMP. Use the same runtime objects for separate BLIB and COMPBLIB links. Verify FORMTREE survives at G!150, DEBUGINT uses G!310, compiler G!3 differs from G!112 before F, and F selects the standard handler. Check G!45, START argument, FINDPARM, member GET, record I/O, APTOVEC bounds and termination. Preserve the installed BOOT_OBJ baseline.
3. Require separate approval of the candidate and target jobs. A probe cannot establish actual compiler bindings. Check the compiler's own exports, startup and results separately in NCC.1 after its opening.

Offline review at f79041d5 passed 36 CBR.4 and 19 CBR.8 host unit tests. No MVS results are claimed. The [opening decisions](milestone-native-cambridge-compiler.md) outside this organization decision retain their prior status.
