#!/usr/bin/env python3
"""The bundled carry-on copy must match carry-on.lock.json.

Run from the repository root:
  python3 -m unittest discover -s tests -v
"""

import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
TOOL = ROOT / "tools" / "sync_carry_on.py"


def run_check(root: Path) -> subprocess.CompletedProcess:
    return subprocess.run([sys.executable, "-I", str(TOOL), "--check", "--root", str(root)],
                          capture_output=True, text=True)


class CarryOnCopyTests(unittest.TestCase):
    def test_bundled_copy_matches_lock(self):
        res = run_check(ROOT)
        self.assertEqual(res.returncode, 0, res.stderr)

    def test_edit_inside_bundle_is_caught(self):
        with tempfile.TemporaryDirectory() as tmp:
            t = Path(tmp)
            shutil.copytree(ROOT / "skills" / "carry-on", t / "skills" / "carry-on")
            shutil.copy(ROOT / "carry-on.lock.json", t / "carry-on.lock.json")
            self.assertEqual(run_check(t).returncode, 0)
            skill = t / "skills" / "carry-on" / "SKILL.md"
            skill.write_text(skill.read_text() + "\nlocal edit\n")
            res = run_check(t)
            self.assertEqual(res.returncode, 1)
            self.assertIn("do not edit it here", res.stderr)

    def test_python_caches_do_not_count_as_edits(self):
        with tempfile.TemporaryDirectory() as tmp:
            t = Path(tmp)
            shutil.copytree(ROOT / "skills" / "carry-on", t / "skills" / "carry-on")
            shutil.copy(ROOT / "carry-on.lock.json", t / "carry-on.lock.json")
            cache = t / "skills" / "carry-on" / "scripts" / "__pycache__"
            cache.mkdir(parents=True, exist_ok=True)
            (cache / "x.cpython-314.pyc").write_bytes(b"\0")
            self.assertEqual(run_check(t).returncode, 0)


if __name__ == "__main__":
    unittest.main()
