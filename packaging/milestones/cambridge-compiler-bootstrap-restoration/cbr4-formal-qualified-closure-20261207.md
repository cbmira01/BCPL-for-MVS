# CBR.4 — Native Runtime and Compiler Library Integration

**CLOSED (qualified) by owner acceptance, 7 December 2026 EST.**
[Cambridge Compiler Bootstrap Restoration](milestone-cambridge-compiler-bootstrap-restoration.md)
remains open. The verified acceptance record is at
`634bb5f69ac20218faf5dec660fe1e579869ce33`.
[CBR.5 — CG370 Sections, Dependencies and Object Generation](milestone-cambridge-compiler-bootstrap-restoration.md#cbr5--cg370-sections-dependencies-and-object-generation)
awaits its opening.

| MVS jobs | Accepted evidence |
| --- | --- |
| 2370–2379, 2382–2391 | The private DEBUGINT relocation and FORMTREE ownership passed. Separate BLIB and COMPBLIB links, library-selection controls, and the controlled ABORT, SPIE and ESTAE cases passed at their recorded scope. |
| 2392–2420, 2429–2430, 2437–2442, 2445–2448 | Focused tests passed for EXEC PARM, FINDPARM, stack limits, APTOVEC, DATE, native PDS member input, WRAPOUTPUT, regression 109, UNRDCH and SKIPREC. The FB80 and FB132 character-output baseline passed byte for byte. |
| 2449–2456 | All seven native FB80 cases passed. The independent checker matched the mixed raw and text records and EOF. |
| 2457–2470 | Identical job-private Core Runtime sources passed separate BLIB and COMPBLIB links, textual CODE through IFOX and IEWL, runtime services, FB80 readback, member replay and skip, and coroutine switching and overflow. |
| 2471 | The read-only installed BCEX/BCRG probe passed all 18 registrar cases and finalization. |

The [opening and acceptance record](cbr4-opening-20261205.md#cbr4-acceptance-review)
identifies the passing runs, failed attempts, and report locations.
The closure applies to those job-private candidates and preserves
ICINT19, the MR10 libraries and resident `BOOT_INTCODE(CAMBCOMP)`.
Production promotion is a separate decision.

Native READREC and WRITEREC cover whole FB80 records on ordinary
sequential DDs with vectors in usable root-stack storage. Native V/VB,
segmentation and additional vector storage classes require separate
scope and evidence. The controlled ABORT, SPIE and ESTAE evidence
applies to the documented dispatch cases. Native nested GET and
missing-member compiler diagnostics still require compiler-level
evidence. The CBR.3 interpreter-hosted tests verified those cases
within that environment.

CBR.5 owns direct binary SYSGO generation and link-edit verification
alongside textual CODE. CBR.8 owns actual compiler first-phase F
verification and native compiler construction.
