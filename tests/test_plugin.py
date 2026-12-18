import json
import re
import shutil
import tempfile
import unittest
from pathlib import Path
from urllib.parse import urlsplit

import yaml

ROOT = Path(__file__).resolve().parents[1]
NAME = "skill-metaskill"
SKILL = ROOT / "skills" / NAME


class PluginTests(unittest.TestCase):
    def test_marketplaces_load_the_same_skill_and_version(self):
        def listing(directory):
            market = json.loads((ROOT / directory / "marketplace.json").read_text())
            self.assertEqual(market["name"], NAME)
            (entry,) = market["plugins"]
            self.assertEqual(entry["name"], NAME)
            return entry

        def manifest(source, directory):
            self.assertTrue(source.startswith("./"))
            root = (ROOT / source).resolve(strict=True)
            self.assertEqual(root, ROOT)
            plugin = json.loads((root / directory / "plugin.json").read_text())
            self.assertEqual(plugin["name"], NAME)
            return plugin

        claude = listing(".claude-plugin")
        codex = listing(".agents/plugins")
        self.assertEqual(codex["source"]["source"], "local")
        self.assertNotIn("version", codex)
        claude_plugin = manifest(claude["source"], ".claude-plugin")
        codex_plugin = manifest(codex["source"]["path"], ".codex-plugin")
        self.assertRegex(claude["version"], r"^\d+\.\d+\.\d+$")
        for plugin in (claude_plugin, codex_plugin):
            self.assertEqual(plugin["version"], claude["version"])
        for path in (claude_plugin.get("skills", "./skills"), codex_plugin["skills"]):
            self.assertTrue(path.startswith("./"))
            self.assertEqual((ROOT / path / NAME).resolve(strict=True), SKILL)
            self.assertTrue((SKILL / "SKILL.md").is_file())

    def test_standalone_discovery_and_references(self):
        with tempfile.TemporaryDirectory() as tmp:
            skill = shutil.copytree(SKILL, Path(tmp).resolve() / NAME, symlinks=True)
            document = (skill / "SKILL.md").read_text()
            header = re.match(r"\A---\n(.*?)\n---\n", document, re.DOTALL)
            self.assertIsNotNone(header)
            metadata = yaml.safe_load(header[1])
            self.assertEqual(metadata["name"], skill.name)
            self.assertIsInstance(metadata["description"], str)
            self.assertTrue(metadata["description"].strip())
            self.assertIn("](references/infrastructure.md)", document)
            for page in skill.rglob("*.md"):
                self.assertTrue(page.resolve().is_relative_to(skill), page)
                for link in re.findall(r"\]\(([^)]+)\)", page.read_text()):
                    url = urlsplit(link)
                    if url.scheme in ("http", "https") or not url.path:
                        continue
                    target = (page.parent / url.path).resolve()
                    self.assertTrue(target.is_relative_to(skill) and target.is_file(), link)
