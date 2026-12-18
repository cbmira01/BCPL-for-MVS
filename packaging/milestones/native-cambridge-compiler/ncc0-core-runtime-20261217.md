# NCC.0 — Shared Core Runtime and library selection

**Status** — Shared Core Runtime approved, 17 December 2026. See the [subsequent section registration decision](ncc0-static-sections-20261217.md).
**Prepared by** — ChatGPT Codex (GPT-6), 2026-12-17; owner direction/approval recorded below

## Owner decision

Following the [source ownership decision](ncc0-source-ownership-20261217.md), the owner approved one set of assembled Core Runtime objects for ordinary native applications and the Native Cambridge Compiler. Use a single BCPLMAIN. Select the library at link-edit and establish effective bindings during initialization. This settles the runtime and library selection part of NCC D7. Distribution inventory remains separate.

Start the maintained core-runtime/ assembly from production. Reconcile the private CBR.4 functionality with later CBR.7 fixes. Keep probes, test-only entries such as C4APGET and fixture-specific owner assertions out of shipped assembly. Maintain ordinary BLIB and COMPBLIB as separate builds of one Base Library source. Provide MVS JCL for both. Preserve installed BOOT_OBJ during development.

| Link | Library and expected binding |
| --- | --- |
| Ordinary application | BLIB supplies ABORT at G!3. The compiler's G!112 convention does not apply. |
| Compiler before first-phase F | COMPBLIB supplies STANDARDABORT at G!112 through the extra ABORT:112 declaration after LIBHDR. The master supplies ABORT at G!3. |
| Compiler after F | The compiler assigns the G!112 value to G!3. Verify the live value separately from initial ownership. |

Include exactly one variant. [BCPLMAIN](../../../bootstrap-toolchain/asm/bcplmain.asm) imports application exports at GINST before BLIMP writes library exports. An ordinary BLIB could overwrite the compiler handler. Verify actual exports and final addresses in addition to IEWL maps. Preserve the [CBR.0 contract](../cambridge-compiler-bootstrap-restoration/cbr0-compblib-architecture-20261128.md) and approved FORMTREE:150 and DEBUGINT:310 assignments. No allocation or installation follows.

## Startup finding from source review at 5b1f982b

[CGGLOBAL](../../../richards-bcpltape/bcplib/bcpl/cg) emits a sentinel and export pairs per section. [Round C](../../../tools/checks/run-cbr8-round-c) links BCPL, SYN, LEX, TRNA, TRNB and CGA through CGE with COMPBLIB and the runtime. BCPLMAIN derives MODEND from the entry prefix at offset 10. GSCAN and GINST traverse that one trailer. BLIMP reads a separate BLIB trailer. The empty BCPLREG supplies no compiler section list. The [CBR.5 static check](../../../tools/checks/run-cbr5-static) exercises two separate entries, each with its own START. It does not demonstrate a shared compiler vector.

No import of the other nine compiler trailers was identified in this path. The [master](../../../richards-bcpltape/bcplib/bcpl/bcpl) tests CODEGEN < 0 to choose overlays. If G!390 retains the negative unset marker, the static image can request LOADSEG despite omission of the loader dependency. FORMTREE at G!150 also needs an actual SYN export after moving DEBUGINT. This is a source-based risk pending target evidence.

## Proposed verification before execution

1. Decode each section's export pairs on both construction paths. Compare each owner and relocated address with the relevant definitions. Check G!1, G!3, G!112, G!150, G!310 and G!390 explicitly. Account for duplicates, bounds and intentional replacements. Check whether any generated code already combines exports.
2. If a bridge is required, review a link-selected table of section addresses with the owner. Let shared startup import listed trailers before library binding. Keep the ordinary single-section path and avoid relying on physical IEWL adjacency. Leave BCPLREG's optional extension contract intact. The subsequent decision approves the table approach.
3. After separate approval, prove one entry calling another section through a global in a small job-private application. Test missing and conflicting exports. Verify identical Core Runtime objects across distinct BLIB and COMPBLIB links. Test PARMS, FINDPARM, member GET, record services, stack boundaries and cleanup with that same selection. Keep probe and actual compiler evidence separate.
4. Before accepting static execution require a bound CODEGEN and FORMTREE, no overlay request and a trace of the real compiler's initialization. NCC.1 and target operations require separate authority.

Agent verification covered 36 CBR.4 and 19 CBR.8 offline unit tests. These exercise existing tools and fixtures. No native compiler execution, migration or resident change occurred.

## Revision notes

- 2026-12-17 — ChatGPT Codex (GPT-6) linked the subsequent approval.
