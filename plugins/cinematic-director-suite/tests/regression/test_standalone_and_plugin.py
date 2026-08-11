from __future__ import annotations

import json
import re
import subprocess
import sys
import unittest
from pathlib import Path

from support.suite_harness import PLUGIN_ROOT


SKILLS = (
    "cinematic-director",
    "cinematic-composition-director",
    "emotion-to-performance",
    "dialogue-emotion-director",
    "jimeng-seedance-director",
)


class StandaloneAndPluginRegressionTests(unittest.TestCase):
    def test_manifest_discovers_five_skills(self) -> None:
        manifest = json.loads((PLUGIN_ROOT / ".codex-plugin" / "plugin.json").read_text(encoding="utf-8"))
        self.assertEqual("cinematic-director-suite", manifest["name"])
        self.assertEqual("./skills/", manifest["skills"])
        for skill in SKILLS:
            self.assertTrue((PLUGIN_ROOT / "skills" / skill / "SKILL.md").is_file(), skill)

    def test_all_json_documents_parse(self) -> None:
        for path in PLUGIN_ROOT.rglob("*.json"):
            with self.subTest(path=path):
                json.loads(path.read_text(encoding="utf-8"))

    def test_skill_names_and_descriptions_are_distinct(self) -> None:
        descriptions = []
        for skill in SKILLS:
            text = (PLUGIN_ROOT / "skills" / skill / "SKILL.md").read_text(encoding="utf-8")
            name = re.search(r"^name:\s*(.+)$", text, re.MULTILINE).group(1).strip()
            description = re.search(r"^description:\s*(.+)$", text, re.MULTILINE).group(1).strip()
            self.assertEqual(skill, name)
            self.assertGreater(len(description), 20)
            descriptions.append(description)
        self.assertEqual(len(descriptions), len(set(descriptions)))

    def test_each_skill_retains_standalone_mode(self) -> None:
        for skill in SKILLS[1:]:
            text = (PLUGIN_ROOT / "skills" / skill / "SKILL.md").read_text(encoding="utf-8")
            self.assertIn("STANDALONE", text, skill)
        orchestrator = (PLUGIN_ROOT / "skills" / SKILLS[0] / "SKILL.md").read_text(encoding="utf-8")
        self.assertIn("ORCHESTRATOR", orchestrator)

    def test_all_markdown_links_resolve(self) -> None:
        link_re = re.compile(r"\[[^\]]+\]\(([^)]+)\)")
        for skill in SKILLS:
            skill_root = PLUGIN_ROOT / "skills" / skill
            for source in skill_root.rglob("*.md"):
                for target in link_re.findall(source.read_text(encoding="utf-8")):
                    if "://" in target or target.startswith("#"):
                        continue
                    resolved = (source.parent / target).resolve()
                    self.assertTrue(resolved.exists(), f"{source}: {target}")

    def test_no_hard_coded_absolute_paths(self) -> None:
        offenders = []
        this_test = Path(__file__).resolve()
        windows_absolute = re.compile(r"(?<![A-Za-z0-9])[A-Za-z]:[\\/]")
        for path in PLUGIN_ROOT.rglob("*"):
            if path.is_file() and path.suffix.lower() in {".md", ".json", ".yaml", ".py"}:
                if path.resolve() == this_test:
                    continue
                text = path.read_text(encoding="utf-8")
                if windows_absolute.search(text):
                    offenders.append(str(path))
        self.assertEqual([], offenders)

    def test_existing_scripts_remain_executable(self) -> None:
        commands = [
            [sys.executable, "-B", str(PLUGIN_ROOT / "skills" / "cinematic-composition-director" / "scripts" / "validate_director_core.py"), "--help"],
            [sys.executable, "-B", str(PLUGIN_ROOT / "skills" / "jimeng-seedance-director" / "scripts" / "validate_prompt.py"), "--help"],
            [sys.executable, "-B", str(PLUGIN_ROOT / "shared" / "schemas" / "validate_director_package.py"), "--help"],
            [sys.executable, "-B", str(PLUGIN_ROOT / "shared" / "contracts" / "route_request.py"), "--help"],
        ]
        for command in commands:
            completed = subprocess.run(command, capture_output=True, text=True, encoding="utf-8")
            self.assertEqual(0, completed.returncode, completed.stderr)


if __name__ == "__main__":
    unittest.main()
