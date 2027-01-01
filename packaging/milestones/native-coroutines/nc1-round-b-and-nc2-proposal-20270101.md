# Native Coroutines NC.1: round B result and NC.2 proposal

**Prepared by** — Claude Code (Claude Sonnet 5.5), 2027-01-01; owner direction: NC.1 authorized 18:25Z, round B run by the owner at 19:08Z

**Status** — NC.1 **results recorded; closure is the owner's decision.** NC.2 is a **proposal only**: nothing is built, installed or changed in the runtime, the section table or any default (rule C1 still holds until the owner chooses). Evidence classes are kept apart below.

## Round B, owner-reported (`main` 1fcdc187, private datasets, nothing installed)

| Job | Result | Verdict (rule C3) |
| --- | --- | --- |
| NC1B, JOB 5987 | All 15 steps RC 0; assembler 0 statements flagged. The accepted CO.3 first-lifecycle program printed its 8 expected lines and the delete-reuse program its 21, both RC 0. | **WORKS** (two accepted programs; the supported domain of 1 root and 2 workers was not exceeded) |
| NC1C, JOB 5988 | Compile and selection table RC 0. Link RC 4, `IEW0461` unresolved `CO2INIT`, `CHANGECO`, `CO3DROP`. Not run. | **DOES NOT WORK** as linked |
| NC1D, JOB 5989 | NC1C plus `BOOT(BCPLCO)`: link RC 0, case 163 printed `BCPLQSAM Q4 QUERY CARRIAGE PASS`, RC 0. | **WORKS** (one case, the QUERY case) |

Round A (JOBs 5976 to 5978, recorded in the [round A record](nc1-round-a-20270101.md)): NC1A **DOES NOT WORK** (S0C1).

## What the results settle

| Q | Answer | Basis |
| --- | --- | --- |
| Q1 | **Coroutines as shipped do not work with `CBRCOMP`.** Compile, link and the control program pass, the first `CREATECO` abends S0C1. | NC1A, owner-reported |
| Q2 | **G!298 to G!300 are the whole gap, and the section table can carry them.** NC1A and NC1B differ only by the job-private bridge section; NC1B passes both accepted programs. So the unbound entries, not `APLIMIT`, `STKLIM`, G!54/55 or the checked frames, caused the abend. The `BCPLAPT`/`NCCAPT` concern did not matter (finding 4 of the [NC.0 record](nc0-opening-20270101.md) holds). | NC1A against NC1B, owner-reported; the inference is mine |
| Q3 | **Partly.** Two of the 13 accepted coroutine cases pass against `CBRCOMP` objects with the bridge. The other 11 are not run. | NC1B |
| Q4 | **`BCPLQSAM` does not have the coroutine gap, but it has a different link fault.** A native link that selects it by `BCXSEL` has unresolved `CO2INIT`, `CHANGECO` and `CO3DROP` until `BOOT(BCPLCO)` is linked. It then works for the QUERY case. **Which object references the three names is not established.** Not in the repository sources of `BCPLQSAM`, the BCX macros, `BCPLRGS` or the core runtime; all ordinary native links without it pass at RC 0. | NC1C, NC1D; the source search is mine |
| Q5 | **The repair is small and touches no runtime member.** See below. | NC1B, and the source reading |

Agent-side, not owner-reported: the column-72 theory for round A's assembler failure is consistent with NC1B assembling cleanly after the cards were cut to 71, but `LIST` changed at the same time, so it is not separately proven. It no longer matters.

## NC.2 proposal (not authorized)

**Recommendation: repair, in the Standard Library pattern, with no change to the runtime.** The alternative is to declare native coroutines unsupported; the result above does not support that.

1. **What is added.** Tracked sources only: the bridge section (`NCCOGLB`, 112 bytes, three stubs, as in `nc1/nc1bind.asm`), a sample job deck, a sample program, a how-to page and regression cases. Location proposed: `native-cambridge-compiler/coroutines/`. Global numbers G!289 to G!300 are already allocated; **no new allocation**.
2. **What is not touched.** `BCPLCO`, `BCPLSECT`, `BCPLMAIN`, the `CAMB_OBJ` and `BOOT_OBJ` inventories, `dspal.yaml` members and the clean rebuild. The user's job compiles the library source (`bootstrap-toolchain/library/coroutines.bcpl`, unchanged plus one `SECTION` line), assembles the bridge, links `BOOT(BCPLCO)` and a per-application table listing the library and the bridge, exactly as NC1B did. This mirrors how BSL sections are used, so nothing is installed and nothing needs promotion.
3. **Replaces any member?** No. The rejected alternative is to make `BCPLCO` itself carry the section: it would change an installed, accepted `BOOT_OBJ` member and re-open the bootstrap coroutine suite for no gain.
4. **Regression.** A new native suite in the BSL style (suite 026, `native-coroutines`), built from the accepted sources of cases 177 to 189 and their unchanged expected files: one private job of about 13 compile, link and run groups (the 255-step limit allows it), plus a duplicate-export negative job. Registry YAML, counts and `tests/README.md` change with it. Existing suite 009 (`coroutines`, bootstrap profile) stays as it is. The owner may instead ask for fewer cases.
5. **`BCPLQSAM` link rule.** Until the referencing object is found, a native link that selects `BCPLQSAM` must also link `BOOT(BCPLCO)` and leave out `BOOT(BCPLREG)`; document it in the System Extensions how-to. Finding the reference takes one small bench job (link subsets that drop one object at a time) and would be the first job of the NC.2 round. One native QSAM case, the QUERY case, joins the new suite if the owner wants Q4 carried into the regression.
6. **Documentation.** Fix the two "not tried together" statements (Compile and Run how-to, Standard Library reference, and the `0.2.0-rc1` library notes), add the how-to page, and record limits.
7. **Limits to state, unchanged from CO.5:** one root and two live workers; checked entries needed (`/C/`); the compile path tested is the direct path only (the text path `/CLN/` is untested); only two of 13 accepted cases have run so far.
8. **Effort and risk.** One offline preparation, one bench round (suite plus link-subset probe), one rebuild and regression gate at closure. Risk: a case of the 13 may fail natively for a reason unrelated to the bridge, which would be a result to record, not a fault of this plan.

## Decisions for the owner

1. **NC.1:** close it now (qualified: two of 13 cases, QUERY case only for QSAM), or run one more probe first. Recommend closing.
2. **NC.2:** repair as proposed, or declare unsupported. Recommend repair.
3. If repair: confirm the location (`native-cambridge-compiler/coroutines/`), a new suite 026 rather than cases added to suite 009, and whether the QSAM query case joins it.

## Revision notes

- 2027-01-01 — Claude Code (Claude Sonnet 5.5): record written.
