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

## 3. Owner decision and round A design

On 12 December 2026 the owner answered the hosting question in words: the resident bootstrap path moves to `ICINT20G`; `ICINT19` stays for the MR10 kit compiler only ("icint20g supports the bootstrap compiler, icint19 supports the kit compiler"). This was recorded on the decision card as the agent's note of the owner's words, not as a tap.

**Image for round A.** A shim-free compiler image is already installed: `CAMB_INTCODE(CBR6COMP)` (CBR.6 additive install; shim-free, CG370 sign-mask fix, helper-based READFLOAT, the G!311 wrapper). It runs under `CAMB_LOAD(ICINT20G)`. Building a new `CAMBNOSH` from the incumbent `BOOT_INTCODE` units was considered and dropped: the CBR.2 to CBR.8 candidates are built from per-run private baselines (including the interpreter slot wrappers for G!21, 23, 24 and 25), not from the installed units, so a `CAMBNOSH` would be a new unproven build rather than the image the evidence covers. Which image finally becomes the resident compiler (installed `CBR6COMP`, or a rebuild under the CBR.7/CBR.8 profile) is decided after round A and round B, with the owner.

**Opt-in host mode in `tools/bootstrap/compile-mvs`** (this change). `--host icint20g` (or `CAMBRIDGE_HOST=icint20g`) selects `ICINT20G` from `CAMB_LOAD`, the image from `CAMB_INTCODE`, and passes the options as EXEC PARM instead of the `CAMBPARM`/`OPTIONS` DDs. The default `icint19` deck is byte-identical to the previous one (checked offline). The name `CAMBCOMP` under the new host maps to `CBR6COMP` (override `CAMBRIDGE_ICINT20_IMAGE`), so existing drivers that name `CAMBCOMP` explicitly follow the host choice. The PARM text is derived from the option records by collapsing the trailing padding slashes to one (`/N////...` becomes `/N/`); this equivalence is an assumption that round A tests.

**Round A (bench)**, `tools/checks/run-cbr9-round-a`, read-only on datasets (no install, no write):
- A0 preflight: `ICINT20G` and `CBR6COMP` present.
- A1 compile eight fixtures through both hosts and diff the CODE. Expected differences are classified by review: CG370 changes since the incumbent was built (CBR.6 sign-mask fix, float handling), and nothing else.
- A2 the `bootstrap` suite with `CAMBRIDGE_HOST=icint20g` (native, `--profile production`).

Passing A2 would show the resident bootstrap suite works on `ICINT20G` with the shim-free image. It would not by itself approve replacing `CAMBCOMP`; that is D1 step 2.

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
