"""Synthetic offline reports and binary cards, never target evidence."""
from pathlib import Path
import runpy
import tempfile
import unittest

HERE = Path(__file__).parent
M = runpy.run_path(str(HERE / "run-ncc1-map"))
C = runpy.run_path(str(HERE / "check-ncc1-compiler"))
F = runpy.run_path(str(HERE / "test_ncc1_startup_build.py"))
card, sd = F["card"], F["sd"]


def item(name, kind, address=0):
    return (name.ljust(8).encode("cp037") + bytes([kind]) +
            address.to_bytes(3, "big") + bytes(3) + bytes([int(kind == 1)]))


def obj(name, slots, dependency="BCPLMAIN"):
    image = bytearray.fromhex("90ECD00C5840F00C07F4") + bytearray(46)
    rld = bytearray()
    for slot in sorted(slots):
        image.extend((4 * slot).to_bytes(4, "big"))
        rld.extend(b"\0\1\0\1\x0c" + len(image).to_bytes(3, "big"))
        image.extend((40).to_bytes(4, "big"))
    image[10:12] = len(image).to_bytes(2, "big")
    return (card("ESD", sd(name, len(image)) + item(dependency, 2)) +
            card("TXT", image[:48]) + card("TXT", image[48:], address=48) +
            card("RLD", rld) + card("END"))


def table(end=36):
    records = [card("ESD", sd("BCPLSTB", 40) + item("BSECBEG", 1) + item("BSECEND", 1, end))]
    for i, name in enumerate(C["TABLE"]):
        records.append(card("ESD", item(name, 2), esdid=i+2))
    records.append(card("TXT", bytes(36)))
    for i in range(9):
        records.append(card("RLD", bytes([0, i+2, 0, 1, 12, 0, 0, i*4])))
    return b"".join(records + [card("END")])


class Readiness(unittest.TestCase):
    def test_inputs_and_map_decks(self):
        self.assertEqual(list(C["inputs"]()), list(C["WITNESS"]))
        tasks = M["prepare"](M["N"]["CORE"]["load_config"]())
        self.assertEqual(list(tasks), ["NC1MAPB", "NC1MAPF"])
        for name, (deck, plan) in tasks.items():
            self.assertNotIn("NOMAP", deck)
            self.assertEqual("GLOBAL $( ABORT:112 $)" in deck, name == "NC1MAPF")
            self.assertEqual(plan["oracle"][0], 0 if name == "NC1MAPB" else 100)

    def test_map_qualification(self):
        body = ["LIMIT OF STACK 17448", "HIGH WATER MARK 1060", "BASE OF STACK 1000",
                "699 GLOBALS ALLOCATED", "G    1: G    3: G    4: G    5: G    6: G   11:",
                "G   78: G  310:", "MAP AND COUNTS FROM 400(000640) TO 600"]
        normal = ["NCC1 LIST HEADS PASS", *body, "NCC1 MAP RETURNED"]
        self.assertEqual(M["verify"]("NC1MAPB", normal), 60)
        selected = ["NCC1 HANDLERS DISTINCT", "NCC1 STANDARD SELECTED",
                    "STEP ABEND USER CODE 37", *body[:-1], "G  112:", body[-1]]
        self.assertEqual(M["verify"]("NC1MAPF", selected), 60)
        for line in normal:
            with self.assertRaises(ValueError):
                M["verify"]("NC1MAPB", [x for x in normal if x != line])
        for extra in ["STACK OVERFLOW", "G  112:", "GLOBAL ZERO CORRUPTED"]:
            with self.assertRaises(ValueError):
                M["verify"]("NC1MAPB", normal + [extra])

    def test_raw_decks(self):
        with tempfile.TemporaryDirectory() as tmp:
            folder = Path(tmp)
            for name, slots in C["WITNESS"].items():
                (folder / (name + ".obj")).write_bytes(obj(name, slots))
            stb = folder / "BCPLSTB.obj"
            stb.write_bytes(table())
            path = folder / "SYN.obj"
            self.assertEqual(C["inspect"](folder, True)[150], "SYN")
            good = path.read_bytes()
            alt = good.replace(bytes.fromhex("5840F00C"), bytes.fromhex("584F000C"))
            path.write_bytes(alt)
            self.assertEqual(C["inspect"](folder, False)[310], "Core Runtime")
            for bad in [alt, good[:-1], obj("SYN", {151}), obj("SYN", {150, 310}),
                        obj("SYN", {150, 1}), obj("SYN", {150}, "$LOAD$")]:
                path.write_bytes(bad)
                with self.assertRaises(ValueError):
                    C["inspect"](folder, True)
            path.write_bytes(good)
            stb.write_bytes(table(32))
            with self.assertRaises(ValueError):
                C["inspect"](folder, True)
