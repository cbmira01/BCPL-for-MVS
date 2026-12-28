"""Offline checks of the Standard Library sample members (REL.2 E5, draft until the bench judges them)."""
from pathlib import Path
import re
import sys
import unittest

import yaml

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(HERE))
import render_bsl_sample as r  # noqa: E402
import tape_jcl as t  # noqa: E402

DRAFT = ROOT / "packaging/distribution/manifest/drafts/BCPL-0.2.0-rc1.draft.yaml"


class Sample(unittest.TestCase):
    def test_section_table_is_the_host_generators_text(self):
        table = r.section_table(["BSLSTR", "BSLCVT"])
        self.assertIn("EXTRN BSLSTR,BSLCVT", table)
        self.assertIn("DC    A(BSLSTR)", table)
        self.assertTrue(table.startswith("BCPLSTB  CSECT"))

    def test_job_is_site_independent_and_fits_after_worst_case_tailoring(self):
        job = r.sample_job()
        self.assertNotIn("HERC02", job)
        self.assertNotRegex(job, r"(?m)^//\S+\s+JOB\b")
        self.assertTrue(all(len(l) <= t.WIDTH for l in job.splitlines() if l.startswith("//") and not l.startswith("//*")))
        for hlq, site in (("A", "B"), ("ABCDEFGH", "ABCDEFGH")):
            out = t.tailor(job, hlq, site)
            self.assertTrue(all(len(l) <= 71 for l in out.splitlines() if l.startswith("//") and not l.startswith("//*")))
            self.assertNotIn("@", out)

    def test_every_dataset_the_job_names_is_in_the_draft_manifest(self):
        manifest = yaml.safe_load(DRAFT.read_text())
        targets = {row["target_dsn_template"].replace("{HLQ}.", "@HLQ@.").replace(".BCPL.", ".BCPL.@SITE@.", 1)
                   for row in manifest["datasets"][2:]}
        named = set(re.findall(r"DSN=(@HLQ@\.BCPL\.@SITE@\.[A-Z0-9.]+?)(?:\(|,|$)", r.sample_job(), re.M))
        self.assertTrue(named)
        self.assertEqual(named - targets, set())
        row = {x.get("bsl_key"): x for x in manifest["datasets"] if x.get("bsl_key")}
        self.assertIn(r.EXAMPLE["member"], row["BSL_SAMPLE"]["members"])
        self.assertIn(r.EXAMPLE["expected"], row["BSL_SAMPLE"]["members"])
        self.assertEqual(set(r.HEADER_MEMBERS), set(row["BSL_HEADERS"]["members"]))
        self.assertTrue(set(r.EXAMPLE["sections"]) <= set(row["BSL_OBJ"]["members"]))
        self.assertIn("SECTAB", row["BSL_SAMPLE"]["members"])

    def test_example_matches_the_accepted_application_definition(self):
        apps = {a["name"]: a for a in yaml.safe_load((ROOT / "bcpl-standard-library/tests/apps.yaml").read_text())["apps"]}
        self.assertEqual(apps[r.EXAMPLE["name"]]["sections"], r.EXAMPLE["sections"])
        self.assertIn(f"INCLUDE BSL({r.EXAMPLE['sections'][0]})", r.sample_job())

    def test_job_has_the_steps_of_the_accepted_application_pattern(self):
        steps = re.findall(r"(?m)^//(\w+)\s+EXEC PGM=(\S+?)[ ,]", r.sample_job() + " ")
        self.assertEqual([s for s, _ in steps][-4:], ["CMP", "TAB", "LNK", "RUN"])
        self.assertEqual(dict(steps)["CMP"], "CBRCOMP")

    def test_manual_is_plain_ascii_records(self):
        text = r.manual_text(r.MANUAL_SOURCE.read_text(encoding="utf-8"))
        self.assertTrue(all(len(l) <= 72 for l in text.splitlines()))
        self.assertTrue(all(32 <= ord(c) < 127 or c == "\n" for c in text))
        self.assertNotIn("](", text)
        self.assertIn("BCPL Standard Library", text)
        self.assertRaises(ValueError, r.manual_text, "caf\u00e9\n")

    def test_render_returns_the_three_members(self):
        self.assertEqual(set(r.render()), {"SECTAB", "SAMPJCL", "MANUAL"})


if __name__ == "__main__":
    unittest.main()
