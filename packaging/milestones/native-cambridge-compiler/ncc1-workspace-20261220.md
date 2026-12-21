# NCC.1 — Native compiler workspace boundary

**Status** — PASS on MVS. The owner approved one NC1WORK submission.
**Prepared by** — ChatGPT Codex (GPT-6), 2026-12-20

The owner requested recording [JOB 602](ncc1-handlers-20261220.md)
and offline checks. The [execution contract](ncc0-execution-contract-20261218.md)
requires checking the minimum workspace. The [compiler master](../../../native-cambridge-compiler/source/bcpl)
subtracts the first-phase P value from the published extent of 16,448
words. APTOVEC requires one more word than the resulting upper bound.
The usable root remains 16,384 words plus 64 reserved clearance words.

One 40-step private job builds CBRCOMP once without instrumentation.
Each invocation reads NCCEMPTY with the same LIBHDR and SYSPRINT setup.

| Step | PARM | Upper bound | Required result | RC |
| --- | --- | ---: | --- | ---: |
| RABOVE | P11447/LN/ | 5001 | Successful compilation, positive unused count | 0 |
| RMIN | P11448/LN/ | 5000 | Successful compilation, positive unused count | 0 |
| RBELOW | P11449/LN/ | 4999 | INSUFFICIENT REGION SIZE before APTOVEC, no workspace report | 8 |

All prior steps must return zero. Check the exact banner and reported
bounds. The unused count is TRNUNUSED, not an all-phase minimum.
No change to defaults, installation or application link.

Agent verified 53 offline NCC.1 tests and deck preparation.
Only `tools/checks/run-ncc1-workspace --run` submits. Retain the full
workarea for --replay and review any failure before retrying.

## Owner-reported JOB 603

The owner ran NC1WORK at 3643e626f98781218ce330a3985f604295d61383.
JES dated the run 21 DEC 26, 02.53.56 to 02.54.41. Retain
`workarea/ncc1-workspace-v3bneseq` on Morkies.

| Step | Upper bound | Observed | RC |
| --- | ---: | --- | ---: |
| RABOVE | 5,001 | Successful, 3,235 reported unused | 0 |
| RMIN | 5,000 | Successful, 3,234 reported unused | 0 |
| RBELOW | 4,999 | INSUFFICIENT REGION SIZE | 8 |

All 40 steps matched. The other 37 returned zero. Assembler statements
flagged and highest severity were zero. JES reported success with highest
RC 8. Panel RC 0. Both successful bounds minus TRNUNUSED give 1,766.
The owner approved [NCC.1 closure](ncc1-closure-20261220.md).

## Revision notes

- 2026-12-20 — ChatGPT Codex (GPT-6) recorded JOB 603.
