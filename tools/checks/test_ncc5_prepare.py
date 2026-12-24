import importlib.machinery
import importlib.util
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
PATH = ROOT / "tools/checks/prepare-ncc5.py"
loader = importlib.machinery.SourceFileLoader("prepare_ncc5", str(PATH))
spec = importlib.util.spec_from_loader("prepare_ncc5", loader)
P = importlib.util.module_from_spec(spec)
loader.exec_module(P)


class PrepareNcc5(unittest.TestCase):
    def test_committed_files_match_regeneration(self):
        for path, text in P.expected_files().items():
            self.assertEqual(path.read_text("ascii"), text, path.name)

    def test_generated_jobs_are_clean(self):
        for name, text in P.build_jobs().items():
            self.assertEqual(P.lint(name, text), [], name)

    def test_step_counts_and_names_within_limit(self):
        for name, text in P.build_jobs().items():
            steps = P.STEP.findall(text)
            self.assertLessEqual(len(steps), P.MAX_STEPS, name)
            self.assertEqual(len(steps), len(set(steps)), name)

    def test_modified_member_differs_by_exactly_the_marker_line(self):
        members = P.member_texts()
        a, b = members["BCPL"].split("\n"), members["BCPLMOD"].split("\n")
        self.assertEqual(len(a), len(b))
        diff = [(x, y) for x, y in zip(a, b) if x != y]
        self.assertEqual(len(diff), 1)
        self.assertIn("COMPILATION SUCCESSFUL*N", diff[0][0])
        self.assertIn("COMPILATION SUCCESSFUL NCC5MOD*N", diff[0][1])

    def test_no_job_names_a_bootstrap_component(self):
        for name, text in P.build_jobs().items():
            for word in P.FORBIDDEN:
                self.assertNotRegex(text, rf"\b{word}\b", f"{name} {word}")

    def test_lint_rejects_seeded_defects(self):
        good = P.build_jobs()["NCCAPP"]
        cases = {
            "bootstrap": good + "//X1 EXEC PGM=ICINT20G\n",
            "long record": good + "//" + "A" * 80 + "\n",
            "job card": "//NCCAPP JOB (X)\n" + good,
            "permanent object": good + "//SYSGO    DD DSN=HERC02.BCPL.CAMBRIDG.OBJ(X),DISP=SHR\n",
            "permanent load": good + "//SYSLMOD  DD DSN=HERC02.BCPL.CAMBRIDG.LOAD(X),DISP=SHR\n",
            "foreign dataset": good + "//D DD DSN=HERC02.BCPL.OTHER.PDS,DISP=SHR\n",
            "too many steps": good + "".join(f"//S{i:04d} EXEC PGM=IEFBR14\n" for i in range(300)),
        }
        for label, text in cases.items():
            self.assertTrue(P.lint("NCCAPP", text), label)

    def test_only_nccrt_writes_permanent_objects(self):
        for name, text in P.build_jobs().items():
            wrote = "SYSGO    DD DSN=HERC02" in text
            self.assertEqual(wrote, name == "NCCRT", name)

    def test_rebuild_jobs_compare_every_unit(self):
        for name in ("NCCREB", "NCCMOD"):
            text = P.build_jobs()[name]
            self.assertEqual(text.count("EXEC PGM=IEBCOMPR"), 11)
            self.assertEqual(text.count("PGM=*.LNK1.SYSLMOD"), 12)

    def test_diagnostic_job_probes_run_regardless_and_write_nothing_permanent(self):
        text = P.build_jobs()["NCCDBG"]
        self.assertFalse(P.lint("NCCDBG", text))
        for probe in ("PA", "PB", "PC", "PD"):
            block = text.split(f"//{probe:<8} EXEC ", 1)[1] .split(" EXEC ", 1)[0]
            self.assertNotIn("COND=", block, probe)
        self.assertIn("//MKPA     EXEC PGM=IEBGENER,COND=EVEN", text)
        for link in ("LNK1", "LNK2", "LNK3"):
            self.assertEqual(text.count(f"PGM=*.{link}.SYSLMOD"), 1, link)
        self.assertEqual(text.count("EXEC PGM=IFOX00"), 6)

    def test_blib_abort_declaration_joins_the_header_concatenation(self):
        # NCC.4 run-ncc4-generation: the trailer follows //LIBHDR, not //SYSIN. NCC.5 JOB 754 had it the
        # other way round and the rebuilt compiler ended RC 16 at startup.
        for name in ("NCCREB", "NCCMOD", "NCCDBG"):
            text = P.build_jobs()[name]
            step = text.split("//G1BL     EXEC", 1)[1].split("//LNK1", 1)[0].split(" EXEC ", 1)[0]
            self.assertIn("//LIBHDR   DD DSN=&&HDR,DISP=(OLD,PASS)\n//         DD DATA,DLM=Z9\n"
                          "GLOBAL $( ABORT:112 $)\nZ9\n", step, name)
            self.assertEqual(step.count("GLOBAL $( ABORT:112 $)"), 1, name)
            self.assertEqual(text.count("GLOBAL $( ABORT:112 $)"), 1 if name == "NCCDBG" else 2, name)


if __name__ == "__main__":
    unittest.main()
