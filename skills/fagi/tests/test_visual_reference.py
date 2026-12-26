import json
from pathlib import Path
import sys
import tempfile
import unittest

main_dir = Path(__file__).resolve().parents[1]
expert = main_dir / 'fagi-xhs-visual-designer'
if not expert.is_dir():
    expert = main_dir.parent / 'fagi-xhs-visual-designer'
sys.path.insert(0, str(expert / 'scripts'))
import reference


class TestReference(unittest.TestCase):
    def test_directions(self):
        for n in range(1, 11):
            path = expert / "originals" / ("S%02d.jpg" % n)
            self.assertTrue(path.read_bytes().startswith(b"\xff\xd8"))
        for folder in [main_dir, expert]:
            self.assertIn("同一张原图", (folder / "SKILL.md").read_text(encoding="utf8"))

    def test_lock(self):
        with tempfile.TemporaryDirectory() as tmp:
            lock = Path(tmp) / "pair.json"
            a = "a" * 64
            reference.run("before", lock, "private-web", a, [])
            self.assertEqual(set(json.loads(lock.read_text())), {"digest", "kind"})
            with self.assertRaises(FileExistsError):
                reference.run("before", lock, "private-web", a, [])
            with self.assertRaises(ValueError):
                reference.run("after", lock, "private-web", "b" * 64, ["result.jpg"])
            with self.assertRaises(ValueError):
                reference.run("after", lock, "private-web", a, [])
            with self.assertRaises(ValueError):
                reference.identify("original", "../test")

    def test_local(self):
        try:
            import PIL
        except ImportError:
            self.skipTest("Pillow unavailable")
        with tempfile.TemporaryDirectory() as tmp:
            lock = Path(tmp) / "pair.json"
            original = expert / "originals" / "S01.jpg"
            reference.run("before", lock, "original", "S01", [])
            with self.assertRaises(ValueError):
                reference.run("after", lock, "original", "S01", [original])
            with self.assertRaises(ValueError):
                reference.run("after", lock, "original", "S02", [original])
            reference.run("after", lock, "original", "S01", [expert / "layout-atlas.png"])
