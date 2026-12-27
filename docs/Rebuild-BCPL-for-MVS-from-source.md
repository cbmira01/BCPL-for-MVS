# Rebuild BCPL for MVS from source

Use this guide to rebuild the supported BCPL programming environment on a dedicated Hercules/TK5 MVS 3.8J system. Run all commands from the Git repository root.

The rebuild creates the `ICINT19` interpreter, the interpreter-hosted Cambridge Compiler (`RSTCOMP` under `ICINT20G`; the `BOOTHOST` shim and `CAMBCOMP` image were retired in CBR.9), the native Core Runtime, historical `BLIB`, native coroutine support (`BCPLCO` and `COROUTIN`), and the installed System Extensions (`BCPLDEMO`, `BCPLTIME`, and `BCPLQSAM`). **It does not build the separately planned native-running Cambridge Compiler.**

## 1. Check before starting

**Warning: This procedure deletes data.** It clears the managed `workarea/` contents and deletes and recreates the BCPL MVS datasets selected by the effective `dspal` configuration, including installed object libraries. It does not recreate TK5 itself or erase the MVS system datasets.

**By design, this rebuild deletes everything in `workarea/` except `.gitignore`: build output, test reports and any evidence that is not committed.** Nothing there is protected, and the cleanup prompt lists every top-level item before it asks for `DELETE`. Anything worth keeping, such as bench job summaries or evidence a record cites, must be committed under `packaging/` first (for the native Cambridge Compiler work, `tools/checks/run-ncc5-keep-evidence` selects the small text files and hashes the rest). Save any needed output first. Make sure no other user or job is working in the managed BCPL datasets. Check the Git working tree and the exact target datasets:

```sh
git status --short
tools/datasets/dspal info
tools/datasets/dspal purgebcpl --show-jcl
```

Review the high-level qualifier, the proposed delete list, and any local changes **before** continuing. The rebuild driver will also run `git pull --ff-only` and start TK5 if needed.

## 2. Run the rebuild

**Recommended: interactive rebuild**

```sh
tools/reconstruction/rebuild-from-source
```

Follow the on-screen prompts:

| Prompt | Action |
| --- | --- |
| `hit ENTER to continue` | Review the previous step, then press Enter. |
| `DELETE` | Confirm removal of managed `workarea/` contents. |
| `YES` | Confirm deletion of the listed BCPL MVS datasets. |
| System Extension checkpoint | Check the JES job results and read-back comparison before pressing Enter. |

**Unattended rebuild — only after authorizing the full deletion and rebuild:**

```sh
tools/reconstruction/rebuild-from-source --unattended --batch-populate
```

`--unattended` skips all confirmation prompts and authorizes the destructive steps for that invocation. `--batch-populate` groups source-member transfers into fewer MVS jobs; it is optional and can also be used in interactive mode.

## 3. What the driver does

| Driver step | Operation |
| --- | --- |
| 0 | Check Git, configuration and MVS availability. |
| 1 | Clear the managed host work area. |
| 2 | Recreate the managed BCPL datasets and install Git-tracked sources. |
| 3 | Assemble and run `ICINT19`. |
| 5 | Generate and install the Cambridge bootstrap inputs. |
| 6 | Build the ten compiler units; rebuild `CAMB_LOAD(ICINT20G)` and `CAMB_INTCODE(RSTCOMP)` (shim-free restored compiler); compile and stage the coroutine library source. |
| 7 | Build the seven initial Core Runtime/registration objects. |
| 8 | Install `BLIB`, `BCPLCO`, and `COROUTIN`; verify the ten production objects and run the installed-coroutine check. |
| 9 | Install `BCPLDEMO`, `BCPLTIME`, and `BCPLQSAM`. |
| 10 | Restore the native Cambridge compiler: install `CAMB_LOAD(CBRCOMP)` from the digest-checked seed image in Git, then run `CAMB_JCL(NCCRT)` to rebuild the NCC runtime objects and `CAMB_OBJ(NCCLIB)`. The build procedures in `CAMB_JCL` and the sources in `CAMB_LIBRARY` and `CAMB_ASM` come back with the Git population of Step 2. |

The driver prints each command's return code. **It always starts at step 0 and cannot resume after a failure.** It does not run the complete regression campaign.

## 4. Confirm the build

The run should end with `REBUILD COMMANDS COMPLETED` and no failed command. Look for the ten-member `BOOT_OBJ` verification and the successful installed-coroutine application check.

To check the object libraries again:

```sh
python3 -B tools/reconstruction/verify-boot-obj.py
tools/datasets/dspal ls EXT_OBJ
```

`BOOT_OBJ` must contain exactly these ten members:

| Core Runtime and registration | Base Library | Coroutines |
| --- | --- | --- |
| `BCPLMAIN` | `BLIB` | `BCPLCO` |
| `BCPLMEM` | | `COROUTIN` |
| `BCPLBYTE` | | |
| `BCPLAPT` | | |
| `BCPLIO` | | |
| `BCPLRGS` | | |
| `BCPLREG` | | |

`CAMB_LOAD` must hold exactly `ICINT20G` and `CBRCOMP`. `CAMB_OBJ` must hold exactly the eight members `NCCAPT`, `NCCIO`, `NCCMAIN`, `NCCSEC`, `NCCLEV`, `NCCTABLE`, `NCCTEMPT` and `NCCLIB`, and `CAMB_JCL` the five procedures `NCCRT`, `NCCAPP`, `NCCREB`, `NCCMOD` and `NCCDBG`. Step 10 judges its own `NCCRT` job with `tools/checks/judge-ncc5`; the seed install is the one place the bootstrap compiler is used, and it is used for setup only. Rollback of the compiler member: `tools/datasets/dspal rm CAMB_LOAD CBRCOMP`.

`EXT_OBJ` should contain `BCPLDEMO`, `BCPLTIME`, and `BCPLQSAM`. Review the three installation JES jobs for zero return codes, zero IFOX severity, and successful `IEBCOMPR` verification.

## 5. Run the supported regressions

Run the first two host checks separately and inspect both return codes.
Stop before submission if either fails. Keep the named selections below
for the historical DR.5 campaign. Numeric ownership can select different
tests. See the [operator guide](../tools/tests/README.md) for evidence and
device handling.

This is a **separate operation**. The command below submits MVS jobs. `--allow-device` also authorizes the BCPLQSAM printer and punch tests; obtain explicit permission before using it.

```sh
tools/tests/check-registry
tools/tests/run-project-regressions --check

tools/tests/run-project-regressions \
    --run \
    --suite mr10 \
    --suite mr10-coroutines-supported \
    --suite bootstrap \
    --suite runtime-extensions \
    --suite bcpltime \
    --suite bcplqsam \
    --suite coroutines \
    --suite coroutine-contract \
    --profile production \
    --allow-device \
    --progress
```

A successful campaign reports `PROJECT REGRESSION RESULT: PASS`. The historical CO.6 campaign recorded 208 PASS and one expected SKIP. The [final DR.5 consolidated campaign](../packaging/milestones/documentation-refactoring/dr5-final-evidence-reconciliation-and-closure-recommendation-20261127.md) recorded **219 PASS, 0 FAIL, 0 BLOCKED and 1 expected SKIP (083)** (220 selected). Check the results of your own run; do not substitute this earlier result. The coordinator saves a `summary.json` and supporting logs under `workarea/project-regressions/`.

## If something fails

Stop at the first error. Read the failing command and its JES job report before taking action. Do not treat a partially rebuilt object library as complete. After fixing the problem, rerun `tools/reconstruction/rebuild-from-source` **from the beginning**; it will clear and recreate the managed data again.

For manual build commands and detailed operator checks, see [Manual reconstruction steps for maintainers](Manual-Rebuild-BCPL-for-MVS.md). For tool syntax and diagnostics, see [Reference for Project Tools](project/Reference-for-Project-Tools.md) and [the test runner guide](../tools/tests/README.md).
