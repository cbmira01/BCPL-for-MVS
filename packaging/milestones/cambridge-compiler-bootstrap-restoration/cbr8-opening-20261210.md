# CBR.8 — Source Restoration and Native Compiler Construction

**Project** — BCPL for MVS 3.8 Reconstruction

**Milestone** — [Cambridge Compiler Bootstrap Restoration](milestone-cambridge-compiler-bootstrap-restoration.md)

**Status** — Opened by owner direction, 10 December 2026 EST. This record itself authorizes no MVS job, allocation, installation or promotion.

**Prepared by** — Claude Code (Claude Sonnet 5.5), 10 December 2026; owner direction recorded below

## Owner direction

After CBR.7 was closed (qualified) and `BOOT_OBJ(BCPLMAIN)` was installed (job 2553), the owner directed "Let's open CBR8. Describe its scope, and begin." (10 December 2026 EST). This opens the march only. Allocation of globals or X-class instructions, creation of datasets, installs, promotion and any native execution each need a separate owner approval. The [design note](cbr8-design-note-20261210.md) proposes no allocation.

## Baseline

Opened from `main` at `80e4cfc` (merge of PR 33). No pull request was open and the [agent workflow status record](../../operations/agent-workflow-status.md) showed no in-flight work.

CBR.1 to CBR.7 are closed (CBR.0, 4, 5, 6 and 7 qualified). Installed state: `BOOT_OBJ(BCPLMAIN)` carries the CBR.7 runtime (backup `BOOT_DEVOBJ(BMAINPRE)`); `CAMB_LOAD(ICINT20F)` and `CAMB_INTCODE(CBR6COMP)` were added additively in CBR.6; the resident `CAMBCOMP` is unchanged and is still the default.

## Governing authority

- [Milestone CBR.8 section](milestone-cambridge-compiler-bootstrap-restoration.md#cbr8--source-restoration-and-native-compiler-construction).
- [Approved design discussion](../../architecture/cambridge-compiler-bootstrap-restoration-design-discussion-20261128.md), decisions 2, 7, 8, 14, 16 and 17.
- [CBR.0 source demotion inventory](cbr0-source-demotion-inventory-20261128.md) (13 transformation rows), [historical runtime services](cbr0-historical-runtime-services-20261128.md), [CG370 architecture](cbr0-cg370-architecture-20261128.md), [COMPBLIB architecture](cbr0-compblib-architecture-20261128.md) and [candidate isolation architecture](cbr0-candidate-isolation-architecture-20261129.md).

## Scope in plain terms

CBR.8 is the march in which the compiler is built from its own historical source. Until now the interpreter-hosted compiler has been compiled by the MR10 Kit Compiler from a *demoted* copy of the Cambridge source, adjusted so the older compiler can read it. CBR.8:

1. Reconciles every `make-demoted.py` transformation (the thirteen inventory rows) against what CBR.1 to CBR.7 restored, and removes each one that is no longer justified.
2. Retires `bootstrap-host.bcpl` only after every service it provides (DATE, WRAPOUTPUT, FINDPARM, UNRDCH, SKIPREC) is replaced and verified. CBR.2 to CBR.4 supplied the replacements; this march proves nothing depends on the shim.
3. Builds the restored interpreter-hosted Cambridge Compiler, which then compiles its own source components into native System/370 object modules.
4. Builds the compiler-specific libraries as approved, resolves the actual global and static external dependencies (including the static treatment of `NEEDS "$LOAD$"`), and links the native compiler load module with IEWL.

Acceptance (milestone): a source provenance and demotion audit; verified interpreter-hosted compiler error behavior including first-phase F; a complete native compiler object inventory; an IEWL map and successful static linkage with the intended entry point and no unresolved required symbols. At least one complete static construction path yields the load module, and both generation paths are verified on compiler components at appropriate scope.

### Out of scope

- Executing the native compiler load module, and self-compilation by it. Neither is authorized or established by this march.
- Dynamic loading, overlays and load-and-go; changing the `/N` default; promotion or installation of any object; the full clean-room reconstruction and full regression (CBR.9).
- Preserved historical sources under `richards-bcpltape/` are not altered.

### Carried in from earlier marches

| Item | Origin | Proposed treatment (see design note D5) |
| --- | --- | --- |
| Historical READFLOAT expressions restored in the compiler | CBR.6 | In scope |
| First-phase F verification, first-phase A (CODEA) assessment | CBR.5 | In scope |
| Static `$LOAD$` / NEEDS dependency audit | CBR.5 | In scope |
| Compiler-dependent ABORT tests | CBR.4 | In scope (compiler-level GET and missing-member diagnostics) |
| MAPSTORE wide-count limit | CBR.7 | Decision requested |
| Literals at or above 2^31 | CBR.6 | Remain report-only |
| Independent code-site (P, CP) oracle | CBR.7 | Remains open |
| Cases 175 and 176 (device) | CBR.7 | Remain blocked |
| Installing or promoting candidates | CBR.4 to 7 | Not in this march |

## Workflow

Work is batched by bench round: one test bundle and one consolidated operator script per round; the combined output is analyzed in one pass.

| Stage | Content | Gate |
| --- | --- | --- |
| 1 | This record and the [design note](cbr8-design-note-20261210.md): scope, decisions D1 to D5, transformation ledger plan, round plan. One pull request. | Owner approval of D1 to D5. |
| 2 | Offline audit by the agent: the transformation ledger (every row, current status, proposed disposition), the shim-service matrix, source provenance comparison against `richards-bcpltape/`, the compiler component list and dependency graph. | Offline checks; the owner reviews the pull request. |
| 3 | Bench round A: build the restored compiler from historical source with the seed compiler; second-generation fixed-point comparison; shim removed; error behavior including F; compiler-dependent ABORT tests. | Owner runs and pastes output. |
| 4 | Bench round B: native objects for all compiler components on the textual and direct paths; compiler libraries; object inventory. | Owner runs. |
| 5 | Bench round C: dependency resolution and IEWL link, map review, unresolved-symbol check. Repairs as needed. | Owner runs. |
| 6 | Evidence records and closure proposal. | Owner acceptance. |

Each stage that changes the repository is one short-lived `claude/` branch and one pull request, merged by the owner. Jobs that write `BOOT_*` or `CAMB_*` datasets must go through `dspal submit`; temporary output goes in `workarea/`.

## Revision notes

- None yet.
