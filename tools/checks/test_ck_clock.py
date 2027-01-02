"""Offline checks for the MVS Clock reader (CK.0). Expected values come from the architecture constants and from
log lines the owner pasted, not from the reader's own output."""
from datetime import datetime, timezone
from pathlib import Path
import runpy
import unittest

HERE = Path(__file__).resolve().parent
K = runpy.run_path(str(HERE / "ck_clock.py"))


def words(dt):
    """Independent encoding: microseconds since 1900 times 4096, split in two 32-bit words."""
    us = int((dt - datetime(1900, 1, 1)).total_seconds()) * 1_000_000
    value = us * 4096
    return value >> 32, value & 0xFFFFFFFF


class TodTests(unittest.TestCase):
    def test_architecture_constant_for_the_unix_epoch(self):
        # Hercules clock.h: TOD_1970 = 0x7D91048BCA000000 is the TOD value of 1970-01-01 00:00:00.
        self.assertEqual(K["tod_datetime"](0x7D91048B, 0xCA000000), datetime(1970, 1, 1))

    def test_signed_words_are_accepted(self):
        self.assertEqual(K["tod_datetime"](0x7D91048B, 0xCA000000 - 2**32), datetime(1970, 1, 1))

    def test_round_trip_of_a_recent_date(self):
        when = datetime(2027, 1, 2, 12, 10, 37)
        self.assertEqual(K["tod_datetime"](*words(when)), when)

    def test_one_second_and_one_microsecond(self):
        hi, lo = words(datetime(2000, 1, 1, 0, 0, 1))
        self.assertAlmostEqual(K["tod_seconds"](hi, lo) - K["tod_seconds"](*words(datetime(2000, 1, 1))), 1.0)
        self.assertEqual(K["tod_datetime"](0, 4096).microsecond, 1)


class TimeDecTests(unittest.TestCase):
    def test_packed_fields(self):
        t = K["time_dec"](0x12345678, 0x0027001F)
        self.assertEqual((t["hh"], t["mm"], t["ss"], t["hundredths"], t["yy"], t["ddd"]), (12, 34, 56, 78, 27, 1))

    def test_not_decimal_or_out_of_range_is_refused(self):
        self.assertIsNone(K["time_dec"](0x1A000000, 0x0027001F))
        self.assertIsNone(K["time_dec"](0x25000000, 0x0027001F))
        self.assertIsNone(K["time_dec"](0x12000000, 0x0027001A))


class LogTests(unittest.TestCase):
    OWNER_LINES = [
        "16:48:07 /17.48.06 STC  274  $HASP100 EMBSTC ON STCINRDR",
        "  22:31:15 /23.31.15 JOB  357  $HASP100 JESGTEST ON READER1     ASM LINK GO",
        "  22:31:17 /23.31.17 JOB  357  $HASP000 JESGTEST EXECUTING A PRIO  4 TK5R",
        "15:20:00 /16.19.59           $HASP000 NO ACTIVE JOBS",
        "HHC01603I some hercules line without two stamps",
        "2027-01-01 22:31:15 /23.31.15 JOB  357  with a date in front",
    ]

    def test_pairs_found(self):
        rows = K["log_pairs"](self.OWNER_LINES)
        self.assertEqual([r[0] for r in rows], [1, 2, 3, 4, 6])

    def test_differences_of_the_owner_lines(self):
        diffs = [K["signed_diff"](g, h) for _, h, g, _ in K["log_pairs"](self.OWNER_LINES)]
        self.assertEqual(diffs, [3599, 3600, 3600, 3599, 3600])

    def test_spread_of_one_second_is_called_steady(self):
        s = K["summarize_pairs"](K["log_pairs"](self.OWNER_LINES))
        self.assertEqual((s["count"], s["mode"], s["spread"]), (5, 3600, 1))
        self.assertIn("steady", s["verdict"])

    def test_a_real_change_is_not_called_steady(self):
        rows = K["log_pairs"](["10:00:00 /11.00.00 a", "11:00:00 /12.00.10 b", "12:00:00 /13.00.30 c"])
        self.assertNotIn("steady", K["summarize_pairs"](rows)["verdict"])

    def test_midnight_folds_both_ways(self):
        self.assertEqual(K["signed_diff"](3599, 23 * 3600 + 3599), 3600)
        self.assertEqual(K["signed_diff"](23 * 3600, 0), -3600)

    def test_window_filter(self):
        rows = K["log_pairs"](self.OWNER_LINES, start=22 * 3600, stop=23 * 3600)
        self.assertEqual(len(rows), 3)

    def test_empty_log(self):
        self.assertEqual(K["summarize_pairs"]([])["count"], 0)


class ReportTests(unittest.TestCase):
    def lines(self, shift_hours=0):
        out = []
        base = datetime(2027, 1, 2, 13, 0, 0)
        for k in range(3):
            moment = base.replace(second=2 * k)
            a, b = words(moment), words(moment.replace(microsecond=5))
            t = moment.replace(hour=(moment.hour + shift_hours) % 24)
            r0 = int(f"{t.hour:02d}{t.minute:02d}{t.second:02d}00", 16)
            r1 = int(f"0027{2:03d}F", 16)
            sg = lambda x: x - 2**32 if x >= 2**31 else x
            out.append(f"CK1 READ {k} {sg(a[0])} {sg(a[1])} 0 {sg(r0)} {r1} {sg(b[0])} {sg(b[1])} 0")
        return out

    def test_readings_parse_and_steps(self):
        rows = K["readings"](self.lines() + ["other line"])
        self.assertEqual(len(rows), 3)
        text = "\n".join(K["analyze"](rows))
        self.assertIn("STCK advanced 2.000 s", text)
        self.assertIn("TIME DEC minus STCK +0:00:00", text)

    def test_time_dec_a_zone_away_from_stck_shows_as_offset(self):
        text = "\n".join(K["analyze"](K["readings"](self.lines(shift_hours=1))))
        self.assertIn("TIME DEC minus STCK +1:00:00", text)

    def test_host_bracket(self):
        rows = K["readings"](self.lines())
        before = datetime(2027, 1, 2, 12, 0, 0, tzinfo=timezone.utc).timestamp()
        text = "\n".join(K["analyze"](rows, before, before + 60))
        self.assertIn("minus host UTC before submit: 3600.0 s", text)

    def test_no_readings_is_said(self):
        self.assertIn("no CK1 READ line", K["analyze"]([])[0])


if __name__ == "__main__":
    unittest.main()
