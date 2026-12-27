# Cleanup K.3 — stale dataset families (proposal)

**Prepared by** — Claude Code (Claude Sonnet 5.5), 2026-12-27; owner direction: widen C5 to an audit of the whole MVS filesystem

**Status** — PROPOSAL. K.3 is not open. Nothing has been deleted. Source: the owner's audit run of 27 December 2026 (JOBs 4322 to 4324, folder `mvs-audit-20261227T024714Z`); exact counts come from `tools/mvs/cleanup-datasets.py plan`.

## Findings from the audit

15 online volumes were listed (WORK01 is empty, SPOOL0 holds only `SYS1.HASPCKPT` and `SYS1.HASPACE`). 330 datasets were classed leftover: 304 under `HERC02.BCPL.`, 25 `SMF.DAILY.*` and 1 `TK5.ED-LISS.*`. The last two are system or TK5-site data and are now classed unknown, not leftover. The tool deletes only `HERC02.BCPL.*`.

## Families

| Family | Created | Origin | Used by live tools, tests or guides? | Recreate? | Recommendation |
| --- | --- | --- | --- | --- | --- |
| trial-install: `R4CB`, `R4MR`, `R4NT` | 2026-11-23 | RC4 tape install profiles (TA.3 acceptance); named in `docs/product/How-to-Install-BCPL-from-Tape.md` as examples of the target prefix | No tool reads them. Guides use the prefixes only as documented examples | Yes: tape BC0004 (`bcpl-0.1.0-rc4-BC0004.aws`) is still in `/tk5/tape`, and the installer is in the repo | Delete |
| trial-install: `T7CB`, `T7MR`, `T7NT` | 2026-11-24 | TA.7 clean-namespace acceptance, tape BC0004 | Only TA.7 records (history) | Yes, same tape | Delete |
| tape-test: `TA1A.*`, `TA4R1.*`, `TPTEST.*`, `TPOBJ.*` | 2026-10/11 | TA.1 to TA.4 tape round-trip research, scratch-PDS and object tests (TP01 to TP04, TO03, TO04 JCL) | Only those JCL members and tests under `packaging/distribution/create-tape/`, which build their own datasets | Yes: tapes `pdstest`, `objtest`, `ta1-a`, `ta1-b` are still on the host | Delete |
| native-old: `NATIVE.*` | 2026-10-19 | October bootstrap builds (`bootstrap-toolchain/jcl/history/`) | History JCL only; `check-bcplmain-canonical.py` reads JCL text, not the datasets | Superseded by the managed `BOOT.*` datasets, rebuilt from Git | Delete |
| old-naming: `ASM`, `BCPLDEMO`, `DEVOBJ`, `INTCODE`, `JCL`, `LANGDEMO`, `LIBRARY`, `LOAD`, `REGRESS`, `SOURCE`, `TEST` | 2026-10-06 to 10-13 | Pre-M3 namespace; the config says they were kept on purpose | `check-native-bootstrap-jcl.py` rejects `SOURCE`, `INTCODE`, `LOAD` as old names; `BCPL.JCL` and `BCPL.SOURCE` appear only in guides and briefings | Partly: from Git history and archived early-workflow notes, not byte for byte | Owner decision; recommend delete |
| old-naming, protected: `HERC02.BCPL.OBJ`, `HERC02.BCPL.ASM` | 2026-10-06 to 10-08 | Pre-M3 | Suite 005 fixtures 069 and 070 (tests 0070, 0071) name `HERC02.BCPL.OBJ(BLIB)` and `HERC02.BCPL.ASM(BCMWIP)` in `prepare-linkage.py` and `prepare-stage2.py`. Whether the runner rewrites them to `BOOT.*` is not established | Not byte for byte | **Never deleted by the tool** until tests 0070 and 0071 are shown not to read them |

## Tool and rule K4

`dspal rm` deletes one PDS member and `purgebcpl` only managed datasets, so neither can remove an unmanaged dataset. K4's wording ("through `dspal rm`") cannot be followed for this. `tools/mvs/cleanup-datasets.py delete` is the exception: only `HERC02.BCPL.*`, audit class leftover, known family, not in `config/dspal.yaml`, not protected, cataloged; an upper-case Y per family; managed datasets checked afterwards; list written to `workarea/`.

## Revision notes

- 2026-12-27 — Claude Code (Claude Sonnet 5.5): created.
