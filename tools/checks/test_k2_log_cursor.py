"""Offline tests for Cleanup K.2: guarded printer cursors and jes-idle logging."""
import importlib.machinery
import importlib.util
import os
import runpy
import sys
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest import mock

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools/mvs"))
import printer_session  # noqa: E402


def banner(kind, job, name):
    """A JES START/END banner line as bytes (the matching code reads text)."""
    tag = "  START" if kind == "start" else "   END "
    return f"****A{tag}  JOB {job:4d}  {name}  SOMETHING\n".encode("ascii")


class SessionTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.dir = Path(self.tmp.name)
        self.printer = self.dir / "prt.txt"
        self.printer.write_bytes(b"old line one\nold line two\n")
        self.session = printer_session.PrinterSession(self.printer, base=self.dir / "cur")

    def tearDown(self):
        self.tmp.cleanup()

    def test_window_holds_only_new_bytes(self):
        self.session.capture(100)
        self.session.bind(100, 7)
        with self.printer.open("ab") as f:
            f.write(b"new line\n")
        self.assertEqual(self.session.read(7), "new line\n")
        self.assertEqual(self.session.args(7)[0], "--cursor-file")

    def test_unbound_job_has_no_cursor(self):
        self.assertIsNone(self.session.read(99))
        self.assertEqual(self.session.args(99), [])

    def test_missing_printer_is_not_guarded(self):
        s = printer_session.PrinterSession(self.dir / "absent.txt", base=self.dir / "c2")
        self.assertIsNone(s.capture(0))

    def test_replaced_printer_stops(self):
        self.session.capture(5)
        self.session.bind(5, 8)
        other = self.dir / "other.txt"
        other.write_bytes(b"x" * 500)
        os.replace(other, self.printer)
        with self.assertRaises(printer_session.PrinterSessionError):
            self.session.read(8)

    def test_truncated_printer_stops(self):
        self.session.capture(5)
        self.session.bind(5, 9)
        self.printer.write_bytes(b"short\n")
        with self.assertRaises(printer_session.PrinterSessionError):
            self.session.read(9)

    def test_rewritten_prefix_stops(self):
        self.session.capture(5)
        self.session.bind(5, 10)
        data = bytearray(self.printer.read_bytes())
        data[0:4] = b"XXXX"
        self.printer.write_bytes(bytes(data) + b"more\n")
        with self.assertRaises(printer_session.PrinterSessionError):
            self.session.read(10)


class RunnerTest(unittest.TestCase):
    """The real run-intcode and compile-and-run-core functions, printer faked."""

    def load(self, relative):
        module = runpy.run_path(str(ROOT / relative), run_name="not_main")
        return module["submit_job"].__globals__

    def exercise(self, relative):
        g = self.load(relative)
        with tempfile.TemporaryDirectory() as d:
            d = Path(d)
            printer = d / "prt.txt"
            printer.write_bytes(banner("start", 500, "TESTJOB") + banner("end", 500, "TESTJOB"))
            g["PRINTER"] = printer
            g["SESSION"] = printer_session.PrinterSession(printer, base=d / "cur")
            jcl = d / "x.jcl"
            jcl.write_text("//TESTJOB JOB\n//\n")
            fake_socket = mock.MagicMock()
            with mock.patch.object(g["socket"], "create_connection", return_value=fake_socket):
                offset = g["submit_job"](jcl, "127.0.0.1", 3505)
            with printer.open("ab") as f:
                f.write(banner("start", 501, "TESTJOB") + b"body line\n" + banner("end", 501, "TESTJOB"))
            number = g["wait_for_new_job"]("TESTJOB", offset, 2, 0.01)
            self.assertEqual(number, 501)
            # the whole-file reader must not be used for a job that has a cursor
            g["read_printer"] = mock.Mock(side_effect=AssertionError("whole-file read"))
            report = g["wait_for_job_report"](501, 2, 0.01)
            self.assertEqual(report, "body line\n")
            self.assertEqual(g["cursor_args"](501)[0], "--cursor-file")
            # replace the printer: the wait must stop with an error
            other = d / "other.txt"
            other.write_bytes(b"z" * 900)
            os.replace(other, printer)
            with self.assertRaises(printer_session.PrinterSessionError):
                g["wait_for_job_report"](501, 2, 0.01)

    def test_run_intcode(self):
        self.exercise("tools/mr10/run-intcode")

    def test_compile_and_run_core(self):
        self.exercise("tools/mr10/compile-and-run-core.py")

    def test_legacy_job_without_cursor_still_reads_whole_file(self):
        g = self.load("tools/mr10/run-intcode")
        with tempfile.TemporaryDirectory() as d:
            d = Path(d)
            printer = d / "prt.txt"
            printer.write_bytes(banner("start", 42, "OLD") + b"history\n" + banner("end", 42, "OLD"))
            g["PRINTER"] = printer
            g["SESSION"] = printer_session.PrinterSession(printer, base=d / "cur")
            self.assertEqual(g["wait_for_job_report"](42, 1, 0.01), "history\n")
            self.assertEqual(g["cursor_args"](42), [])


class DspalCursorTest(unittest.TestCase):
    def test_submit_and_wait_creates_and_removes_its_own_cursor(self):
        spec = importlib.util.spec_from_file_location("dspal_core_k2", ROOT / "tools/datasets/dspal-core.py")
        core = importlib.util.module_from_spec(spec)
        sys.modules["dspal_core_k2"] = core
        spec.loader.exec_module(core)
        with tempfile.TemporaryDirectory() as d:
            d = Path(d)
            (d / "prt.txt").write_bytes(b"")
            config = {"runtime": {"printer": "prt.txt", "submit_timeout": 5, "completion_timeout": 5}}
            calls = []
            seen = {}

            def fake_run(command, **kw):
                calls.append(command)
                index = command.index("--cursor-file") + 1
                seen["cursor"] = Path(command[index])
                if len(calls) == 1:
                    return SimpleNamespace(returncode=0, stdout="JOB 321\n", stderr="")
                return SimpleNamespace(returncode=0, stdout="summary ok\n", stderr="")

            with mock.patch.object(core, "ROOT", d), mock.patch.object(core.subprocess, "run", fake_run):
                job, summary = core.submit_and_wait(config, "//X JOB\n//\n")
            self.assertEqual(job, 321)
            self.assertEqual(len(calls), 2)
            self.assertIn("--cursor-file", calls[0])
            self.assertIn("--cursor-file", calls[1])
            self.assertFalse(seen["cursor"].parent.exists(), "private cursor directory not removed")


def load_idle():
    loader = importlib.machinery.SourceFileLoader("jes_idle_k2", str(ROOT / "tools/reconstruction/jes-idle"))
    spec = importlib.util.spec_from_loader(loader.name, loader)
    module = importlib.util.module_from_spec(spec)
    sys.modules[loader.name] = module
    loader.exec_module(module)
    return module


class JesIdleTest(unittest.TestCase):
    ECHO = ("16:36:36 HHC00013I '/' input entered for console 0:0009: \"$DA\"\n"
            "16:36:36 $DA\n")
    REPLY = "16:36:37 /16.19.59           $HASP000 NO ACTIVE JOBS\n"

    def setUp(self):
        self.idle = load_idle()

    def test_clean_reply_is_clear_without_unrecognized_lines(self):
        o = self.idle.parse_delta(self.ECHO + self.REPLY)
        self.assertEqual((o.state, o.unrecognized), ("CLEAR", ()))

    def test_extra_line_stays_unknown_and_is_recorded(self):
        extra = "16:36:37 IEF403I SOMEJOB - STARTED\n"
        o = self.idle.parse_delta(self.ECHO + extra + self.REPLY)
        self.assertEqual(o.state, "UNKNOWN")
        self.assertIn("16:36:37 IEF403I SOMEJOB - STARTED", o.unrecognized)

    def test_busy_system_stays_active(self):
        o = self.idle.parse_delta("16:36:37 $HASP608 JOB 12 RUNNING\n")
        self.assertEqual(o.state, "ACTIVE")

    def test_empty_and_transport_failure_unknown(self):
        self.assertEqual(self.idle.parse_delta("").state, "UNKNOWN")
        self.assertEqual(self.idle.parse_delta(self.ECHO + self.REPLY, 1).state, "UNKNOWN")

    def test_live_output_prints_unrecognized_lines(self):
        import contextlib
        import io
        extra = "16:36:37 IEF403I SOMEJOB - STARTED\n"
        fake = SimpleNamespace(capture=lambda cmd, timeout, settle: (0, self.ECHO + extra + self.REPLY))
        out, err = io.StringIO(), io.StringIO()
        with mock.patch.object(self.idle, "load_mvs_console", return_value=fake), \
                contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            rc = self.idle.main(["--live"])
        self.assertEqual(rc, 2)
        self.assertIn("unrecognized console line: 16:36:37 IEF403I SOMEJOB - STARTED", out.getvalue())
        self.assertIn("BLOCKED", err.getvalue())


    def echo_block(self, a, b, c, e, console="0:0009"):
        sent = "16:36:%02d HHC00013I '/' input entered for console " + console + ": \"$DA\"\n"
        typed = "16:36:%02d $DA\n"
        return (sent % a) + (typed % b) + (sent % c) + (typed % e)

    def test_two_echo_pairs_within_one_second_are_clear_in_every_order(self):
        for ticks in ((36, 36, 36, 36), (36, 36, 36, 37), (36, 36, 37, 37), (36, 37, 36, 37)):
            o = self.idle.parse_delta(self.echo_block(*ticks) + self.REPLY)
            self.assertEqual(o.state, "CLEAR", ticks)

    def test_echoes_spread_over_two_seconds_still_block(self):
        for ticks in ((36, 37, 37, 38), (36, 36, 36, 38), (36, 38, 38, 38), (37, 37, 36, 36), (36, 36, 36, 35)):
            o = self.idle.parse_delta(self.echo_block(*ticks) + self.REPLY)
            self.assertEqual(o.state, "UNKNOWN", ticks)

    def test_different_console_or_extra_line_still_blocks(self):
        mixed = self.echo_block(36, 36, 36, 36).replace("0:0009", "0:000A", 1)
        self.assertEqual(self.idle.parse_delta(mixed + self.REPLY).state, "UNKNOWN")
        extra = self.echo_block(36, 36, 36, 36) + "16:36:36 IEF403I X - STARTED\n"
        self.assertEqual(self.idle.parse_delta(extra + self.REPLY).state, "UNKNOWN")

    def test_midnight_rollover_is_one_second(self):
        sent = "%s HHC00013I '/' input entered for console 0:0009: \"$DA\"\n"
        block = (sent % "23:59:59") + "23:59:59 $DA\n" + (sent % "00:00:00") + "00:00:00 $DA\n"
        self.assertEqual(self.idle.parse_delta(block + self.REPLY).state, "CLEAR")

    def test_active_job_blocks_even_with_clean_echoes(self):
        o = self.idle.parse_delta(self.echo_block(36, 36, 36, 36) + "16:36:37 $HASP608 JOB 12 RUNNING\n")
        self.assertEqual(o.state, "ACTIVE")

    def test_refusal_prints_every_captured_line_in_plain_live_mode(self):
        import contextlib
        import io
        text = self.echo_block(36, 37, 37, 38) + self.REPLY
        fake = SimpleNamespace(capture=lambda cmd, timeout, settle: (0, text))
        out, err = io.StringIO(), io.StringIO()
        with mock.patch.object(self.idle, "load_mvs_console", return_value=fake), \
                contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            rc = self.idle.main(["--live"])
        self.assertEqual(rc, 2)
        self.assertIn("Console lines captured for sample 1 (5):", out.getvalue())
        self.assertIn("|", out.getvalue())
        for line in text.splitlines():
            self.assertIn(line.rstrip(), out.getvalue())
        self.assertNotIn("Raw JES2", out.getvalue())

if __name__ == "__main__":
    unittest.main()
