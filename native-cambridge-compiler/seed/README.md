# NCC seed image

`ncc2-job606.intcode` (added by the owner's bench, see below) is the interpreted compiler image the
NCC.2 JOB 606 produced from the restored compiler sources. `tools/checks/run-ncc5-install` uses it to
build the seed `CBRCOMP`. It is a **generated transformation**, kept so that a clean rebuild can
restore the native compiler without a host build of the image.

- SHA-256: `dd52dd2756102730a3f80f927e9f02d5fdc632933fc35b0ccb132865a2cf2a83`
- Provenance: NC2CGB job (JOB 606), [NCC.2 record](../../packaging/milestones/native-cambridge-compiler/ncc2-compiler-20261221.md).
- Rights: derived from preserved Cambridge sources whose redistribution rights are unresolved
  (see [PUBLIC-RELEASE-AUDIT.md](../../PUBLIC-RELEASE-AUDIT.md)). Committing it does not grant or infer
  any right. The owner approved the commit on 24 December 2026.
- Never edited. Any change needs a new digest, a new record and owner approval.
