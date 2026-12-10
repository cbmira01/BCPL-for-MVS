"""CBR.7 job-private BCPLMAIN candidate: counting and overflow-safe checking.

Derived the CBR.7 candidate from bootstrap-toolchain/asm/bcplmain.asm by
exact-anchor replacement of CNTIMPL, STKIMPL and STKCIMP and by adding two
private words (the rounds A and B evidence used that output). The owner
adopted the result into the repository source on 10 December 2026, so this
now returns the source unchanged; applied to the pre-adoption source it
reproduces the adopted text. The installed BCPLMAIN object is not changed.
"""

from pathlib import Path
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[2]
SOURCE = ROOT / "bootstrap-toolchain/asm/bcplmain.asm"

DATA = (
    "STKLIM   DC    F'0'\n"
    "*\n"
    "* CBR.7 private words: save area for the counter service and the\n"
    "* constant one used by the logical-add counter increment.\n"
    "CNTSAV   DC    2F'0'\n"
    "CNTONE   DC    F'1'\n"
)

CNTIMPL = """\
* CBR.7: inline counter at 0(R14), then skip it. The increment is a
* logical add, so the counter wraps modulo 2**32 (LA would wrap at
* 2**24). BALR 4,0 captures the condition code and program mask and
* SPM restores them; R4 and R5 are saved in CNTSAV. Only R14 changes.
CNTIMPL  STM   4,5,CNTSAV
         BALR  4,0
         L     5,0(14)
         AL    5,CNTONE
         ST    5,0(14)
         SPM   4
         LM    4,5,CNTSAV
         LA    14,4(14)
         BR    14
"""

STKIMPL = """\
* CBR.7 overflow-safe check: compare the frame size with STKLIM-W as
* unsigned values instead of adding it to W. W beyond STKLIM overflows.
STKIMPL  L     4,0(14)
         LTR   4,4
         BC    12,STKFORM
         TM    3(14),X'03'
         BC    7,STKFORM
         L     5,STKLIM
         SLR   5,15
         BC    4,STKOVFL
         CLR   4,5
         BH    STKOVFL
         LR    5,15
         L     4,0(15)
         LA    14,4(14)
         BR    14
STKOVFL  LR    5,15
         LR    9,10
"""

STKCIMP = """\
* CBR.7: count the entry (before the check), then share STKIMPL with
* the frame-size word now at 4(R14). R4 was saved by the entry STM.
STKCIMP  L     4,0(14)
         AL    4,CNTONE
         ST    4,0(14)
         LA    14,4(14)
         B     STKIMPL
"""


def edit(text, old, new):
    if text.count(old) != 1:
        raise ValueError(f"expected exactly one BCPLMAIN anchor {old!r}")
    return text.replace(old, new, 1)


def candidate_main(text=None):
    text = text if text is not None else SOURCE.read_text("ascii")
    if "CNTSAV" in text:
        # Adopted into bootstrap-toolchain/asm/bcplmain.asm: the source is the candidate.
        return text
    text = edit(text, "STKLIM   DC    F'0'\n", DATA)
    text = edit(text, "CNTIMPL  LA    14,4(14)\n         BR    14\n",
                CNTIMPL)
    text = edit(text, """STKIMPL  LR    5,15
         L     4,0(14)
         LTR   4,4
         BC    12,STKFORM
         TM    3(14),X'03'
         BC    7,STKFORM
         AR    4,15
         C     4,STKLIM
         BH    STKOVFL
         L     4,0(15)
         LA    14,4(14)
         BR    14
STKOVFL  LR    9,10
""", STKIMPL)
    text = edit(text, "STKCIMP  LA    14,4(14)\n         BR    14\n",
                STKCIMP)
    return text


def main():
    text = candidate_main()
    for number, line in enumerate(text.splitlines(), 1):
        if len(line) > 71 or "\t" in line:
            raise ValueError(f"candidate line {number} invalid")
    out = ROOT / "workarea/cbr7-offline"
    out.mkdir(parents=True, exist_ok=True)
    path = out / "bcplmain-cbr7.asm"
    path.write_text(text, "ascii")
    subprocess.run([sys.executable, str(ROOT / "tools/checks/check-asm-source.py"),
                    str(path)], check=True)
    print(f"OK {path}")


if __name__ == "__main__":
    main()
