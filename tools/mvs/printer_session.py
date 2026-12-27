"""Per-process printer cursors for the MR10 runners and the suite runners.

A cursor is captured immediately before each JES submission and bound to the
job number once the job's START banner is found. Later reads of that job use the
guarded byte window of printer-window.py, so a poll reads only the new bytes
instead of the whole accumulated printer history. A replaced, truncated or
rewritten printer file raises PrinterSessionError; there is no fallback to an
unbounded read for a job that has a cursor.

Jobs without a cursor (for example a job submitted by another process and
resumed with --job) keep the legacy whole-file read: the caller decides.
"""
from __future__ import annotations

import atexit
import importlib.util
import itertools
import os
import shutil
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]


class PrinterSessionError(RuntimeError):
    pass


def _load_window():
    path = Path(__file__).with_name("printer-window.py")
    spec = importlib.util.spec_from_file_location("printer_window_for_session", path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


class PrinterSession:
    def __init__(self, printer: Path, base: Path | None = None):
        self.printer = Path(printer)
        self._base = Path(base) if base is not None else ROOT / "workarea" / "printer-cursors"
        self._dir: Path | None = None
        self._count = itertools.count(1)
        self._by_offset: dict[int, Path] = {}
        self._by_job: dict[int, Path] = {}
        self._window = _load_window()

    def _directory(self) -> Path:
        if self._dir is None:
            self._base.mkdir(parents=True, exist_ok=True)
            self._dir = Path(tempfile.mkdtemp(prefix=f"session-{os.getpid()}-", dir=self._base))
            atexit.register(shutil.rmtree, self._dir, True)
        return self._dir

    def capture(self, offset: int) -> Path | None:
        """Capture a cursor now and remember it under the submit-time offset.

        Returns None when the printer file does not exist yet (nothing to guard).
        """
        if not self.printer.exists():
            return None
        cursor = self._directory() / f"cursor-{next(self._count)}.json"
        try:
            self._window.capture(self.printer, cursor)
        except (OSError, self._window.PrinterWindowError) as exc:
            raise PrinterSessionError(f"printer-window: {exc}") from exc
        self._by_offset[offset] = cursor
        return cursor

    def bind(self, offset: int, job: int) -> None:
        cursor = self._by_offset.get(offset)
        if cursor is not None:
            self._by_job[job] = cursor

    def cursor_for(self, job: int) -> Path | None:
        return self._by_job.get(job)

    def args(self, job: int) -> list[str]:
        cursor = self.cursor_for(job)
        return ["--cursor-file", str(cursor)] if cursor is not None else []

    def read(self, job: int) -> str | None:
        """Window text for the job, or None when the job has no cursor."""
        cursor = self.cursor_for(job)
        if cursor is None:
            return None
        try:
            data = self._window.read(self.printer, cursor)
        except (OSError, self._window.PrinterWindowError) as exc:
            raise PrinterSessionError(f"printer-window: {exc}") from exc
        return data.decode("latin-1", errors="replace")
