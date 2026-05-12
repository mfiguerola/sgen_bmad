# /// script
# requires-python = ">=3.9"
# dependencies = ["Pillow>=10.0"]
# ///

#!/usr/bin/env python3
"""
Unit tests for verify-image.py.

Usage:
  python3 skills/sng-visual-qa/scripts/tests/test-verify-image.py
"""
import json
import os
import sys
import tempfile
import unittest

# Load verify-image.py via importlib (hyphenated filename can't be imported directly)
import importlib.util

_spec = importlib.util.spec_from_file_location(
    "verify_image",
    os.path.join(os.path.dirname(__file__), "..", "verify-image.py"),
)
_mod = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_mod)
verify = _mod.verify


def _make_valid_png(path: str, width: int = 100, height: int = 80) -> None:
    from PIL import Image
    img = Image.new("RGB", (width, height), color=(255, 0, 0))
    img.save(path, format="PNG")


class TestVerifyImage(unittest.TestCase):

    def test_valid_png_returns_ok(self):
        with tempfile.NamedTemporaryFile(suffix=".png", delete=False) as f:
            tmp = f.name
        try:
            _make_valid_png(tmp, width=1440, height=900)
            result = verify(tmp)
            self.assertEqual(result["status"], "ok")
            self.assertEqual(result["format"], "PNG")
            self.assertEqual(result["width"], 1440)
            self.assertEqual(result["height"], 900)
            self.assertGreater(result["size_kb"], 0)
        finally:
            os.unlink(tmp)

    def test_missing_file_returns_fail(self):
        result = verify("/nonexistent/path/image.png")
        self.assertEqual(result["status"], "fail")
        self.assertIn("file not found", result["reason"])

    def test_empty_file_returns_fail(self):
        with tempfile.NamedTemporaryFile(suffix=".png", delete=False) as f:
            tmp = f.name
        try:
            result = verify(tmp)
            self.assertEqual(result["status"], "fail")
            self.assertIn("0 bytes", result["reason"])
        finally:
            os.unlink(tmp)

    def test_corrupt_file_returns_fail(self):
        with tempfile.NamedTemporaryFile(suffix=".png", delete=False) as f:
            f.write(b"this is not a valid PNG file at all \x00\x01\x02")
            tmp = f.name
        try:
            result = verify(tmp)
            self.assertEqual(result["status"], "fail")
        finally:
            os.unlink(tmp)

    def test_valid_png_json_output_structure(self):
        with tempfile.NamedTemporaryFile(suffix=".png", delete=False) as f:
            tmp = f.name
        try:
            _make_valid_png(tmp)
            result = verify(tmp)
            self.assertIn("status", result)
            self.assertIn("format", result)
            self.assertIn("width", result)
            self.assertIn("height", result)
            self.assertIn("size_kb", result)
            # Ensure JSON-serializable
            json.dumps(result)
        finally:
            os.unlink(tmp)

    def test_fail_result_json_structure(self):
        result = verify("/nonexistent.png")
        self.assertIn("status", result)
        self.assertIn("reason", result)
        self.assertEqual(result["status"], "fail")
        json.dumps(result)


if __name__ == "__main__":
    unittest.main(verbosity=2)
