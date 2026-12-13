# CBR.9 D1 step 2 design: retiring BOOTHOST from the resident compiler (PROPOSED)

**Status** — PROPOSED. Authorizes no MVS job, install or allocation. The owner chose "Retire it in CBR.9" on a decision card (13 December 2026); the approach below is not yet approved.
**Prepared by** — Claude Code (Claude Sonnet 5.5), 13 December 2026; owner direction recorded above

## 1. Finding: BOOTHOST is also in the build chain

The audit ([stage 2 audit](cbr9-stage2-audit-20261212.md), section 2) showed the shim exists because the resident `CAMBCOMP` runs under ICINT19. Reading the rebuild tooling adds a second use: `build-restored-compiler` and stage 6B compile the restored units "under ICINT19" with the shim-carrying `CAMBCOMP` (tool docstring, line 120). So `CAMBCOMP` with the shim is the **seed** of the whole chain: MR10 builds the demoted units and the shim (CAMBBLD, steps `C11CMP`, `C11CG`, `PACKCOMP`), `CAMBCOMP` under ICINT19 builds `RSTCOMP`. Deleting the shim steps alone would break stage 6B. Switching only the default host would leave the shim in the build path.

## 2. Options

| | Description | Cost / risk |
| --- | --- | --- |
| A (recommended) | Make the seed shim-free and run it under `ICINT20G`. Reorder stage 6: assemble `ICINT20G` first (it needs only the tracked asm). Build the seed from the demoted units with the candidate ICLIB and BLIBI instead of the shim (CBR.8 round A proved a shim-free seed image under ICINT20 with EXEC PARM, jobs 3003 to 3049). `RSTCOMP` is then built by the seed under `ICINT20G`. `compile-mvs` defaults to `icint20g`; `CAMBCOMP` is no longer produced with a shim, `BOOTHOST` leaves `dspal.yaml`, `cambbld.jcl`, `verify.py` and the checks listed in audit section 1. | Restructures CAMBBLD and stage 6/6B, so it needs a new B-round (build, compare to RSTCOMP hash `d957d65b...`) before the destructive rebuild and round C. Largest change; removes the shim completely. |
| B | Keep the shim only as a build-time seed (stage 4, unchanged), default the resident path to `icint20g`/`RSTCOMP`, and remove shim use from everything that runs after the seed. | Small change; BOOTHOST stays in `CAMBBLD` and `dspal.yaml` as a documented seed-only component. Honest but not full retirement. |
| C | Carry to the next milestone. | Already declined by the owner. |

## 3. Recommendation

Option A, in three PRs: (1) offline tool changes plus tests (seed image build mode, contract reorder, `compile-mvs` default host), (2) a bench round B5 that builds the shim-free seed and `RSTCOMP` on MVS and compares `RSTCOMP` to the recorded hash, (3) the destructive rebuild and round C again, then the D8 documentation PR and the closure proposal update. If B5 shows the seed cannot reproduce `RSTCOMP` byte for byte, the fallback is option B and the shim is documented as seed-only.

## 4. Not changed

`MR10` kit compiler and ICINT19 (kit interpreter) are unchanged; the historical shim source `bootstrap-host.bcpl` stays in the tree as evidence; incumbent installed members are not touched without separate approval.

## Revision notes

- 2026-12-13 — Claude Code (Claude Sonnet 5.5): correction to section 1. Reading `build-restored-compiler` during implementation showed the restored build does not run the shim-carrying `CAMBCOMP`: it compiles with MR10 under ICINT19 and copies the ten units from `BOOT_INTCODE`. So no shim-free seed is needed. The implemented option A' drops the BOOTHOST steps and the `CAMBCOMP` pack step from `CAMBBLD`, stops producing `CAMBCOMP`, and defaults `compile-mvs` to `icint20g` (where the name `CAMBCOMP` maps to `RSTCOMP`). The BLIB variant builds now use `C10` (CGE) as their template.
