# Bootstrap toolchain tools

Established entry points for the interpreter-hosted bootstrap compiler,
its native-code output, and the regression suite:

- `prepare-bootstrap`: reconstruct disposable bootstrap input files.
- `BOOT_JCL(CAMBBLD)`: authoritative M3 resident compiler build job, sourced from `bootstrap-toolchain/jcl/cambbld.jcl`.
- `compile-mvs`: compile BCPL using the installed resident Cambridge compiler.
- `BOOT_JCL(BLIBBLD)`: build the BLIB relocatable object module using `bootstrap-toolchain/jcl/blibbld.jcl`.
- `run-regression`: run the native regression panel.
- `capture-writef-cg370`: capture CG370 diagnostics.

The `NATIVE_*` and `MR10_*` dataset names remain in use by this bootstrap
toolchain. The `CAMB_*` names belong to the separate native compiler work
in `cambridge-compiler/`.

## Current complete BOOT_OBJ clean-room runtime

The operator-requested target is a six-member native production
object library: `BCPLMAIN`, `BCPLIO`, `BCPLMEM`,
`BCPLBYTE`, `BCPLAPT`, and `BLIB`.
The canonical `BOOT_JCL(BLDBMAIN)` builds the five assembler
modules and `BOOT_JCL(BLIBBLD)` compiles/assembles BLIB.
Run `tools/bootstrap/run-production-regression 0 145` only
after fresh binary rebuilds and member-inventory checks.
This profile uses `OBJ` exclusively, with no `DEVOBJ` objects;
its end-to-end result is pending operator execution.
See [the current reconstruction runbook]
(../../packaging/clean-room-mvs-reconstruction.md).

## Installed R.5 and T.1 regression profile

Use `tools/bootstrap/run-installed-r5-t1-regression` for a full or focused
production native panel that should consume **installed BCPLDEMO and
BCPLTIME** objects, not temporary source-assembled versions.

```sh
tools/bootstrap/run-installed-r5-t1-regression 0 176
```

The wrapper reads the effective `config/dspal.yaml` plus any ignored
`config/dspal.local.yaml` overrides. It resolves `EXT_OBJ` and
`EXT_MAC` through the shared `dspal` code, then supplies the
`BCPL_R5_EXTENSION_*` and `BCPL_T1_EXTENSION_*` settings only to
its production-regression child process. No shell `export` is needed.
The existing `run-production-regression` remains available unchanged
and still defaults to source-mode optional package tests. Numbered
BCPLQSAM cases **163–176 remain source-selected** in either profile;
the separate Q.5 installed-object verification is documented in
[Q.5 release acceptance](../../packaging/archive/qsam/qsam-q5-installed-reconstruction-20261101.md).

**PUNCH1 safety:** The wrapper discards any inherited
`Q4_PUNCH_RESUME` setting. The optional
`--resume-punch` flag explicitly enables `Q4_PUNCH_RESUME=1`
*for that run only*. It can issue JES2 `$S PUN1` and release
other queued class-B punch work. Use it only when that actual console
operation is intentional:

```sh
tools/bootstrap/run-installed-r5-t1-regression --resume-punch 0 176
```

This is a **regression launcher**, not an installation command. It
submits real MVS/JES test jobs but does not install permanent
runtime or extension object members. Record real JES/IFOX/IEWL/GO
evidence separately; a successful process status alone does not
establish Q.5 closure.

## Historical M5.4 dynamic runtime DEVOBJ candidate

After an **approved** base M3 compiler/OBJ reconstruction,
the current M5 native stream candidate consists of
`BOOT_DEVOBJ(BCPLM6)` and
`BOOT_DEVOBJ(BCPLIO)`, assembled via
historically staged `BOOT_JCL(BLDDEVM6)` and
`BOOT_JCL(BLDDEVI)`. Both job sources now reside under
`bootstrap-toolchain/jcl/history/`; neither is included in the
current `BOOT_JCL` manifest. Reproducing the DEVOBJ profile requires
explicit staging and authorization. The BLDDEVM6 job reads
`BOOT_ASM(BCPLMAIN)`.
The previous no-promotion policy applied to the accepted DEVOBJ
milestone. The owner has since explicitly authorized the fresh
all-OBJ source rebuild; the historical candidate remains independent.
Run candidate regressions with the four environment
variables documented in the [complete clean-room
runbook](../../packaging/milestones/bcplio-dynamic-stream/Milestone-BCPLIO-dynamic-stream-final-acceptance.md).

The [current dynamic BCPLIO stream contract]
(../../packaging/bcplio-dynamic-stream/BCPLIO-dynamic-runtime-contract.md)
describes the BCPL interface and supported QSAM
record semantics. The accepted M4.4 result was
145 PASS/0 FAIL/expected SKIP 083, while the
fresh M5.5 DEVOBJ panel and strict 145/145 log audit **passed**, and the owner formally **closed** the BCPLIO dynamic-stream milestone on 2026-10-17. Production BOOT_OBJ promotion remains a separate decision; see the [final acceptance](../../packaging/milestones/bcplio-dynamic-stream/Milestone-BCPLIO-dynamic-stream-final-acceptance.md).

## M3 clean bootstrap build (not M4)

This environment uses **only** `MR10_SOURCE`, `MR10_LOAD`, `BOOT_SOURCE`,
`BOOT_INTCODE`, and other `NATIVE_*` PDS definitions from
`config/dspal.yaml`. All `CAMB_*` datasets are reserved for M4.

After `dspal initbcpl` and `dspal populate all`, rebuild
`MR10_LOAD(ICINT19)` using `dspal submit MR10_JCL IC19BLD`.
Regenerate `TRNILRG` using `tools/bootstrap/prepare-bootstrap --with-trnilrg`
and position it with `dspal put BOOT_INTCODE TRNILRG`.

Stage the generated bootstrap sources using the `dspal populate` procedure in
[the clean-room runbook](../../docs/Rebuild-BCPL-for-MVS-from-source.md).
The compiler build steps are:

```sh
python3 tools/checks/check-native-bootstrap-jcl.py
tools/datasets/dspal put BOOT_JCL CAMBBLD bootstrap-toolchain/jcl/cambbld.jcl
tools/datasets/dspal submit BOOT_JCL CAMBBLD
```

The manifest-driven population transfers BLIB and ten demoted compiler units,
`OPTIONS`, and `CAMBPARM` into `BOOT_SOURCE`; it never allocates a
dataset. `BOOT_SOURCE` headers are populated directly by the manifest.
The generated resident build uses MR10 INTCODE phases, the installed MR10
interpreter, and writes `BCPL`, `SYN`, `LEX`, `TRNA`, `TRNB`,
and `CGA` through `CGE` into
`BOOT_INTCODE` (no `BOOTHOST` or `CAMBCOMP` since CBR.9; the resident compiler is `RSTCOMP`). All outputs are disposable.

The authoritative build JCL source is
`bootstrap-toolchain/jcl/cambbld.jcl` and is installed as `BOOT_JCL(CAMBBLD)` through `dspal put`. No separate
host-side JCL-generation driver is maintained. JES return codes are insufficient
to establish interpreted compilation success; inspect the ICINT completion
codes in the job report and confirm the ten unit members in `BOOT_INTCODE`.

## Runtime assembly and object build jobs (M3)

The Git-controlled runtime assembler sources under `bootstrap-toolchain/asm/`
are populated by `dspal populate BOOT_ASM` into `BOOT_ASM`, as
specified by `config/dspal.yaml`. Do not put assembler source into
`BOOT_SOURCE`, which contains BCPL compiler input and headers.

Rebuild accepted runtime objects with the authoritative JCL in
`bootstrap-toolchain/jcl/` installed as `BOOT_JCL(BLDBMAIN)` and
`BOOT_JCL(BLIBBLD)`. These source files are installed with `dspal put`
and executed with `dspal submit`. Accepted objects reside in
`BOOT_OBJ`; development candidates reside in `BOOT_DEVOBJ`.
The historical job-body steps for assembling, verifying, and installing
binary FB80 records are preserved. No host build-blib driver exists.

For the full from-scratch M3 reconstruction including MR10 demos and native regression, see [the clean-room PDS runbook](../../docs/Rebuild-BCPL-for-MVS-from-source.md). The obsolete host source-bootstrap driver and the one-time tools relocation script were retired; their sources remain in Git history.

## Restored compiler build (CBR.9, B1)

`tools/bootstrap/build-restored-compiler` rebuilds the interpreted compiler
image for the ICINT20G host from tracked sources and the `BOOT_INTCODE` units
(profile `cbr8float`, regenerated BLIBI, candidate ICLIB, no BOOTHOST). The
default run is read-only on MVS datasets and writes its image and reports to
`workarea/`. `--install --from DIR` is a separate step that writes only
`CAMB_LOAD(ICINT20G)` and `CAMB_INTCODE(RSTCOMP)`; it refuses to overwrite
without `--replace`. `--rebuild --out DIR` builds and then installs both members in one run; it is the
canonical clean-rebuild stage 6B in `tools/reconstruction/contract.py` (neither
member may exist, and no `CBR6COMP` is needed because BLIBI is checked against the
CBR.3 record). Design: [CBR.9 restored-build design](../../packaging/milestones/cambridge-compiler-bootstrap-restoration/cbr9-restored-build-design-20261212.md).
