"""Strict single named BCPL section reader for binary FB80 decks."""
from collections import Counter
from hashlib import sha256
from pathlib import Path
import runpy

from ncc2_compare import Section, Relocation, differences, la_sites, la_encodings

OBJ = runpy.run_path(str(Path(__file__).with_name("run-cbr5-object")))
number, require = OBJ["number"], OBJ["require"]
OLD = (
    ("ncc1-first-t2rvog1v/NC1FIRST", "3abee611e4530ccd47c5925c59816d6b5c1ce990eb22aab458cb7c9c3c1c4ef3"),
    ("ncc1-direct-5ar8qw6e/NC1DIR", "baa09f0feffa4daec4577e04e698563f93f459b30a20399d153f40b0365262c1"),
)


def decode(raw):
    require(raw and len(raw) % 80 == 0, "empty or truncated FB80 deck")
    cards = [raw[i:i+80] for i in range(0, len(raw), 80)]
    order = ("ESD", "TXT", "RLD", "END")
    tags = [c[1:4].decode("cp037") for c in cards]
    require(all(c[0] == 2 for c in cards) and set(tags) <= set(order)
            and tags == sorted(tags, key=order.index) and tags.count("END") == 1
            and "TXT" in tags and "ESD" in tags, "bad object framing or order")
    symbols, data, relocs = {}, {}, []
    sid = None
    for i, (tag, card) in enumerate(zip(tags, cards), 1):
        key = number(card[14:16])
        if tag == "END":
            break
        count = number(card[10:12])
        require(0 < count <= 56, f"record {i}: bad {tag} count")
        body = card[16:16+count]
        if tag == "ESD":
            require(1 not in body[8::16], "LD not supported in this profile")
            for index, (name, kind, base, size) in OBJ["esd_entries"](card, body):
                require(index and index not in symbols and name and name not in symbols.values()
                        and kind in (0, 2), f"record {i}: invalid or unsupported ESD")
                symbols[index] = name
                if kind == 0:
                    require(sid is None and base == 0, "expected one zero-origin SD")
                    sid, length = index, size
        elif tag == "TXT":
            start = number(card[5:8])
            require(key == sid, f"record {i}: wrong TXT section")
            for pos, byte in enumerate(body, start):
                require(pos not in data, f"overlapping TXT at {pos:X}")
                data[pos] = byte
        else:
            for ref, section, flag, pos in OBJ["relocation_entries"](body):
                require(ref in symbols and section == sid and flag < 16,
                        f"record {i}: bad RLD identifier or unsupported relocation")
                relocs.append(Relocation(pos, symbols[ref], 1 + (flag >> 2), -1 if flag & 2 else 1))
    end = cards[-1]
    if end[28] == 0:
        extra = number(end[29:32])
        require(not length or not extra or length == extra, "conflicting SD and END lengths")
        length = length or extra
    entry = None
    if end[5:8] != bytes([0x40])*3 or end[14:16] != bytes([0x40])*2:
        require(end[5:8] != bytes([0x40])*3 and number(end[14:16]) == sid, "invalid END entry")
        entry = number(end[5:8])
    section = Section(symbols[sid], length, data, tuple(relocs), entry)
    section.relocated(dict.fromkeys(symbols.values(), 0))
    return section, sorted(name for key, name in symbols.items() if key != sid)


def empty(raw, direct):
    section, refs = decode(raw)
    require(section.name == "NCCEMPTY" and section.length == len(section.data) == 120
            and refs == ["BCPLMAIN"] and section.entry is None, "NCCEMPTY inventory differs")
    image = bytes(section.data[i] for i in range(120))
    OBJ["check_prefix"](image, direct=direct)
    require(Counter(section.relocations) == Counter([Relocation(12, "BCPLMAIN", 4, 1),
                                                     Relocation(116, "NCCEMPTY", 4, 1)])
            and image[12:16] == bytes(4) and image[112:] == bytes.fromhex("0000000400000034"),
            "NCCEMPTY relocation or export differs")
    return section


def compare(a, b, cross, *, unit=None, repaired=False):
    key = unit or a.name
    require(a.name == ("BLIB" if key == "COMPBLIB" else key), "wrong comparison unit")
    rows = differences(a, b, {a.name: 0x10000, "BCPLMAIN": 0x20000})
    allowed = [(a.name, kind, i, old, new) for kind in ("TXT", "relocated")
               for i, old, new in ((5, 0x4f, 0x40), (6, 0, 0xf0))]
    if cross and la_sites(key, repaired):
        # Require each differing instruction in full, with no relocation
        # touching it. Check both original and relocated bytes below.
        for pos, pair in la_sites(key, repaired).items():
            before, after = la_encodings(pair)
            span = range(pos, pos+4)
            if (all(a.data.get(i) == before[i-pos] and b.data.get(i) == after[i-pos] for i in span)
                    and not any(r.offset < pos+4 and r.offset+r.width > pos
                                for sec in (a, b) for r in sec.relocations)):
                allowed.extend((a.name, kind, pos+i, before[i], after[i])
                               for kind in ("TXT", "relocated") for i in (1, 2))
            elif repaired and key in ("BLIB", "COMPBLIB"):
                raise ValueError(f"{key} missing or relocated LA +{pos:04X}")
        allowed.sort(key=lambda row: (row[1], row[2]))
    require(not rows or (cross and rows == allowed), f"unexplained differences: {rows}")
    return rows


def replay(root):
    sections = []
    for direct, (folder, digest) in enumerate(OLD):
        raw = (root / folder / "NCCEMPTY.obj").read_bytes()
        require(sha256(raw).hexdigest() == digest, f"JOB {599+direct}: retained deck differs")
        sections.append(empty(raw, bool(direct)))
    require(compare(*sections, True), "expected historical RX difference")
    print("PASS JOB 599/600 hashes, inventory, relocations and RX difference at NCCEMPTY+05/+06")
