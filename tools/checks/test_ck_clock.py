"""Offline checks for the MVS Clock reader (CK.0). Expected values come from the architecture constants and from
log lines the owner pasted, not from the reader's own output."""
from datetime import datetime, timedelta, timezone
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

    def test_hour_below_ten_is_printed_with_a_space_and_still_counts(self):
        # Lines from the owner's log, 1 to 3 January 2027: MVS pads the hour with a blank, not a zero.
        rows = K["log_pairs"](["23:57:03 / 0.57.02          *IEE362A SMF ENTER DUMP FOR SYS1.MANX ON TK5RES",
                               "02:33:23 / 3.33.23           IEE450I 03.33.23 UNIT STATUS 444"])
        self.assertEqual([K["signed_diff"](g, h) for _, h, g, _ in rows], [3599, 3600])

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


class SampleTests(unittest.TestCase):
    """Lines are the ones the owner pasted from CK.1 round A (2 January 2027): Hercules formatted the TOD itself."""
    CLOCKS = ["[hercules / operational] clocks",
              "12:38:35 HHC02274I tod = E3D25D1B5998A8A7    2027.002 12:38:35.372938",
              "12:38:35 HHC02274I off = 0000000000000000       0.000 00:00:00.000000"]
    DT = ["12:38:38 /13.38.38           IEE136I LOCAL: TIME=13.38.38 DATE=2027.002  UTC: TIME=12.38.38 DATE=2027.002"]
    T0 = datetime(2027, 1, 2, 12, 38, 35, tzinfo=timezone.utc).timestamp()

    def block(self, n, shift=0.0):
        return [f"SAMPLE {n} {self.T0 - 0.1:.3f} {self.T0 + 0.3:.3f} {self.T0 + 2.6:.3f} {self.T0 + 3.2:.3f}"] \
            + self.CLOCKS + self.DT

    def test_hercules_tod_matches_the_time_hercules_printed(self):
        self.assertEqual(K["tod_datetime"](0xE3D25D1B, 0x5998A8A7), datetime(2027, 1, 2, 12, 38, 35, 372938))

    def test_parse_and_difference(self):
        rows, marks = K["samples"](self.block(0))
        self.assertEqual(rows[0]["tod"], datetime(2027, 1, 2, 12, 38, 35, 372938))
        self.assertEqual(rows[0]["off"], 0)
        self.assertEqual(rows[0]["local"] - rows[0]["utc"], timedelta(hours=1))
        text = "\n".join(K["sample_report"](rows, marks))
        self.assertIn("TOD minus host UTC +0.273 s", text)     # 35.372938 against the bracket middle 35.1
        self.assertIn("MVS local minus MVS UTC +1:00:00", text)
        self.assertIn("D T UTC minus host UTC", text)

    def test_drift_is_computed_over_the_run(self):
        a = self.block(0)
        b = [l.replace(f"{self.T0 - 0.1:.3f}", f"{self.T0 + 3599.9:.3f}").replace(f"{self.T0 + 0.3:.3f}", f"{self.T0 + 3600.3:.3f}")
             for l in self.block(1)]
        b = [b[0]] + ["12:38:35 HHC02274I tod = %016X    x" % (0xE3D25D1B5998A8A7 + int(3600.2 * 4096e6))] + b[2:]
        rows, marks = K["samples"](a + b)
        text = "\n".join(K["sample_report"](rows, marks))
        self.assertIn("about", text)
        self.assertIn("ppm", text)

    def test_pause_markers(self):
        rows, _ = K["samples"](self.block(0) + self.block(1))
        marks = [("PAUSE_START", self.T0 + 10), ("PAUSE_END", self.T0 + 40)]
        self.assertIn("container pause of 30.0 s", "\n".join(K["sample_report"](rows, marks)))

    def test_empty(self):
        self.assertIn("no SAMPLE line", K["sample_report"]([], [])[-1])


class OutlierTests(unittest.TestCase):
    def test_a_stray_line_is_placed_with_its_neighbours(self):
        lines = ["10:00:00 /11.00.00 a", "10:00:01 /11.00.01 b", "10:00:02 /10.49.48 c", "10:00:03 /11.00.03 d"]
        found = K["outliers"](lines)
        self.assertEqual(len(found), 1)
        n, diff, context, text = found[0]
        self.assertEqual((n, diff), (3, 49 * 60 + 46))      # 10.49.48 against 10:00:02
        self.assertEqual(len(context), 2)
        self.assertIn("c", text)

    def test_steady_log_has_none(self):
        self.assertEqual(K["outliers"](["10:00:00 /11.00.00 a", "10:00:01 /11.00.00 b"]), [])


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
