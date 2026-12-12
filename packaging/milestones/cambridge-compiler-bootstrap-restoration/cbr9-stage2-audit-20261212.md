# CBR.9 — Stage 2 offline audit

**Project** — BCPL for MVS 3.8 Reconstruction

**Milestone** — [Cambridge Compiler Bootstrap Restoration](milestone-cambridge-compiler-bootstrap-restoration.md), march [CBR.9](cbr9-opening-20261212.md)

**Status** — Offline audit by the agent. One finding changes D1 (section 2) and is put to the owner as a decision. No MVS job was run and nothing is authorized by this record.

**Prepared by** — Claude Code (Claude Sonnet 5.5), 12 December 2026; owner approval of D1 to D8 as recommended, 12 December 2026 EST ("Let's go with your recommendations on D1 thru D8")

Evidence here is the agent's reading of the repository on `main` at `d880f83`. Nothing was checked on the bench.

## 1. Every reference to `BOOTHOST` outside records

| Where | Role | Disposition under D1 |
| --- | --- | --- |
| `bootstrap-toolchain/bootstrap-cambridge/bootstrap-host.bcpl` | The shim source | Stays in the tree as evidence (CBR.8 D3). |
| `bootstrap-toolchain/jcl/cambbld.jcl` (steps `C11CMP`, `C11CG`, `PACKCOMP`) | Compiles the shim with MR10 and appends it to `CAMBCOMP` after `CGE`, before `BLIBI` and the MR10 `ICLIB` | Cannot simply lose the steps: see section 2. |
| `config/dspal.yaml` (`BOOT_SOURCE` member `BOOTHOST`) | Stages the shim source | Drop the member only after the owner approves the swap (D1 step 2). |
| `packaging/distribution/compiler-source/source-selection.json` | Source-selection manifest | Same. |
| `tools/bootstrap/prepare-bootstrap` (input list) | Digest of the inputs | Same. |
| `tools/reconstruction/verify.py` (`CAMB_UNITS`) | Reconstruction inventory check | Remove `BOOTHOST` from the required set in the same change. |
| `tools/checks/check-native-bootstrap-jcl.py` | Asserts the `CAMBBLD` deck carries `BOOT_SOURCE(BOOTHOST)` | Update with the deck. |
| `tools/checks/run-icint20-bootstrap-panel` | `--section BOOTHOST` option | Keep as a historical measurement option or drop with the swap. |
| `tools/checks/run-dr5-bootstrap-host-fix.py` | Historical DR.5 runner | Leave; it is dated evidence tooling. |
| `tools/checks/run-cbr8-round-*`, `test_cbr8_round_a.py` | Check that no shim-like module is present | Unchanged; they are the CBR.8 evidence. |
| Docs: `docs/product/Reference-for-BCPL-Compilers.md`, `bootstrap-cambridge/README.md`, `tools/bootstrap/README.md`, `cambridge-compiler/tests/icint20/README.md`, `cambridge-compiler/source/README.md` | Describe the shim | Revised under D8 once the outcome is known. |

## 2. Finding: the shim exists because the resident compiler runs under ICINT19

- `tools/bootstrap/compile-mvs` runs the resident image with `EXEC PGM=ICINT19` and passes options through a `CAMBPARM` DD.
- The shim implements FINDPARM by reading that DD and wraps RDCH, SELECTINPUT and ENDREAD ([exec-parm architecture](cbr0-exec-parm-architecture-20261128.md), section 3). The MR10 `ICLIB` has no FINDPARM.
- `ICINT19` has no EXEC PARM or PARMS handling (no reference in `icintv19.asm`). The candidate `cambridge-compiler/source/iclib.int`, which supplies DATE, WRAPOUTPUT, FINDPARM, UNRDCH and SKIPREC, takes options from the packed EXEC PARM string at G!45, which `ICINT20` provides.
- CBR.8 proved the shim-free image only under `ICINT20` with EXEC PARM (jobs 3003 to 3049); the CBR.2 baseline image never contained the shim.

So "rebuild `CAMBCOMP` against `ICLIB` instead of the shim" cannot be done in place. A shim-free `CAMBCOMP` is an ICINT20-hosted image, and the resident compile path (`compile-mvs`, and the bootstrap suite that calls it) would have to run it under `ICINT20G` with options in the EXEC PARM, not under `ICINT19` with a `CAMBPARM` DD. That is a change of how the resident compiler is hosted, not only of what is linked into it. A decision card to the owner presents three options (move the resident path to `ICINT20G`, keep the shim permanently, or port the services to `ICINT19`). The recommendation is the first.

## 3. Candidate under the recommended option

- **Image `CAMB_INTCODE(CAMBNOSH)`**, additive and never overwriting: the eleven `BOOT_INTCODE` units as installed (`BCPL`, `SYN`, `LEX`, `TRNA`, `TRNB`, `CGA` to `CGE`), then `BLIBI`, then the candidate `ICLIB`; no `BOOTHOST`. Same compiler units as the incumbent, so any difference from the incumbent isolates the host change and the shim removal.
- **Host:** `CAMB_LOAD(ICINT20G)`, options by EXEC PARM, `PROGVEC` as in CBR.8.
- **Round A comparison (bench):** compile the same fixture sources with the incumbent (`ICINT19`, `CAMBPARM`, shim) and the candidate (`ICINT20G`, PARM) and compare the generated CODE listings, then run the bootstrap suite with the candidate through an opt-in `compile-mvs` mode. The default `compile-mvs` behavior and the incumbent stay unchanged until the owner approves the swap.
- **Known differences to expect and classify:** the D8 trailing-blank trim (an `ICINT20G` default), the "EXECUTION CYCLES" trailer, and option-stream behavior at the first slash or newline.

Round A tooling is written after the owner answers the card; none is included in this record.

## 4. Cases 175 and 176 (D5 note)

Both are BCPLQSAM cases that need a JES device, and they are BLOCKED unless the operator passes `--allow-device` together with separate authorization ([tests README](../../../tests/README.md), safety paragraph).

| Case | Device | What the runner does | Risk |
| --- | --- | --- | --- |
| 175 | Punch (`PUN1`) | With the opt-in it enables one guarded `$S PUN1` (installed profile: `--resume-punch`), requires a verified paused `PUNCH1` and an exclusive Q4PUNCH queue, and never retries a failed start. | `$S PUN1` can also release other queued class-B punch work. Needs an idle punch queue on the bench. |
| 176 | Printer | Never starts `PUNCH1`; runs against the printer device. | Needs the printer device available on the bench. |

Command from the README: `tools/tests/run-project-regressions --run --suite bcplqsam --profile installed-r5-t1 --allow-device` (add `--resume-punch` only if the console operation is intended). Per D5, the owner chooses in round C whether to run them once or to excuse them with a recorded reason.

## 5. Qualification ledger (draft, per D7)

Dispositions are proposals for the closure proposal; none is accepted yet.

| # | Item | Origin | Proposed disposition |
| --- | --- | --- | --- |
| 1 | Native `F` / ABORT behavior; native module never run | CBR.8 1, 2 | Carried to next milestone (needs native execution). |
| 2 | G!3 / G!112 ownership not shown by the map | CBR.8 3 | Carried. |
| 3 | `$LOAD$` omitted (no overlays or load-and-go) | CBR.8 4 | Carried; permanent for the static compiler. |
| 4 | Map-level comparison of the two native paths | CBR.8 5 | Carried (byte comparison). |
| 5 | X46 outside the repository interpreter | CBR.8 6 | Closed: X46 merged in PR 61 and installed as `ICINT20G`. |
| 6 | D8 trim not installed; `TRIMINPUT` (G!20) unimplemented | CBR.8 7 | Trim closed by `ICINT20G`; `TRIMINPUT` permanent qualification. |
| 7 | Shim retirement from resident `CAMBCOMP` undecided | CBR.8 8 | CBR.9 D1; outcome depends on the section 2 decision. |
| 8 | MAPSTORE wide counts | CBR.8 9 | Permanent (D16). |
| 9 | Option A without CODE comparison | CBR.8 10 | Permanent unless round A shows otherwise. |
| 10 | P/CP code-site oracle | CBR.7 | Open; no CBR.9 work planned. |
| 11 | Literals at or above 2^31 | CBR.6 | Report-only; permanent unless the owner directs. |
| 12 | `PUTFW #XAAAAAAAA` | CBR.6 | Decide whether any CBR.9 case covers it. |
| 13 | Cases 175 and 176 | CBR.7 | CBR.9 D5. |
| 14 | `mr10-probes` RC 1, known fixed-stack-producer-consumer FAIL | baseline | Expected FAIL of the preserved MR10 environment (D6). |
| 15 | Job-private candidates only | CBR.8 12 | Closed if the reconstruction (round B) and any approved install replace them. |

## 6. Reconstruction comparison plan (D3, sketch)

Round B uses the existing `tools/reconstruction/` plan and run tooling and the canonical rebuild document, into approved candidate namespaces, and compares member inventories and key listings with the installed set. What exactly replaces the installed compiler image depends on the section 2 decision; the script is written after it.

## Revision notes

- None yet.
