# NCC.5 — Integration and acceptance (MVS-only reconstruction and use)

**Status** — OPENED by owner direction on 24 December 2026. Planning only. Decisions D1 to D8 below await owner approval.
**Prepared by** — Claude Code (Claude Sonnet 5.5), 2026-12-24; owner direction recorded below

On 24 December 2026 the owner wrote "Please do close NCC4 and PR its records as needed; then proceed NCC5".
That opens NCC.5. It does not approve the design decisions below, any JES submission, any installation or
promotion, or any release. Starting revision on main is `29d96b5`. The
[milestone](milestone-native-cambridge-compiler.md) remains OPEN. NCC.4 closure is recorded separately
(PR 112). The [approved execution contract](ncc0-execution-contract-20261218.md) governs.

## What this march must show

The contract row for NCC.5, verbatim in substance: *install, compile an application, modify a controlled
source copy, rebuild and verify using maintained source, headers, assembly, libraries, JCL and procedures.
No routine Python, WSL, GitHub, emulator tooling, ICINT20G or RSTCOMP dependency. Separate authority for
target changes and campaigns.*

The [milestone page](milestone-native-cambridge-compiler.md) words the exit more broadly: "routine builds,
documentation, clean rebuild, full regression, input to the later release and tape milestone". Where the
two differ, the contract governs (D3 of the contract). The extra items are carried here as the closing gate
(D6), not as extra scope.

## Starting position (from NCC.4)

- `CBRCOMP`, `CBRCOMP1`, `CBRCOMP2` exist only inside JES jobs. Nothing is installed.
- Fixed point shown on objects (G1 = G2) and on load modules apart from the link time stamp.
- Installed today: `CAMB_LOAD(ICINT20G)`, `CAMB_INTCODE(RSTCOMP)` (the bootstrap), runtime in `BOOT_OBJ`.
  `compile-mvs` still defaults to those and runs from the WSL host.
- Owner tape rule: release tapes carry the MR10 kit compiler and the native Cambridge compiler with its
  library. The bootstrap compiler stays repository-only.

## Proposed decisions

| ID | Decision | Recommendation |
| --- | --- | --- |
| D1 | **Install target.** Where does `CBRCOMP` live? (a) job-private again, (b) a new candidate library, (c) additive member in `CAMB_LOAD`. | (c), after an offline design round, as an additive member with `dspal rm CAMB_LOAD <member>` rollback, no existing member touched, behind its own authorization. Nothing is installed in round A. |
| D2 | **What "MVS-only" means.** Staging sources and JCL from Git with `dspal put` is a one-time setup step. The compile, modify, rebuild and verify cycle uses only JES jobs and MVS utilities (IEBUPDTE/IEBGENER from SYSIN, IFOX00, IEWL, the installed compiler). | Accept. Setup staging is recorded as setup, not as routine use. |
| D3 | **Build procedures.** Provide cataloged-procedure JCL (compile text path, compile direct path, link, go) with symbolic parameters, kept in `native-cambridge-compiler/jcl/` and staged to `CAMB_JCL`. | Accept. Direct path first-class, text path kept. |
| D4 | **Proving no ICINT20G/RSTCOMP dependency.** | Static scan of every JCL member and procedure the march uses for those names, plus job-log evidence that no step ran them. Do not uninstall the bootstrap to prove it. |
| D5 | **Controlled source modification.** A copy of one compiler section (not the repository source) gets a small, observable change (a diagnostic text or banner marker). Rebuild the compiler from the copy on MVS, then show the rebuilt compiler's output changes as predicted. Also rebuild unmodified and require the NCC.4 fixed point result again. | Accept. Marker chosen and predicted before the run. |
| D6 | **Closing gate.** Documentation of the MVS-only workflow, one clean rebuild and one full regression with the native compiler installed, each only after separate authorization. | One clean rebuild and one full regression at the end, not per round. Existing accepted panels are not rerun without cause. |
| D7 | **Permanent regression.** One new suite (021) for the MVS-only workflow, YAML registry, one owner per identity, no profile change. | Accept. |

| D8 | **Clean-rebuild interaction.** `dspal purgebcpl` purges every managed dataset, including all nine `CAMB_*` and `CAMB_JCL`. `tools/reconstruction/verify.py` accepts exactly `ICINT20G` in `CAMB_LOAD` and `RSTCOMP` in `CAMB_INTCODE` (`CAMB_LOAD_RESTORED`, `CAMB_INTCODE_RESTORED`). A rebuild would therefore delete the D1 member and the D3 procedures, and an extra installed member would fail the member check. | Extend the clean-rebuild contract (`tools/reconstruction/contract.py`, `rebuild-from-source`, `verify.py`) with stages that restore the native compiler member and the procedures, and widen the member check to the new expected set. Change it in round A, with offline tests, before any rebuild is authorized. The closing gate rebuild must end with the native compiler present. |

## Planned rounds

One consolidated WSL script and one PR per round. Each bench round needs the owner's separate authorization.

- **Round A (offline, no JES).** Procedures, static dependency scan, marker prediction, suite 021
  registration, `--check` runs, safety stops in the runner.
- **Round B (bench).** Install `CBRCOMP` per D1, compile the NCC.2 fixture applications through the
  installed compiler, modify the copy, rebuild, verify against the predictions. Rollback command listed
  before submission.
- **Gate (bench, last).** Clean rebuild and full regression per D6, then closure proposal.

## Not authorized by this record

JES submission, installation, promotion, device operations, release or tape production, and any change to
accepted CBR or NCC evidence.

## Revision notes
