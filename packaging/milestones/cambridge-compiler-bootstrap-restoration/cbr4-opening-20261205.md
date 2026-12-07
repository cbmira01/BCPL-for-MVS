# CBR.4 — Native Runtime and Compiler Library Integration

**Project:** BCPL for MVS 3.8 Reconstruction

**Status:** Opened by owner approval on 5 December 2026 EST. See the [qualified closure](cbr4-formal-qualified-closure-20261207.md).

**Verified GitHub main:** `7249576574d6eda029e17bbb5e851c9db837d27c`, which records [CBR.3 formal closure](cbr3-formal-closure-20261205.md).

The [milestone](milestone-cambridge-compiler-bootstrap-restoration.md#cbr4--native-runtime-and-compiler-library-integration), [Global Number Registry](../../architecture/global-number-registry.md), and the approved CBR.0 architecture govern this march. Keep builds job-private and identify every link input. Read the preserved ICINT19, MR10 libraries and resident BOOT_INTCODE(CAMBCOMP) only as needed. Retain textual CODE through IFOX and IEWL. CBR.5 owns direct binary SYSGO verification. Owner review precedes major design changes. Git staging, commits and pushes each require owner approval.

## DEBUGINT and FORMTREE

| Layer | Finding at the opening baseline |
| --- | --- |
| Historical and generated source | The historical [compiler master](../../../richards-bcpltape/bcplib/bcpl/bcpl) calls FORMTREE at G!150. [SYNHDR](../../../richards-bcpltape/bcplib/bcpl/synhdr) declares it and [SYN](../../../richards-bcpltape/bcplib/bcpl/syn) defines it. Regenerating the demoted sources retained the declaration and call in the master and the definition in SYN. The bootstrap takes SYNHDR separately through BOOT_SOURCE. Native full-compiler linkage is a later march. |
| Current Core Runtime | [BCPLMAIN](../../../bootstrap-toolchain/asm/bcplmain.asm) initializes globals, imports the application trailer in GINST, imports the selected BLIB trailer in BLIMP, then stores DEBUGINT at byte offset 600 and marks owner-ledger index 150 as Core Runtime. A startup G!150 export is overwritten. The registry approves DEBUGINT at G!310, byte offset 1240. The source scan found no direct competing native binding there. |
| Generated application and link inputs | Native CG370 uses byte offsets for global references. The application trailer carries offset/address pairs for exports, so declaring DEBUGINT in a caller does not export it. The existing [R.0 observer](../../../bootstrap-toolchain/probes/r0-g150-startup-probe/README.md) adapts CG370 output with an offset-600 marker and links it with installed Core Runtime and BLIB. Its expected result is the incumbent overwrite. [DR.5's BLIB census](../../../tools/checks/run-dr5-blib-trailer.py) expects 21 BLIB exports with neither G!150 nor G!310. The new candidate needs fresh compiler output, IFOX listings, an explicit IEWL map and a runtime witness. |
| Migration inventory | 56 tracked bootstrap regression BCPL sources declare DEBUGINT at 150. Review related probe sources, generated or embedded assembler, test expectations and selecting JCL together. Recompile affected callers for their matching runtime. Historical R.0 and DR.5 fixtures retain their original meaning and linkage. The MR10 SYN INTCODE also uses G!150 in its separate execution environment. |

Proposed first change for review. Move the private BCPLMAIN startup binding and owner-ledger index to G!310, preserving DEBUGINT's calling convention and output. Supply no G!150 alias. Compile a real BCPL probe whose own FORMTREE export occupies G!150 and whose DEBUGINT calls use G!310. Test it alongside an ordinary BLIB-linked probe with no G!150 export. Keep the installed regression profile paired with its existing callers while the private profile is tested. Decide how to migrate maintained callers and profiles together before changing defaults. The [DR.5 signed diagnostic evidence](../documentation-refactoring/dr5-debugint-native-baseline-20261127.md) supplies independent expected values.

## BLIB and COMPBLIB

The [approved architecture](cbr0-compblib-architecture-20261128.md) follows historical MAKEOBJ and MAKELIB. Ordinary BLIB uses the normal LIBHDR declaration ABORT:3. COMPBLIB uses the same body and a private LIBHDR concatenation that redeclares ABORT at 112. The compiler master exports its own G!3 ABORT and refers to G!112 as STANDARDABORT. First-phase F assigns that standard handler to G!3.

The current [ordinary BLIB build](../../../bootstrap-toolchain/jcl/blibbld.jcl) derives BLIB from historical source using make-demoted.py, compiles it with the resident Cambridge bootstrap using P2000/N, validates the compiler report, normalizes textual CODE to the BLIB CSECT, and assembles with IFOX. Its install step targets BOOT_OBJ(BLIB). The [private BLIB build check](../../../tools/checks/run-dr5-blib-build-verification.py) demonstrates redirecting the build output to a temporary FB80 object. Historical COMPBLIB JCL documents the variant, while the current native consumer [explicitly includes BLIB](../../../tools/checks/prepare-runtime-pds-regression.py) and BCPLMAIN imports a relocated trailer through EXTRN BLIB.

Proposed link experiment after the slot move. Build both variants from the same derived source with the declaration override supplied only in the compiler-library job. Use distinct temporary object inputs, each providing the existing BLIB trailer symbol, and explicitly include one using IEWL with NCAL. Verify selection and original BLIB exports with IEWL and an independent trailer census. A COMPBLIB trailer should differ by moving G!3 to G!112. This proposal keeps one Core Runtime and its current application-then-library import order. The external symbol contract, the historical header concatenation under the current compiler, actual compiler-global initialization and ABEND dispatch require review and target evidence.

## Sequence and MVS acceptance

| Work in order | MVS acceptance |
| --- | --- |
| DEBUGINT relocation | Compile real BCPL through textual CODE. Inspect CG370 offsets, IFOX listing and IEWL MAP/XREF. Prove the application's G!150 is callable, G!150 stays unset when unexported, and G!310 produces the exact accepted signed values, including both signed extremes. Check actual owner tags and keep BCEX/BCRG collision behavior. |
| BLIB selection, STANDARDABORT and global initialization | Link ordinary BLIB and COMPBLIB separately with the same Core Runtime. Check the complete export/owner census, explicit G!3 and G!112 calls, ordinary BLIB formatting, and rejection of missing or dual library input. Establish early initialization, runtime fault and MVS ABEND dispatch, argument and fallback behavior before changing it. Use a small BCPL probe for handler reassignment. Verify actual first-phase F with the restored interpreter-hosted compiler by CBR.8. |
| EXEC PARM, FINDPARM and root stack | Apply the [EXEC PARM](cbr0-exec-parm-architecture-20261128.md) and [native stack](cbr0-native-stack-architecture-20261128.md) decisions together. Verify unconsumed EBCDIC PARMS at G!45 and START, FINDPARM at G!39 with replay and EOF, and malformed/unsupported directives. Verify the default 64 KiB root stack and larger nS requests under real REGION limits. Check extent, markers, APTOVEC, boundary failures and cleanup. Exercise root/worker switching with distinct limits. Keep compiler Pnnn separate from nS. |
| DATE and input/output services | Apply the [historical services](cbr0-historical-runtime-services-20261128.md) and [member input](cbr0-member-input-architecture-20261128.md) decisions. Verify DATE bytes independently of BCPLTIME, member OPEN and interleaved same-PDS input, missing member, parent restoration and nested GET at the applicable compiler boundary. Check Boolean WRAPOUTPUT and previous state, preserve legitimate record-boundary coverage from 109, and verify per-stream UNRDCH and SKIPREC at newline, EOF and record boundaries. |
| Native record I/O and integration | Apply the [record-I/O architecture](cbr0-record-io-architecture-20261128.md). Start with FB80 READREC/WRITEREC, exact byte counts, guards, EOF and mixed record/character output on one stream. Use independently assembled data and a separate byte verifier. Bring forward V/VB and segmentation only within the agreed native scope and with independent target evidence. Rerun focused textual CODE, coroutine and BCEX/BCRG checks. |

### DEBUGINT relocation candidate

The owner approved proceeding with the job-private relocation. [The runner](../../../tools/checks/run-cbr4-debugint) compiles two [BCPL probes](../../../cambridge-compiler/tests/cbr4) using resident CAMBCOMP and checks the recovered global operands and trailer. It derives the candidate from maintained BCPLMAIN source for each job. The inline witness checks the G!150 value and owner tag after registration, along with the relocated DEBUGINT address and Core Runtime owner tag at G!310. The FORMTREE case compares G!150 against the address read immediately after application import, then calls FORMTREE from BCPL. The vacant case checks the startup sentinel in assembly before START. Each link explicitly selects the temporary BCPLMAIN and the read-only installed service objects with IEWL NCAL. The maintained BCPLMAIN source remains the incumbent build input.

Run `tools/checks/run-cbr4-debugint` on Morkies with TK5 running. The runner submits the compile and native jobs, waits for JES completion, saves the reports in ignored workarea, and prints each job number, PASS/FAIL and relevant diagnostics. The opening inventory regenerated demoted source and passed the existing host-only R.0 owner-probe, DR.5 DEBUGINT and DR.5 BLIB build and trailer checks. See the MVS results below.

The first Morkies run reached ICINT19 CODE=0 for jobs 2368 (CB4FORM) and 2369 (CB4VAC). The host runner stopped while saving textual CODE because the shared receipt had decoded printer bytes as UTF-8. The runner now reads the saved printer report as Latin-1, matching compile-mvs. Neither native job was submitted on that run.

At `210d0ca5`, the owner reported four PASS results from `workarea/cbr4-debugint-r8be9n4m`. JOB 2370 compiled G!1 and G!150 exports and JOB 2371 passed IFOX, IEWL and GO, reporting FORMTREE 73, application ownership at G!150, and Core Runtime ownership at G!310. DEBUGINT printed 0, 42, 2147483647, −1, −42 and −2147483648. JOB 2372 compiled a G!1-only application and JOB 2373 passed IFOX, IEWL and GO, with G!150 unset and G!310 printing 31. These results verify the job-private relocation. Migration of the installed runtime and its existing DEBUGINT callers is a separate change.

### BLIB and COMPBLIB candidate link experiment

[The runner](../../../tools/checks/run-cbr4-compblib) derives a single BLIB source and compiles it twice through resident CAMBCOMP. The COMPBLIB job appends the historical ABORT:112 declaration to its private LIBHDR concatenation. Each native job assembles one chosen library and links it directly from a temporary FB80 object with IEWL NCAL. Both jobs use the same private BCPLMAIN source. The runner checks complete generated export lists, IFOX and IEWL evidence, runtime ownership at G!3, G!112 and G!76, and exact formatting.

The ordinary probe calls historical ABORT through G!3. The COMPBLIB probe calls its own G!3 handler, then assigns STANDARDABORT at G!112 to G!3 and calls it, as the compiler does for first-phase F. Both expect historical ABORT's user-code diagnostic and STOP(100). The probes replace MAPSTORE with a no-op for this explicit call so postmortem coverage remains a separate check. Actual compiler F and automatic ABEND dispatch require their own verification.

At `a2454ea9`, the owner reported six PASS results from `workarea/cbr4-compblib-pjvf8ugo`.

| MVS jobs | Verified result |
| --- | --- |
| 2374–2376 | BLIB exported all 21 expected globals. The ordinary app exported only G!1. Native startup bound BLIB ABORT at G!3, left G!112 unset, and used BLIB formatting. Explicit ABORT printed user code 37 and terminated with GO RC=100. |
| 2377–2379 | The appended LIBHDR declaration moved the single ABORT export from G!3 to G!112. The compiler-like app exported G!1 and G!3. Startup preserved its G!3, bound G!112 from COMPBLIB and used the same formatting. The app handler printed 16, then reassignment to STANDARDABORT produced the user-code-37 diagnostic and GO RC=100. |

The [link-only checks](../../../tools/checks/run-cbr4-compblib) reuse the three recovered CODE artifacts from that run. They present zero library inputs and then both library inputs to IEWL with NCAL. Both jobs require clean IFOX assembly and end at link edit.

At `231fbcb9`, the owner reported both jobs from `workarea/cbr4-compblib-e_mjkhbn`. JOB 2380 reported the unresolved BLIB reference through two consecutive IEW0461 lines. The first runner required the symbol and explanation on one line and marked the receipt FAIL. JOB 2381 assembled both variants, and IEWL completed with RC=0. The first runner expected a duplicate-definition rejection and marked the receipt FAIL. No program ran in either job.

The corrected checks require the split BLIB diagnostic and a nonzero IEWL RC for the missing input, and report RC=0 as the observed outcome for the dual-input link. The runnable deck generator enforces exactly one library input before submission. The link-only runner exercises both rejected runnable inputs locally, then submits the separate IEWL experiments. The dual-input result establishes linker acceptance only. It does not establish which library definition is usable at runtime.

### ABEND dispatch design for owner review

[DOCMEMO Appendix A.6](../../../richards-bcpltape/km10/docmemo) specifies `ABORT(CODE, ADDR, OLDSTACK, DATA)` at G!3. Historical STAE/SPIE supplied the packed completion code and, where applicable, the failing instruction address. OLDSTACK identifies the old stack level and controls whether standard ABORT attempts BACKTRACE. Historical recovery guards against recursive postmortems. The successful explicit calls above reached the library code with a controlled BCPL frame and a replacement MAPSTORE.

[BCPLMAIN](../../../bootstrap-toolchain/asm/bcplmain.asm) currently handles allocation and import errors before START with direct MVS returns. Registrar failure closes runtime I/O and releases storage. IOSTOP maps to STOP(12), and checked-entry overflow takes its own diagnostic and finish path. STOP and FINISH share finalization of BCEX packages, I/O and storage. These paths have distinct existing contracts. The job-private startup witness runs after registration and observes both library bindings with live runtime state.

Proposed first dispatch experiment for review. Use a single controlled fatal fault after successful startup in a job-private native program. Define the failure's completion code and the source and validity of each ABORT argument, then call the live G!3 through the native BCPL calling convention. Verify the handler's received arguments, including address and stack units. Test a returning handler and a recursive fault with a bounded fallback. Retain existing early-startup and recoverable service error behavior. Evaluate STAE/SPIE and real MVS abend interception as a separate target experiment after the controlled call and fallback are proven. The actual compiler's first-phase F remains a CBR.8 verification obligation.

At `3b8fdb21`, the owner reported PASS for both link-only checks from `workarea/cbr4-compblib-dfi593nz`. JOB 2382 returned IEWL RC=0004 with the split IEW0461 diagnostic for unresolved BLIB. JOB 2383 returned IEWL RC=0000 with both inputs. The runnable deck builder rejected both invalid counts. Neither job included GO.

### Controlled ABORT dispatch candidate

[The runner](../../../tools/checks/run-cbr4-abort-dispatch) compiles one probe and links three job-private BCPLMAIN candidates against read-only ordinary BLIB and the installed runtime dependencies. The probe replaces the live G!3 value after START. A test-only G!151 entry is guarded against an existing application or library owner and invokes the current G!3 from an initialized root frame. The controlled path supplies packed synthetic code X'000D3000', the byte address of its fault label, the incoming R5 byte address, and synthetic DATA=77. The BCPL handler compares ADDR with the entry's address-query result, compares OLDSTACK with the frame linkage as historical ABORT does, and checks CODE and DATA.

The test cases cover a handler that calls STOP(16), a handler that returns, and a handler that invokes the same controlled fault a second time. Return and reentry fall back through STOP(100), and each target report must show just one handler invocation. This is a private calling-convention experiment. The G!151 hook, synthetic arguments and entry guard belong solely to the probe. MVS STAE/SPIE, corrupted frames, other fault sources, and compiler first-phase F require separate work.

At `478425e3`, the owner reported PASS for JOBs 2384–2387 from `workarea/cbr4-abort-dispatch-kfxr_cu4`. The compiler emitted the G!1-only probe, and all three native jobs reached the BCPL handler with the four expected arguments. Handler STOP produced RC=16 in JOB 2385. Handler return in JOB 2386 and controlled reentry in JOB 2387 each produced RC=100 after one handler invocation.

### SPIE fixed-point divide candidate

`tools/checks/run-cbr4-abort-dispatch --spie` uses a job-private BCPLMAIN and a single controlled System/370 DR instruction with a zero divisor. The SPIE exit captures the interruption code and old instruction address from the Program Interruption Element (PIE). It redirects the return address and returns through MVS in R14. The resumed program restores the prior SPIE environment before calling live G!3. The bridge requires interruption code 9 and the expected address after the two-byte DR. It passes CODE X'000C9000', the fault instruction's byte address, the interrupted R5 frame address, and DATA=0. The BCPL handler checks all four arguments, prints the SPIE observation and stops with RC=16. This candidate covers a synchronous root-stack interruption at a known site. STAE, worker-stack interrupts and arbitrary interrupted contexts require separate evidence.

References: [OS/VS2 MVS Supervisor Services and Macro Instructions, SPIE and PIE](https://bitsavers.trailing-edge.com/pdf/ibm/370/OS_VS2/Release_3.7_1976/GC28-0683-3_OS_VS2_MVS_Supervisor_Services_and_Macros_Rel_3.7_Sep83.pdf#page=56), [System/370 Principles of Operation, fixed-point divide exception](https://bitsavers.trailing-edge.com/pdf/ibm/370/princOps/GA22-7000-4_370_Principles_Of_Operation_Sep75.pdf#page=78).

At `f36cd1dc`, the owner reported PASS for JOBs 2388–2389 from `workarea/cbr4-abort-dispatch-5qnswws9`. The SPIE candidate reached the BCPL handler at G!3 with all four expected arguments. The handler printed `CBR4 SPIE DIVIDE INTERRUPT 9` and ended at GO RC=16.

### ESTAE user ABEND candidate

`tools/checks/run-cbr4-abort-dispatch --estae` tests a separate MVS recovery path using ESTAE, the extended STAE macro. A job-private entry saves the live BCPL registers and issues MVS `ABEND 37`. Its ESTAE exit checks the completion code in the system diagnostic work area (SDWA) and asks MVS to retry at a designated routine and free the SDWA. With a missing SDWA or a different completion code, the exit allows ordinary ABEND processing to continue.

The retry routine cancels the probe's ESTAE, restores the saved BCPL registers and calls live G!3. The BCPL handler checks CODE=37 from the SDWA, ADDR=0 for this user ABEND, OLDSTACK against the saved frame link, and DATA=0. It prints `CBR4 ESTAE USER ABEND 37` and calls STOP(16). Acceptance applies to this controlled root-stack case with ESTAE. The legacy STAE macro, I/O failures and arbitrary interrupted contexts remain outside this probe.

References: [OS/VS2 MVS Supervisor Services and Macros, ESTAE and retry](https://bitsavers.org/pdf/ibm/370/OS_VS2/Release_3.0_1975/GC28-0683-1_OS_VS2_Supervisor_Services_and_Macro_Instructions_Rel_3_Jun75.pdf#page=65), [IBM MVS/370 data areas, SDWA](https://bitsavers.trailing-edge.com/pdf/ibm/370/MVS/LC28-1389-0_MVS_370_System_Programming_Library_Debugging_Handbook_Volume_5_Data_Areas_S-Z_Jul1985.pdf#page=69).

At `b36e8e4d`, the owner reported PASS for JOBs 2390–2391 from `workarea/cbr4-abort-dispatch-kr8r_p_z`. The ESTAE path delivered all four expected arguments to live G!3. The handler printed `CBR4 ESTAE USER ABEND 37` and ended at GO RC=16.

### Native EXEC PARM candidate

[The runner](../../../tools/checks/run-cbr4-exec-parm) checks the first part of the [approved EXEC PARM architecture](cbr0-exec-parm-architecture-20261128.md). Before GETMAIN the private BCPLMAIN decodes the MVS halfword length. An initial `$$` is removed. The candidate accepts an absent or plain field or an empty runtime directive field. A leading dollar followed by an incomplete field or any nonempty directive field returns RC=88 before START. Nonempty directives remain pending, including the approved native stack directive nS.

For accepted input, the candidate copies the payload into a word-aligned native counted string, publishes its word address as G!45, and passes it to START in R7. A second copy in the original halfword-length shape feeds the existing BCPLIO FINDPARM stream through IOINIT. The MVS probe checks exact contents, shared START and G!45 identity, FINDPARM newline and EOF, UNRDCH replay, reopen and independent BCPIN position. The candidate uses the existing root stack size. The verified ABORT probes and installed runtime remain separate from this parameter experiment.

At `58ffdef5`, the owner reported PASS for JOBs 2392–2397 from `workarea/cbr4-exec-parm-av1m4z6f`. JOBs 2393–2395 verified absent PARM, plain `P3000/CK`, and the exact suffix ` P3000/CK $TAIL` after an empty directive field. All three verified START, G!45, FINDPARM, replay, reopen and independent BCPIN position. JOBs 2396–2397 verified RC=88 before START for a missing closing delimiter and an unsupported directive.

### Native root stack candidate

`tools/checks/run-cbr4-exec-parm --stack` adds the approved `nS` directive to the private EXEC PARM candidate. For this experiment the parser accepts 64–1024 KiB inclusive, keeps 64 KiB as the default and returns RC=88 before START for an invalid field or size. The upper and lower bounds are candidate limits pending target evidence. The parser checks the accumulated value before processing the next digit. Both buffers still receive the untouched application suffix.

The requested size drives conditional GETMAIN, the checked stack limit, marker initialization, the end of the reserved clearance and the recorded FREEMAIN length. The probe reads G!54/G!55 and checks the final marker pair, the clearance guard and the published initialization marker. Positive jobs exercise 64, 128 and 256 KiB. Negative jobs exercise below-range, above-range and unterminated fields. A valid 1024 KiB request with GO REGION=192K expects the existing allocation-failure RC=24 before START.

The installed runtime keeps its existing behavior. This experiment addresses root allocation and startup. BCPLAPT's fixed APMAXN bound, checked-entry boundary tests and coroutine switching with different active limits remain follow-on work.

At `246d62e4`, the owner reported PASS for JOBs 2398–2405 from `workarea/cbr4-exec-parm-1ssj7sob`. The target verified the 64, 128 and 256 KiB root extents and end markers. The 256 KiB request preserved the exact application suffix ` P3000/CK $TAIL`. Three invalid directives ended before START with RC=88. The valid 1024 KiB request with REGION=192K ended before START with RC=24.

### APTOVEC active-stack candidate

`tools/checks/run-cbr4-aptovec` links private BCPLMAIN and BCPLAPT objects. APTOVEC uses the current APLIMIT and incoming next-frame address W. It subtracts the 20-byte frame and vector overhead and 16-byte call clearance from the available bytes. Dividing the remainder by four gives the largest legal maximum subscript N. The count comparison is unsigned, so negative and very large values are rejected before the candidate scales N or writes to the new frame. The existing BCPL linkage, vector representation and STOP path are retained.

MVS acceptance for this probe is a successful N=0 call on the default stack, and a successful N=20000 call on a 128 KiB root stack with correct writes at both vector endpoints. N=20000 on 64 KiB, N=−1 and N=1073741824 must each produce the established STACK OVERFLOW record without reaching the callback. The 64/128 KiB comparison tests the root limit change. Coroutine switching with a distinct worker limit remains a separate test.

At `f838faa0`, the owner reported PASS for JOBs 2406–2411 from `workarea/cbr4-aptovec-isyixpqj`. The probes returned 42 for N=0 on the default stack and for N=20000 on a 128 KiB root stack. N=20000 on 64 KiB, N=−1 and N=1073741824 produced the expected STACK OVERFLOW record without entering the callback.

### APTOVEC coroutine limit probe

`tools/checks/run-cbr4-aptovec --coroutine` compiles the probe with checked `/CN` entries and links the two private runtime objects with the installed COROUTIN and BCPLCO. It uses the existing coroutine application bindings and adds a probe-only G!301 witness that reads APLIMIT and STKLIM. The BCPL fixture compares these limits with G!54/G!55 on a 128 KiB root and a 4 KiB worker.

The first case exercises a small worker vector, returns to the root, verifies the restored limits, deletes the worker and exercises N=20000 on the root. The second presents N=20000 to the worker and requires the controlled STACK OVERFLOW record before callback entry. Both use job-private executable objects.

At `2ac95e20`, the owner reported PASS for JOBs 2412–2414 from `workarea/cbr4-aptovec-npbocgpu`. The positive run verified the root and worker extents and both active limits, returned to the root, deleted the worker and succeeded with N=20000. The worker-only N=20000 test produced STACK OVERFLOW before callback entry. Both programs used checked entries.

### Native DATE candidate

`tools/checks/run-cbr4-date` binds DATE at G!29 in a job-private BCPLMAIN. Its TIME DEC conversion follows the tested ICINT20 day-of-year algorithm and writes native EBCDIC directly. DATE returns the word address of a job-local three-word counted string. The contents can be replaced by the next DATE call. An out-of-year day returns zero. The native object uses the MVS TIME macro and has no BCPLTIME dependency.

The live test compares exact output with the JES job date, including day padding, and verifies all three packed EBCDIC words. Fixed TIME words check the 1900 and 2000 leap-day distinction, the last day of leap year 2000, and invalid day 366 in 2001. The fixture prints both the BCPL string and its raw words. Compiler-generated header integration remains for the compiler path in a later march.

At `e2917f4a`, the owner reported PASS for JOBs 2415–2420 from `workarea/cbr4-date-73qbo6dd`. The live result matched the JES date (`   6 DEC 26`) and packed words `0B404040 F640C4C5 C340F2F6`. The fixed inputs produced 1 March 1900, 29 February 2000 and 31 December 2000. The invalid day returned zero.

### Native member input candidate

`tools/checks/run-cbr4-member` exercises the [approved member-input architecture](cbr0-member-input-architecture-20261128.md) through FINDINPUT at G!42. A job-private BCPLIO normalizes the two parts of a qualified name separately and checks the existing DD for PDS FB80 with an 80-byte block size before OPEN. It follows the ICINT20 BPAM sequence of BLDL, FIND and synchronous READ/CHECK. Each member open, including a repeated open of the same member, owns a separate DCB, buffer and handle. Plain DDNAME lookup continues through the existing QSAM path, and member reads share BCPLIO's character, newline, EOF and UNRDCH processing.

The probe builds a temporary PDS with IEBGENER and requires RC=0 from ICINT19, IFOX, IEWL, IEBGENER and GO. It checks malformed names, missing DD/member, sequential DD rejection, interleaved reads of distinct and repeated members, independent replay and EOF, and closing and reopening a member while retaining the ordinary input position. The probe leaves one member open at FINISH to exercise normal runtime cleanup. Nested GET and compiler diagnostics require separate compiler evidence.

At `8f5ddd6f`, the owner reported that JOB 2421 compiled the BCPL probe successfully and JOB 2422 stopped at ASMFIO RC=12 with two IFO216 errors. The qualified-name parser used indexed addresses in two CLI operands. The corrected candidate forms those addresses with LA before comparing each parenthesis. IEWL, IEBGENER and GO results are pending.

At `aaa68c4a`, the owner reported that JOB 2423 compiled successfully and JOB 2424 returned RC=0 for both assemblies, link-edit and both IEBGENER steps. JES reported a failed job with no GO completion. The runner now prints JES allocation and JCL diagnostics from the saved report on failure.

The full JOB 2424 report confirmed GO allocated all DDs and abended with S0C1. Code review found that MFFIND called helpers that replace R10, then returned to IOFINDIN, whose FRET still uses R10 as its base. The candidate now saves and restores that base on all member-lookup returns, following the existing DIFIND convention. The rerun will verify whether this accounts for the observed abend.

At `e0653275`, JOB 2425 compiled successfully. JOB 2426 reached GO and printed `CBR4 MEMBER REJECTS BAD LOOKUPS`. It returned RC=19, indicating that at least one of the three expected successful opens returned zero. The candidate now records which stage rejected each lookup, and the BCPL probe prints the first valid name that fails. Successful open, read and cleanup remain pending on MVS.

At `3a031bf6`, JOB 2427 compiled successfully and JOB 2428 traced `memlib(first)` to DDNAME normalization before RDJFCB. The DDNAME copy used EX with a zero register field, so its MVC copied only one byte regardless of the count. The candidate now uses R2 for the count minus one, preserving the full DDNAME for normalization. The trace remains enabled for the MVS rerun.

At `69abd94d`, the owner reported PASS for JOBs 2429–2430 from `workarea/cbr4-member-805km_oq`. JOB 2429 compiled under ICINT19 with only G!1 exported. JOB 2430 passed both IFOX steps, IEWL, both IEBGENER steps and GO. It verified rejection of bad lookups, distinct handles and independent position, UNRDCH and EOF across distinct and repeated PDS member opens, plus reopening a member and restoring the ordinary input stream. This qualifies the job-private FINDINPUT candidate for the tested FB80 PDS fixture. Nested GET and missing-member compiler diagnostics remain compiler verification work.

### Native WRAPOUTPUT candidate

The owner approved a job-private BCPLIO candidate for WRAPOUTPUT at
G!33. The setter returns the previous BCPL Boolean and leaves buffered
characters in place. The per-run setting starts FALSE. With wrapping
enabled, a data character past column 132 starts a continuation record.
An explicit newline after exactly 132 characters writes one record.
With wrapping disabled, the existing STOP(12) overflow path applies.
These native defaults preserve the incumbent overflow handling, while
the CBR.2 interpreted probe verified initially enabled wrapping with
truncation when disabled.

`tools/checks/run-cbr4-wrap` compiles BCPL using resident CAMBCOMP, then
assembles and links with IFOX and IEWL using temporary BCPLIO objects.
It checks previous-state returns, toggles across output selections, and
continuation, newline, close and FINISH on SYSPRINT, BCPALT and a dynamic
output DD. Its private regression 109 source substitutes a logical newline
for the old no-argument WRAPOUTPUT call and keeps the original expected
BCPALT records A and B and SYSPRINT record Z. A separate assembler
checker reads each output DD, compares all 132 bytes of every expected
record, and checks EOF. A third native job expects STOP(12) when a
133rd character is written after restoring FALSE. MVS receipts are pending.

At `e1bcd509`, the owner reported jobs 2431–2436 from
`workarea/cbr4-wrap-tr_wkam_`. All three BCPL compiles passed, and job
2436 confirmed STOP(12) on the 133rd character with wrapping disabled.
Jobs 2432 and 2434 passed assembly, link-edit and GO, but VCHK returned
2200 and 3472. Its final register restore loaded the incoming R15 over
the result. The verifier now restores R14 and R0–R12 without overwriting
R15. Exact FB132 readback and EOF for both jobs remain pending.

At `8f66aa24`, the owner reported PASS for jobs 2437–2442 from
`workarea/cbr4-wrap-8n8fmduc`. Job 2438 verified five SYSPRINT, two
BCPALT and three REPORT records byte for byte, then EOF on each DD.
Regression 109 job 2440 verified one SYSPRINT and two BCPALT records
and EOF. Job 2442 confirmed STOP(12) with wrapping disabled. These
results accept the job-private WRAPOUTPUT candidate and regression 109
record-boundary coverage on MVS.

### Native SKIPREC and UNRDCH candidate

`tools/checks/run-cbr4-skiprec` links private BCPLMAIN and BCPLIO
objects. BCPLMAIN binds historical SKIPREC at G!26 and retains
UNRDCH at G!15. BCPLIO shares the existing RDCH record fetch and
tracks boundaries from the stream state. SKIPREC discards replay and
the remainder of the selected record. A queued synthetic newline
completes that boundary and leaves the next record current. After a
consumed newline without replay, SKIPREC skips the next record.
FINDPARM supplies one logical record. Other streams retain their own
state.

The BCPL probe covers both fixed input DDs, a dynamic DD, an FB80 PDS
member and FINDPARM. It checks initial and mid-record skips, the two
newline cases, EOF, one-character replay, and isolation of queued replay
across streams. MVS verification is pending.

At `7bd80c50`, job 2443 compiled cleanly. Job 2444 reached IFOX RC=8
in ASMFIO with IFO209 addressability errors. IEWL and GO were bypassed.
The revised candidate places SKIPREC past the existing BCPLIO code,
data and literal pools. It uses address literals for the existing
input state and calls RDCH to fetch when no record is buffered.
Dynamic RDCH now returns without overwriting BCPIN's saved replay byte.
The probe queues replay on BCPIN and FINDPARM across the other inputs to
check the two streams independently. Assembly and execution are pending.

At `4adefc99`, the owner reported PASS for jobs 2445–2446 from
`workarea/cbr4-skiprec-_wq7b5za`. Job 2445 compiled cleanly. Job 2446
verified SKIPREC and UNRDCH on BCPINB, the dynamic DYNIN DD,
MEMLIB(FIRST), BCPIN and FINDPARM. It preserved queued replay on BCPIN
and FINDPARM across the other inputs. This accepts the job-private
candidate within the tested native stream scope.

### Native FB80 record I/O

The first native record-I/O probe checks the character path that will
share the selected output stream with WRITEREC. The current dynamic
BCPLIO buffer is 132 bytes. With `--fb80-text-only`, the private probe
switches between blocked FB80 SYSGO and FB132 REPORT with a partial
record pending. It writes the full 80 and 132 columns, a WRITEF NAME
card on SYSGO and a close-flushed REPORT record. A separate QSAM
checker compares both datasets and SYSPRINT byte for byte through EOF.
This establishes the baseline for mixed character and raw output.
MVS verification is pending.

The first READREC and WRITEREC implementation should use validated FB80
geometry on ordinary sequential DDs, preserve raw bytes across selection
and leave EOF distinct from an invalid request. Follow the CBR.3
whole-record contract for valid counts and clean record boundaries.
Resolve native vector-span checking and define the width limit on the
same character-output stream before exercising raw transfers.

At `1f153aa2`, the owner reported PASS for jobs 2447–2448 from
`workarea/cbr4-wrap-xcgkcekj`. Job 2448 verified both FB80 SYSGO
records, both FB132 REPORT records and the FB132 SYSPRINT record, with
exact bytes and EOF on each DD.

`tools/checks/run-cbr4-fb80` compiles one real BCPL probe and submits
seven native cases. Its private BCPLMAIN binds READREC at G!23 and
WRITEREC at G!24. Private BCPLIO includes the tested WRAPOUTPUT and
SKIPREC candidates. It uses the existing dynamic stream selection,
validates an ordinary PS DD and the opened FB80 DCB, and applies the
80-column character limit on that output. Raw operations accept clean
record boundaries. READREC returns 80 per record and leaves the
destination intact at EOF. WRITEREC accepts 80 and −80; it diagnoses
invalid counts and pending text and leaves output position intact.
The initial span check covers the usable root stack and excludes its
256-byte clearance. The BCPL caller supplies all 20 words. Heap,
coroutine-stack and static vectors are outside this probe's scope.

The positive case checks raw bytes, guard words, independent stream
positions, a WRITEF NAME record between raw writes, and exact EOF.
The CBR.3 assembler fixtures independently generate source and expected
records. Their verifier compares all output bytes and EOF. The six
additional cases cover the last legal vector, both operations one word
past the span limit, FB81 input rejection, partial character input,
and a write past column 80 with wrapping disabled. Each case saves a
separate report. MVS evidence is pending and V/VB remains a later step.

At `cab976f3`, the owner reported PASS for jobs 2449–2456 from
`workarea/cbr4-fb80-hcm8wbcl`. Job 2449 compiled the probe. Job 2450
verified the three FB80 output records and EOF with an independent
checker, and covered exact input, guard words and recoverable write
rejections. Jobs 2451–2456 verified the last legal span, each one-word
overrun, FB81 input rejection, partial character input rejection and
the FB80 character limit. This accepts whole-record FB80 on ordinary
sequential DDs with vectors in usable root stack storage.

### Combined native acceptance candidate

`tools/checks/run-cbr4-integration` builds BLIB and COMPBLIB from the
same source and links each separately against identical private
BCPLMAIN, BCPLIO and BCPLAPT sources. The two application probes verify
START/PARMS identity, FINDPARM replay, a 128 KiB root stack, APTOVEC at
20000 words, DATE against the JES date, and WRAPOUTPUT save and restore.
The compiler-like application calls its G!150 FORMTREE before
reassigning G!3 to STANDARDABORT at G!112. The shared startup witness
checks the effective owner tags for G!3, G!76, G!112, G!150 and G!310.
A separate job reuses the ordinary application and verifies RC=88 for
an unterminated EXEC PARM field.

The same runtime with ordinary BLIB reruns the exact-byte FB80
positive case and the native SKIPREC/UNRDCH case including an FB80 PDS
member. Two jobs link the installed coroutine objects read-only and
check root-to-worker limit changes, restoration, and overflow. The
batch also runs the independent, read-only BCEX/BCRG registrar contract
probe. The previous controlled ABORT, SPIE and ESTAE receipts apply
to their private experiments. The completed integrated MVS results
are recorded below.

Native V/VB, segmentation and additional vector storage classes need
separate scope and evidence. Interpreted CBR.3 acceptance covers its
own V/VB and segmentation. CBR.5 owns direct binary SYSGO verification
and CBR.8 owns actual compiler first-phase F verification.

At `819bf6d8`, the owner reported jobs 2457–2470 from
`workarea/cbr4-integration-m6o831pw`. All submitted jobs passed.

| Jobs | Integrated evidence |
| --- | --- |
| 2457–2463 | Both library export sets and private links passed. The programs verified PARMS, root stack, APTOVEC, DATE and WRAPOUTPUT. The compiler-like application retained and called its FORMTREE and ABORT before reassignment to STANDARDABORT. The unterminated EXEC PARM returned RC=88 before START. |
| 2464–2467 | The combined runtime passed exact FB80 readback and the SKIPREC and UNRDCH checks across fixed, dynamic, member and parameter input. |
| 2468–2470 | The coroutine worker and root limits switched and restored. The worker overflow case reached the expected diagnostic before entering the APTOVEC callback. |

The BCEX/BCRG script failed to launch because it is a regular Python
source file without execute permission. No registrar job was submitted.
The runner now invokes it through Python. Use
`tools/checks/run-cbr4-integration --registrar-only` for the outstanding
read-only registrar run. The passing integrated jobs remain valid.

At `71f185cb`, the owner reported DR5RGIN job 2471 PASS for all 18
installed registrar cases and finalization. The report and result
record are in `workarea/dr5-registrar-fix/run-u4mgp_1a`. Together with
jobs 2457–2470, this completes the combined MVS acceptance batch.

### CBR.4 acceptance review

The job-private Core Runtime meets the CBR.4 acceptance criteria at
the tested scope. Both links kept their expected global ownership.
The native member and parameter stream probes, coroutine bounds,
exact FB80 record handling and independent BCEX/BCRG check passed.
The integrated BCPL probes were compiled through textual CODE and
assembled and linked by IFOX and IEWL.

The native READREC and WRITEREC evidence covers whole FB80 records on
ordinary sequential DDs and usable root-stack vectors. Native V/VB,
segmentation and additional vector storage classes require separate
scope and evidence. The controlled ABORT, SPIE and ESTAE jobs qualify
their specific dispatch cases. Native nested GET and missing-member
compiler diagnostics still need compiler-level evidence. CBR.3
qualifies those two cases on its interpreter-hosted path. CBR.5 owns
direct binary SYSGO verification. Actual compiler first-phase F
verification belongs to CBR.8.

The owner accepted this tested scope on 7 December 2026 EST. See the
[qualified closure](cbr4-formal-qualified-closure-20261207.md).
