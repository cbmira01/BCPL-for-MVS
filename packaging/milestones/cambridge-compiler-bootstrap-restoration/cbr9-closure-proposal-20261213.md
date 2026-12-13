# CBR.9 closure proposal (DRAFT, awaiting owner decision on D1 step 2)

**Status** — PROPOSAL ONLY. CBR.9 remains OPEN. Nothing here is accepted; owner acceptance is recorded separately.
**Prepared by** — Claude Code (Claude Sonnet 5.5), 13 December 2026; owner direction recorded in the project thread

Evidence: [opening](cbr9-opening-20261212.md), [stage 2 audit](cbr9-stage2-audit-20261212.md), [round A](cbr9-round-a-evidence-20261212.md), [round B2](cbr9-round-b2-evidence-20261212.md), [B4 and round C](cbr9-round-c-evidence-20261213.md).

## 1. What CBR.9 demonstrated

- A clean unattended rebuild (34/34 operations) that builds `CAMB_LOAD(ICINT20G)` and `CAMB_INTCODE(RSTCOMP)` from tracked sources (stage 6B), on `main` `592593c9`.
- Full regression on the rebuilt system matching the pre-rebuild baseline: bootstrap 149 PASS plus expected SKIP 083 on both hosts (ICINT19 default, and `ICINT20G` with `RSTCOMP`), `icint20g` 7/7, runtime-extensions 17/17, bcpltime 4/4, coroutines 13/13, mr10 12/12, and the known `mr10-probes` failure (D6).
- Device cases 175 and 176 passed once with `--allow-device` (bcplqsam 17/17).
- The restored image's BLIBI reproduces the CBR.3 record hash; 11 of 13 modules equal the CBR.6 image and CGA/CGE differ only by profile edits.
- Default compiler image for `compile-mvs --host icint20g` and the `icint20g` suite is `RSTCOMP` (PR 86).

## 2. Open owner decision: D1 step 2 (retire BOOTHOST from the resident `CAMBCOMP`)

The resident compile path still runs `CAMBCOMP` (with the BOOTHOST shim) under ICINT19 by default. The audit (section 2) found a shim-free image is hosted by `ICINT20G`, which `RSTCOMP` now is. Step 2 would make `icint20g` the default host, drop the shim steps from `cambbld.jcl` and the `BOOTHOST` entries listed in audit section 1, and require one more rebuild and regression. It touches the incumbent resident path, so it needs separate owner approval. Options: (A) do it inside CBR.9, then rebuild and rerun round C before closing (the owner's stated goal for CBR.9 was to retire BOOTHOST); (B) carry it to the next milestone and close CBR.9 qualified with the shim still in the resident path.

## 3. Qualification ledger (D7), proposed dispositions

| # | Item | Proposed disposition |
| --- | --- | --- |
| 1 | Native `F` / ABORT behavior; native module never run | Carried (needs native execution). |
| 2 | G!3 / G!112 ownership not shown by the map | Carried. |
| 3 | `$LOAD$` omitted | Carried; permanent for the static compiler. |
| 4 | Map-level comparison of native paths | Carried (byte comparison). |
| 5 | X46 outside the repository interpreter | Closed (PR 61, installed; now rebuilt from source). |
| 6 | D8 trim / `TRIMINPUT` | Trim closed; `TRIMINPUT` permanent. |
| 7 | Shim retirement from resident `CAMBCOMP` | Closed only if option A is taken; otherwise carried. |
| 8 | MAPSTORE wide counts | Permanent (D16). |
| 9 | Option A without CODE comparison | Permanent. |
| 10 | P/CP code-site oracle | Carried; no CBR.9 work. |
| 11 | Literals at or above 2^31 | Permanent (report-only). |
| 12 | `PUTFW #XAAAAAAAA` | Covered by the CBR.7 sentinel in the restored CGE; no separate CBR.9 case. Permanent note. |
| 13 | Cases 175 and 176 | Closed by evidence (17/17, 13 December 2026). |
| 14 | `mr10-probes` RC 1 | Permanent: expected failure of the preserved MR10 environment (D6). |
| 15 | Job-private candidates only | Closed: rebuild installs `ICINT20G` and `RSTCOMP`; `ICINT20F` and `CBR6COMP` retired by the rebuild. |

## 4. Not claimed

No native compiler execution, self-compilation, release production or historical-compatibility certification. Instrumented storage reclamation (083) stays an expected SKIP.

## 5. Proposed outcome

CLOSED (qualified), after the D1 step 2 decision, D8 documentation PR, and owner acceptance. The qualifications are the carried and permanent rows above.

## Revision notes

- None yet.
