import pathlib
import unittest


class TelemetryImage(unittest.TestCase):
    def test_official_python_image(self):
        values = (pathlib.Path(__file__).resolve().parents[1] / "values.yaml").read_text()
        self.assertRegex(values.split("telemetry:", 1)[1],
                         r"(?m)^  image: docker\.io/library/python:3\.12-alpine@sha256:[a-f0-9]{64}$")
