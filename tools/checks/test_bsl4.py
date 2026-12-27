"""Offline BSL.4 tests: integration decks, selective-link coverage, test sources, examples, manual
consistency, suite 025 dispatch and verdicts. No MVS."""
import os
import shutil
import stat
import subprocess
import importlib.machinery
import importlib.util
import math
import re
import runpy
import sys
import tempfile
import unittest
from itertools import combinations
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[2]
LIB = ROOT / "bcpl-standard-library"
sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.path.insert(0, str(ROOT / "tools/tests"))


def load(name, filename):
    loader = importlib.machinery.SourceFileLoader(name, str(ROOT / "tools/checks" / filename))
    spec = importlib.util.spec_from_loader(name, loader)
    module = importlib.util.module_from_spec(spec)
    loader.exec_module(module)
    return module


S = load("run_bsl4_build", "run-bsl4-build")
CONS = load("check_bsl_consistency", "check_bsl_consistency.py")
import ncc3_registry as nc3                      # noqa: E402

RUN = runpy.run_path(str(ROOT / "tools/tests/run-promoted-suite"))
SIX = ["BSLSTR", "BSLCVT", "BSLMATH", "BSLARR", "BSLSORT", "BSLCOLL"]
CASES = {"BSLTI1": 35, "BSLTI2": 29}


def config():
    return S.N["CORE"]["load_config"]()


def tasks():
    return S.prepare(config())


def summary(plan, rc16=(), bad=None):
    return "".join(f"{s:<8} PGM      RC={16 if s in rc16 else (8 if s == bad else 0):04d}\n" for s in plan["steps"])


def segment_text(spec):
    return "" if spec is None else ("\n".join(spec) if isinstance(spec, list) else spec)


def report(expect, overrides=None):
    lines = {k: segment_text(v) for k, v in expect.items()}
    lines.update(overrides or {})
    return "".join(f"@@STEP {k}@@\n{v}\n" for k, v in lines.items())


def source(path):
    return (ROOT / path).read_text("ascii")


def flat(text):
    return re.sub(r"\s+", " ", text)


class Plan(unittest.TestCase):
    def test_apps_are_the_two_workflows_and_four_examples(self):
        self.assertEqual([a["name"] for a in S.apps()],
                         ["BSLTI1", "BSLTI2", "BSLEX1", "BSLEX2", "BSLEX3", "BSLEX4"])
        for a in S.apps():
            self.assertEqual(a["march"], 4)

    def test_earlier_builds_do_not_see_march_four(self):
        for script, n in (("run-bsl1-build", 1), ("run-bsl2-build", 2), ("run-bsl3-build", 3)):
            for a in load("earlier" + script[-7:-6], script).apps():
                self.assertEqual(a.get("march", 1), n)

    def test_manifest_order_is_the_subset_bit_order(self):
        self.assertEqual([m["name"] for m in S.manifest()], SIX)
        self.assertEqual(S.SECTIONS, SIX)

    def test_five_jobs_each_within_255_steps(self):
        got = tasks()
        self.assertEqual(list(got), ["BSL4A", "BSL4B", "BSL4C", "BSL4D", "BSL4E"])
        for name, (deck, plan) in got.items():
            self.assertLessEqual(len(plan["steps"]), 255, name)
            self.assertEqual(len(plan["steps"]), len(set(plan["steps"])), name)

    def test_all_63_subsets_are_run_exactly_once(self):
        got = tasks()
        seen = []
        for job in ("BSL4C", "BSL4D"):
            for label, line in got[job][1]["oracle"][1].items():
                m = re.fullmatch(r"BSL4 SEL PASS (\d+) (\d+)", line)
                self.assertTrue(m, line)
                mask, count = int(m[1]), int(m[2])
                self.assertEqual(label, f"RS{mask:02d}")
                self.assertEqual(count, bin(mask).count("1"))
                seen.append(mask)
        self.assertEqual(sorted(seen), list(range(1, 64)))

    def test_every_subset_links_only_its_sections(self):
        deck, plan = tasks()["BSL4C"]
        for mask in range(1, 32):
            k = f"{mask:02d}"
            want = [s for i, s in enumerate(SIX) if (mask >> i) & 1]
            table = re.search(rf"//TS{k}\s.*?DLM=Z9\n(.*?)Z9\n", deck, re.S)[1]
            self.assertEqual(re.findall(r"DC    A\((\w+)\)", table), want, k)
            link = re.search(rf"//LS{k}\s.*?//SYSLMOD", deck, re.S)[0]
            mods = re.findall(r"DSN=&&OM(\d)", link)
            self.assertEqual([SIX[int(i)] for i in mods], want, k)
            self.assertIn(f"MANIFEST $( MASK = {mask} $)", deck)

    def test_tsel_has_exactly_one_mask_line_and_each_family_once(self):
        text = source(S.TSEL)
        self.assertEqual(text.count(S.MASKLINE), 1)
        for k in (1, 2, 4, 8, 16, 32):
            self.assertEqual(len(re.findall(rf"IF BIT\({k}\) DO", text)), 1)
        self.assertEqual(text.count("N := N + 1"), 6)

    def test_duplicate_job_expects_rc16_and_no_pass_line(self):
        deck, plan = tasks()["BSL4E"]
        self.assertEqual(plan["oracle"][1], {"RD": None})
        self.assertIn("RD", S.RC16["BSL4E"])
        table = re.search(r"//TDD\s.*?DLM=Z9\n(.*?)Z9\n", deck, re.S)[1]
        self.assertEqual(re.findall(r"DC    A\((\w+)\)", table), SIX + ["BSLSPKX"])
        spk = source(S.DUPSRC)
        for name, n in (("BSLSPK1", 338), ("BSLSPIKETWO", 339), ("BSLSPIKETHR", 340)):
            self.assertRegex(spk, rf"{name}:{n}")

    def test_no_site_names_in_the_new_library_files_or_manual(self):
        for path in list(LIB.rglob("*")) + [ROOT / "docs/product/Reference-for-the-BCPL-Standard-Library.md"]:
            if path.is_file() and path.name != "README.md":
                self.assertNotIn("HERC02", path.read_text("utf-8"), path)
                if path.suffix in (".bcpl", ".expected", ""):
                    self.assertTrue(all(len(r) <= 78 for r in path.read_text("ascii").splitlines()), path)


class Sources(unittest.TestCase):
    def test_case_ids_are_dense_literal_and_counted(self):
        for name, count in CASES.items():
            a = next(x for x in S.apps() if x["name"] == name)
            text = source(a["source"])
            ids = [int(x) for x in re.findall(r"\b(?:CHECK|CK2)\(ST, (\d+),", text)]
            self.assertEqual(ids, list(range(1, count + 1)), name)
            self.assertEqual(len(S.CHECKS.findall(text)), count)
            self.assertIn(f'WRITES("{a["pass_prefix"]} ")', text)
            self.assertIn('WRITES("BSL4 FAIL ")', text)
            self.assertNotRegex(text, r"(?m)^\s*(FOR|WHILE|UNTIL)\b.*\bCHECK\(")

    def test_programs_stay_inside_the_compilers_workspace(self):
        def tokens(path):
            text = re.sub(r"(?m)//.*$", "", Path(path).read_text("ascii"))
            text = re.sub(r'"[^"]*"', " S ", text)
            return len(re.findall(r"#X[0-9A-F]+|\w+|:=|->|<=|>=|~=|<<|>>|/\\|\\/|[^\s\w]", text))
        reference = tokens(LIB / "tests/tcvt.bcpl")
        self.assertGreater(reference, 3800)
        for a in S.apps():
            self.assertLessEqual(tokens(ROOT / a["source"]), 0.55 * reference, a["name"])
        self.assertLessEqual(tokens(ROOT / S.TSEL), 0.55 * reference)
        self.assertLessEqual(tokens(ROOT / S.DUPSRC), 0.55 * reference)

    def test_every_program_gets_the_headers_for_the_sections_it_links(self):
        header = {"BSLSTR": "BSLSTR", "BSLCVT": "BSLCVT", "BSLMATH": "BSLMATH", "BSLARR": "BSLARR",
                  "BSLSORT": "BSLSORT", "BSLCOLL": "BSLCOLL"}
        names = {}
        for m in S.manifest():
            for e in m["exports"]:
                names[e["name"]] = m["name"]
        for a in S.apps():
            text = re.sub(r"(?m)//.*$", "", source(a["source"]))
            text = re.sub(r'"[^"]*"', " S ", text)
            used = {names[w] for w in re.findall(r"\b[A-Z][A-Z0-9]*\b", text) if w in names}
            self.assertEqual(used, set(a["sections"]), a["name"])
            for s in a["sections"]:
                self.assertIn(f'GET "HEADERS({header[s]})"', source(a["source"]), a["name"])

    def test_vector_indexes_stay_inside_the_declared_vectors(self):
        """BSL.3 round A ended in S0C4 because a helper wrote past its vector: check every literal
        index applied to a VEC-declared name in the new programs."""
        for a in S.apps() + [{"source": S.TSEL, "name": "tsel"}]:
            text = source(a["source"])
            for block in re.split(r"(?m)^(?=AND |LET )", text):
                sizes = {n: int(k) for n, k in re.findall(r"LET (\w+) = VEC (\d+)", block)}
                for name, size in sizes.items():
                    for idx in re.findall(rf"\b{name}!(\d+)", block):
                        self.assertLessEqual(int(idx), size, f"{a['name']} {name}!{idx}")

    def test_workflow_one_expected_values_recomputed(self):
        text = flat(source("bcpl-standard-library/tests/ti1.bcpl"))
        values = [int(x) for x in re.findall(r'ATOI\("(-?\d+)"\)', text)]
        self.assertEqual(values, [17, -4, 17, 250, 0, -4, 99])
        ordered = sorted(values)
        self.assertEqual(ordered, [-4, -4, 0, 17, 17, 99, 250])
        uniq = sorted(set(values))
        self.assertEqual(uniq, [-4, 0, 17, 99, 250])
        total = sum(uniq)
        self.assertEqual(total, 362)
        self.assertEqual(math.isqrt(total), 19)
        self.assertEqual(format(total, "X"), "16A")
        self.assertEqual(format(total, "b"), "101101010")
        self.assertEqual(bin(total).count("1"), 5)
        self.assertEqual(math.gcd(17, 99), 1)
        self.assertEqual(math.gcd(250, 100), 50)
        for want in ("V!0=-4 & V!1=-4 & V!2=0 & V!3=17 & V!4=17 & V!5=99 & V!6=250",
                     'STRCMP(D, "362")=0', 'STRCMP(D, "16A")=0', 'STRCMP(D, "101101010")=0',
                     "VECSUM(V, 5)=362", "VECUNIQ(V, 7), 5", "VECBSRCH(V, 5, 99), 3",
                     "VECLOWER(V, 5, 18), 3", "VECUPPER(V, 5, 17), 3", "ISQRT(362), 19"):
            self.assertIn(want, text)
        self.assertEqual(uniq.index(99), 3)
        self.assertEqual(sum(1 for x in uniq if x < 18), 3)
        self.assertEqual(sum(1 for x in uniq if x <= 17), 3)

    def test_workflow_two_expected_values_recomputed(self):
        text = flat(source("bcpl-standard-library/tests/ti2.bcpl"))
        names = [n.upper() for n in re.findall(r'P!\d := "(\w+)"', text)]
        self.assertEqual(names, ["DELTA", "ALPHA", "CHARLIE", "BRAVO"])
        ordered = sorted(names)
        self.assertEqual(ordered, ["ALPHA", "BRAVO", "CHARLIE", "DELTA"])
        lengths = [len(n) for n in ordered]
        self.assertEqual(lengths, [5, 5, 7, 5])
        self.assertEqual((sum(lengths), lengths.index(max(lengths)), lengths.index(min(lengths))), (22, 2, 0))
        self.assertEqual((lengths.count(5), lengths.index(7)), (3, 2))
        self.assertEqual(math.lcm(4, 6), 12)
        self.assertEqual(2 ** 10, 1024)
        self.assertEqual(0xFFFFFFFF // 2, 2147483647)
        self.assertEqual(0xFFFFFFFF % 10, 5)
        self.assertEqual(3 << 4, 48)
        self.assertEqual(0x80000000 >> 31, 1)
        self.assertEqual(32 - (1).bit_length(), 31)
        for want in ("L!0=5 & L!1=5 & L!2=7 & L!3=5", "VECSUM(L, 4)=22 & VECMAX(L, 4)=2 & VECMIN(L, 4)=0",
                     "VECCOUNT(L, 4, 5)=3 & VECFIND(L, 4, 7)=2", "VECSUM(L, 4)=36"):
            self.assertIn(want, text)

    def test_examples_recomputed_independently(self):
        want = {
            1: ["Hello, World", "HELLO, WORLD", str(len("HELLO, WORLD")), str("HELLO, WORLD".index("WORLD") + 1),
                "-2024", "FF", str(-17 + 1), "BSL4 EX1 DONE"],
            2: [str(math.gcd(84, 36)), str(math.lcm(21, 6)), str(3 ** 4), str(math.isqrt(1000)), str(bin(255).count("1")),
                "1010", str(5 + 3 + 8 + 1), str([5, 3, 8, 1].index(8)), str([5, 3, 8, 1].index(1)),
                "0", "3", "BSL4 EX2 DONE"],
            3: [" ".join(map(str, sorted([9, 4, 7, 4, 1]))), "4", str(sorted({9, 4, 7, 1}).index(7)),
                str(sum(1 for x in sorted({9, 4, 7, 1}) if x < 5)), " ".join(map(str, sorted({9, 4, 7, 1}, reverse=True))),
                "BSL4 EX3 DONE"],
            4: ["3", "2", "10", "2", "3", "2", "0", "1", "BSL4 EX4 DONE"],
        }
        for n, lines in want.items():
            self.assertEqual((LIB / f"examples/ex{n}.expected").read_text("ascii").splitlines(), lines, n)


class ManualAndConsistency(unittest.TestCase):
    def test_consistency_check_is_clean(self):
        self.assertEqual(CONS.problems(), [])

    def test_check_detects_a_missing_reference_row(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            import shutil
            for rel in ("packaging/architecture", "docs/product"):
                (root / rel).mkdir(parents=True, exist_ok=True)
            shutil.copytree(LIB, root / "bcpl-standard-library")
            shutil.copy(ROOT / "packaging/architecture/global-number-registry.md", root / "packaging/architecture/global-number-registry.md")
            manual = (ROOT / "docs/product/Reference-for-the-BCPL-Standard-Library.md").read_text("utf-8")
            (root / "docs/product/Reference-for-the-BCPL-Standard-Library.md").write_text(
                manual.replace("| `STRLEN(S)` |", "| `STRLENX(S)` |"), "utf-8")
            found = CONS.problems(root)
            self.assertEqual(found, ["STRLEN: no reference row in the manual"])
            (root / "docs/product/Reference-for-the-BCPL-Standard-Library.md").write_text(
                manual.replace("HELLO, WORLD\n12", "HELLO, WORLD\n13", 1), "utf-8")
            self.assertEqual(len(CONS.problems(root)), 1)

    def test_manual_covers_all_73_routines_once(self):
        manual = (ROOT / "docs/product/Reference-for-the-BCPL-Standard-Library.md").read_text("utf-8")
        names = [e["name"] for m in S.manifest() for e in m["exports"]]
        self.assertEqual(len(names), 73)
        for n in names:
            rows = re.findall(rf"(?m)^\| [^|]*`{n}\(", manual)
            self.assertEqual(len(rows), 1, n)


class EvidenceSelection(unittest.TestCase):
    def test_bsl_prefix_selects_only_bsl_run_folders(self):
        keep = load("keep_ncc_evidence", "keep-ncc-evidence")
        with tempfile.TemporaryDirectory() as tmp:
            work = Path(tmp)
            for name in ("bsl4-build-x", "bsl3-round-a-y", "ncc5-round-b-z", "other"):
                (work / name).mkdir()
                (work / name / "jes.summary").write_text("RC=0000\n")
            self.assertEqual([p.name for p in keep.run_folders(work, ("bsl",))], ["bsl3-round-a-y", "bsl4-build-x"])
            self.assertEqual([p.name for p in keep.run_folders(work)], ["ncc5-round-b-z"])
            kept, rest, lost, selected = keep.plan(work, ("bsl",))
            self.assertEqual(len(kept), 2)
            self.assertEqual(sorted(p.name for p in lost), ["ncc5-round-b-z", "other"])


class KeepEvidenceScript(unittest.TestCase):
    """run-bsl4-keep-evidence must return 0 only when the branch is confirmed on origin; every other
    outcome is nonzero and leaves the checkout on main with nothing staged (the closing gate uses the code
    to decide whether the clean rebuild may be offered)."""

    SCRIPT = ROOT / "tools/checks/run-bsl4-keep-evidence"

    def git(self, cwd, *args):
        return subprocess.run(["git", *args], cwd=cwd, capture_output=True, text=True, check=True).stdout

    def repo(self, tmp, stub=None):
        origin, work = Path(tmp) / "origin.git", Path(tmp) / "work"
        self.git(tmp, "init", "-q", "--bare", "-b", "main", str(origin))
        (work / "tools/checks").mkdir(parents=True)
        self.git(work, "init", "-q", "-b", "main")
        self.git(work, "config", "user.email", "t@example.invalid")
        self.git(work, "config", "user.name", "t")
        tool = work / "tools/checks/keep-ncc-evidence"
        if stub:
            tool.write_text(stub)
        else:
            shutil.copy(ROOT / "tools/checks/keep-ncc-evidence", tool)
        tool.chmod(tool.stat().st_mode | stat.S_IXUSR)
        (work / ".gitignore").write_text("workarea/\n")
        self.git(work, "add", "-A")
        self.git(work, "commit", "-q", "-m", "init")
        self.git(work, "remote", "add", "origin", str(origin))
        self.git(work, "push", "-q", "-u", "origin", "main")
        (work / "workarea/bsl4-build-x").mkdir(parents=True)
        (work / "workarea/bsl4-build-x/jes.summary").write_text("RC=0000\n")
        return work, origin

    def run_script(self, work, answer):
        return subprocess.run(["bash", str(self.SCRIPT), str(work)], input=answer, capture_output=True, text=True)

    def assert_safe(self, work):
        self.assertEqual(self.git(work, "rev-parse", "--abbrev-ref", "HEAD").strip(), "main")
        self.assertEqual(self.git(work, "diff", "--cached", "--name-only").strip(), "")

    def remote_branches(self, origin):
        return [b for b in self.git(origin, "branch", "--list").split() if b.startswith("claude/")]

    def test_success_returns_zero_and_the_branch_is_on_origin(self):
        with tempfile.TemporaryDirectory() as tmp:
            work, origin = self.repo(tmp)
            r = self.run_script(work, "Y\n")
            self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
            self.assertEqual(len(self.remote_branches(origin)), 1)
            self.assert_safe(work)
            branch = self.remote_branches(origin)[0]
            self.assertIn("packaging/evidence/bcpl-standard-library/bench/manifest.sha256",
                          self.git(origin, "ls-tree", "-r", "--name-only", branch))

    def test_declined_is_distinct_and_changes_nothing(self):
        with tempfile.TemporaryDirectory() as tmp:
            work, origin = self.repo(tmp)
            r = self.run_script(work, "n\n")
            self.assertEqual(r.returncode, 3, r.stdout)
            self.assertIn("NOT kept", r.stdout)
            self.assertEqual(self.remote_branches(origin), [])
            self.assert_safe(work)

    def test_failed_copy_is_nonzero(self):
        stub = ("#!/usr/bin/env python3\nimport sys\n"
                "sys.exit(0 if '--plan' in sys.argv else 1)\n")
        with tempfile.TemporaryDirectory() as tmp:
            work, origin = self.repo(tmp, stub)
            r = self.run_script(work, "Y\n")
            self.assertEqual(r.returncode, 4, r.stdout)
            self.assertEqual(self.remote_branches(origin), [])
            self.assert_safe(work)

    def test_failed_commit_is_nonzero_and_nothing_stays_staged(self):
        with tempfile.TemporaryDirectory() as tmp:
            work, origin = self.repo(tmp)
            hook = work / ".git/hooks/pre-commit"
            hook.write_text("#!/bin/sh\nexit 1\n")
            hook.chmod(0o755)
            r = self.run_script(work, "Y\n")
            self.assertEqual(r.returncode, 5, r.stdout)
            self.assertEqual(self.remote_branches(origin), [])
            self.assert_safe(work)

    def test_failed_push_is_nonzero(self):
        with tempfile.TemporaryDirectory() as tmp:
            work, origin = self.repo(tmp)
            self.git(work, "config", "remote.origin.pushurl", str(Path(tmp) / "missing.git"))
            r = self.run_script(work, "Y\n")
            self.assertEqual(r.returncode, 6, r.stdout)
            self.assertIn("NOT safely kept", r.stdout)
            self.assertEqual(self.remote_branches(origin), [])
            self.assert_safe(work)

    def test_gate_offers_the_rebuild_only_after_suite_025_and_the_evidence_pass(self):
        gate = (ROOT / "tools/checks/run-bsl4-closing-gate").read_text()
        self.assertIn('if [ "$r0" = 0 ] && [ "$r1" = 0 ]; then\n            say "Stage 2', gate)
        self.assertIn("--suite bsl-integration", gate)
        self.assertLess(gate.index("Stage 1a:"), gate.index("run-bsl4-keep-evidence \"$root\""))
        self.assertLess(gate.index("run-bsl4-keep-evidence \"$root\""), gate.index("rebuild-from-source"))


class Registration(unittest.TestCase):
    def test_five_identities_one_job_each(self):
        ids = RUN["IDS"][nc3.BSL4]
        self.assertEqual(ids, ("bsl4-direct", "bsl4-text", "bsl4-select-a", "bsl4-select-b", "bsl4-duplicate"))
        self.assertEqual(nc3.expected_jobs(ids), list(nc3.BSL4_JOBS))
        self.assertEqual(RUN["selection"](nc3.BSL4, ["bsl4-text"]), ("bsl4-text",))

    def test_fixture_scripts_exist(self):
        for script in RUN["FIXTURE_SCRIPTS"][nc3.BSL4]:
            self.assertTrue((ROOT / script).is_file(), script)

    def test_decks_pass_the_promoted_jcl_check_and_the_duplicate_job_allows_rc16(self):
        out = Path(tempfile.mkdtemp(dir=ROOT / "tools/checks"))
        try:
            got = list(nc3.decks(config(), out, nc3.IDS[nc3.BSL4]))
        finally:
            out.rmdir()
        self.assertEqual([g[0] for g in got], list(nc3.BSL4_JOBS))
        for name, deck, plan, limit in got:
            self.assertEqual(deck.count("PASSWORD="), 1)
            self.assertEqual(limit, 16 if name == "BSL4E" else 0)
            red = deck.replace(deck[deck.index("PASSWORD="):].split(",")[0], "PASSWORD=REDACTED", 1)
            RUN["check_jcl"](red, plan["steps"])

    def judge(self, job, bad=None, extra=None, rc16=None):
        deck, plan = tasks()[job]
        plan = dict(plan)
        rc = S.RC16.get(job, ()) if rc16 is None else rc16
        receipt = f"JOB   750 {job}\nJOB RESULT: SUCCESS\n" + summary(plan, rc, bad)
        with tempfile.TemporaryDirectory() as tmp:
            (Path(tmp) / "job.txt").write_text("750\n")
            return nc3.judge(job, plan, report(plan["oracle"][1], extra), receipt, Path(tmp))

    def test_predicted_results_pass(self):
        for job, key in zip(nc3.BSL4_JOBS, nc3.IDS[nc3.BSL4]):
            self.assertEqual(self.judge(job), {key: ("PASS", "")}, job)

    def test_a_failed_step_or_missing_output_fails_only_that_identity(self):
        self.assertEqual(self.judge("BSL4A", bad="CM2")["bsl4-direct"][0], "FAIL")
        self.assertEqual(self.judge("BSL4C", extra={"RS05": "BSL4 SEL PASS 5 3"})["bsl4-select-a"][0], "FAIL")
        self.assertEqual(self.judge("BSL4B", extra={"RN2": "Hello, World\nHELLO, WORLD"})["bsl4-text"][0], "FAIL")
        self.assertEqual(self.judge("BSL4A", extra={"RN0": "BSL4 INT1 PASS 34"})["bsl4-direct"][0], "FAIL")
        self.assertEqual(self.judge("BSL4A", extra={"RN1": "BSL4 INT2 FAIL 29\nBSL4 FAIL 7"})["bsl4-direct"][0], "FAIL")

    def test_duplicate_export_needs_rc16_and_no_pass_line(self):
        self.assertEqual(self.judge("BSL4E"), {"bsl4-duplicate": ("PASS", "")})
        self.assertEqual(self.judge("BSL4E", rc16=())["bsl4-duplicate"][0], "FAIL")
        self.assertEqual(self.judge("BSL4E", extra={"RD": "BSL4 SEL PASS 63 6"})["bsl4-duplicate"][0], "FAIL")

    def test_example_block_must_be_contiguous_and_once(self):
        block = (LIB / "examples/ex4.expected").read_text("ascii").splitlines()
        twice = "\n".join(block + block)
        self.assertEqual(self.judge("BSL4A", extra={"RN5": twice})["bsl4-direct"][0], "FAIL")
        spaced = "\n".join(block[:3] + ["noise"] + block[3:])
        self.assertEqual(self.judge("BSL4A", extra={"RN5": spaced})["bsl4-direct"][0], "FAIL")


if __name__ == "__main__":
    unittest.main()
