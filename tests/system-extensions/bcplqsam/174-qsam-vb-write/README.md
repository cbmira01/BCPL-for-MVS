# Native regression 174 — qsam-vb-write

**Milestone QSAM — Q.3 — Variable logical records.**

RECFM=VB, effective DCB LRECL=1024, BLKSIZE=2052.
Private BCPLQSAM logical stage 1024 bytes including four-byte RDW,
so maximum BCPL payload is 1020 bytes; QSAM owns physical blocking
and any BDW. The BCPL application uses `QSAMSVC:200` directly.

Coverage: MVS QSAM blocking; RDW construction; zero and two successive maximum-length records; independent assembler RDW/binary/EOF verifier.

The numbered `source.bcpl` must be byte-identical to
`bootstrap-toolchain/extensions/bcplqsam/test-q3-limit-write.bcpl`.
The established QSAM native regression runner enforces that identity,
uses the existing Q.3 limit JCL generator, links a temporary source-mode
BCPLQSAM, and verifies every IFOX/IEWL/application step and the exact
`expected.txt` output records. An independent IFOX reader validates RDWs and every payload byte.

Standalone acceptance campaign: JOB 7350 Q3VBWRT, all ten steps RC=0000,
native output PASS, as reported by the operator on MVS 3.8J.
**Numbered regression status: PASS, 30 October 2026.** The owner
ran the focused 163–174 and full 00–174 native production panels;
case 174 passed in both. The earlier standalone JOB above remains
separate native verification. See the
[Q.3 closure](../../../../packaging/milestones/qsam/qsam-q3-closure-20261030.md).

Run with `tools/bootstrap/run-production-regression 174`.
No permanent MVS dataset writes or BCPLQSAM object promotion.
