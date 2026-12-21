"""Explain FB80 differences without changing any retained input."""
from collections import Counter
import json
import re

from ncc2_fb80 import OBJ, number

PAIRS = ("IT-NT", "ID-ND", "IT-ID", "NT-ND")


def relocations(card):
    size = number(card[10:12])
    if not 0 < size <= 56 or card[16+size:72] != b"@" * (56-size):
        raise ValueError("bad RLD extent or padding")
    return [(ref, sid, flag & ~1, pos) for ref, sid, flag, pos
            in OBJ["relocation_entries"](card[16:16+size])]


def fields(section, rec, a, b):
    """Recognize only witnessed, directional transformations."""
    known = {}
    if len(a) != 80 or len(b) != 80 or a[:4] != b[:4]:
        return known
    if (a[72:] == f"{rec:08}".encode("cp037")
            and b[72:] == f"{section[:4]}{rec:04}".encode("cp037")):
        known.update(dict.fromkeys(range(73, 77), "card ID"))
    tag = a[1:4].decode("cp037")
    if tag == "ESD" and a[32:41] == b[32:41] == "BCPLMAIN".encode("cp037")+bytes([2]):
        if a[45:48] == b"@@@" and b[45:48] == bytes(3):
            known.update(dict.fromkeys(range(46, 49), "ER length"))
    if (tag == "ESD" and section == "NC2CALLR" and a[10:12] == b[10:12] == bytes([0, 48])
            and a[48:57] == b[48:57] == "NC2MATHX".encode("cp037")+bytes([2])
            and a[61:64] == b"@@@" and b[61:64] == bytes(3)):
        known.update(dict.fromkeys(range(62, 65), "NEEDS ER length"))
    if tag == "TXT" and a[5:8] == b[5:8] == bytes(3):
        if a[20:24].hex() == "584f000c" and b[20:24].hex() == "5840f00c":
            known.update({22: "RX +05/+06", 23: "RX +05/+06"})
    if tag == "END" and b[32:52] == b"@" * 20:
        if re.fullmatch(r"15741SC103 0201[0-9]{5}", a[32:52].decode("cp037")):
            known.update(dict.fromkeys(range(33, 53), "IFOX ID/date"))
    if tag == "RLD":
        try:
            entries = relocations(a)
            if entries == relocations(b):
                known.update(dict.fromkeys([11, 12, *range(17, 73)], "RLD packing"))
        except ValueError:
            pass  # Keep differences unclassified. The section decoder also checks RLD.
    return known


def review(section, left, right, cross):
    raw, unknown, counts = [], [], Counter()
    for i in range(0, max(len(left), len(right)), 80):
        a, b = left[i:i+80], right[i:i+80]
        if a == b:
            continue
        rec = i//80 + 1
        labels = fields(section, rec, a, b) if cross else {}
        for j in range(max(len(a), len(b))):
            x, y = a[j:j+1], b[j:j+1]
            if x == y:
                continue
            raw.append((rec, j+1, x.hex(), y.hex()))
            if j+1 in labels:
                counts[labels[j+1]] += 1
            else:
                unknown.append(raw[-1])
    return raw, dict(counts), unknown


def report_differences(section, files, folder):
    failures, results = [], {}
    for pair in PAIRS:
        a, b = pair.split("-")
        x, y = files["OBJ"+a], files["OBJ"+b]
        raw, counts, unknown = review(section, x, y, a[0] == b[0])
        (folder / f"{pair}.json").write_text(json.dumps(raw, indent=2))
        results[pair] = raw
        print(pair, "raw bytes differing", len(raw), counts, "unexplained", len(unknown))
        if counts.get("RLD packing"):
            for i in range(0, len(x), 80):
                card, other = x[i:i+80], y[i:i+80]
                if (card[1:4] == "RLD".encode("cp037") and card[:72] != other[:72]
                        and fields(section, i//80+1, card, other).get(12) == "RLD packing"):
                    print(pair, "RLD record", i//80+1, "body lengths",
                          number(card[10:12]), number(other[10:12]),
                          "ref/section/flag/offset",
                          [f"{ref}/{sid}/{flag:02X}/+{pos:06X}"
                           for ref, sid, flag, pos in relocations(card)])
        if unknown:
            failures.append(f"{pair} unexplained object differences")
            for rec, col, old, new in unknown:
                print(pair, f"R{rec} C{col} {old} -> {new}")
            for rec in sorted({item[0] for item in unknown}):
                for key, deck in ((a, x), (b, y)):
                    print(key, rec, deck[(rec-1)*80:rec*80].hex())
    print("Cross-path difference lists identical:", results["IT-ID"] == results["NT-ND"])
    x, y = files["SRCIT"], files["SRCNT"]
    for i in range(0, max(len(x), len(y)), 80):
        a, b = x[i:i+80], y[i:i+80]
        if a != b:
            print("CODE record", i//80+1, "columns",
                  [j+1 for j in range(80) if a[j:j+1] != b[j:j+1]])
            for key, card in (("IT", a), ("NT", b)):
                print(key, repr(card.decode("cp037")), card.hex())
    return failures
