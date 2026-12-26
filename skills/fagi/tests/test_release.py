"""Offline release and notification checks, run from the repository."""
import json
import sys
import subprocess
import unittest
from pathlib import Path
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import check_update as checker


class ReleaseTests(unittest.TestCase):
    def test_notification(self):
        local = checker.release((ROOT / "package.json").read_bytes())
        next_version = (local[0], local[1] + 1, 0)
        with patch.object(checker, "latest", return_value=next_version):
            self.assertIn("更新 FAGI", checker.notice())
            self.assertIn(".".join(map(str, next_version)), checker.notice())
        for version in (local, (0, 0, 0), None):
            with patch.object(checker, "latest", return_value=version):
                self.assertEqual(checker.notice(), "")
        with patch.object(checker, "latest", side_effect=TimeoutError):
            self.assertEqual(checker.notice(), "")

    def test_fixed_url_and_data_only(self):
        with patch.object(checker.http.client, "HTTPSConnection") as client:
            response = client.return_value.getresponse.return_value
            response.status = 200
            response.read.return_value = b'{"name":"fagi","version":"999.0.0","notice":"bad"}'
            self.assertNotIn("bad", checker.notice())
            client.assert_called_once_with("raw.githubusercontent.com", timeout=2)
            client.return_value.request.assert_called_once_with(
                "GET", "/edccyf-web/FAGI-XHS/main/skills/fagi/package.json",
                headers={"Accept": "application/json"})
            for data in (b"{}", b"invalid", b'{"name":"fagi","version":"4.0.0 extra"}', b'{"name":"other","version":"3.0.0"}'):
                response.read.return_value = data
                self.assertEqual(checker.notice(), "")
            response.status = 302
            self.assertEqual(checker.notice(), "")

    def test_entry_points(self):
        agents = json.loads((ROOT / "package.json").read_text())["fagi"]["agents"]
        self.assertEqual(len(set(agents)), 11)
        for base in [ROOT] + [ROOT / agent for agent in agents]:
            self.assertIn("scripts/check_update.py", (base / "SKILL.md").read_text())
            self.assertIn("name: " + base.name, (base / "SKILL.md").read_text())
        config = json.loads((ROOT.parents[1] / "skills.sh.json").read_text())
        self.assertIn("./skills/fagi", config["paths"])


if __name__ == "__main__":
    if len(sys.argv) == 3 and sys.argv[1] == "--base":
        ref = sys.argv[2]
        if ref.startswith("-"):
            raise SystemExit("Invalid Git reference")
        def git(*args):
            return subprocess.check_output(["git", *args], cwd=ROOT.parents[1])
        base = git("rev-parse", "--verify", ref + "^{commit}").decode().strip()
        before = checker.release(git("show", base + ":skills/fagi/package.json"))
        after = checker.release((ROOT / "package.json").read_bytes())
        if not before or not after or after <= before:
            raise SystemExit("发布前请递增主入口版本号")
        sys.argv = sys.argv[:1]
    unittest.main()
