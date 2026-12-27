# Release milestone — opening proposal

**Prepared by** — Claude Code (Claude Sonnet 5.5), 2026-12-27; owner direction: "Open a release milestone. Let's just do a clean rebuild first", 27 December 2026

**Status** — SUPERSEDED in its approach by the [opening record](release-opening-20261227.md) (owner chose the existing instance). Original text follows. The milestone and march REL.0 are not open until the owner confirms the rules below. Nothing here has run on MVS or Docker. Source read at `main` 1a73dcc.

## Purpose

Prepare the next public release of the three accepted environments (MR10 kit compiler, native Cambridge compiler with its library, and the BCPL Standard Library) and prove it first with a build from nothing. Release payload, tape layout, versioning, rights and publication are later marches; this proposal covers the milestone frame and the first march only.

## What "clean rebuild" means here (findings)

| Finding | Evidence at `main` |
| --- | --- |
| A rebuild from source already exists and has passed on the working bench system (BSL.4 gate, main 8e318f36). | `tools/reconstruction/rebuild-from-source`; [rebuild guide](../../../docs/Rebuild-BCPL-for-MVS-from-source.md) |
| That rebuild deletes and recreates managed datasets on the same long-lived TK5, so it starts from a system that has had every earlier job run on it. No build from an untouched TK5 is on record. | Guide section 1; owner's own memory of the bench |
| User DASD is a bind mount (`mvs-state/dasd.usr`). The TK5 system disks (`/tk5/dasd`) live in the container layer of `mvs38j`. A new container from the unchanged image therefore starts with untouched system disks. | `docker/compose.yaml`, `docker/README.md` |
| The image build downloads the TK5 archive from a URL with no content digest. | `docker/README.md` |
| `compose.yaml` fixes `container_name: mvs38j` and ports 3270, 3505, 8038, and all tools read those values (`config/dspal.yaml`, `submit-jcl`, `mvs-console`, `tape-map`). | grep of `tools/` and `config/` |
| The rebuild clears `workarea/` and the working checkout's `mvs-state/dasd.usr` is the working system's data. | Guide section 1 |

## Proposed march REL.0 — Clean rebuild on an untouched TK5

Goal: the documented rebuild, from a fresh clone of GitHub `main`, on a freshly created TK5 container, ends with `REBUILD COMMANDS COMPLETED`, and the registry suites and production regression pass. Scope excludes any change to the working system.

### Proposed approach (recommended)

1. A second checkout, `~/Source/Repos/BCPL-for-MVS-clean`, cloned from GitHub. This also proves the Git contents are sufficient. It has its own `mvs-state/` and `workarea/`, so nothing of the working checkout is touched.
2. The working container is shut down in order (`tools/mvs/shutdown-tk5`), never removed, and renamed (`docker rename mvs38j mvs38j-keep`). Its disks stay in its container layer. As a free safety net, a `docker commit` snapshot image can be taken while it is stopped (owner option).
3. The clean checkout starts a new container from the existing, unmodified image `mvs38j-tk5:local`, under a different Compose project name (`COMPOSE_PROJECT_NAME`), so Compose cannot recreate or remove the kept container. Same container name and ports as normal, so no tool changes.
4. Rebuild in the clean checkout (`tools/reconstruction/rebuild-from-source`, interactive or `--unattended --batch-populate` on the owner's Y), then the regression gate, with timings and the Git revision recorded.
5. Afterward the owner chooses: keep the clean system as the new working system, or stop it, rename the kept container back to `mvs38j` and carry on. Nothing is deleted by this march.

Optional, separate Y: rebuild the image with `--no-cache` to exercise the unpinned TK5 download and record the archive digest. It could change the TK5 bytes, so it is not part of the recommended path.

### Proposed rules

| ID | Rule |
| --- | --- |
| R1 | Nothing is removed. The working container is stopped and renamed, never `rm`'d; its snapshot is optional. |
| R2 | The build runs only from a fresh clone of `main`; the working checkout is read-only for this march. |
| R3 | No installation of the working system, no promotion, no tape, no publication; each needs its own owner approval. |
| R4 | The bench script is one script per round, with no shell fail-fast, rehearsed offline against a stubbed `docker` with real argument parsing before it is handed over. It stops safely on wrong branch, dirty tree, unpushed commits, an existing target directory, a container name already in use, or a Compose project that would touch `mvs38j-keep`. |
| R5 | Evidence is kept as the build proceeds: revision, image ID, TK5 identity, job numbers, return codes, timings. `workarea/` evidence worth keeping goes under `packaging/evidence/` before any later cleanup. |
| R6 | A failure stops the march. The rebuild cannot resume; a fix goes through a PR and the rebuild restarts from step 0 in the same clean container only if the owner agrees, otherwise in a new one. A rerun is not counted as an uninterrupted pass. |
| R7 | The owner gives the Y for each bench stage: container swap, rebuild (it deletes managed data in the clean system), regression. |

### Acceptance (proposed)

- Rebuild ends `REBUILD COMMANDS COMPLETED`, ten-member `BOOT_OBJ`, `CAMB_LOAD` with `ICINT20G` and `CBRCOMP`, the eight `CAMB_OBJ` members, the five `CAMB_JCL` procedures, `EXT_OBJ` with three members.
- Suites 011 to 025 and the production list pass in the clean system with the device cases, with the expected 083 skip only.
- Differences from the working system (if any) are listed: dataset inventory via `tools/mvs/audit-datasets.py`.
- The rebuild guide is corrected wherever the clean run shows it wrong.

## Later marches (not proposed for opening)

Release payload and manifest (`native_compiler` with `cambridge_source`; BSL on tape per the [BSL distribution proposal](../bcpl-standard-library/bsl4-distribution-proposal-20261226.md)), site-independent JCL and the `HERC02` names, the recipient script gap, the NCC loose ends, rights and publication. Cal's tape rule applies: the release tapes carry only the MR10 kit compiler and the native Cambridge compiler with its library, never the bootstrap compiler.

## Owner decisions needed

1. Open the Release milestone and REL.0 with rules R1 to R7.
2. Approach: second checkout and second container (recommended), or another way to get untouched system disks.
3. Whether to take a `docker commit` snapshot of the stopped working container.

## Revision notes

- 2026-12-27 — Claude Code (Claude Sonnet 5.5): proposal written.
- 2026-12-27 — Claude Code (Claude Sonnet 5.5): marked superseded; the owner chose a rebuild on the existing MVS instance.
