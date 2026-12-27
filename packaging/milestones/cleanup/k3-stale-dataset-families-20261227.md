# Cleanup K.3 — stale dataset families (proposal)

**Prepared by** — Claude Code (Claude Sonnet 5.5), 2026-12-27; owner direction: widen C5 to an audit of the whole MVS filesystem

**Status** — K.3 RUN by the owner on 27 December 2026 EST (owner-reported); 281 datasets deleted, all five families approved by the owner's own upper-case Y. Formal K.3 closure is not requested; it folds into the Cleanup milestone's final acceptance. Source: the owner's audit run of 27 December 2026 (JOBs 4322 to 4324, folder `mvs-audit-20261227T024714Z`); exact counts come from `tools/mvs/cleanup-datasets.py plan`.

## Findings from the audit

15 online volumes were listed (WORK01 is empty, SPOOL0 holds only `SYS1.HASPCKPT` and `SYS1.HASPACE`). 330 datasets were classed leftover: 304 under `HERC02.BCPL.`, 25 `SMF.DAILY.*` and 1 `TK5.ED-LISS.*`. The last two are system or TK5-site data and are now classed unknown, not leftover. The tool deletes only `HERC02.BCPL.*`.

## Families (second revision, after the first delete run stopped on 171 unplaced names)

The first run on 27 December printed 304 leftovers under `HERC02.BCPL.`: 110 placed in the four original families, 23 protected release sets and 171 unplaced. Nothing was deleted. All 304 are now accounted for; exact prefixes are used, never `TA*` or `X5*`.

| Family (own Y) | Prefixes | Origin | Used by live tools, tests or guides? | Recreate? |
| --- | --- | --- | --- | --- |
| install-trials | `R4CB R4MR R4NT` (rc4 install profiles), `T7CB T7MR T7NT` (TA.7), `TA2INS` (rc2), `TA2R3I` (rc3), `TA3N1 TA3N2 TA3N3` (rc3 recipient profiles), `X5CB X5MR X5NT` (post-release integration harness) | TA.2, TA.3, TA.7 and the post-release audit installed the tape profiles into these namespaces | No file under `tools/`, `tests/` or `config/` names them. Records and guides use them as examples. The producers require such targets to be absent before they run | Yes: tapes BC0002 to BC0005 are on the host |
| tape-staging | `TA2RB`, `TA2STG`, `X5ST`; only `BT0001` to `BT0021` names | Staging and readback copies made on the way to the tapes | `ta2-stage-jcl` and `ta2-target-preflight` name the TA2STG namespace but need it empty before staging; nothing reads the copies | Yes, from the tapes or the producer scripts |
| tape-test | `TA1A TA1B TA4R1 TPTEST TPOBJ` | TA.1 to TA.4 research | Only the TA.1 to TA.4 records and JCL; legacy `BCPL_TAPE_OBJECT_PDS` override names `TPOBJ.RESTORE`, unused by suites | Yes, from the test tapes |
| native-old | `NATIVE.*` | October bootstrap builds | History JCL only | Superseded by managed `BOOT.*` |
| old-naming | `ASM BCPLDEMO DEVOBJ INTCODE JCL LANGDEMO LIBRARY LOAD OBJ REGRESS SOURCE TEST` | Pre-M3 namespace, **kept on purpose** per the config comment | Registered suites do not read them: `run-test.sh` defaults `BCPL_RUNTIME_PDS` to 1 and takes `BOOT_OBJ` from `config/dspal.yaml`; `prepare-stage2.py` replaces the `BCPL.ASM(BCMWIP)` input inline. Only the legacy `BCPL_RUNTIME_PDS=0` mode and the `tools/checks/prepare-runtime-object-*` probes read `OBJ(BLIB)` | Not byte for byte |
| **protected** release sources | `TA2R3S.BT0001-21`, `TA3R4S.BT0001-2` | RC3 and RC4 producer sources | **Needed:** `tools/distribution/create-release` in `reuse-rc4` mode requires `HERC02.BCPL.TA2R3S.BT0004` to `BT0021` to exist, and `test_release.py` names `TA3R4S`. The tooling does not recreate them (it reuses the accepted prepared payload) | Only by repeating the RC3 and RC4 preparation | Never deleted by the tool |

## Tool and rule K4

`dspal rm` deletes one PDS member and `purgebcpl` only managed datasets, so neither can remove an unmanaged dataset. K4's wording ("through `dspal rm`") cannot be followed for this. `tools/mvs/cleanup-datasets.py delete` is the exception, in one run: fresh audit, JES idle check, every family listed in full (and saved under `workarea/`), an upper-case Y per family (the old-names prompt says they were kept on purpose), one explicit `DELETE` per dataset (scratch and uncatalog together), stop at the first non-zero return code, then a second audit that must show every managed dataset present. Only `HERC02.BCPL.*`, audit class leftover, known family, cataloged, not in `config/dspal.yaml`, not a release source set; the same checks run again where each JCL deck is made. Unknown names, `SMF.*` and `TK5.*` are never touched.

## Note for the later release work

No build from an untouched TK5 is recorded. `/tk5/dasd` (all volumes, the catalog, JES history) lives only in the container's writable layer; `mvs-state/dasd.usr` is empty. The tape files in `mvs-state/tape` are host files and survive a container removal. The only change to stock TK5 in the repo is `unattended/mode`=CONSOLE in the Dockerfile; the HERC02 batch password is in the gitignored `config/dspal.local.yaml`.

## Result (owner-reported, 27 December 2026 EST)

Run at `main` cf3c724a with `tools/mvs/cleanup-datasets.py delete` (the third attempt; the first two stopped before any prompt, see below). Audit folder before: `workarea/mvs-audit-20261227T050331Z` (`k3-deleted.txt` lists every name); after: `workarea/mvs-audit-20261227T050842Z`. JES idle check clear before each family.

| Family | Deleted | JOBs |
| --- | ---: | --- |
| install-trials | 210 | 4335 (one-dataset canary), 4336 to 4341 |
| tape-staging | 44 | 4342, 4343 |
| tape-test | 9 | 4344 |
| native-old | 6 | 4345 |
| old-naming | 12 | 4346 |

Verification audit (JOBs 4347 to 4349): managed datasets 30 of 30, none lost; no deleted name still present; no leftovers remaining; 23 release source sets (`TA2R3S`, `TA3R4S`) left in place; 0 unfamilied. Distinguish: this evidence is the tool's own output as reported by the owner; the tool's offline tests passed before the run. Not run: the regression suites after the deletion. Suite 005 should be unaffected (the runner uses the managed `BOOT_OBJ`), but that reading of the source is not a test result; a later regression gate of the Cleanup milestone should confirm it.

Follow-ups (not done here): `config/dspal.yaml` comment about the pre-M3 datasets corrected; legacy probes that hardcode `HERC02.BCPL.OBJ` (`tools/checks/prepare-runtime-object-*`, `prepare-installed-runtime-consumer.py`, `prepare-stackhwm-pds-probe.py`) and the READMEs of tests 070 to 075 that describe `OBJ(BLIB)` can no longer run as written and belong to the K.1 document and tool sweep. The 23 protected release source sets stay until the release work decides.

## Hardening after the second stopped run

The second `delete` run stopped before any prompt because the script called `jes-idle` without `--live`; the usage error (exit 2, the same code as a busy system) was reported as a busy JES. Now the verdict comes from the output: only "Two fresh idle responses observed" is clear; `BLOCKED:` is busy or unclear and is shown and retried four times at 20-second intervals, never passed; anything else (a usage or tool error) stops at once. The check also runs again after each Y. Delete jobs are batches of at most 40 datasets (the very first is a one-dataset canary, which proves HERC02 may scratch these RACF-marked names before the rest), with a 300-second job wait instead of the default 120. `tools/mvs/test_cleanup_flow.py` runs the real `main`, argument parsing, parsers, classifier and JCL generator against a fake MVS for: all Y; one family declined; a wrong answer; a non-zero RC partway; a managed dataset missing afterwards; a busy JES. It also runs the real `jes-idle` command line. Not testable offline: RACF permission on the real datasets (the canary job covers it), and the real console text of a busy JES.

## Revision notes

- 2026-12-27 — Claude Code (Claude Sonnet 5.5): recorded the owner-reported K.3 result and follow-ups.
- 2026-12-27 — Claude Code (Claude Sonnet 5.5): hardening: idle verdict from output with retries, batches with a canary, end-to-end offline tests.
- 2026-12-27 — Claude Code (Claude Sonnet 5.5): second revision: 171 unplaced names assigned to the install-trials and tape-staging families or tape-test by exact prefix; protected sets explained.
- 2026-12-27 — Claude Code (Claude Sonnet 5.5): K.3 opened by the owner; OBJ and ASM moved to old-naming after reading the runner; release source sets protected; tool changed to one run.
- 2026-12-27 — Claude Code (Claude Sonnet 5.5): created.
