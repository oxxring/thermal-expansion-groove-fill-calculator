import json
import pathlib
import re
import subprocess
import sys
import unittest

REPO_ROOT = pathlib.Path(__file__).resolve().parents[1]
for _p in (REPO_ROOT / "src", REPO_ROOT / "scripts"):
    if str(_p) not in sys.path:
        sys.path.insert(0, str(_p))

from oxxring_thermal_fill import screen_thermal_groove_fill  # noqa: E402

FORBIDDEN_TM = re.compile(r"\b(viton|kalrez|buna-?n|teflon|aflas|dupont|chemours)\b", re.I)


class TestThermalGrooveFill(unittest.TestCase):
    def test_nominal_static_nbr_pass(self) -> None:
        res = screen_thermal_groove_fill(
            cs_mm=3.53,
            groove_depth_mm=2.82,
            groove_width_mm=4.90,
            material="NBR",
            temp_c=85.0,
            swell_pct=4.0,
            service="static",
        )
        self.assertEqual(res["status"], "PASS")
        self.assertLess(res["metrics"]["hot_fill_pct"], 85.0)
        self.assertEqual(res["warnings"], [])

    def test_hot_vmq_thermal_overfill_fails(self) -> None:
        res = screen_thermal_groove_fill(
            cs_mm=3.53,
            groove_depth_mm=2.85,
            groove_width_mm=4.30,
            material="VMQ",
            temp_c=190.0,
            swell_pct=5.0,
            service="static",
        )
        self.assertEqual(res["status"], "FAIL")
        self.assertGreater(res["metrics"]["hot_fill_pct"], 85.0)
        self.assertTrue(any("OVERFILL" in w or "CRITICAL" in w for w in res["warnings"]))
        self.assertGreater(res["metrics"]["recommended_min_width_mm"], 4.30)

    def test_dynamic_80pct_stricter_than_static(self) -> None:
        res = screen_thermal_groove_fill(
            cs_mm=2.62,
            groove_depth_mm=2.24,
            groove_width_mm=3.20,
            material="FKM",
            temp_c=160.0,
            swell_pct=3.0,
            service="dynamic",
        )
        self.assertEqual(res["status"], "FAIL")
        self.assertLess(res["metrics"]["hot_fill_pct"], 85.0)
        self.assertGreater(res["metrics"]["hot_fill_pct"], 80.0)

    def test_critical_above_100pct_lock(self) -> None:
        res = screen_thermal_groove_fill(
            cs_mm=5.33,
            groove_depth_mm=4.10,
            groove_width_mm=5.60,
            material="FFKM",
            temp_c=240.0,
            swell_pct=6.0,
            service="static",
        )
        self.assertEqual(res["status"], "FAIL")
        self.assertGreater(res["metrics"]["hot_fill_pct"], 100.0)
        self.assertTrue(any("CRITICAL_THERMAL_LOCK" in w for w in res["warnings"]))

    def test_temp_over_ceiling_caution(self) -> None:
        res = screen_thermal_groove_fill(
            cs_mm=3.53,
            groove_depth_mm=2.82,
            groove_width_mm=5.20,
            material="NBR",
            temp_c=130.0,
            swell_pct=0.0,
            service="static",
        )
        self.assertEqual(res["status"], "CAUTION")
        self.assertTrue(any("TEMP_OVER_CEILING" in w for w in res["warnings"]))

    def test_recommended_width_satisfies_limit(self) -> None:
        res = screen_thermal_groove_fill(
            cs_mm=3.53,
            groove_depth_mm=2.85,
            groove_width_mm=4.10,
            material="EPDM",
            temp_c=135.0,
            swell_pct=4.0,
            service="static",
        )
        min_w = res["metrics"]["recommended_min_width_mm"]
        recheck = screen_thermal_groove_fill(
            cs_mm=3.53,
            groove_depth_mm=2.85,
            groove_width_mm=min_w + 0.02,
            material="EPDM",
            temp_c=135.0,
            swell_pct=4.0,
            service="static",
        )
        self.assertLessEqual(recheck["metrics"]["hot_fill_pct"], 85.0)

    def test_invalid_inputs_raise(self) -> None:
        with self.assertRaises(ValueError):
            screen_thermal_groove_fill(0, 2.0, 3.0, "FKM", 100)
        with self.assertRaises(ValueError):
            screen_thermal_groove_fill(2.0, 1.5, 3.0, "UNKNOWN", 100)
        with self.assertRaises(ValueError):
            screen_thermal_groove_fill(2.0, 1.5, 3.0, "FKM", 100, swell_pct=250)

    def test_cli_json_and_zero_trademarks(self) -> None:
        out = subprocess.check_output(
            [
                sys.executable,
                str(REPO_ROOT / "scripts" / "thermal_groove_fill.py"),
                "--cs-mm", "3.53",
                "--groove-depth-mm", "2.85",
                "--groove-width-mm", "4.80",
                "--material", "VMQ",
                "--temp-c", "180",
                "--swell-pct", "5",
                "--service", "static",
                "--json",
            ],
            text=True,
        )
        parsed = json.loads(out)
        self.assertIn(parsed["status"], {"PASS", "CAUTION", "FAIL"})
        self.assertEqual(parsed["material"], "VMQ")

        skip_dirs = {".git", "build", "dist", ".venv", "__pycache__"}
        for p in REPO_ROOT.rglob("*"):
            if p.resolve() == pathlib.Path(__file__).resolve() or any(d in p.parts for d in skip_dirs):
                continue
            if p.is_file() and p.suffix in {".py", ".md", ".cff", ".toml", ".txt", ".json"}:
                content = p.read_text(encoding="utf-8", errors="ignore")
                self.assertEqual(FORBIDDEN_TM.findall(content), [], f"Trademark leak in {p}")


if __name__ == "__main__":
    unittest.main()
