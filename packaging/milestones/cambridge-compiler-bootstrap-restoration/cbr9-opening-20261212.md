# CBR.9 — Reconstruction, Regression and Acceptance

**Project** — BCPL for MVS 3.8 Reconstruction

**Milestone** — [Cambridge Compiler Bootstrap Restoration](milestone-cambridge-compiler-bootstrap-restoration.md)

**Status** — Opened by owner direction, 12 December 2026 EST. Decisions D1 to D8 below are PROPOSED and await owner approval. This record authorizes no MVS job, allocation, installation or promotion.

**Prepared by** — Claude Code (Claude Sonnet 5.5), 12 December 2026; owner direction recorded below

## Owner direction

After CBR.8 was closed (qualified) and its tidy-up completed (`icint20g` suite 7 of 7), the owner discussed the shape of CBR.9 and directed "Yes, proceed with CBR9" (12 December 2026 EST). The agreed framing: this march locks in the **bootstrap compiler** (minimizing stubs and demotions, retiring `BOOTHOST`). It does not run the native compiler. Allocation of globals or X-class instructions, installs, promotion and any native execution each need a separate owner approval.

## Baseline

Opened from `main` at `f26eb4a` (merge of PR 68). No pull request was open. CBR.0 to CBR.8 are closed (CBR.0, 4, 5, 6, 7 and 8 qualified).

Installed state: `BOOT_OBJ(BCPLMAIN)` carries the CBR.7 runtime (backup `BOOT_DEVOBJ(BMAINPRE)`); `CAMB_LOAD(ICINT20F)`, `CAMB_LOAD(ICINT20G)` and `CAMB_INTCODE(CBR6COMP)` were added additively; the resident `CAMBCOMP` is unchanged and still the default. The pre-CBR.9 baseline regression (owner, 12 December 2026) was green except the expected cases: `mr10-probes` RC 1 (known fixed-stack-producer-consumer FAIL), `bcplqsam` RC 2 (cases 175 and 176 BLOCKED), case 083 expected SKIP.

## Governing authority

- [Milestone CBR.9 section](milestone-cambridge-compiler-bootstrap-restoration.md#cbr9--reconstruction-regression-and-acceptance) and section 4 (global acceptance, decision 17).
- [CBR.8 formal qualified closure](cbr8-formal-qualified-closure-20261211.md) and its [closure proposal](cbr8-closure-proposal-20261211.md): twelve qualifications that CBR.9 inherits.
- [CBR.8 tidy-up](cbr8-tidyup-20261212.md), the [CBR.6 closure](cbr6-formal-qualified-closure-20261210.md) and [CBR.7 closure](cbr7-formal-qualified-closure-20261210.md) for the carried items.
- [Clean-room reconstruction](../../../docs/Rebuild-BCPL-for-MVS-from-source.md), [regression suite contracts](../../../tests/README.md), [test coordinator](../../../tools/tests/README.md), [dataset manifest](../../../config/dspal.yaml).

## Scope in plain terms

Until now each march was proved on its own, often in job-private candidates, and some of its results were installed additively beside the incumbents. CBR.9 puts the pieces together and checks that they still work together:

1. **Retire `BOOTHOST`.** The resident `CAMBCOMP` is still built with the `bootstrap-host.bcpl` shim. CBR.8 showed that the library (`ICLIB`) supplies all five services (DATE, WRAPOUTPUT, FINDPARM, UNRDCH, SKIPREC). Rebuild against `ICLIB`, with a backup and rollback, then drop the shim from the manifests.
2. **Clean reconstruction.** Fold every accepted change into one unattended rebuild from source: `ICINT20G` (X46 and the D8 trim), the libraries, the restored compiler, the CBR.7 runtime.
3. **Full regression.** All production suites plus `icint20g`, in installed and source-selected modes, with the MR10/ICINT19 suites confirming nothing was disturbed.
4. **Settle the blocked cases.** Cases 175 (punch) and 176 (printer) need an explicit device decision; case 083 stays an expected SKIP.
5. **Reconcile qualifications.** Every CBR.8 qualification and the CBR.6 leftovers gets a disposition: closed, permanent, or carried to the next milestone.
6. **Acceptance.** The owner reviews the evidence and accepts the milestone.

### Out of scope

- Executing the native compiler load module, and self-compilation. Neither is authorized or established by this march.
- Dynamic loading, overlays, load-and-go, the `/N` default, release production, new language or library features.
- Changing the historical sources under `richards-bcpltape/`.

### Carried to the next milestone (opening list, not CBR.9 work)

Native entry convention and `BCPLMAIN` start-up with the compiler module; native `F`/ABORT behavior; G!3/G!112 ownership at run time; `$LOAD$` and load-and-go; a byte-level comparison of the two native paths.

## Proposed decisions

| ID | Question | Recommendation |
| --- | --- | --- |
| D1 | How to retire `BOOTHOST` | Two steps. Step 1: build a shim-free `CAMBCOMP` candidate under a new member name, run the bootstrap suite against it, and compare its compile output with the incumbent on the existing fixtures. Step 2, only with a separate owner approval: replace the incumbent, keeping the old member as backup with a documented rollback. Then remove `BOOTHOST` from `config/dspal.yaml` and the source-selection manifest. The file `bootstrap-host.bcpl` stays in the tree as historical evidence, as CBR.8 D3 already decided. |
| D2 | Which interpreter the reconstruction produces | `ICINT20G` (repository source with X46 and the D8 trim) becomes the reconstructed ICINT20. `ICINT20F` and `CBR6COMP` remain installed as historical members and are not removed in this march. Whether the default compiler flow switches to `ICINT20G` is an install decision, asked separately after regression. |
| D3 | Reconstruction run | One unattended clean-room run per the canonical rebuild document, into job-private or approved candidate namespaces, comparing member inventories and key listings with the installed set. It follows the documented procedure; deviations are recorded, not patched silently. Nothing is promoted by the run itself. |
| D4 | Regression plan | Stanza from the baseline run, extended with `icint20g` and the shim-free compiler: native suites with `--profile production` (bootstrap, runtime-extensions, bcpltime, bcplqsam, coroutines), `coroutine-contract` and the MR10 suites without a profile, `icint20g` without a profile. Run installed mode and source-selected mode. One consolidated script and one analysis pass per round. Accepted expensive panels are not rerun without cause. |
| D5 | Cases 175 and 176 | The agent first documents what each needs (punch and printer device state, recovery steps, risks) from the existing safety contract. The owner then chooses: run them with `--allow-device` under separate authorization, or formally excuse them for this milestone with the reason recorded as a permanent qualification. Recommendation: run them once if the bench allows it, because "no blocked required case" is an acceptance criterion; otherwise excuse. |
| D6 | Known `mr10-probes` failure | Record it as a pre-existing, expected FAIL of the preserved MR10 environment (not a CBR defect), preserved as historical evidence. The milestone's "no unexplained failure" criterion is met by the explanation, not by changing MR10. The owner confirms this treatment. |
| D7 | Qualification reconciliation | A ledger with one row per item (CBR.8 qualifications 1 to 12, CBR.6 literals at or above 2^31, PUTFW `#XAAAAAAAA`, the CBR.7 code-site oracle, cases 175/176) and a disposition each: closed by evidence in CBR.9, permanent (documented limit), or carried to the next milestone. Items needing native execution default to carried. No qualification is silently converted to unconditional acceptance. |
| D8 | Documentation | Update the guides, `config/dspal.yaml` comments, milestone README and the rebuild document in proportion to what changed (BOOTHOST gone, ICINT20G, `icint20g` suite), as one docs PR near the end. |

## Workflow

Work is batched by bench round: one test bundle and one consolidated operator script per round; output goes in `workarea/`. Jobs that write `BOOT_*` or `CAMB_*` datasets go through `dspal submit`.

| Stage | Content | Gate |
| --- | --- | --- |
| 1 | This record. One pull request. | Owner approval of D1 to D8. |
| 2 | Offline preparation by the agent: shim dependency audit (every manifest, script and test that names `BOOTHOST`), candidate build script, case 175/176 requirements note, qualification ledger draft, reconstruction comparison plan. | Offline checks; owner reviews the pull request. |
| 3 | Round A (bench): shim-free `CAMBCOMP` candidate, bootstrap suite and fixture comparison against the incumbent. | Owner runs and pastes output. |
| 4 | Round B (bench): unattended clean-room reconstruction (D3). | Owner runs. |
| 5 | Round C (bench): full regression, installed and source-selected, including the device decision of D5. | Owner runs. |
| 6 | Installation of the shim-free `CAMBCOMP` (D1 step 2) and any `ICINT20G` default switch, if approved. | Separate owner approval. |
| 7 | Documentation (D8), evidence records, closure proposal. | Owner acceptance. |

Each repository change is one short-lived `claude/` branch and one pull request, merged by the owner.

## Acceptance (from the milestone)

Authorized clean-room reconstruction and full supported regression pass; no unexplained failure or blocked required case; case 083 expected SKIP preserved; all new required cases pass; documented scope; owner acceptance. The 219 / 0 / 1 / 0 baseline does not constrain the expanded suite. No release production and no native compiler execution or self-compilation is implied.

## Revision notes

- None yet.
