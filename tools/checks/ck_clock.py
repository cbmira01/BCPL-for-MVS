#!/usr/bin/env python3
"""MVS Clock milestone (CK.0): host-side reader for Hercules log stamps and raw BCPLTIME readings.

Everything here is offline and read-only. It reads text files and prints; it never talks to Hercules, Docker
or MVS. Every time value it prints carries its source and a zone or "unknown" (rule K4).

  ck_clock.py log FILE [--from HH:MM:SS] [--to HH:MM:SS]
      Find the log lines that carry two stamps, "HH:MM:SS /HH.MM.SS", and report how far the second stamp
      (the MVS console time) is from the first (the Hercules log time, host side) on each line.
  ck_clock.py log FILE --outliers [N]
      Also print each line whose difference is more than 2 s from the commonest one (first N, default 20),
      with the two lines before it, so a stray value such as +0:49:46 can be placed in time.
  ck_clock.py samples FILE
      Decode a CK.2 sampling file (run-ck2-round-a): per sample the Hercules `clocks` TOD, the MVS `D T` local and
      UTC time, and the host UTC bracket; report guest minus host, its drift, and any pause.
  ck_clock.py report FILE [--host-before EPOCH] [--host-after EPOCH]
      Decode the "CK1 READ" lines printed by packaging/milestones/mvs-clock/ck1/ckclock.bcpl: raw STCK words,
      raw TIME DEC words, their difference, the spacing of readings, and (with a host bracket in UTC seconds
      since 1970) the guest clock minus the host clock.
  ck_clock.py tod HI LO        decode one raw STCK value (signed or unsigned 32-bit words)
  ck_clock.py time R0 R1       decode one raw TIME DEC pair
"""
from collections import Counter
from datetime import datetime, timedelta, timezone
from pathlib import Path
import argparse
import re
import sys

TOD_EPOCH = datetime(1900, 1, 1)
TOD_UNITS_PER_US = 4096            # bit 51 is one microsecond (System/370 Principles of Operation; clock.h)
DAY = 86400
STAMPS = re.compile(r"^\s*(?:\d{4}-\d\d-\d\d\s+)?(\d\d):(\d\d):(\d\d) / ?(\d{1,2})\.(\d\d)\.(\d\d)(?=\s|$)")
READ = re.compile(r"^CK1 READ (-?\d+) (-?\d+) (-?\d+) (-?\d+) (-?\d+) (-?\d+) (-?\d+) (-?\d+) (-?\d+)\s*$")
U32 = 0xFFFFFFFF


def u32(value):
    return int(value) & U32


def tod_datetime(hi, lo):
    """Raw STCK words to a naive datetime counted from 1900-01-01 (the TOD epoch); microsecond resolution."""
    value = (u32(hi) << 32) | u32(lo)
    return TOD_EPOCH + timedelta(microseconds=value // TOD_UNITS_PER_US)


def tod_seconds(hi, lo):
    value = (u32(hi) << 32) | u32(lo)
    return value / (TOD_UNITS_PER_US * 1_000_000)


def time_dec(r0, r1):
    """Raw TIME DEC registers. R0 is taken as packed hhmmsstt and R1 as 00yydddF: **unverified layout** for
    MVS 3.8 (CK.1 compares it with STCK). Returns None for a field that is not packed decimal."""
    t, d = f"{u32(r0):08X}", f"{u32(r1):08X}"
    if not t.isdigit() or not d[:7].isdigit() or d[7] not in "FCDfcd":
        return None
    out = dict(hh=int(t[0:2]), mm=int(t[2:4]), ss=int(t[4:6]), hundredths=int(t[6:8]),
               yy=int(d[2:4]), ddd=int(d[4:7]), raw=(t, d), lead=d[:2])
    if out["hh"] > 23 or out["mm"] > 59 or out["ss"] > 59:
        return None
    return out


def time_of_day(dt):
    return dt.hour * 3600 + dt.minute * 60 + dt.second + dt.microsecond / 1e6


def signed_diff(guest, host):
    """Seconds by which a guest time of day is ahead of a host time of day, folded into [-12h, 12h)."""
    return (guest - host + DAY // 2) % DAY - DAY // 2


def hms(seconds):
    sign = "-" if seconds < 0 else "+"
    s = abs(int(round(seconds)))
    return f"{sign}{s // 3600}:{s % 3600 // 60:02d}:{s % 60:02d}"


def log_pairs(lines, start=None, stop=None):
    """(line number, host seconds of day, guest seconds of day, text) for each line with both stamps."""
    rows = []
    for n, line in enumerate(lines, 1):
        m = STAMPS.match(line)
        if not m:
            continue
        h, g = (int(m[1]) * 3600 + int(m[2]) * 60 + int(m[3]), int(m[4]) * 3600 + int(m[5]) * 60 + int(m[6]))
        if (start is not None and h < start) or (stop is not None and h > stop):
            continue
        rows.append((n, h, g, line.rstrip()))
    return rows


def summarize_pairs(rows):
    """Count of each guest-minus-host difference, and a plain statement of what the spread means."""
    diffs = [signed_diff(g, h) for _, h, g, _ in rows]
    if not diffs:
        return dict(count=0, counts={}, verdict="no line with two stamps")
    counts = Counter(diffs)
    low, high = min(diffs), max(diffs)
    mode = counts.most_common(1)[0][0]
    spread = high - low
    if spread <= 2:
        verdict = (f"steady offset {hms(mode)} (mode) within {spread} s: consistent with two stamps taken "
                   "at slightly different moments, with no sign of drift in this sample")
    else:
        verdict = (f"offset varies from {hms(low)} to {hms(high)}: more than stamp timing; "
                   "look at the lines, the order in time, and the host clock")
    return dict(count=len(diffs), counts=dict(sorted(counts.items())), low=low, high=high, mode=mode,
                spread=spread, verdict=verdict)


def outliers(lines, limit=20, tolerance=2):
    """Lines whose difference is more than `tolerance` seconds from the commonest difference, with context."""
    rows = log_pairs(lines)
    if not rows:
        return []
    diffs = [signed_diff(g, h) for _, h, g, _ in rows]
    mode = Counter(diffs).most_common(1)[0][0]
    found = []
    for (n, h, g, text), d in zip(rows, diffs):
        if abs(d - mode) > tolerance:
            context = [f"{i}: {lines[i - 1].rstrip()}" for i in range(max(1, n - 2), n)]
            found.append((n, d, context, text))
            if len(found) >= limit:
                break
    return found


TOD_LINE = re.compile(r"HHC02274I tod = ([0-9A-F]{16})")
OFF_LINE = re.compile(r"HHC02274I off = ([0-9A-F]{16})")
IEE136 = re.compile(r"IEE136I LOCAL: TIME=(\d+)\.(\d+)\.(\d+) DATE=(\d{4})\.(\d{3})\s+UTC: TIME=(\d+)\.(\d+)\.(\d+) DATE=(\d{4})\.(\d{3})")
HEAD = re.compile(r"^SAMPLE (\d+) ([\d.]+) ([\d.]+) ([\d.]+) ([\d.]+)\s*$")
MARK = re.compile(r"^(PAUSE_START|PAUSE_END) ([\d.]+)\s*$")


def _julian(year, ddd, h, m, s):
    return datetime(int(year), 1, 1) + timedelta(days=int(ddd) - 1, hours=int(h), minutes=int(m), seconds=int(s))


def samples(lines):
    """Parse a sampling file. Returns (samples, marks). A sample without a TOD or D T line keeps None for it."""
    out, marks, cur = [], [], None
    for line in lines:
        m = HEAD.match(line)
        if m:
            cur = dict(n=int(m[1]), clocks=(float(m[2]), float(m[3])), dt=(float(m[4]), float(m[5])), tod=None,
                       off=None, local=None, utc=None)
            out.append(cur)
            continue
        m = MARK.match(line)
        if m:
            marks.append((m[1], float(m[2])))
            continue
        if cur is None:
            continue
        if (m := TOD_LINE.search(line)) and cur["tod"] is None:
            v = int(m[1], 16)
            cur["tod"] = tod_datetime(v >> 32, v & U32)
        elif (m := OFF_LINE.search(line)) and cur["off"] is None:
            cur["off"] = int(m[1], 16)
        elif (m := IEE136.search(line)) and cur["utc"] is None:
            g = m.groups()
            cur["local"] = _julian(g[3], g[4], g[0], g[1], g[2])
            cur["utc"] = _julian(g[8], g[9], g[5], g[6], g[7])
    return out, marks


def _host(epoch):
    return datetime.fromtimestamp(epoch, timezone.utc).replace(tzinfo=None)


def sample_report(rows, marks):
    """Guest minus host per sample, the drift over the run, and the pause if there was one."""
    report, series = [], []
    for r in rows:
        line = f"CK RESULT sample {r['n']}:"
        if r["tod"] is not None:
            mid = (r["clocks"][0] + r["clocks"][1]) / 2
            delta = (r["tod"] - _host(mid)).total_seconds()
            series.append((mid, delta))
            line += f" Hercules TOD minus host UTC {delta:+.3f} s (source Hercules clocks, host date -u; off={r['off']:016X})" \
                if r["off"] is not None else f" Hercules TOD minus host UTC {delta:+.3f} s"
        else:
            line += " no TOD line"
        if r["utc"] is not None:
            mid = (r["dt"][0] + r["dt"][1]) / 2
            line += (f"; MVS D T UTC minus host UTC {(r['utc'] - _host(mid)).total_seconds():+.1f} s, "
                     f"MVS local minus MVS UTC {hms((r['local'] - r['utc']).total_seconds())} (source MVS IEE136I)")
        report.append(line)
    if len(series) >= 2:
        deltas = [d for _, d in series]
        span = series[-1][0] - series[0][0]
        slope = (deltas[-1] - deltas[0]) / span * 1e6 if span > 0 else 0.0
        report.append(f"CK RESULT TOD minus host: min {min(deltas):+.3f} s, max {max(deltas):+.3f} s, "
                      f"first to last {deltas[-1] - deltas[0]:+.3f} s over {span:.0f} s host time (about {slope:+.1f} ppm)")
    locals_ = {hms((r["local"] - r["utc"]).total_seconds()) for r in rows if r["utc"] is not None}
    if locals_:
        report.append(f"CK RESULT MVS local minus MVS UTC seen: {', '.join(sorted(locals_))}")
    starts = [t for k, t in marks if k == "PAUSE_START"]
    ends = [t for k, t in marks if k == "PAUSE_END"]
    for a, b in zip(starts, ends):
        before = [(m, d) for m, d in series if m < a]
        after = [(m, d) for m, d in series if m > b]
        report.append(f"CK RESULT container pause of {b - a:.1f} s (host UTC {a:.1f} to {b:.1f})"
                      + (f"; TOD minus host before {before[-1][1]:+.3f} s" if before else "")
                      + (f", first sample after {after[0][1]:+.3f} s" if after else ""))
    if not rows:
        report.append("CK RESULT no SAMPLE line found")
    return report


def readings(lines):
    out = []
    for line in lines:
        m = READ.match(line)
        if m:
            k, hi1, lo1, cc1, r0, r1, hi2, lo2, cc2 = (int(x) for x in m.groups())
            out.append(dict(k=k, hi1=hi1, lo1=lo1, cc1=cc1, r0=r0, r1=r1, hi2=hi2, lo2=lo2, cc2=cc2))
    return out


def analyze(rows, host_before=None, host_after=None):
    """Report lines for the readings of one run. Statements are evidence classes, not conclusions."""
    report = []
    if not rows:
        return ["CK RESULT no CK1 READ line found (source: program output)"]
    first = tod_datetime(rows[0]["hi1"], rows[0]["lo1"])
    for r in rows:
        a, b = tod_datetime(r["hi1"], r["lo1"]), tod_datetime(r["hi2"], r["lo2"])
        t = time_dec(r["r0"], r["r1"])
        line = (f"CK RESULT read {r['k']}: STCK {a:%Y-%m-%d %H:%M:%S.%f} .. {b:%H:%M:%S.%f} "
                f"(source STCK, zone of the guest clock, unknown) cc={r['cc1']},{r['cc2']}")
        if t is None:
            line += f"; TIME DEC R0={u32(r['r0']):08X} R1={u32(r['r1']):08X} not packed decimal as assumed"
        else:
            tod = t["hh"] * 3600 + t["mm"] * 60 + t["ss"] + t["hundredths"] / 100
            offset = signed_diff(tod, time_of_day(a))
            line += (f"; TIME DEC {t['hh']:02d}:{t['mm']:02d}:{t['ss']:02d}.{t['hundredths']:02d} "
                     f"yy={t['yy']:02d} ddd={t['ddd']:03d} (source TIME DEC; layout unverified); "
                     f"TIME DEC minus STCK {hms(offset)} ({offset:+.2f} s)")
        report.append(line)
    for previous, r in zip(rows, rows[1:]):
        step = tod_seconds(r["hi1"], r["lo1"]) - tod_seconds(previous["hi1"], previous["lo1"])
        report.append(f"CK RESULT step {previous['k']}->{r['k']}: STCK advanced {step:.3f} s")
    span = tod_seconds(rows[-1]["hi2"], rows[-1]["lo2"]) - tod_seconds(rows[0]["hi1"], rows[0]["lo1"])
    report.append(f"CK RESULT span: STCK advanced {span:.3f} s over {len(rows)} readings")
    if host_before is not None:
        before = datetime.fromtimestamp(host_before, timezone.utc).replace(tzinfo=None)
        lag = (first - before).total_seconds()
        report.append(f"CK RESULT guest STCK of reading 0 minus host UTC before submit: {lag:.1f} s = {hms(lag)} "
                      "(includes submit and start latency: read it with the log lines of the job)")
        if host_after is not None:
            after = datetime.fromtimestamp(host_after, timezone.utc).replace(tzinfo=None)
            last = tod_datetime(rows[-1]["hi2"], rows[-1]["lo2"])
            report.append(f"CK RESULT guest STCK of the last reading minus host UTC after the job: "
                          f"{(last - after).total_seconds():.1f} s")
    return report


def _hms(text):
    h, m, s = (int(x) for x in text.split(":"))
    return h * 3600 + m * 60 + s


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    p = sub.add_parser("log")
    p.add_argument("file", type=Path)
    p.add_argument("--from", dest="start", type=_hms)
    p.add_argument("--to", dest="stop", type=_hms)
    p.add_argument("--outliers", nargs="?", const=20, type=int)
    p = sub.add_parser("samples")
    p.add_argument("file", type=Path)
    p = sub.add_parser("report")
    p.add_argument("file", type=Path)
    p.add_argument("--host-before", type=float)
    p.add_argument("--host-after", type=float)
    p = sub.add_parser("tod")
    p.add_argument("hi", type=lambda x: int(x, 0))
    p.add_argument("lo", type=lambda x: int(x, 0))
    p = sub.add_parser("time")
    p.add_argument("r0", type=lambda x: int(x, 0))
    p.add_argument("r1", type=lambda x: int(x, 0))
    args = ap.parse_args(argv)
    if args.cmd == "log":
        lines = args.file.read_text(errors="replace").splitlines()
        summary = summarize_pairs(log_pairs(lines, args.start, args.stop))
        print(f"CK RESULT log lines with two stamps: {summary['count']} (source: {args.file.name})")
        for diff, n in summary["counts"].items():
            print(f"CK RESULT   MVS stamp minus Hercules stamp {hms(diff)}: {n} lines")
        print(f"CK RESULT {summary['verdict']}")
        if args.outliers is not None:
            for n, d, context, text in outliers(lines, args.outliers):
                print(f"CK RESULT outlier {hms(d)} at line {n}:")
                for c in context:
                    print(f"    {c}")
                print(f"    {n}: {text}")
    elif args.cmd == "samples":
        rows, marks = samples(args.file.read_text(errors="replace").splitlines())
        for row in sample_report(rows, marks):
            print(row)
    elif args.cmd == "report":
        for row in analyze(readings(args.file.read_text(errors="replace").splitlines()),
                           args.host_before, args.host_after):
            print(row)
    elif args.cmd == "tod":
        print(f"{tod_datetime(args.hi, args.lo):%Y-%m-%d %H:%M:%S.%f} (TOD epoch 1900, zone unknown)")
    else:
        print(time_dec(args.r0, args.r1))
    return 0


if __name__ == "__main__":
    sys.exit(main())
