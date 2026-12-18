# NCC.0 — Historical compiler DD names and EXEC PARM

**Status** — Interface approved on 18 December 2026. Native verification outstanding.
**Prepared by** — ChatGPT Codex (GPT-6), 2026-12-18; owner direction/approval recorded below

The owner directed preservation of the historical DD names and parameter syntax. Retain both textual CODE for IFOX and direct binary SYSGO. This decision covers the static Native Cambridge Compiler. It does not restore overlays or load-and-go, change MR10 or authorize execution.

## Parameter processing

In `PARM='$128S$P3000/LN/'` the [Core Runtime](ncc0-core-runtime-20261217.md) consumes the optional dollar-delimited directive requesting a 128 KiB root stack. The remaining packed EBCDIC string is `P3000/LN/`. Publish it at G!45 PARMS and follow the START argument convention. G!39 FINDPARM supplies that same text, one newline and EOF. The [master](../../../richards-bcpltape/bcplib/bcpl/bcpl) selects this stream and closes it before reading SYSIN. Preserve spaces and delimiters. No parameter means empty text. The example does not establish the required compiler stack size.

The first slash separates compiler options from generator options. P3000 reserves 3,000 words within the published extent. It does not resize the stack. First-phase F selects STANDARDABORT. Generator L enables listing, N suppresses the object deck, C enables stack checking, K counts calls and P counts calls and code sites. Thus /LN/ and / are distinct build requests. Preserve extra slashes accepted by the generator. Generator G requests load-and-go and is outside the static execution contract.

See the [EXEC PARM architecture](../cambridge-compiler-bootstrap-restoration/cbr0-exec-parm-architecture-20261128.md) and [CBR.4 private cases](../../../tools/checks/run-cbr4-exec-parm). Malformed or unsupported runtime directives must be distinguished from compiler option errors. The production startup still needs the private candidate work.

## DD contract

| DD | Use and selection |
| --- | --- |
| SYSIN | Source input. Missing selection leads to STOP(8). |
| SYSPRINT | Required diagnostics and banner. Missing selection leads to STOP(8) in the master if reached. |
| LIBHDR | GET input for library declarations when requested. Retain the COMPBLIB concatenation in its own build only. |
| HEADERS | Member GET input, including SYNHDR, TRNHDR and CGHDR. Verify return to the calling stream. |
| OCODE | Optional intermediate listing. Allocation enables OCODE. Otherwise the master uses SYSPRINT for requested intermediate output. |
| CODE | Textual assembler output. Allocation also enables listing. Without it the listing destination falls back to SYSPRINT. Allocate CODE explicitly for IFOX. |
| SYSGO | Required with deck generation enabled, including the default. Missing selection then leads to STOP(8). Preserve all 80 bytes per binary record. |

[CG370](../../../richards-bcpltape/bcplib/bcpl/cg) selects SYSGO, writes the 20-word card by WRITEREC(V,80) and restores CODESTREAM. Do not translate binary records or pass them through text handling. Keep DD names independent of [dataset qualifiers](ncc0-source-ownership-20261217.md).

## Proposed acceptance cases

| Case | Independent evidence required after authorization |
| --- | --- |
| Empty, plain, empty prefix and valid stack prefix | Compare PARMS, START argument and FINDPARM bytes, newline, EOF, unread, closure and reopening. Verify root bounds separately. |
| Malformed or unsupported prefix | Runtime RC 88 before compiler entry. Unknown first-phase option warns and continues. Unknown generator option stops with 8. |
| /LN/ with CODE and no SYSGO | Retain FB80 assembler records, run IFOX and IEWL, verify application output and RC. |
| / with SYSGO and no CODE | Retain unmodified binary FB80 records, link and check the same application. Verify missing SYSGO separately. |
| GET and output switching | Exercise member success, missing member, source resumption, optional OCODE, CODE fallback and simultaneous listing and deck. Verify FB132 diagnostics independently. |
| F and ordinary error cases | Distinguish syntax failure from controlled ABORT. Check actual handler addresses and step RCs against the selected library. |

These are future checks. Record job, step, inputs, DD geometry, expected and actual results and retained artifacts. A successful host check or link cannot establish native execution. No new registry identity is assigned here.
