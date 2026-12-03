import contextlib
import io
import unittest
from pathlib import Path

from recipebox.cli import main

EXAMPLES = Path(__file__).resolve().parents[1] / "examples"


class CliTest(unittest.TestCase):
    def test_show_scales_to_the_requested_servings(self):
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            main(["show", str(EXAMPLES / "pancakes.txt"), "--serves", "8"])
        self.assertIn("400 g flour", out.getvalue())
        self.assertIn("(serves 8)", out.getvalue())
