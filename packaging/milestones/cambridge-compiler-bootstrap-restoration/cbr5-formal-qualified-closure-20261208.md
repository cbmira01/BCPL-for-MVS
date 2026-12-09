# CBR.5 — CG370 Sections, Dependencies and Object Generation

**CLOSED (qualified) by owner acceptance, 8 December 2026 EST.**
[Cambridge Compiler Bootstrap Restoration](milestone-cambridge-compiler-bootstrap-restoration.md)
remains open. The verified acceptance record is at
`bda08a19773cd8d5198b2cca287f662aad30d6cf`.
CBR.6 — Floating-Point Restoration awaits its own owner opening.

**Prepared by** — Claude Code (Claude Sonnet 5.5), 9 December 2026 UTC; owner acceptance of CBR.5 as CLOSED (qualified) recorded 8 December 2026 EST

| MVS jobs | Accepted evidence |
| --- | --- |
| 2477–2478 | Encoding failures in the unmodified compiler were measured. The job-private CG370 candidate (CGA, CGB, CGD) was rebuilt with preserved global exports. INTIN SHA-256 `3a697b0ca0249148a9aae21ebc79b88d7775616d57648c4a5253cb0f07fb6c21`. |
| 2479, 2481 | Named and private objects passed on both the textual CODE and direct SYSGO paths. ESD, TXT, RLD and END were decoded independently, with EBCDIC headers, dates and literals verified. Both linked programs printed `A0`. The L/N listing control, two sections in one stream and NAME-card emission and suppression passed. |
| 2480 | The private PC decks passed inspection. The textual link, which lacked an explicit entry, ended S0C1; this prompted the explicit-ENTRY link copies used in job 2481. |
| 2482 | Both V relocations, the IEWL entry offsets and the outputs `A0` and `B1` were verified. Declaration-only ER and an actual missing target each produced IEW0461 and RC4 under NCAL. |
| 2483 | IEWL used the compiler's NAME cards. JES ran both temporary load members by name. |
| 2484–2487 | Eight-byte names, repeated NEEDS (IFOX IFO196, RC8), a second ESD card, the distinct-EXTRN control, 4,018 words assembled by IFOX, and 4,202 words rejected by CG370 error 317 at RC8. Jobs 2484 and 2485 were diagnostic and 2486–2487 are the accepted limits runs. |
| Replay, 8 December 2026 | The owner re-ran `tools/checks/run-cbr5-limits --replay workarea/cbr5-limits-bfg7s2df` on the bench. Jobs 2486 and 2487 passed, and the replay submitted no MVS job. |

The [opening and acceptance record](cbr5-opening.md#cbr5-acceptance-review)
identifies the passing runs, failed attempts and report locations.
The closure applies to the job-private candidate and preserves
ICINT19, the MR10 libraries and resident `BOOT_INTCODE(CAMBCOMP)`.

## Qualifications and downstream obligations

- The evidence applies to job-private candidates. Promotion of the
  job-private CG370 candidate is a separate decision and is not approved
  by this closure.
- Evidence covers generated objects for the tested applications and
  static linking by explicit IFOX bridge and NAME members. Historical
  dynamic loading, overlays and load-and-go remain excluded.
- CBR.8 owns native compiler construction, source reconciliation, the
  static `$LOAD$` dependency audit, actual compiler first-phase F
  verification and assessment of the historical first-phase A (CODEA)
  option alongside representation reconciliation.
- The CG370 size check brackets the historical 4,095-word ceiling
  (4,018 accepted, 4,202 rejected). It does not locate the exact threshold.
- This closure does not open CBR.6 or authorize any subsequent march.

## Revision notes

- 2026-12-09 — Claude Code (Claude Sonnet 5.5): drafted this closure record from the owner's acceptance.
