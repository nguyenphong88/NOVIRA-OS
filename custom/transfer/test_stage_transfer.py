import ast
from pathlib import Path
import tempfile
import unittest

import stage


class TransferTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name).resolve()
        self.app = self.root / stage.APP
        self.app.parent.mkdir(parents=True)
        source = Path(__file__).resolve().parents[2] / "packages/caramos-ota" / stage.APP
        self.source = source.read_bytes().replace(b"\r\n", b"\n")
        self.app.write_bytes(self.source)
        logo = self.root / stage.LOGO
        logo.parent.mkdir(parents=True)
        logo.write_bytes(b"\x89PNG\r\n\x1a\n")

    def test_repeat_and_scope(self):
        self.assertTrue(stage.stage(self.root))
        self.assertFalse(stage.stage(self.root))
        result = self.app.read_bytes()
        self.assertIn(stage.NEW.encode(), result)
        self.assertNotIn(stage.OLD.encode(), result)
        self.assertEqual(self.source.split(b"def build_window")[1], result.split(b"def build_window")[1])
        func = next(f for f in ast.parse(result).body if getattr(f, "name", "") == "locked_text")
        for vi, phrase in ((True, "Ổ đĩa"), (False, "this disk")):
            ns = {"prefers_vietnamese": lambda: vi}
            exec(compile(ast.Module([func], []), "<locked_text>", "exec"), ns)
            message = ns["locked_text"]()
            self.assertIn(phrase, message)
            self.assertIn("NOVIRA", message)
            self.assertNotIn("Caram", message)

    def test_preserve_new_upstream(self):
        self.app.write_bytes(self.source + b"\n")
        with self.assertRaises(ValueError):
            stage.stage(self.root)
        self.assertEqual(self.app.read_bytes(), self.source + b"\n")

    def test_missing_brand(self):
        (self.root / stage.LOGO).unlink()
        with self.assertRaises(FileNotFoundError):
            stage.stage(self.root)
        self.assertEqual(self.app.read_bytes(), self.source)

    def test_reject_host(self):
        with self.assertRaises(ValueError):
            stage.stage(self.root.anchor)
