"""Offline checks for release selection, sidebar preservation and failed merges."""
from pathlib import Path
import subprocess
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]


class ReleaseTests(unittest.TestCase):
    def test_no_publication_or_nightly_builds(self):
        flow = ROOT / ".github/workflows/updates.yml"
        self.assertTrue(flow.exists(), "No hourly update workflow")
        text = flow.read_text()
        self.assertIn("cron:", text)
        self.assertIn("--draft", text)
        self.assertNotIn("release publish", text)
        self.assertNotIn("push origin main", text)

    def test_releases(self):
        from update import select
        old = dict(version="0.1.18", t3="1"*40, j3="2"*40)
        def release(v, **kwargs):
            return dict(tag_name=v, prerelease=False, draft=False, **kwargs)
        for version in ["v0.1.17", "v0.1.19-nightly.1", "0.1.19", "v0.1.19/other"]:
            with self.assertRaises(ValueError):
                select(old, release(version), old["t3"], old["j3"])
        for key in ["draft", "prerelease"]:
            with self.assertRaises(ValueError):
                select(old, {**release("v0.1.19"), key: True}, "3"*40, old["j3"])
        with self.assertRaises(ValueError):
            select(old, release("v0.1.18"), "4"*40, old["j3"])
        self.assertEqual(select(old, release("v0.1.18"), old["t3"], old["j3"]), old)
        self.assertEqual(select(old, release("v0.1.18"), old["t3"], "3"*40)["j3"], "3"*40)
        self.assertEqual(select(old, release("v0.1.19"), "4"*40, old["j3"])["version"], "0.1.19")

    def test_sidebar(self):
        patch = (ROOT / "frontend.patch").read_text()
        for value in ['"boringSidebarEnabled": true', 'aria-label={gt`Sidebar view`}',
                      'couleursDesMachines', 'rangerInbox', 'j3-inbox-demo.png',
                      'current: APP_VERSION']:
            self.assertTrue(value in patch, f"Missing {value}")

    def test_sidebar_icon_dimensions_before_css(self):
        patch = (ROOT / "frontend.patch").read_text()
        # Removed lines in the patch describe the original T3 icons.
        patch = "\n".join(line for line in patch.splitlines() if not line.startswith("-"))
        for name in ("FolderFilledIcon", "CloudFilledIcon", "FilledGlyphIcon"):
            start = patch.index(name)
            svg = patch[start:].split("<svg ", 1)[1].split(">", 1)[0]
            self.assertIn('width="', svg, name)
            self.assertIn('height="', svg, name)

    def test_candidate_site(self):
        from render import rewrite
        old = dict(version="0.1.18", t3="1"*40, j3="2"*40)
        first = dict(version="0.1.18", t3="1"*40, j3="3"*40)
        second = dict(version="0.1.19", t3="4"*40, j3="5"*40)
        template = "T3 0.1.18 /releases/download/v0.1.18/J3-Glass-0.1.18.zip.sha256"
        text = rewrite(template, old, first)
        self.assertIn("/v0.1.18-glass.333333333333/J3-Glass-0.1.18-333333333333.zip", text)
        text = rewrite(text, first, second)
        self.assertEqual(text, "T3 0.1.19 /releases/download/v0.1.19-glass.555555555555/J3-Glass-0.1.19-555555555555.zip.sha256")

    def test_conflict_stops_update(self):
        from update import apply
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp)
            def git(*args):
                return subprocess.check_output(["git", "-C", tmp, *args])
            git("init", "-q")
            file = path / "example"
            file.write_text("old\n")
            git("add", "example")
            file.write_text("new\n")
            patch = git("diff", "--binary")
            file.write_text("local\n")
            git("add", "example")
            with self.assertRaisesRegex(RuntimeError, "example"):
                apply(path, patch, "fixture")


if __name__ == "__main__":
    unittest.main()
