# CBR.1 — Formal closure

**Milestone:** Cambridge Compiler Bootstrap Restoration  
**Date:** 1 December 2026 EST  
**Acceptance baseline:** `ea5ddb15ad0f8ac9557f4c399ddea178e1da4a18`  
**Disposition:** CBR.1 CLOSED. The milestone remains OPEN. CBR.2–CBR.9 remain NOT STARTED.

The owner accepted CBR.1 by directing “Close CBR1, commit records.”
The [verification review](cbr1-verification-review-20261201.md) records the
MVS evidence and the [completion contract](cbr1-opening-and-icint20-completion-contract-20261129.md)
defines the accepted interpreter behavior.

- ICINT20 uses 32-bit words, four-byte MSB-first packing, internal ASCII
  and a fixed 60,000-word PROGVEC.
- The permanent ICINT20 panel passed 42/42 in jobs 2083 and 2085–2125,
  including the storage limits and injected host-failure paths.
- All ten demoted Cambridge compiler sections produced matching System/370
  assembler under private ICINT19 and ICINT20 in jobs 2029–2048.
- The canonical MR10 panel passed 12/12 in jobs 2069–2080. ICINT13 job
  2081 verified the preserved unsupported-X38 diagnostic.

Acceptance covers the private MVS execution path. The 42-case panel is
callable through `tools/checks/run-icint20-panel`. The full reconstruction
and expanded regression run belong to CBR.9. CBR.2 owns interpreted
library and host service restoration, and CBR.3 owns the X38/X39 gate.

The next conversation begins with the owner's questions before formal
opening of CBR.2.
