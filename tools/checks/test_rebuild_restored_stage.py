"""Exercise the clean-room compiler stage with host-only command doubles."""
from pathlib import Path
import subprocess
import tempfile
import unittest


DRIVER = Path(__file__).resolve().parents[1] / "reconstruction/rebuild-from-source"
BUILD = "tools/bootstrap/build-restored-compiler --rebuild --out workarea/cbr9-restored-rebuild"


class RestoredStage(unittest.TestCase):
    def stage(self, fault=""):
        # Exclude main entirely. No real tools are present in the temporary root.
        source = DRIVER.read_text().split('main "$@"')[0]
        stub = r"""
run() {
    echo "CALL $*"
    case "$*" in
        *CAMBBLD) [ "$fault" != units ] || return 5 ;;
        *build-restored-compiler*) [ "$fault" != build ] || return 7 ;;
        *"ls CAMB_LOAD")
            [ "$fault" != listing ] || return 8
            if [ "$fault" = load ]; then echo ICINT20GX; else echo '    ICINT20G'; fi ;;
        *"ls CAMB_INTCODE")
            if [ "$fault" = image ]; then echo CBR6COMP; else echo '    RSTCOMP'; fi ;;
    esac
    return 0
}
step6
"""
        with tempfile.TemporaryDirectory() as tmp:
            script = Path(tmp) / "tools/reconstruction/rebuild-from-source"
            script.parent.mkdir(parents=True)
            script.write_text(source + '\nfault="$1"\n' + stub)
            return subprocess.run(["bash", str(script), fault], cwd=tmp,
                                  capture_output=True, text=True)

    def test_order(self):
        result = self.stage()
        self.assertEqual(result.returncode, 0, result.stderr)
        calls = [line[5:] for line in result.stdout.splitlines() if line.startswith("CALL ")]
        self.assertEqual(calls[:5], [
            "tools/datasets/dspal submit BOOT_JCL CAMBBLD",
            "tools/datasets/dspal ls BOOT_INTCODE", BUILD,
            "tools/datasets/dspal ls CAMB_LOAD",
            "tools/datasets/dspal ls CAMB_INTCODE",
        ])
        self.assertTrue(calls[5].startswith("tools/bootstrap/compile-mvs tests/bootstrap/00-"))

    def test_stop_before_compilation(self):
        for fault, rc in [("units", 5), ("build", 7), ("listing", 8),
                          ("load", 2), ("image", 2)]:
            with self.subTest(fault=fault):
                result = self.stage(fault)
                self.assertEqual(result.returncode, rc, result.stderr)
                self.assertNotIn("tools/bootstrap/compile-mvs", result.stdout)
