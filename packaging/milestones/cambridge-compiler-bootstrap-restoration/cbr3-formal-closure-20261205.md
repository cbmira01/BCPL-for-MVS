# CBR.3 — Historical Record I/O

**CLOSED by owner acceptance, 5 December 2026 EST.** The accepted [verification record](cbr3-opening-20261203.md#whole-record-vvb-confirmation-and-acceptance-review) is at `f55d534199269a8e9d11132f5b67799b3611d060`. Cambridge Compiler Bootstrap Restoration remains OPEN. CBR.4 — Native Runtime and Compiler Library Integration is next and awaits its own opening.

The accepted job-private ICINT20 candidate implements historical READREC (G!23), WRITEREC (G!24), SETWINDOW (G!21) and WRITESEG (G!25). The [INTCODE X-class Instruction Registry](../../architecture/intcode-x-class-instruction-registry.md) records X38, X39, X44 and X45 for this candidate. The opening record documents the audit scope, known uses and gaps.

| MVS jobs | Accepted evidence |
| --- | --- |
| 2353–2357 | FB80 exact lengths, EOF, guards, both buffer-span checks and FB81 rejection. An independent verifier matched the raw object-card bytes and the translated NAME card in the same output stream. The segmented test also checked FB80 SKIPREC suffix discard and recovery after a rejected write. |
| 2358–2360 | The real BCPL probe compiled and passed segmented V and VB tests. An independent verifier checked seven RDWs, their payloads and EOF for each format. The jobs also evidenced invalid-length and unfinished-record diagnostics. |
| 2361–2365 | The textual CODE regression passed nested GET, the expected missing-member case and two compile–assemble–link–run cases. |
| 2366–2367 | Whole-record V and VB each passed with program result 27 and independent verification of all seven RDWs, payload bytes and EOF. |

The V/VB contract covers payloads through 1020 bytes and distinguishes a zero-length record from EOF. SETWINDOW and WRITESEG operate on logical records. Physical VS/VBS spanning, variable character I/O, TRIMINPUT, BINARYINPUT, carriage controls and SYNAD recovery remain outside the verified scope.

Acceptance applies to the job-private candidate. ICINT19, the MR10 libraries and resident BOOT_INTCODE(CAMBCOMP) remain the preserved bootstrap. Candidate promotion is a separate owner decision. CBR.4 owns the native record-I/O counterparts. CBR.5 owns direct binary object-deck generation and link-edit verification.
