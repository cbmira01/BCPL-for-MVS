# NCC.0 — Execution contract and plan

**Status** — OPEN for planning, 17 December 2026 EST. Execution contract pending review.
**Prepared by** — ChatGPT Codex (GPT-6), 2026-12-17; owner direction/approval recorded below

The owner opened [Native Cambridge Compiler](milestone-native-cambridge-compiler.md) and NCC.0 on 17 December. This record covers both openings. No NCC.1, CBRCOMP execution, JES, device, installation, allocation, release, tape, commit or push authority follows. No baseline campaign reruns without demonstrated cause and separate approval.

## Starting evidence

Agent checked GitHub main and clean main checkout at 99de10cca27d3b77d123ce47e1fbd65f8d757968, no open PR or competing workflow row. [CBR closed qualified](../cambridge-compiler-bootstrap-restoration/milestone-formal-qualified-closure-20261213.md) on 13 December. [RTR closed without qualification](../regression-test-registry/rtr4-acceptance-20261216.md) on 16 December. RTR.2 is satisfied. Five families, 16 suites, 320 owners, 329 ordered references. Preserve YAML authority and historical aliases.

Owner evidence in the [17 December baseline](../../operations/clean-room-rebuild-20261217.md) at 8fdde790 follows Step 6 repair 5b2ca044 and fixture correction 8fdde790. Morkies rebuilt in 11m 52s, RC 0, exact ten BOOT_OBJ members and BCPLDEMO, BCPLTIME, BCPLQSAM. Registry and coordinator passed. Production 219 PASS plus expected bootstrap 083 SKIP, promoted Cambridge 93 PASS, zero failures or blocks across 14 supported selections. All eight native-compiler-build cases passed. Preserve [jobs 8826 and 8827](../../operations/promoted-round-tests-20261214.md) judged by replay after a runner failure, [uninterrupted RTR.3](../regression-test-registry/rtr3-closure-20261216.md) and this clean-room result separately. Recorded DR.5 run 12 passed ten gates (1,035 host and 813 distribution/packaging tests).

Keep MR10 Kit Compiler, demoted Bootstrap toolchain, restored interpreter-hosted Cambridge Compiler (RSTCOMP under ICINT20G) and Native Cambridge Compiler distinct. Native application generation and native compiler construction are demonstrated. Native execution, successful compilation, self-compilation and convergence each need separate evidence.

## Construction and proposed readiness checks

[CBR.8 round C](../cambridge-compiler-bootstrap-restoration/cbr8-round-c-plan-20261211.md) jobs 3042/3043 and [construction driver](../../../tools/checks/run-cbr8-round-c) establish two temporary 19-section links. Text CODE through IFOX00 and direct SYSGO agree in map names and lengths. ENTRY BCPL, NCAL and resolved externals do not establish live global ownership. The temporary modules were deleted. Pin the precise compiler image and input transformations for each later build. Distinguish the reduced image used by the historical driver from installed RSTCOMP.

1. Trace ENTRY BCPL through generated startup into [BCPLMAIN](../../../bootstrap-toolchain/asm/bcplmain.asm), GINST then BLIMP, runtime bindings, IOINIT and registration to G!1 COMPILE in the [master](../../../richards-bcpltape/bcplib/bcpl/bcpl). Verify generated entry transfers, FINISH, STOP, unexpected return, cleanup and step RC separately. Check exports and actual stores after all imports. CBR.4 integrated candidates were job-private. Round C includes BOOT_OBJ members. Inventory alone cannot prove equivalence.
2. Resolve two startup hazards before execution. BCPLMAIN stores DEBUGINT at displacement 600 after imports, threatening FORMTREE. It clears R7 and lacks the G!45 packed PARMS setup. COMPILE reads PARMS for its banner even though it takes no formal argument. Compare [private integration](../../../tools/checks/run-cbr4-integration) against the exact link inputs, including BCPLIO and BCPLAPT. Require a reviewed isolated runtime selection and evidence plan before NCC.1. Keep the production baseline intact.
3. Budget G!0–699, 16,384 usable root words plus 64 clearance words. Published extent 16,448 minus default 3,000 gives APTOVEC upper bound 13,448 (13,449 words), above the 5,000 minimum. Check APMAXN 16,380, active APLIMIT, frames, guard and high-water margin on small and compiler inputs. Clearance is unavailable for work. First-phase Pnnn reserves space within the extent. Separate runtime stack sizing and generator P. Larger private capacities require evidence.
4. [BCPLIO](../../../bootstrap-toolchain/asm/bcplio.asm) owns stream state and raw EXEC PARM input. Verify directive removal, packed EBCDIC G!45, START convention, G!39 FINDPARM replay/newline/EOF, empty, plain, malformed and unsupported prefixes (expected 88 under the directive contract). Separate first-phase F from generator options. Test SYSIN source, LIBHDR and HEADERS(member) GET including missing member and resume, SYSPRINT diagnostics, optional OCODE, CODE listing and fallback, SYSGO binary FB80. Check READREC/WRITEREC boundaries independently of RDCH/WRCH. Preserve object bytes without text conversion. Verify historical option delimiters and DD geometry against generated JCL.
5. Trace SECTION and NEEDS through SYN, TRN and CG370. Retain the static omission of NEEDS "$LOAD$" only in prepared input. Check CODEGEN is bound, inventory dependencies, reject unresolved references and exclude overlays and load-and-go. Check float helper linkage and results separately from interpreted X46. Use known control-flow paths to predict per-site P/CP counts by hand, including zero-trip, branch and loop cases. Correlate offsets with listings and verify C, K, CK entry checks, frames and overflow independently.
6. Compare the two construction routes by section bytes, symbol definitions, entry and relocation targets at common origins. Preserve raw decks and explain record layout differences. Separately compare restored and native outputs on identical source, headers, options and runtime inputs. Record first differing record, offset and section. Compile, link and run a small application with independent expected output before treating native compilation as successful.

## Owner decisions

| ID | Standing direction and recommendation |
| --- | --- |
| D1 | Settled by opening. Keep the name, prefix and milestone directory. |
| D2 | Cambridge first is settled. Keep BSL.0 waiting unless separately opened. |
| D3 | Review all proposed subjects as directed. Recommend retaining all five carried rows and associated checks as acceptance work. Move startup dependencies ahead of execution. |
| D4 | Pending. Seed CBRCOMP produces stage 1 objects. Link CBRCOMP1 and repeat to produce stage 2 and CBRCOMP2. Require byte-identical same-path ordered FB80 objects, equal linked content, entry and relocation semantics, and execution of both generations. Allow no unexplained variance. Allow only separately approved, demonstrated non-executable binder metadata differences. Compare seed results separately at equivalent inputs and paths. |
| D5 | Owner direction settles routine MVS independence. Switch after verified convergence and MVS-only rebuild. Preserve repository bootstrap recovery. |
| D6 | Pending. Keep PM, $IOS$ and EDITMAIN as evidence only because the static build has no demonstrated need for them. Revisit on a documented dependency. |
| D7 | CBR.0 and round C already specify COMPBLIB alone for the compiler. Ordinary BLIB imported later could replace G!3. Retain BLIB for applications. Recommend shipping both roles with one maintained source and reproducible variant JCL, separately linked. Product packaging pending. |
| D8 | Pending. Retain run-cbr5-limits for name, dependency and size boundaries, run-cbr5-static for multi-section and negative linkage, run-cbr7-round-b for wrap and malformed frames. In NCC.3 promote distinct assertions or document exact replacement coverage and retirement. |
| D9 | Review authorized. [Registry](../../architecture/global-number-registry.md) already reserves FORMTREE:150 and assigns DEBUGINT:310. No alias at 150. Prove compiler ABORT:3 and COMPBLIB STANDARDABORT:112 before F, then G!3 equal to G!112 after F. Preserve MR10 MEMCPY:112 in its own environment. No allocation. |

Separate verifier repair 1b380f32 from runtime semantics. Review DEBUGINT signed output, stream and side effects. For controlled compiler and standard ABORT calls distinguish historical STOP(16) and STOP(100) from observed MVS results. Compare with interpreted error fixtures with and without F. Do not assume automatic ABEND dispatch or full postmortem support.

## Qualification disposition and march order

[CBR.9 D7 ledger](../cambridge-compiler-bootstrap-restoration/cbr9-formal-qualified-closure-20261213.md) remains authoritative. Proposed handling follows.

| Rows | Treatment |
| --- | --- |
| 1–3 | Establish binding and static assumptions in NCC.0. Demonstrate native F/ABORT, effective owners and static operation in NCC.1. Keep $LOAD$ omitted. |
| 4, 10 | Design comparisons now. Apply byte and independent P/CP checks in NCC.2. |
| 5–7 | Preserve X46 installation, completed trim work and shim retirement. Retain TRIMINPUT qualification. |
| 8–9 | Preserve wide MAPSTORE counts and option A without CODE comparison. Neither supplies byte equivalence. |
| 11–12 | Keep literals at or above 2^31 report-only and the PUTFW sentinel note. |
| 13–16 | Preserve final 175/176 evidence, expected MR10 probes RC 1, installed ICINT20G/RSTCOMP supersession and restored-generated production BLIB coverage. |

Keep NCC.0 through NCC.5 in order. Require runtime compatibility before the first CBRCOMP step, leaving broader DEBUGINT acceptance and consolidation in NCC.3. NCC.4 establishes convergence. NCC.5 integrates and verifies reconstruction subject to separate permissions. For permanent tests use one owning suite per identity, retain ordered references and aliases, validate registry and coordinator, and preserve existing profiles. Keep all six promoted suites as gates using accepted evidence until a rerun is justified and authorized. Record revision, input hashes, jobs, step RCs, assembler severity, maps, output, expected results and failures separately.

## Product boundary for review

Preserve richards-bcpltape as evidence. Identify one maintained copy of each compiler source and header with explicit provenance and generated changes. Keep shared Core Runtime assembly under one owner with distinct tested build selections. Review repository paths before moving anything. Map MVS roles for compiler source, GET headers, assembler, objects, load modules, procedures, examples and verification separately from application and temporary stage datasets. No names selected.

Require MVS-only install, application build, source modification, compiler rebuild and verification without host tools or the interpreter seed. Retain MR10 independently and Cambridge with BSL when available. Preserve the [single manifest and position-based tape rules](../../distribution/native-cambridge-compiler-distribution-decisions-20261108.md), version/VOLSER controls and [scoped release decision](../../distribution/release-without-native-compiler-decision-20261116.md). No production authority.

NCC.0 remains open pending the exact runtime and DD contract, source and dataset review, comparison rules, registry proposals, test matrix and owner acceptance.
