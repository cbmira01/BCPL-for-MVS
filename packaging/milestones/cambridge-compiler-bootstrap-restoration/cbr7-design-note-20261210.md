# CBR.7 — Design note: counters, checked entry and overflow

**Project** — BCPL for MVS 3.8 Reconstruction

**Milestone** — [Cambridge Compiler Bootstrap Restoration](milestone-cambridge-compiler-bootstrap-restoration.md), march [CBR.7](cbr7-opening-20261210.md)

**Status** — D1 to D4 approved by the owner as recommended, 10 December 2026. Implementation in round A is job-private; no MVS job is authorized by this note.

**Prepared by** — Claude Code (Claude Sonnet 5.5), 10 December 2026; owner direction recorded in the [opening record](cbr7-opening-20261210.md)

Evidence in this note is the agent's offline reading of the sources named; no target evidence has been gathered in CBR.7.

## 1. What the sources establish

- CG370 `CGSAVE` emits `STM` and then one of four sequences (`cg`, lines 616 to 670): `BAL R14,S.COUNT(R11)` plus `DC F'0'` (K/P); `BAL R14,S.STKCK(R11)` plus the frame word (C); `BAL R14,S.STKCKCOUNT(R11)` plus `DC F'0'` plus the frame word (CK/CP); or plain `LR R5,R15` (none). The `BAL` is preceded by `CNOP(0,4)` for code sites (`INSERTCOUNT`, line 2110) and follows a fullword-aligned `STM` at procedure entry, so the counter word is fullword aligned. Round A checks this on the generated listing rather than assuming it.
- On entry through any of the three services, R14 addresses the first inline word. For +80 that word is the counter and the frame size follows at 4(R14); the return address is 8(R14). The current `STKCIMP` (`bcplmain.asm`, line 619) skips one word only, so the frame word would be executed as an instruction. Combined output must not be run against it.
- `CNTIMPL` (line 500) returns past the counter without incrementing. `STKIMPL` (line 587) already validates the frame word, sets R5, checks the limit and restores R4 from 0(R15).
- `MAPSTORE` (`blib`, lines 243 to 346) finds entries by the encodings of `BAL R14,20(R11)` and `BAL R14,80(R11)` and prints the following word; code-site counters are found by the same `BAL` encoding. It needs no change if the inline layout is kept, which is the proposal.
- `GENSTKCK1` writes `#XAAAAAAAA` as a placeholder; `GENSTKCK2` overwrites it with the frame size through `BASEFRMADDR`, a pointer into the work buffer, in the binary path (the source comment says it cannot correct binary output, which round A must confirm or refute by comparing raw words). The listing path gets the value from the `EQU`.

## 2. Proposed design

**Counter increment (D1).** Entry counters and code-site counters share one sequence that changes no condition code and no register except R14 and a temporary:

```
CNTIMPL  STM   4,5,CNTSAV     temporaries saved in runtime words
         BALR  4,0            R4 = ILC, condition code and program mask
         L     5,0(14)
         AL    5,CNTONE       logical add: wraps modulo 2**32
         ST    5,0(14)
         SPM   4              condition code and mask restored
         LM    4,5,CNTSAV
         LA    14,4(14)
         BR    14
```

A runtime save area is used because code-site counters occur mid-procedure where R4 and R5 are live; R14 is the documented instrumentation work register (DOCMEMO B.1). `INSERTCOUNT` is placed at instruction boundaries and condition-code liveness across it is not proven, so the sequence saves and restores the condition code and program mask with `BALR 4,0` and `SPM 4` rather than assume it dead. (An earlier draft of this note used `LA R4,1(R4)`; `LA` yields a 24-bit address in this environment, so that counter would have wrapped at 2**24, not 2**32. Corrected before implementation.) One task runs at a time and the stubs have no interior interrupts, so the shared word is safe across coroutine switches. Overflow: the 32-bit counter wraps to zero at 2^32. `MAPSTORE` prints it with `%I7`, so counts of 2^31 and more appear negative; this is a documented limit. The alternative is saturation at 2^31−1, which needs a compare that changes the condition code and an audit of CC liveness; not recommended.

**Combined entry (D2).** `STKCIMP` increments the counter at 0(R14) using R4 (saved by the `STM` at 0(R15) and restored by the shared code), advances R14 by 4, and falls into the `STKIMPL` logic, so the bounds arithmetic exists once. The counter is incremented before the check: an entry that overflows or has a malformed frame word is still counted as an attempted entry, and the run then ends through the controlled path. The alternative, counting only accepted entries, gives the same result on every successful run and differs only in the final report of an aborted one.

**Overflow-safe check (D3).** `STKIMPL` computes `R15 + frame` and compares signed against `STKLIM`. A frame word near 2^31 makes the sum wrap negative and pass. The proposal replaces it with an unsigned comparison of the frame against `STKLIM − R15` after verifying `R15 ≤ STKLIM`. Valid frames (positive, multiple of 4, as the existing form check requires) behave identically; the existing controlled overflow and form-failure paths are unchanged. The `STM` at entry stores at most a handful of words above R15 before the check; round A confirms this fits the 256-byte provisional clearance, and boundary probes test a frame exactly at, and one word beyond, the limit. Whether equality at the limit is accepted is not recoverable from the historical sources; the existing reconstruction (accept equality) is kept and recorded as such.

**The `#XAAAAAAAA` literal (D4).** The candidate profile (as the CBR.6 sign mask in `tools/checks/cbr5-compiler.py`) builds the value at run time instead of writing the literal. Recommendation: keep the sentinel, built from two representable constants, so an unpatched frame word stays recognizable and the form check rejects it; the offline checker and round A compare the final word with the listing `EQU`. A zero placeholder is the simpler alternative; the form check (`LTR`, branch on low or zero) rejects it as well, but it loses the recognizable pattern that distinguishes an unpatched word from a genuine zero frame.

**No allocation.** No new global, X-class instruction or runtime entry point is proposed. The two save words (`CNTSAV`) are private to `BCPLMAIN`.

## 3. Case matrix (independent expected values)

Programs are small BCPL sources whose counts follow from the source by hand, not from the runtime output: a direct call loop of N calls (expect N plus one entry for the caller), self-recursion of depth D (D entries), mutual recursion, a procedure called through a global and through a pointer, a coroutine create/call/resign pair (counts per activation), and statement-level code sites for a loop of N iterations (P and CP only). Each is built under C, K, P, CK, CP and the default `/N`, on both generation paths. Checks: (1) raw inline count words read from the load module image by a probe and compared with the hand-derived values (not through `MAPSTORE`); (2) the `MAPSTORE` listing agrees with the raw words; (3) program results identical to the uninstrumented build; (4) unaffected default behavior; (5) controlled overflow at C and CK with an exactly-at-limit, a beyond-limit and a huge-frame case; (6) alignment and writability recorded from the run; (7) existing coroutine checked-stack cases 49 to 52 still pass.

## 4. Owner decisions requested

| ID | Question | Recommendation |
| --- | --- | --- |
| D1 | Counter overflow | Wrap modulo 2^32, documented |
| D2 | Count rejected entries | Count before the check |
| D3 | Make the limit check overflow-safe | Yes |
| D4 | `#XAAAAAAAA` workaround | Run-time sentinel |

## 5. Risks and unknowns

- The historical machine-code bodies are missing; none of this claims historical behavior.
- Whether the load module's storage is writable under the linkage attributes used is assumed from existing static data use; round A reports it.
- Candidate promotion, if the literal change is wanted in the production compiler, is a separate decision.

## Revision notes

- 2026-12-10 — Claude Code (Claude Sonnet 5.5): D1 to D4 approved by the owner as recommended (10 December 2026, thread decision). Counter sequence corrected from `LA` to `AL` with condition-code and mask preservation; the design choice (wrap modulo 2^32) is unchanged.
