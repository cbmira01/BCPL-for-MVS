"""Independent System/370 short hexadecimal floating-point reference model (CBR.6).

Pure Python integer arithmetic; no host floating point. It models the
truncating (non-rounding) behavior of AE/SE/ME/DE and the CG370 FLOAT and
FIX instruction sequences. Exponent overflow and underflow are rejected
because the probe avoids them. The model is a hypothesis about the
hardware until the MVS probe confirms it.
"""

from fractions import Fraction

VALS = (0x00000000, 0x41100000, 0xC1100000, 0x40800000, 0xC0800000,
        0x41200000, 0x41A00000, 0x40199999, 0x40555555, 0x413243F6,
        0xC13243F6, 0x42FF0000, 0x40100000, 0x41100001, 0x41FFFFFF,
        0x3E123456, 0x45123456)
INTS = (0, 1, -1, 16, 255, -255, 65535, 16777215, 16777216, 16777217,
        33554433, 2147483647, -2147483648, 305419896, -305419896,
        123456789)
FIXV = (0x41100000, 0x41280000, 0xC1280000, 0x40800000, 0xC0800000,
        0x40FFFFFF, 0xC0FFFFFF, 0x413243F6, 0xC13243F6, 0x42FF0000,
        0x47FFFFFF, 0x487FFFFF, 0x48800000, 0xC8800000, 0x49100000,
        0x00000000, 0x3E123456)
FIX_CONSTANT = (0, 0x4F, 0x08000000000000)  # X'4F08000000000000', 2**55


def unpack(bits):
    return bits >> 31, (bits >> 24) & 0x7F, bits & 0xFFFFFF


def pack(sign, exp, frac):
    if not 0 <= exp <= 127:
        raise ValueError("exponent overflow or underflow in model")
    return (sign << 31) | (exp << 24) | frac


def add(a, b, digits):
    """Normalized add of (sign, exp, fraction) with one guard digit."""
    (sa, ea, fa), (sb, eb, fb) = a, b
    if ea < eb:
        (sa, ea, fa), (sb, eb, fb) = (sb, eb, fb), (sa, ea, fa)
    fa <<= 4
    fb = (fb << 4) >> (4 * (ea - eb))
    if sa == sb:
        total, sign = fa + fb, sa
    else:
        total, sign = fa - fb, sa
        if total < 0:
            total, sign = -total, sb
    if total == 0:
        return 0, 0, 0
    exp = ea
    if total >= 16 ** (digits + 1):
        total >>= 4
        exp += 1
    else:
        while total < 16 ** digits:
            total <<= 4
            exp -= 1
    return sign, exp, total >> 4


def prenormalize(exp, frac, digits):
    while frac < 16 ** (digits - 1):
        frac <<= 4
        exp -= 1
    return exp, frac


def multiply(a, b, digits=6):
    (sa, ea, fa), (sb, eb, fb) = a, b
    if fa == 0 or fb == 0:
        return 0, 0, 0
    ea, fa = prenormalize(ea, fa, digits)
    eb, fb = prenormalize(eb, fb, digits)
    product, exp = fa * fb, ea + eb - 64
    if product < 16 ** (2 * digits - 1):
        product <<= 4
        exp -= 1
    return sa ^ sb, exp, product >> (4 * digits)


def divide(a, b, digits=6):
    (sa, ea, fa), (sb, eb, fb) = a, b
    if fb == 0:
        raise ZeroDivisionError("model: divide by zero")
    if fa == 0:
        return 0, 0, 0
    ea, fa = prenormalize(ea, fa, digits)
    eb, fb = prenormalize(eb, fb, digits)
    exp = ea - eb + 64
    if fa < fb:
        quotient = fa * 16 ** digits // fb
    else:
        quotient = fa * 16 ** (digits - 1) // fb
        exp += 1
    return sa ^ sb, exp, quotient


def value(bits):
    sign, exp, frac = unpack(bits)
    return (-1 if sign else 1) * Fraction(frac) * Fraction(16) ** (exp - 64 - 6)


def float_op(x):
    """CGFLOAT: returns (short result, low word of the long register)."""
    sign = (x >> 31) & 1
    magnitude = (1 << 31) if x == -(1 << 31) else abs(x)
    if magnitude == 0:
        return 0, 0
    exp, frac = 0x4E, magnitude
    while frac < 16 ** 13:
        frac <<= 4
        exp -= 1
    return pack(sign, exp, frac >> 32), frac & 0xFFFFFFFF


def fix_op(bits):
    """CGFIX: returns (low word, high word) of the stored long result."""
    sign, exp, frac = unpack(bits)
    s, e, f = add((sign, exp, frac << 32) if frac else (0, 0, 0),
                  FIX_CONSTANT, 14)
    return f & 0xFFFFFFFF, pack(s, e, f >> 32)


def short_add(a, b, negate=False):
    (sa, ea, fa), (sb, eb, fb) = unpack(a), unpack(b)
    return pack(*add((sa, ea, fa), (sb ^ (1 if negate else 0), eb, fb), 6))


def expected_records():
    """Records in the exact order the assembler probe emits them."""
    rows = []
    for x in INTS:
        short, low = float_op(x)
        rows.append(("FLT", x & 0xFFFFFFFF, None, short, low))
    for bits in FIXV:
        low, high = fix_op(bits)
        rows.append(("FIX", bits, None, low, high))
    for a in VALS:
        for b in VALS:
            rows.append(("ADD", a, b, short_add(a, b), None))
            rows.append(("SUB", a, b, short_add(a, b, True), None))
            rows.append(("MUL", a, b, pack(*multiply(unpack(a), unpack(b))), None))
            if b != 0:
                rows.append(("DIV", a, b, pack(*divide(unpack(a), unpack(b))), None))
            va, vb = value(a), value(b)
            rows.append(("CMP", a, b, 0 if va == vb else (1 if va < vb else 2), None))
    for a in VALS:
        rows.append(("NEG", a, None, a ^ 0x80000000, None))
        rows.append(("ABS", a, None, a & 0x7FFFFFFF, None))
    return rows


def fadd(a, b):
    return short_add(a, b)


def fsub(a, b):
    return short_add(a, b, True)


def fmul(a, b):
    return pack(*multiply(unpack(a), unpack(b)))


def fdiv(a, b):
    return pack(*divide(unpack(a), unpack(b)))


def signed(word):
    return word - (1 << 32) if word & 0x80000000 else word


TUPLES = ((0x41100000, 0x41200000, 0x41300000, 0x41400000),
          (0x40800000, 0xC1200000, 0x41A00000, 0x40555555),
          (0x413243F6, 0x40199999, 0xC1100000, 0x42FF0000))
RECURSION_DEPTH = 12


def native_records():
    """Expected output of the two native BCPL programs, in print order.

    FLOAT and FIX print only what BCPL can observe: the short result or
    the integer. CMV is the value-context comparison bit mask.
    """
    ops = []
    for row in expected_records():
        op, a, b, r1, r2 = row
        ops.append((op, a, b, r1, None))
        if op == "CMP":
            va, vb = value(a), value(b)
            mask = ((1 if va == vb else 0) | (2 if va < vb else 0) | (4 if va > vb else 0)
                    | (8 if va <= vb else 0) | (16 if va >= vb else 0)
                    | (32 if va != vb else 0))
            ops.append(("CMV", a, b, mask, None))
    exps = []
    for k, (a, b, c, d) in enumerate(TUPLES):
        exps.append(("EX1", k, None,
                     fadd(fmul(fadd(a, b), fsub(c, d)), fsub(fmul(a, c), fmul(b, d))), None))
        exps.append(("EX2", k, None,
                     fdiv(fadd(fmul(fadd(a, b), fadd(c, d)),
                               fmul(fsub(a, b), fsub(c, d))),
                          fadd(fmul(a, b), fmul(c, d))), None))
        exps.append(("EX3", k, None,
                     fadd(a, fmul(b, fadd(c, fmul(d, fadd(a, fmul(b, fadd(c, d))))))), None))
        exps.append(("EX4", k, None, fix_op(fadd(fmul(a, b), fmul(c, d)))[0], None))
        fa, fb = float_op(signed(fix_op(a)[0]))[0], float_op(signed(fix_op(b)[0]))[0]
        exps.append(("EX5", k, None, fadd(fa, fmul(fb, c)), None))
    x = 0
    for n in range(RECURSION_DEPTH, 0, -1):
        x = fadd(x, float_op(n)[0])
    exps.append(("EX6", RECURSION_DEPTH, None, x, None))
    return {"OPS": ops, "EXP": exps}


def self_test():
    """Offline sanity checks against independently known hexadecimal values."""
    known = {0: 0, 1: 0x41100000, -1: 0xC1100000, 16: 0x42100000,
             255: 0x42FF0000, 65535: 0x44FFFF00, 16777216: 0x47100000}
    for integer, bits in known.items():
        assert float_op(integer)[0] == bits, (integer, hex(float_op(integer)[0]))
    one, two, half = 0x41100000, 0x41200000, 0x40800000
    assert short_add(one, one) == two
    assert short_add(two, one, True) == one
    assert pack(*multiply(unpack(half), unpack(two))) == one
    assert pack(*divide(unpack(one), unpack(two))) == half
    assert pack(*divide(unpack(one), unpack(0x41300000))) == 0x40555555
    assert fix_op(0x41280000)[0] == 2 and fix_op(0xC1280000)[0] == 0xFFFFFFFE
    assert fix_op(0xC0800000)[0] == 0 and fix_op(0x40FFFFFF)[0] == 0
    assert fix_op(0x48800000)[0] == 0x80000000
    assert len(expected_records()) > 1000
    native = native_records()
    assert len(native["OPS"]) == len(expected_records()) + len(VALS) ** 2
    assert len(native["EXP"]) == 16
    return len(expected_records())


if __name__ == "__main__":
    print(f"model self-test passed; {self_test()} probe records")
