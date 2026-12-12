# SPDX-License-Identifier: GPL-3.0-or-later
"""Host tests for pi-power-test.py (issue #19). Run: python3 -m unittest discover tools/pi-power"""
import importlib.util
import pathlib
import unittest

HERE = pathlib.Path(__file__).parent
spec = importlib.util.spec_from_file_location("pi_power", HERE / "pi-power-test.py")
pp = importlib.util.module_from_spec(spec)
spec.loader.exec_module(pp)


class ResultsPath(unittest.TestCase):
    def test_one_file_per_camera(self):
        for camera in ("zwo", "hq", "imx296"):
            with self.subTest(camera=camera):
                path = pp.results_path(camera)
                self.assertEqual(path.name, f"pi-power-results-{camera}.csv")
                self.assertEqual(path.parent, pathlib.Path.home())


class CsiFound(unittest.TestCase):
    def test_sensor_model_must_match_camera(self):
        cases = [
            ("hq on imx477", "hq", [{"Model": "imx477"}], True),
            ("imx296 on imx296", "imx296", [{"Model": "imx296"}], True),
            ("hq on imx296", "hq", [{"Model": "imx296"}], False),
            ("imx296 on imx477", "imx296", [{"Model": "imx477"}], False),
            ("no camera", "hq", [], False),
            ("mono variant name", "imx296", [{"Model": "imx296_mono"}], True),
        ]
        for name, camera, info, want in cases:
            with self.subTest(name):
                self.assertEqual(pp.csi_found(camera, info), want)


class CameraChoice(unittest.TestCase):
    def test_parser_accepts_each_camera_and_defaults_to_zwo(self):
        p = pp.parser()
        self.assertEqual(p.parse_args(["idle"]).camera, "zwo")
        for camera in ("zwo", "hq", "imx296"):
            with self.subTest(camera=camera):
                self.assertEqual(p.parse_args(["idle", "--camera", camera]).camera, camera)
        with self.assertRaises(SystemExit):
            p.parse_args(["idle", "--camera", "imx462"])


if __name__ == "__main__":
    unittest.main()
