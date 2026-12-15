from pathlib import Path
import copy
import hashlib
import json
import sys
import tempfile
import unittest

import ezdxf
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from render_approved_symbols import render


class ApprovedRenderTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)
        original = self.root / "fixture-original.txt"
        original.write_text("Synthetic test fixture, not a real EPLAN or Mengge source.",
                            encoding="utf-8")
        library = self.root / "fixture-export.dxf"
        doc = ezdxf.new("R2007", units=4)
        block = doc.blocks.new("TEST_RELAY", base_point=(1, 2))
        block.add_line((0, 0), (2, 3))
        block.add_circle((2, 2), 1)
        doc.blocks.new("CCSYM001").add_line((0, 0), (2, 2))
        doc.blocks.new("TEST_NESTED").add_blockref("TEST_RELAY", (0, 0))
        doc.saveas(library)
        sha = lambda p: hashlib.sha256(p.read_bytes()).hexdigest()
        self.manifest = {
            "schema_version": 1, "sources": {"fixture": {
                "library": "user-eplan", "original": original.name,
                "original_sha256": sha(original), "dxf": library.name,
                "dxf_sha256": sha(library)}},
            "symbols": {"relay": {
                "status": "approved", "source": "fixture", "block": "TEST_RELAY",
                "native_id": "TEST", "variant": "TEST_NC",
                "approval_reference": "synthetic fixture only", "pins": {"A1": [0, 0]}}}}
        self.plan = {"schema_version": 1, "placements": [
            {"ref": "Q1-coil", "symbol": "relay", "x": 2, "y": 3},
            {"ref": "Q2-coil", "symbol": "relay", "x": 20, "y": 7, "rotation": 90}]}
        self.out = self.root / "review.dxf"

    def run_case(self):
        files = []
        for name, obj in [("manifest", self.manifest), ("plan", self.plan)]:
            p = self.root / f"{name}.json"
            p.write_text(json.dumps(obj), encoding="utf-8")
            files.append(p)
        return render(*files, self.out)

    def check_blocked(self, message):
        with self.assertRaisesRegex(ValueError, message):
            self.run_case()
        self.assertFalse(self.out.exists())
        self.assertFalse(self.out.with_suffix(".symbols.json").exists())

    def test_positive_keeps_blocks_and_per_instance_provenance(self):
        result = self.run_case()
        self.assertEqual(result["placements"], 2)
        self.assertTrue(result["review_only"])
        doc = ezdxf.readfile(self.out)
        self.assertEqual(doc.dxfversion, "AC1021")
        self.assertEqual(len(doc.blocks["TEST_RELAY"]), 2)
        self.assertNotIn("CCSYM001", doc.blocks)
        self.assertEqual(tuple(doc.blocks["TEST_RELAY"].block.dxf.base_point), (1,2,0))
        report = json.loads(self.out.with_suffix(".symbols.json").read_text(encoding="utf-8"))
        self.assertEqual(report["drawing_sha256"], hashlib.sha256(self.out.read_bytes()).hexdigest())
        self.assertEqual([row["ref"] for row in report["placements"]], ["Q1-coil", "Q2-coil"])
        self.assertEqual([row["handle"] for row in report["placements"]],
                         [e.dxf.handle for e in doc.modelspace()])
        first = self.out.read_bytes()
        with self.assertRaisesRegex(ValueError, "overwrite"):
            self.run_case()
        self.assertEqual(self.out.read_bytes(), first)

    def test_missing_or_unapproved(self):
        self.plan["placements"][0]["symbol"] = "missing"
        self.manifest["symbols"]["relay"]["status"] = "pending"
        self.check_blocked("Q1-coil: missing; Q2-coil: relay")

    def test_external_family(self):
        self.manifest["sources"]["fixture"]["library"] = "extra"
        self.check_blocked("not a specified main library")

    def test_tampered_original(self):
        (self.root / "fixture-original.txt").write_text("tampered", encoding="utf-8")
        self.check_blocked("SHA-256 mismatch")

    def test_tampered_export(self):
        self.manifest["sources"]["fixture"]["dxf_sha256"] = "0" * 64
        self.check_blocked("SHA-256 mismatch")

    def test_missing_named_block(self):
        self.manifest["symbols"]["relay"]["block"] = "NOT_IN_SOURCE"
        self.check_blocked("block missing")

    def test_nested_and_legacy_are_rejected(self):
        for name, error in [("TEST_NESTED", "nested"), ("CCSYM001", "legacy")]:
            self.manifest["symbols"]["relay"]["block"] = name
            self.check_blocked(error)

    def test_conflicting_symbol_aliases(self):
        self.manifest["symbols"]["second"] = copy.deepcopy(self.manifest["symbols"]["relay"])
        self.plan["placements"][-1]["symbol"] = "second"
        self.check_blocked("conflicting approved entries")


if __name__ == "__main__":
    unittest.main()
