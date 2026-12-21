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
