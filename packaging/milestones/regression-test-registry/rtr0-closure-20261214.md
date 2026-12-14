# Regression Test Registry — RTR.0 — Contract and inventory

**Status** — CLOSED by owner direction, 14 December 2026 EST
**Prepared by** — ChatGPT Codex (GPT-6), 14 December 2026. Owner direction recorded below.

After accepting the recommendations, the owner directed “Close RTR0, give me a handoff for RTR1”. This closes RTR.0 only. Regression Test Registry remains open. RTR.1 requires separate approval.

## Exit evidence

The [opening](rtr0-opening-20261214.md), [approved contract](rtr0-contract.md) and [MR10 disposition](rtr0-mr10-study.md) settle D1–D10. D7 schedules the final TSV disposition for RTR.4. Preserve the six unverified probes outside active numbering and the original fixed-stack diagnostic as FAIL.

At GitHub main 11754a8c6f34b0d298a829766b56a775647f97f7, offline review checked [320 owned identities](rtr0-inventory.tsv), [329 ordered references](rtr0-selections.tsv) across 16 named selections, primary fixture paths, YAML examples and gate definitions. These counts describe inventory. No new JES jobs ran. Existing owner-reported evidence remains unchanged.

## Next march

RTR.1 — Registry and validator will require offline listing parity at the same revision, a permanent alias check against tracked records, validation of dependencies and passing unit tests. Preserve the independent baseline. Leave coordinator changes to RTR.2 and bench parity to RTR.3. NCC.0 waits for completion of RTR.2.

Frozen comparison files, SHA-256

```
07526f90bae2bb8c108bfda2a91b79e7da7d052c606690c88cb286755daf0605  rtr0-inventory.tsv
b659984fa97cb52c4998925ab03940333f5a4fc1990d704ff58e94888353e91e  rtr0-selections.tsv
```
