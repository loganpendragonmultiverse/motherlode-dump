import tempfile
import unittest
from pathlib import Path
from sample_island import estimate, generate


class Island(unittest.TestCase):
    def test_resume_and_reject_drift(self):
        with tempfile.TemporaryDirectory() as root:
            out = Path(root) / "preview"
            plan = estimate(1000, 20)
            generate(out, plan, stop_after=4)
            self.assertFalse((out / "index.html").exists())
            generate(out, plan, resume=True)
            page = (out / "index.html").read_text(encoding="utf-8")
            self.assertIn("2 imported features", page)
            self.assertIn("data:image/png", page)
            self.assertIn("<polygon", page)
            self.assertIn("<polyline", page)
            with self.assertRaises(ValueError):
                generate(out, estimate(1000, 10), resume=True)
            (out / "row-0000.rgb").write_bytes(b"broken")
            with self.assertRaises(ValueError):
                generate(out, plan, resume=True)

    def test_large_request_stays_a_plan(self):
        self.assertFalse(estimate(10000, 1)["preset_fits"])
        with self.assertRaises(ValueError):
            estimate(1000, 0)
