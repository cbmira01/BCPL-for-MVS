"""Offline checks of the compile-mvs ICINT20G host mode: no MVS job is submitted."""
from pathlib import Path
import os
import runpy
import subprocess
import sys
import unittest

ROOT = Path(__file__).resolve().parents[2]
CM = runpy.run_path(str(ROOT / "tools/bootstrap/compile-mvs"))
SOURCE = ROOT / "tests/bootstrap/01-one-procedure-call/source.bcpl"


def deck(host, image="CAMBCOMP", parm=None):
    os.chdir(ROOT)
    config = CM["core"].load_config()
    return CM["build_deck"](config, SOURCE, "T1", True, parm, image, host=host)


class HostMode(unittest.TestCase):
    def test_default_is_icint19_with_shim_inputs(self):
        text = deck("icint19")
        self.assertIn("EXEC PGM=ICINT19", text)
        self.assertIn("CAMBPARM DD", text)
        self.assertIn("(CAMBCOMP)", text)
        self.assertNotIn("ICINT20G", text)

    def test_icint20g_uses_camb_datasets_and_exec_parm(self):
        text = deck("icint20g", "CBR6COMP")
        self.assertIn("EXEC PGM=ICINT20G", text)
        self.assertIn("PARM='/N/'", text)
        self.assertIn(".INTCODE(CBR6COMP)", text)
        self.assertNotIn("CAMBPARM", text)
        self.assertNotIn("//OPTIONS", text)
        self.assertNotIn("ICINT19", text.replace("MSGLEVEL", ""))
        self.assertIn("//CODE     DD", text)

    def test_jcl_records_fit_71_columns(self):
        for line in deck("icint20g", "CBR6COMP").splitlines():
            if line.startswith("//"):
                self.assertLessEqual(len(line), 71, line)

    def test_exec_parm_conversion(self):
        parm = CM["exec_parm"]
        self.assertEqual(parm(["/N" + "/" * 70]), "/N/")
        self.assertEqual(parm(["/LN/"]), "/LN/")
        self.assertEqual(parm(["/PN/", "/"]), "/PN/")
        for bad in ([""], ["A'B"], ["A&B"], ["X" * 101]):
            with self.assertRaises(ValueError):
                parm(bad)

    def test_cambcomp_name_maps_to_shim_free_image(self):
        env = dict(os.environ, CAMBRIDGE_HOST="icint20g")
        env.pop("CAMBRIDGE_ICINT20_IMAGE", None)
        run = subprocess.run([sys.executable, str(ROOT / "tools/bootstrap/compile-mvs"), str(SOURCE),
                              "--compiler-image", "CAMBCOMP", "--show-jcl"],
                             capture_output=True, text=True, env=env, cwd=ROOT)
        self.assertEqual(run.returncode, 0, run.stderr)
        self.assertIn("INTCODE(RSTCOMP)", run.stdout)
        env["CAMBRIDGE_ICINT20_IMAGE"] = "CBR9IMG"
        run = subprocess.run([sys.executable, str(ROOT / "tools/bootstrap/compile-mvs"), str(SOURCE),
                              "--show-jcl"], capture_output=True, text=True, env=env, cwd=ROOT)
        self.assertIn("INTCODE(CBR9IMG)", run.stdout)


class CompatibilityRunner(unittest.TestCase):
    """Cases 190 to 192 check the compile step's program name against the host."""

    def steps(self, host):
        env = dict(os.environ)
        env.pop("CAMBRIDGE_HOST", None)
        if host:
            env["CAMBRIDGE_HOST"] = host
        code = ("import runpy;m=runpy.run_path('tools/checks/run-bootstrap-compatibility.py');"
                "print(m['CC_STEPS'][0][1])")
        return subprocess.run([sys.executable, "-c", code], capture_output=True, text=True,
                              env=env, cwd=ROOT).stdout.strip()

    def test_expected_compile_program_follows_host(self):
        self.assertEqual(self.steps(None), "ICINT20G")  # default host since CBR.9
        self.assertEqual(self.steps("icint19"), "ICINT19")
        self.assertEqual(self.steps("icint20g"), "ICINT20G")


class CompatRunnerHostDefault(unittest.TestCase):
    """Bootstrap cases 190 to 192 expect the compile program of compile-mvs's default host."""

    def test_runner_default_matches_compile_mvs_default(self):
        import re
        import runpy
        env = dict(os.environ)
        env.pop("CAMBRIDGE_HOST", None)
        saved = os.environ.pop("CAMBRIDGE_HOST", None)
        try:
            runner = runpy.run_path(str(ROOT / "tools/checks/run-bootstrap-compatibility.py"))
        finally:
            if saved is not None:
                os.environ["CAMBRIDGE_HOST"] = saved
        run = subprocess.run([sys.executable, str(ROOT / "tools/bootstrap/compile-mvs"), str(SOURCE),
                              "--show-jcl"], capture_output=True, text=True, env=env, cwd=ROOT)
        self.assertEqual(run.returncode, 0, run.stderr)
        program = re.search(r"(?m)^//COMP +EXEC PGM=(\w+)", run.stdout).group(1)
        self.assertEqual(runner["COMPILE_PROGRAM"], program)


if __name__ == "__main__":
    unittest.main()
