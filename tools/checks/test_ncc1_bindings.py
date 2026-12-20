"""Host-only pre-COMPILE controls, using synthetic addresses and object cards."""
from pathlib import Path
import runpy
import unittest

HERE = Path(__file__).parent
R = runpy.run_path(str(HERE / "run-ncc1-bindings"))


def example():
    g = [0xc7d3f000 + 4*i for i in range(700)]
    bases, details = {}, {}
    for i, (section, slots) in enumerate(R["C"]["WITNESS"].items()):
        bases[section] = i * 256
        offsets = {slot: 40 + 16*j for j, slot in enumerate(sorted(slots))}
        details[section] = dict(exports=offsets)
        for slot, offset in offsets.items():
            g[slot] = 0x10000 + bases[section] + offset
    bases["BCPLMAIN"] = 0x2000
    g[0], g[45], g[310] = 699, 0x4810, 0x12040
    root = 0x30000
    limit = root + 65536
    g[52:56] = [0x4000, 0x4020, root//4, limit//4 + 64]
    info = [0x10000, g[310], root - 2800, g[1], root, g[45], limit,
            0x5c40e2e3, limit//4 - 2, 0x12000]
    return info, g, bases, details, 128, 512


class Bindings(unittest.TestCase):
    def test_guarded_deck(self):
        deck, plan = R["prepare"](R["N"]["CORE"]["load_config"]())[R["JOB"]]
        self.assertEqual(len(plan["steps"]), 51)
        self.assertEqual(len(plan["arms"]), 12)
        self.assertNotIn(R["TRANSFER"], deck)
        self.assertIn(R["TRANSFER"], R["N"]["common"]())
        self.assertLess(deck.index("=A(RGINIT)"), deck.index(R["HOOK"]))
        self.assertIn("         L     15,=A(STOPENT)", R["HOOK"])
        self.assertIn("DD DSN=&&LBOUND(NC1TEST)", deck)
        for old, new in [(R["HOOK"], R["TRANSFER"]), ("*.LBOUND.SYSLMOD", "CBRCOMP"),
                         ("&&LBOUND(NC1TEST)", "PERM.LOAD(NC1TEST)"),
                         ("OBJ(BCPLMEM)", "OBJ(BCPLMAIN)")]:
            with self.assertRaises(ValueError):
                R["audit"](deck.replace(old, new, 1))

    def test_capture(self):
        info, g, *_ = example()
        rows = [[0xffffffff, *info]] + [[i, *g[i:i+10]] for i in range(0, 700, 10)]
        lines = ["NC1BIND " + "".join(f"{word:08X}" for word in row) for row in rows]
        self.assertEqual(R["snapshot"]("\n".join(lines)), (info, g))
        for bad in (lines[1:], lines[:-1], lines + lines[-1:], lines[::-1]):
            with self.assertRaises(ValueError):
                R["snapshot"]("\n".join(bad))

    def test_all_witnesses_and_startup(self):
        info, g, *args = example()
        R["verify"](info, g, *args)
        for slot in {0, 9, 10, 45, 52, 53, 54, 55, 310}.union(*R["C"]["WITNESS"].values()):
            bad = g.copy()
            bad[slot] += 4
            with self.subTest(slot=slot), self.assertRaises(ValueError):
                R["verify"](info, bad, *args)
        for index in range(10):
            bad = info.copy()
            bad[index] += 4
            with self.subTest(index=index), self.assertRaises(ValueError):
                R["verify"](bad, g, *args)
