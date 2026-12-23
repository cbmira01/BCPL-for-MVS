"""Compare decoded, section-relative bytes and ordinary address relocations."""
from collections import Counter
from dataclasses import dataclass


@dataclass(frozen=True)
class Relocation:
    offset: int
    target: str
    width: int
    sign: int


@dataclass
class Section:
    name: str
    length: int
    data: dict[int, int]
    relocations: tuple[Relocation, ...]
    entry: int | None = None

    def relocated(self, origins):
        image = self.data.copy()
        if self.length <= 0 or any(not 0 <= i < self.length or not 0 <= b <= 255
                                   for i, b in image.items()):
            raise ValueError("invalid section extent or byte")
        if self.entry is not None and self.entry not in image:
            raise ValueError("undefined entry")
        fields = {}
        for r in self.relocations:
            if r.width not in (1, 2, 3, 4) or r.sign not in (-1, 1) or r.target not in origins:
                raise ValueError(f"invalid relocation or missing origin: {r}")
            positions = range(r.offset, r.offset + r.width)
            for i in positions:
                if i not in image or fields.setdefault(i, positions) != positions:
                    raise ValueError(f"undefined or partially overlapping field: {r}")
            value = int.from_bytes(bytes(image[i] for i in positions), "big")
            value = (value + r.sign * origins[r.target]) % (1 << (8 * r.width))
            image.update(zip(positions, value.to_bytes(r.width, "big")))
        return image


def differences(left, right, origins):
    """Return all differences. None denotes an undefined byte or absent item."""
    if left.name != right.name:
        raise ValueError("pair sections by name before comparison")
    images = left.relocated(origins), right.relocated(origins)
    rows = []
    for field in ("length", "entry"):
        a, b = getattr(left, field), getattr(right, field)
        if a != b:
            rows.append((left.name, field, None, a, b))
    a, b = Counter(left.relocations), Counter(right.relocations)
    for item in a.keys() | b.keys():
        if a[item] != b[item]:
            rows.append((left.name, "RLD", item.offset, item, (a[item], b[item])))
    for kind, a, b in (("TXT", left.data, right.data), ("relocated", *images)):
        for i in a.keys() | b.keys():
            if a.get(i) != b.get(i):
                rows.append((left.name, kind, i, a.get(i), b.get(i)))
    return sorted(rows, key=lambda row: (row[1], row[2], repr(row[3])))


# JOBs 614, 616 and 617. Exact section-relative LA pairs, IFOX then CG370.
LA_SITES = {
    "COMPBLIB": {pos: ("41720710", "41702710") for pos in (0x4CE, 0xCD2)},
    "BLIB": {pos: ("41720710", "41702710") for pos in (0x4B0, 0xC8C)},
    "SYN": {0x456: ("41720710", "41702710"), 0x4A0: ("41720710", "41702710")},
    "LEX": {0x126C: ("41720711", "41702711")},
    "TRNA": {0x08C: ("41720710", "41702710")},
    "CGC": {0xF44: ("41710000", "41701000")},
}


# Only the second LA moved after the MAPSTORE module-prefix repair.
REPAIRED_LIBRARY_SITES = {
    "COMPBLIB": {pos: ("41720710", "41702710") for pos in (0x4CE, 0xCE4)},
    "BLIB": {pos: ("41720710", "41702710") for pos in (0x4B0, 0xC9E)},
}


def la_sites(unit, repaired):
    if repaired and unit in REPAIRED_LIBRARY_SITES:
        return REPAIRED_LIBRARY_SITES[unit]
    return LA_SITES.get(unit, {})


def la_encodings(pair):
    return bytes.fromhex(pair[0]), bytes.fromhex(pair[1])


def check_code(section, files):
    """Return the reviewed representation difference, or None for identity."""
    it, nt = files["SRCIT"], files["SRCNT"]
    if not it or len(it) % 80 or len(it) != len(nt):
        raise ValueError("invalid or unequal CODE extents")
    if it == nt:
        return None

    cases = {"NC2FLOAT": (139, 122, 609), "LEX": (2113, 2066, 614),
             "CGD": (2077, 2005, 617)}
    count, record, job = cases.get(section, (0, 0, 0))
    # Match whole CP037 records including leading and trailing
    # blanks. Never normalize the decks or relax either binary comparison.
    start = (record - 1) * 80
    end = start + 80
    if (record and len(it) == count * 80
            and it[:start] == nt[:start] and it[end:] == nt[end:]
            and it[start:end] == " DC X'80000000'".ljust(80).encode("cp037")
            and nt[start:end] == " DC F'-2147483648'".ljust(80).encode("cp037")
            and files["OBJIT"] and files["OBJIT"] == files["OBJNT"]
            and files["OBJID"] and files["OBJID"] == files["OBJND"]):
        return f"{section} CODE record {record}: IT X'80000000' vs NT F'-2147483648' (JOB {job})"
    raise ValueError("CODE differs, inspect SRCIT and SRCNT")
