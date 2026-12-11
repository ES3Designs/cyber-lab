#!/usr/bin/env python3
"""Tests for seclog v0.1. Each test gets its own SECLOG_FILE."""
import os
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import seclog


class SecLogTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.log = Path(self.tmp.name) / "sub" / "seclog.log"
        self.old = os.environ.get("SECLOG_FILE")
        os.environ["SECLOG_FILE"] = str(self.log)

    def tearDown(self):
        if self.old is None:
            os.environ.pop("SECLOG_FILE", None)
        else:
            os.environ["SECLOG_FILE"] = self.old
        self.tmp.cleanup()

    def test_path_env(self):
        self.assertEqual(str(seclog.log_path()), str(self.log))

    def test_path_default(self):
        os.environ.pop("SECLOG_FILE", None)
        self.assertEqual(seclog.log_path().name, "seclog.log")

    def test_add_creates_parent_and_line(self):
        rc = seclog.main(["add", "hello world"])
        self.assertEqual(rc, 0)
        self.assertTrue(self.log.exists())
        text = self.log.read_text(encoding="utf-8")
        self.assertRegex(text, r"^\d{4}-\d\d-\d\dT\d\d:\d\d:\d\dZ \| hello world\n$")

    def test_add_appends(self):
        seclog.main(["add", "one"])
        seclog.main(["add", "two"])
        lines = self.log.read_text(encoding="utf-8").splitlines()
        self.assertEqual(len(lines), 2)
        self.assertTrue(lines[0].endswith("| one"))
        self.assertTrue(lines[1].endswith("| two"))

    def test_tail_default_and_n(self):
        for i in range(15):
            seclog.main(["add", f"m{i}"])
        out = self._tail()
        self.assertEqual(len(out), 10)
        out3 = self._tail("3")
        self.assertEqual(len(out3), 3)
        self.assertTrue(out3[-1].endswith("| m14"))

    def test_tail_missing_file_ok(self):
        self.assertEqual(seclog.main(["tail"]), 0)

    def _tail(self, n=None):
        import io
        from contextlib import redirect_stdout
        buf = io.StringIO()
        args = ["tail"] + ([n] if n else [])
        with redirect_stdout(buf):
            seclog.main(args)
        return buf.getvalue().splitlines()


if __name__ == "__main__":
    unittest.main()
