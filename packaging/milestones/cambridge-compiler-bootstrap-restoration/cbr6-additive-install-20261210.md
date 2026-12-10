# CBR.6 — Additive install of the evidenced candidate

**Project** — BCPL for MVS 3.8 Reconstruction

**March** — CBR.6 — Floating-Point Restoration ([closure](cbr6-formal-qualified-closure-20261210.md))

**Status** — INSTALLED and verified at its stated scope (job 2509, 10 December 2026). Evidence below is owner-reported; the plan and safeguards that precede it are unchanged.

**Prepared by** — Claude Code (Claude Sonnet 5.5), 10 December 2026; owner direction: "Let's go with your recommended" (10 December 2026 EST), choosing additive install and leaving incumbents untouched

## Scope

Promotion of the CG370 candidate and the helper compiler is **additive only**. Two new members are written; nothing existing is overwritten.

| New member | Content |
| --- | --- |
| `CAMB_LOAD(ICINT20F)` | ICINT20 candidate with the CBR.3 record services and the X46 helper, assembled and linked from the exact source of job 2494 |
| `CAMB_INTCODE(CBR6COMP)` | Compiler INTCODE image of job 2494 (SHA-256 `6a89a2bc…ef71784fb`): CG370 fix, helper-based READFLOAT, G!311 wrapper |

`CAMB_INTCODE` (`BCPL.CAMBRIDG.INTCODE`) is the dataset proposed in the [CBR.0 isolation architecture](cbr0-candidate-isolation-architecture-20261129.md) and is now in `config/dspal.yaml`; `dspal initbcpl` allocates it if missing and refuses incompatible existing datasets.

Preserved and not written: `BOOT_INTCODE(CAMBCOMP)`, ICINT19 and `MR10_LOAD`, the MR10 libraries, `BOOT_OBJ`, `CAMB_OBJ`. ICINT19-hosted compilation keeps the READFLOAT stub. `compile-mvs` still selects ICINT19 and the incumbent image; selecting `ICINT20F` and `CBR6COMP` for general use is future work and is not done here.

## Safeguards in `tools/checks/install-cbr6-candidate`

- Refuses unless `compiler.intcode` hashes to the INTIN evidenced by job 2494 and the saved `icint20.asm` equals the interpreter regenerated from the checkout.
- Refuses if either target member already exists or a dataset is unallocated.
- Without `--install` it only checks and prepares the job.
- One job: assemble, link to the new member, copy the image, then a smoke compile of `1.5` and `0.1` from the installed members (needs X46 and G!311).
- After the job: reads the image back and compares with the evidenced INTIN; checks the incumbent listings (`BOOT_INTCODE`, `MR10_LOAD`, `CAMB_OBJ`) are unchanged.

## Recovery

Both members are new and can be removed with `dspal rm CAMB_INTCODE CBR6COMP` and a member delete in `CAMB_LOAD`; no incumbent changes, so there is no rollback exposure.

## Owner-reported install evidence

| Item | Result |
| --- | --- |
| `dspal initbcpl` (jobs 2495, 2496) | Created `HERC02.BCPL.CAMBRIDG.INTCODE`; all 29 existing managed datasets reported existing and compatible. |
| First `install-cbr6-candidate` run | Refused at the hash check; nothing written (see revision notes). |
| Dry run at `main` `e401409b` | PREFLIGHT PASS: datasets allocated, target members absent. Built candidate SHA-256 `443290ce…a7a463`; with the G!311 wrapper `6a89a2bc…ef71784fb`, equal to the INTIN of job 2494. |
| Job 2509 (`CBR6INST`) | ASM, LKED, CPY and V1 all RC 0000; assembler statements flagged 0, severity 0. V1 compiled the smoke source (`1.5`, `0.1`) from the installed members. |
| Read-back | `CAMB_INTCODE(CBR6COMP)` identical to the evidenced INTIN. |
| Listings | `CAMB_INTCODE` holds `CBR6COMP`; `CAMB_LOAD` holds `ICINT20F`. `BOOT_INTCODE`, `MR10_LOAD` and `CAMB_OBJ` listings unchanged. |

## What this establishes and what it does not

- The two new members exist, match the evidenced artifacts and run the helper-based READFLOAT under ICINT20 from the installed libraries.
- Incumbent member listings are unchanged. The check compares member names only, not member contents.
- Not done: no tool or JCL selects `ICINT20F` and `CBR6COMP` for general compilation; `compile-mvs` still uses ICINT19 and `CAMBCOMP`. The resident `CAMBCOMP` still has the READFLOAT stub. Any wider adoption, regression panel or overwrite of an incumbent is a separate owner decision.

## Revision notes

- 2026-12-10 — Claude Code (Claude Sonnet 5.5): first run refused safely (nothing installed): the run directory holds the candidate as built, without the G!311 wrapper that job 2494 appended. The tool now applies the same wrapper step before checking the hash. `CAMB_INTCODE` was allocated empty by `dspal initbcpl`.
