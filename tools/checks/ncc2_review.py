"""Explain FB80 differences without changing any retained input."""
from collections import Counter
import json
import re

from ncc2_fb80 import OBJ, number
from ncc2_compare import LA_SITES, la_encodings, la_sites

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
            and b[72:] == f"{section[:4]:<4}{rec:04}".encode("cp037")):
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
    if section != "BLIB" and tag == "TXT" and a[4:16] == b[4:16]:
        for pos, pair in LA_SITES.get(section, {}).items():
            off = pos - number(a[5:8])
            start = 16 + off
            if (0 <= off <= number(a[10:12])-4
                    and (a[start:start+4], b[start:start+4]) == la_encodings(pair)):
                known.update(dict.fromkeys((start+2, start+3), f"LA +{pos:04X}"))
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


def packed_tail(section, left, right):
    """Prove a change in RLD card boundaries including equal-length decks."""
    def read(raw, direct):
        if len(raw) % 80:
            raise ValueError("short deck")
        cards = [raw[i:i+80] for i in range(0, len(raw), 80)]
        first = next(i for i, c in enumerate(cards) if c[1:4].decode("cp037") == "RLD")
        entries = []
        for rec, card in enumerate(cards[first:], first+1):
            ident = f"{section[:4]:<4}{rec:04}" if direct else f"{rec:08}"
            if card[72:] != ident.encode("cp037"):
                raise ValueError("unexpected card ID")
            if rec == len(cards):
                if card[:4] != bytes.fromhex("02c5d5c4"):
                    raise ValueError("missing END")
                break
            if (card[:4] != bytes.fromhex("02d9d3c4") or card[4:10] != b"@"*6
                    or card[12:16] != b"@"*4):
                raise ValueError("unexpected RLD header")
            entries.extend(relocations(card))
        return first, Counter(entries), cards[-1]

    try:
        i, a, end = read(left, False)
        j, b, other = read(right, True)
    except (ValueError, StopIteration):
        return None
    if i != j or not a or a != b:
        return None
    allowed = fields(section, i+1, end, other)
    if any(end[n] != other[n] and n+1 not in allowed for n in range(72)):
        return None
    return i*80


def library_labels(unit, left, right, *, repaired=False):
    # COMPBLIB +04CE spans TXT records 23 and 24. Match complete
    # instructions by section address, retaining the original card columns.
    cells, labels = {}, {}
    for i in range(0, min(len(left), len(right)), 80):
        a, b = left[i:i+80], right[i:i+80]
        if (len(a) != 80 or len(b) != 80 or a[:16] != b[:16]
                or a[:4] != b"\x02" + "TXT".encode("cp037")):
            continue
        size = number(a[10:12])
        if not 0 < size <= 56:
            continue
        base = number(a[5:8])
        for j in range(size):
            pos = base+j
            if pos in cells:
                raise ValueError("duplicate library TXT address")
            cells[pos] = (i+16+j, a[16+j], b[16+j])
    for pos, pair in la_sites(unit, repaired).items():
        span = [cells.get(pos+j) for j in range(4)]
        if all(span) and tuple(bytes(c[k] for c in span) for k in (1, 2)) == la_encodings(pair):
            for j in (1, 2):
                labels[span[j][0]] = f"LA +{pos:04X}"
    return labels


def review(section, left, right, cross, *, repaired=False):
    library = section in ("BLIB", "COMPBLIB")
    sites = library_labels(section, left, right, repaired=repaired) if cross and library else {}
    if library:
        section = "BLIB"
    raw, unknown, counts = [], [], Counter()
    tail = packed_tail(section, left, right) if cross else None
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
            if tail is not None and len(left) != len(right) and i >= tail:
                counts["RLD repacking and shifted END"] += 1
            elif i+j in sites:
                counts[sites[i+j]] += 1
            elif j+1 in labels:
                counts[labels[j+1]] += 1
            elif (tail is not None and tail <= i < len(left)-80
                  and (j in (10, 11) or 16 <= j < 72)):
                counts["RLD packing across cards"] += 1
            else:
                unknown.append(raw[-1])
    return raw, dict(counts), unknown


def report_differences(section, files, folder, *, repaired=False):
    failures, results = [], {}
    for pair in PAIRS:
        a, b = pair.split("-")
        x, y = files["OBJ"+a], files["OBJ"+b]
        raw, counts, unknown = review(section, x, y, a[0] == b[0], repaired=repaired)
        (folder / f"{pair}.json").write_text(json.dumps(raw, indent=2))
        results[pair] = raw
        print(pair, "raw bytes differing", len(raw), counts, "unexplained", len(unknown))
        if "RLD repacking and shifted END" in counts:
            print(pair, "verified RLD multiset, IDs and END, deck records", len(x)//80, len(y)//80)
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
