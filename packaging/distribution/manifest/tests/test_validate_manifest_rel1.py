"""REL.1 schema review checks: native compiler + historical source + standard library. Offline only."""
from __future__ import annotations

import copy
import importlib.util
from pathlib import Path
import unittest

ROOT = Path(__file__).resolve().parents[4]
CODE = ROOT / "tools/distribution/validate-manifest.py"
DRAFT = ROOT / "packaging/distribution/manifest/drafts/BCPL-0.2.0-rc1.draft.yaml"
RC4 = ROOT / "packaging/distribution/manifest/releases/BCPL-0.1.0-rc4.yaml"
spec = importlib.util.spec_from_file_location("rel1_validate", CODE)
v = importlib.util.module_from_spec(spec)
assert spec.loader is not None
spec.loader.exec_module(v)


class Rel1Manifest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.dspal = v.load(v.DSPAL)

    def doc(self):
        return copy.deepcopy(v.load(DRAFT))

    def check(self, doc, **kw):
        return v.check(doc, self.dspal, ROOT, **kw)

    def row(self, doc, key):
        return next(r for r in doc["datasets"] if key in (r.get("dspal_key"), r.get("bsl_key")))

    def fails(self, text, mutate, **kw):
        doc = self.doc()
        mutate(doc)
        with self.assertRaisesRegex(v.ManifestError, text):
            self.check(doc, **kw)

    def test_draft_passes_and_rc4_still_passes(self):
        info = self.check(self.doc())
        self.assertEqual((info["logical_datasets"], info["native_compiler"]), (30, "included"))
        self.check(v.load(RC4))

    def test_draft_is_not_a_candidate_and_names_no_bench(self):
        text = DRAFT.read_text()
        self.assertNotIn("HERC02", text)
        self.assertNotIn("registry_reservation", text)
        self.assertEqual(self.doc()["phase"], "design")
        with self.assertRaises(v.ManifestError):
            self.check(self.doc(), release=True)

    def test_tape_rule_bootstrap_compiler_never_on_tape(self):
        self.fails("CAMB_LOAD must carry CBRCOMP only|candidate member",
                   lambda d: self.row(d, "CAMB_LOAD").update(members=["ICINT20G"]))
        self.fails("development-only dataset CAMB_INTCODE",
                   lambda d: d["datasets"].append({**copy.deepcopy(self.row(d, "CAMB_ASM")), "sequence": 31,
                                                   "dspal_key": "CAMB_INTCODE", "target_dsn_template": "{HLQ}.BCPL.CAMBRIDG.INTCODE"}))

    def test_only_recipient_runnable_native_jobs_ship(self):
        self.assertEqual(self.row(self.doc(), "CAMB_JCL")["members"], ["NCCRT", "NCCAPP", "NCCREB"])
        self.fails("NCCRT, NCCAPP and NCCREB only|incorrect member count",
                   lambda d: self.row(d, "CAMB_JCL").update(members=["NCCRT", "NCCAPP", "NCCREB", "NCCMOD"]))
        self.fails("NCCRT, NCCAPP and NCCREB only",
                   lambda d: self.row(d, "CAMB_JCL").update(members=["NCCRT", "NCCAPP", "NCCDBG"]))

    def test_placeholder_compiler_datasets_are_not_selectable(self):
        self.fails("not a selectable native-compiler release dataset",
                   lambda d: d["datasets"].append({**copy.deepcopy(self.row(d, "CAMB_ASM")), "sequence": 31,
                                                   "dspal_key": "CAMB_TESTS", "target_dsn_template": "{HLQ}.BCPL.CAMBRIDG.TESTS"}))

    def test_library_requires_native_compiler(self):
        def mutate(d):
            d["release"]["native_compiler"] = "absent"
        self.fails("needs the native compiler|native compiler placeholder", mutate)

    def test_bsl_rows_need_the_flag_and_exactly_four_datasets(self):
        self.fails("dependency closure",
                   lambda d: d["release"].update(standard_library="absent"))
        def drop(d):
            d["datasets"] = [r for r in d["datasets"] if r.get("bsl_key") != "BSL_SAMPLE"]
        self.fails("exactly its four datasets", drop)

    def test_bsl_row_rules(self):
        self.fails("no dspal_key", lambda d: self.row(d, "BSL_SOURCE").update(dspal_key="BOOT_SOURCE"))
        self.fails("missing or unsafe Git-backed source",
                   lambda d: self.row(d, "BSL_SOURCE")["source_map"].update(BSLSTR="bcpl-standard-library/src/nope.bcpl"))
        self.fails("missing or unsafe Git-backed source",
                   lambda d: self.row(d, "BSL_SOURCE")["source_map"].update(BSLSTR="../etc/passwd"))
        self.fails("exactly one of source_map or generated_members",
                   lambda d: self.row(d, "BSL_SAMPLE")["generated_members"].pop("MANUAL"))
        self.fails("built not copied",
                   lambda d: self.row(d, "BSL_OBJ").update(source_map={"BSLSTR": "bcpl-standard-library/src/bslstr.bcpl"},
                                                          generated_members={k: "x" for k in ("BSLCVT", "BSLMATH", "BSLARR", "BSLSORT", "BSLCOLL")}))
        self.fails("accepted seven", lambda d: self.row(d, "BSL_HEADERS").update(
            members=self.row(d, "BSL_HEADERS")["members"][:-1],
            source_map={k: p for k, p in self.row(d, "BSL_HEADERS")["source_map"].items() if k != "BSLCOLL"}))
        self.fails("target name mismatch", lambda d: self.row(d, "BSL_OBJ").update(target_dsn_template="{HLQ}.BCPL.BSLOBJ"))

    def test_profiles_must_carry_the_new_groups(self):
        self.fails("dependency closure", lambda d: d["profiles"].update({"combined": ["common", "mr10", "native", "cambridge-source"]}))
        self.fails("dependency closure", lambda d: d["profiles"].update({"mr10-only": ["common", "mr10", "bsl"]}))


if __name__ == "__main__":
    unittest.main()
