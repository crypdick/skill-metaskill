"""Exercise release decisions against a disposable Git history."""

import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

SCRIPT = Path(__file__).resolve().parents[1] / "scripts/prepare_release.py"
CLAUDE = ".claude-plugin/plugin.json"
CODEX = ".codex-plugin/plugin.json"
MARKETPLACE = ".claude-plugin/marketplace.json"
NAME = "skill-metaskill"


class ReleaseTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        self.output = self.root / "output"
        self.env = {k: v for k, v in os.environ.items() if not k.startswith("GIT_")}
        self.env.update(GIT_CONFIG_GLOBAL=os.devnull, GIT_CONFIG_NOSYSTEM="1", GITHUB_OUTPUT=str(self.output))
        self.git("init", "-q", "-b", "main")
        self.git("config", "user.name", "Tester")
        self.git("config", "user.email", "tester@example.org")
        self.write(CLAUDE, {"name": NAME, "version": "1.2.3"})
        self.write(CODEX, {"name": NAME, "version": "1.2.3", "skills": "./skills/"})
        self.write(
            MARKETPLACE, {"name": NAME, "plugins": [{"name": NAME, "source": "./", "version": "1.2.3"}]}
        )
        self.base = self.commit("Initial version")

    def write(self, filename, data):
        path = self.root / filename
        path.parent.mkdir(exist_ok=True)
        path.write_text(json.dumps(data), encoding="utf-8")

    def git(self, *args):
        return subprocess.check_output(["git", *args], cwd=self.root, env=self.env, text=True).strip()

    def commit(self, message):
        self.git("add", CLAUDE, CODEX, MARKETPLACE)
        self.git("commit", "-q", "--allow-empty", "-m", message)
        return self.git("rev-parse", "HEAD")

    def run_release(self, source, previous, expected_error=None):
        self.output.write_text("prior=output\n")
        result = subprocess.run(
            [sys.executable, SCRIPT, "--source", source, "--previous", previous],
            cwd=self.root,
            env=self.env,
            capture_output=True,
            text=True,
        )
        if expected_error:
            self.assertNotEqual(result.returncode, 0)
            self.assertIn(expected_error, result.stderr)
            self.assertEqual(self.output.read_text(), "prior=output\n")
            self.assertEqual(self.git("diff", "HEAD"), "")
        else:
            self.assertEqual(result.returncode, 0, result.stderr)

    def assert_release(self, state, version):
        self.assertEqual(self.output.read_text(), f"prior=output\nstate={state}\nversion={version}\n")
        self.assertEqual(json.loads((self.root / CLAUDE).read_text())["version"], version)
        self.assertEqual(
            json.loads((self.root / CODEX).read_text()),
            {"name": NAME, "version": version, "skills": "./skills/"},
        )
        self.assertEqual(
            json.loads((self.root / MARKETPLACE).read_text())["plugins"],
            [{"name": NAME, "source": "./", "version": version}],
        )

    def test_first_push_keeps_declared_version(self):
        self.run_release(self.base, "0" * 40)
        self.assert_release("new", "1.2.3")

    def test_patch_release_and_retry(self):
        source = self.commit("Change skill")
        self.run_release(source, self.base)
        self.assert_release("new", "1.2.4")
        self.commit(f"Release 1.2.4\n\nSource-Commit: {source}")
        self.run_release(source, self.base)
        self.assert_release("retry", "1.2.4")
        self.assertEqual(self.git("diff", "HEAD"), "")

    def test_manual_bump_earlier_in_push(self):
        self.write(CLAUDE, {"name": NAME, "version": "1.10.0"})
        self.commit("Bump minor version")
        self.run_release(self.commit("Adjust docs"), self.base)
        self.assert_release("new", "1.10.0")

    def test_superseded_push_leaves_tree_untouched(self):
        self.commit("Newer commit")
        self.run_release(self.base, "0" * 40)
        self.assert_release("stale", "1.2.3")
        self.assertEqual(self.git("diff", "HEAD"), "")

    def test_reject_invalid_input_before_writes(self):
        self.run_release("HEAD", self.base, "full Git commit SHA")
        self.run_release(self.base, "HEAD", "full Git commit SHA")
        for version, error in (("1.2.2", "decreased"), ("1.02.4", "major.minor.patch")):
            with self.subTest(version=version):
                self.write(CLAUDE, {"name": NAME, "version": version})
                self.run_release(self.commit("Invalid version"), self.base, error)

    def test_reject_wrong_or_duplicate_plugin_before_writes(self):
        for filename in (CLAUDE, CODEX, MARKETPLACE):
            with self.subTest(filename=filename):
                self.git("restore", "--source", self.base, CLAUDE, CODEX, MARKETPLACE)
                data = json.loads((self.root / filename).read_text())
                if filename == MARKETPLACE:
                    data["plugins"] *= 2
                else:
                    data["name"] = "wrong"
                self.write(filename, data)
                self.run_release(self.commit("Invalid identity"), self.base, NAME)
