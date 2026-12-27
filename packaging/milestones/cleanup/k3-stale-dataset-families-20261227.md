# Cleanup K.3 — stale dataset families (proposal)

**Prepared by** — Claude Code (Claude Sonnet 5.5), 2026-12-27; owner direction: widen C5 to an audit of the whole MVS filesystem

**Status** — K.3 OPENED by the owner on 27 December 2026 ("Let's delete the leftovers"). Nothing has been deleted yet; each family needs its own upper-case Y inside the tool run. Source: the owner's audit run of 27 December 2026 (JOBs 4322 to 4324, folder `mvs-audit-20261227T024714Z`); exact counts come from `tools/mvs/cleanup-datasets.py plan`.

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
| old-naming: `OBJ`, `ASM` (moved into the family above after review) | 2026-10-06 to 10-08 | Pre-M3 | The registered suites do **not** read them: `run-test.sh` defaults `BCPL_RUNTIME_PDS` to 1, and that path builds its JCL through `prepare-runtime-pds-regression.py`, which takes `BOOT_OBJ` from `config/dspal.yaml`. `prepare-stage2.py` replaces the `BCPL.ASM(BCMWIP)` input inline. Only the legacy `BCPL_RUNTIME_PDS=0` reproduction mode (tests 122 and 123 READMEs) and the `tools/checks/prepare-runtime-object-*` probes read `HERC02.BCPL.OBJ(BLIB)`; they could no longer run | Not byte for byte | Same owner decision as the other old names |
| release source sets `TA2R3S.*`, `TA3R4S.*` | Nov | Named by `tools/distribution/create-release` as producer sources | Release tooling | By the release flow | Never deleted by the tool |

## Tool and rule K4

`dspal rm` deletes one PDS member and `purgebcpl` only managed datasets, so neither can remove an unmanaged dataset. K4's wording ("through `dspal rm`") cannot be followed for this. `tools/mvs/cleanup-datasets.py delete` is the exception, in one run: fresh audit, JES idle check, every family listed in full (and saved under `workarea/`), an upper-case Y per family (the old-names prompt says they were kept on purpose), one explicit `DELETE` per dataset (scratch and uncatalog together), stop at the first non-zero return code, then a second audit that must show every managed dataset present. Only `HERC02.BCPL.*`, audit class leftover, known family, cataloged, not in `config/dspal.yaml`, not a release source set; the same checks run again where each JCL deck is made. Unknown names, `SMF.*` and `TK5.*` are never touched.

## Note for the later release work

No build from an untouched TK5 is recorded. `/tk5/dasd` (all volumes, the catalog, JES history) lives only in the container's writable layer; `mvs-state/dasd.usr` is empty. The tape files in `mvs-state/tape` are host files and survive a container removal. The only change to stock TK5 in the repo is `unattended/mode`=CONSOLE in the Dockerfile; the HERC02 batch password is in the gitignored `config/dspal.local.yaml`.

## Revision notes

- 2026-12-27 — Claude Code (Claude Sonnet 5.5): K.3 opened by the owner; OBJ and ASM moved to old-naming after reading the runner; release source sets protected; tool changed to one run.
- 2026-12-27 — Claude Code (Claude Sonnet 5.5): created.
