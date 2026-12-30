# Cambridge BCPL Programming System for MVS 3.8J

Candidate {{CANDIDATE}} / {{VOLSER}}, guide revision {{GUIDE_REVISION}}. This is a **release candidate (prerelease)**, not a final release, and the rights to the historical material in it are unresolved (see the last section).

Tape image `{{AWS_NAME}}`, SHA-256 `{{AWS_SHA}}`. Frozen program source: `{{SOURCE_COMMIT}}`.

## 1. What this is, and what has been shown

The tape carries two compilers and their libraries, in three install profiles:

| Profile | What it installs | PDSes / members |
| --- | --- | --- |
| `MR10` | The MR10 Kit Compiler (interpreter-hosted) with its demonstrations and regression suites | 11 / 94 |
| `NATIVE` | The native Cambridge compiler (`CBRCOMP`), the historical Cambridge sources and libraries, and the Standard Library with its sample | 20 / 139 |
| `COMBINED` | Both of the above | 29 / 218 |

Pick `MR10` to try BCPL under the interpreter, `NATIVE` to use the native compiler and the Standard Library, or `COMBINED` for both. You can install more than one profile; each lives in its own namespace.

What has been run, and by whom:

- On the project's own TK5 system, all three profiles were installed from this tape under the user `HERC02`, the 80 MR10 cases (language 11, BCPL 17 and regression 12, in each of MR10 and COMBINED) passed, and the installed native jobs `NCCRT`, `NCCAPP` and `NCCREB` and the Standard Library sample `SAMPJCL` passed.
- On a second, newly created TK5 container (same image, no project datasets), the tape was installed from this archive under the user `HERC03` with fresh site names, and the installed contents, the tailoring of the job members, the 80 MR10 cases and the native jobs were judged and passed. Project scripts, not a person reading this guide, carried out that second install; the gaps they had to fill are what this revision of the guide supplies.

**Not claimed:** a source rebuild of the compilers from this tape alone; record-byte identity of every dataset with its origin; an independent IPL; any TK5 other than the project's own Docker image; any run by someone outside the project.

## 2. What you need

- An MVS 3.8J system (TK5 under Hercules was used) with the tape unit at address `480`, as the supplied JCL assumes.
- A user who may allocate datasets. The stock TK5 users `HERC01` to `HERC04` all could. The examples below use `<HLQ>` for the user's high-level qualifier.
- **Space:** about 5,700 tracks on `TSO002` for all three profiles together (the release run counted 5,656); less for one profile. If your volume is not `TSO002`, change `DV` in the install member (section 7).
- A way to submit jobs and read their output. On a TK5 the card reader accepts a job on a TCP socket (the project used port 3505) and the printer writes `prt/prt00e.txt`; from TSO you can also `EDIT` and `SUBMIT`. Every JCL file here has **no JOB card**: put your own authorized one in front. Example: `//MYJOB JOB (ACCT),'BCPL',CLASS=A,MSGCLASS=A,USER=<HLQ>,PASSWORD=<password>`.
- Empty target namespaces: nothing is overwritten and a failed install must not be retried on the same names (section 9).

## 3. Check the files

`SHA256SUMS` lists every file in this archive. Check it, and check that `{{AWS_NAME}}` has the SHA-256 given above. Nothing below works on a damaged tape image.

## 4. Mount the tape

Give Hercules the command (your path to the image):

```
devinit 480 /path/to/{{AWS_NAME}} ro
```

`ro` mounts the image read-only; if your Hercules build rejects it, mount without it and check the SHA-256 again afterwards. **The drive unloads the tape at the end of every job that reads it.** Before each job that reads the tape (sections 5, 6 and 7) check with `devlist` that unit `480` still shows the file, and repeat the `devinit` if it shows `*`.

## 5. Read the boot tape file

Submit `BOOT.jcl` behind your JOB card. It reads `BT0001` from the tape. All steps must end with condition code 0000.

## 6. Restore the installer, once for each profile

Install each profile under its own site name. A site name is up to eight letters and digits; the project's examples use `R0007MR`, `R0007NT` and `R0007CB`, and a second install used `R8MR`, `R8NT` and `R8CB`. The restore job writes `<HLQ>.BCPL.<SITE>.DIST.INST`, and the installer you run in the next step reads exactly that dataset, so **repeat this step for every profile, with that profile's site name**.

Submit `BT2.jcl` behind your JOB card after changing one thing: the output dataset name `HERC02.BCPL.R0007MR.DIST.INST` becomes `<HLQ>.BCPL.<SITE>.DIST.INST`. The units (`480`, `SYSDA`) and the volume (`TSO002`) fit a stock TK5. One step, which must end with condition code 0000.

## 7. Install a profile

The installer for each profile is a member of that `DIST.INST`: `MR10`, `NATIVE` or `COMBINED`. Get it out of the PDS: print it (for example with IEBGENER to SYSOUT) and copy the text, or `SUBMIT` it from TSO. It has no JOB card; put yours in front.

If you install under `HERC02` with the site names above, **nothing else needs changing**. Otherwise make these changes, and only these:

1. On the card `//GO EXEC <PROC>` (`M10PROC` for MR10, `NATPROC` for NATIVE, `ALLPROC` for COMBINED) add the overrides: `//GO EXEC <PROC>,HLQ=<HLQ>,SITE=<SITE>`. Also review `TU` (tape unit `480`), `DU` (unit `SYSDA`) and `DV` (volume `TSO002`) in the same way if yours differ.
2. After `//GO`, the member contains a series of TSO `EDIT` steps named `T0001`, `T0002`, and so on, that rewrite the installed job members. Their input holds the names `HERC02.BCPL.R0007xx.`, `/HERC02/` and `/R0007xx/` (`xx` is `MR`, `NT` or `CB`). Change each of them to your own names, in **every** `T` step: 4 steps in MR10, 10 in NATIVE and 14 in COMBINED. Do not change anything above `//GO`.

Check afterwards that every step ended with condition code 0000: 14 steps for MR10, 29 for NATIVE, 42 for COMBINED. A refused `CHANGE` still ends with code 0, so also read section 8.

## 8. Check the install

For each profile, with `<P>` standing for `<HLQ>.BCPL.<SITE>`:

1. **Datasets and members.** The PDSes under `<P>` must number 11 (MR10), 20 (NATIVE) or 29 (COMBINED), cataloged on your volume, with the member counts in section 1 (`TSO LISTDS '<dsn>' MEMBERS` shows them). `VERIFICATION.json` and the manifest list every dataset.
2. **Tailoring.** Print any job member under `<P>.CAMBRIDG.JCL`, `<P>.BOOT.JCL` or `<P>.MR10KIT.JCL`: it must contain your `<HLQ>` and `<SITE>`, and none of `@HLQ@`, `@SITE@`, `HERC02` (unless that is your user) or `R0007`.
3. **Run the installed jobs.** Put your JOB card in front and submit each member as it is. All steps must end with 0000, except where noted.

| Profile | Job member | What a pass looks like |
| --- | --- | --- |
| MR10, COMBINED | `<P>.MR10KIT.JCL(MRLANGDM)` | 11 `DEMO:` lines, every interpreted run ends `CODE = 0` |
| MR10, COMBINED | `<P>.MR10KIT.JCL(MRBCDEMO)` | 17 `DEMO:` lines, every run ends `CODE = 0` |
| MR10, COMBINED | `<P>.MR10KIT.JCL(MRREGRES)` | 12 `TEST:` blocks; in each, the `RP:` result lines equal the `EXP:` lines, and `CODE = 0` |
| NATIVE, COMBINED | `<P>.CAMBRIDG.JCL(NCCRT)` | 18 steps; only the `LIBCHK` step ends 0004 (its one unresolved reference is expected) |
| NATIVE, COMBINED | `<P>.CAMBRIDG.JCL(NCCAPP)` | 37 steps, all 0000 |
| NATIVE | `<P>.CAMBRIDG.JCL(NCCREB)` | 41 steps, all 0000 |
| NATIVE, COMBINED | `<P>.BSL.SAMPLE(SAMPJCL)` | all steps 0000; the Standard Library sample prints its `EX1EXP` block exactly once |

In the project's runs these jobs wrote only job-private temporary datasets and datasets inside their own namespace.

## 9. If something goes wrong

- Do not overwrite existing datasets, and do not retry an install on names that already hold part of one. A failed restore or install can leave some PDSes cataloged. Use a **fresh site name** for the next attempt, then delete the leftovers when you have kept what you need as evidence.
- A job that waits for the tape needs the `devinit` of section 4 again.
- Keep every job's output. If a step fails on a stock TK5 that otherwise matches section 2, the fault is in this candidate, and the project would like to hear it.

## 10. Licence and status

Original work is MIT licensed unless marked otherwise. Historical material is not relicensed; rights remain unresolved. Keep the complete LICENSE, THIRD-PARTY-NOTICES, original archival notes and INDEX with the tape. Hercules, TK5 and MVS are not distributed. This is a release candidate: it carries no warranty and no claim of final release.

### Origin of the parts

`THIRD-PARTY-NOTICES.md` in this archive states the rule: the tape material and everything derived from it is historical evidence under its authors' rights, and the MIT licence covers only the project's own work. It was written before the native compiler and the Standard Library, so it does not list them. This list does. "(documented)" means the project's notices or audit record it. "(owner's statement)" means the project owner stated it on 30 December 2026. "(project's reading)" means the project's own classification, which nobody outside the project has confirmed.

- **Historical, byte-identical copies of files from Martin Richards' transport tape (documented):** `MR10KIT.SOURCE` members `SYNI`, `TRNI`, `CGI`, `BLIBI`; in `CAMBRIDG.SOURCE`, the members `SYN`, `TRN`, `MAKELIB`, `MAKEOBJ`.
- **Other historical Cambridge sources (documented):** the rest of `CAMBRIDG.SOURCE`, and `BOOT.SOURCE(BLIB)`, the historical Base Library.
- **The Cambridge compiler, which belongs to its rights holders (owner's statement):** the native compiler `CBRCOMP` in `CAMBRIDG.LOAD`, built by the project from the historical Cambridge sources, together with those sources.
- **Derived from historical material (project's reading, except where marked):** the `ICINT19` interpreter source, object and load module in `MR10KIT` (a reconstruction closely based on the historical `icint`, documented); the demoted compiler sections and other members of `CAMBRIDG.LIBRARY`; `CAMBRIDG.OBJ`; `BOOT.OBJ(BLIB)`.
- **The project owner's own work, MIT (owner's statement):** the BCPL Standard Library (`BSL.*`) with its sample, the System Extensions (`EXT.*` and their jobs), the Coroutine Support Library, and the assembler and JCL code (the `NCC*` assembler and jobs, the `BOOT` assembler and jobs, the installer). Written by the owner with the assistance of Claude (Anthropic) and ChatGPT (OpenAI).
- **Not individually confirmed (project's reading):** the MR10 library, demonstrations and tests are the project's own, except the Richards factorial demonstration `RFACT`, which is historical; the documents, including this guide, are the project's own.

Whether the derived items are derivative works, and whether any of this may be redistributed, is not settled; see above. No permission has been sought from the rights holders. This is not legal advice.

The seven short documents inside the tape (`DIST.DOCS`, tape file `BT0003`) are the tape's own notes and are older than this guide; where they differ, follow this guide.
