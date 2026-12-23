#!/usr/bin/env python3
"""Tests for the setup templates and the preset overlay.

`/development-company setup` copies `templates/project/`, then each file under
the chosen preset's folder (other than PRESET.md) replaces the base file with
the same path, and new files are added (skills/development-company/SKILL.md,
"Setup", step 2). These tests build a scratch project the same way for the base
template and for every preset, and check the files and sections the team's
process depends on.

Run: python3 tests/test_presets.py   (standard library only)

When you add a preset, add its entry to EXPECTED below: the test fails for a
preset folder it doesn't know, so every preset states what it promises.
"""

from __future__ import annotations

import json
import re
import shutil
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SKILL = ROOT / "skills" / "development-company"
BASE = SKILL / "templates" / "project"
PRESETS = SKILL / "templates" / "presets"

# Per preset: overlay path -> headings or text that must be in the built file.
EXPECTED: dict[str, dict[str, list[str]]] = {
    "regulated-data-platform": {
        "team/PRODUCT.md": ["## Regulated data"],
        "team/GOVERNANCE.md": [
            "## Classification", "## Data contracts", "## Lineage",
            "## Reconciliation", "## Access, de-identification and audit",
            "## Models", "## Generated code",
        ],
        "team/governance/README.md": ["contract-<name>.md"],
    },
    "data-pipeline": {
        "team/GOVERNANCE.md": [
            "## Classification", "## Data contracts", "## Lineage",
            "## Data quality", "## Backfills and replays",
        ],
        "team/governance/README.md": ["contract-<name>.md"],
    },
    "ml-platform": {
        "team/GOVERNANCE.md": [
            "## Training data", "## Lineage", "## Evaluation",
            "## Selection, tuning and compression", "## Serving and rollback",
        ],
    },
    "web-app": {},
}

# Every PRESET.md has these sections, so setup can offer the same starters.
PRESET_SECTIONS = (
    "## Starter: Roadmap (for CLAUDE.md)",
    "## Starter: Conventions (for CLAUDE.md)",
    "## Starter: First request (for team/INBOX.md)",
)

# Guardrails in the settings template that no preset or template change may drop.
REQUIRED_DENY = (
    "Bash(git push --force:*)",
    "Bash(git push origin main:*)",
    "Bash(git branch -D:*)",
    "Bash(gh pr merge:*)",
    "Read(./.env)",
    "Edit(./.claude/settings.json)",
    "Edit(./.cc-safety-net/**)",
)

ROLE_MARKER_RE = re.compile(r"^## .+\((security-engineer|data-scientist|tech-lead)\)\s*$", re.MULTILINE)


def preset_names() -> list[str]:
    return sorted(p.name for p in PRESETS.iterdir() if p.is_dir())


def overlay_files(preset: str) -> list[str]:
    folder = PRESETS / preset
    return sorted(
        str(p.relative_to(folder)) for p in folder.rglob("*")
        if p.is_file() and p.relative_to(folder) != Path("PRESET.md")
    )


def build_project(target: Path, preset: str | None) -> None:
    """Copy the base template, then the preset's files over it, as setup does."""
    shutil.copytree(BASE, target, dirs_exist_ok=True)
    if preset:
        for rel in overlay_files(preset):
            destination = target / rel
            destination.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(PRESETS / preset / rel, destination)
        conventions = target / "team" / "CONVENTIONS.md"
        text, count = re.subn(
            r"^- Preset: none\b", f"- Preset: {preset}", conventions.read_text(encoding="utf-8"),
            flags=re.MULTILINE,
        )
        assert count == 1, "team/CONVENTIONS.md needs exactly one `- Preset: none` line"
        conventions.write_text(text, encoding="utf-8")


def headings(text: str) -> list[str]:
    return [line.strip() for line in text.splitlines() if line.startswith("## ")]


def setup_section() -> str:
    text = (SKILL / "SKILL.md").read_text(encoding="utf-8")
    return text.split("\n## Setup", 1)[1].split("\n## Run", 1)[0]


class ScratchProject(unittest.TestCase):
    def setUp(self) -> None:
        self.tmp = Path(tempfile.mkdtemp(prefix="dc-preset-"))
        self.addCleanup(shutil.rmtree, self.tmp, ignore_errors=True)

    def build(self, preset: str | None) -> Path:
        target = self.tmp / (preset or "base")
        build_project(target, preset)
        return target

    def assert_contains(self, path: Path, needles: list[str]) -> None:
        self.assertTrue(path.is_file(), f"{path.name} missing")
        text = path.read_text(encoding="utf-8")
        for needle in needles:
            self.assertIn(needle, text, f"{path.relative_to(self.tmp)} lacks {needle!r}")


class BaseTemplateTest(ScratchProject):
    def test_base_project_has_the_files_the_process_reads(self) -> None:
        project = self.build(None)
        self.assert_contains(project / "CLAUDE.md", [
            "## Decisions already made", "## Roadmap", "## Conventions",
            "## Code quality standard", "## How work happens here", "@team/TEAM.md",
        ])
        self.assert_contains(project / "team" / "TEAM.md", ["Definition of Done", "## Git model"])
        self.assert_contains(project / "team" / "CONVENTIONS.md", [
            "## Commands", "## Validation ladder", "## Team settings (owner)", "- Preset: none",
        ])
        for name in ("PRODUCT.md", "INBOX.md", "BACKLOG.md", "SPRINT.md", "DECISIONS.md", "DATA.md"):
            self.assertTrue((project / "team" / name).is_file(), f"team/{name} missing")

    def test_settings_keep_the_guardrails(self) -> None:
        project = self.build(None)
        settings = json.loads((project / ".claude" / "settings.json").read_text(encoding="utf-8"))
        deny = settings["permissions"]["deny"]
        for rule in REQUIRED_DENY:
            self.assertIn(rule, deny)
        self.assertEqual(settings.get("attribution"), {"commit": "", "pr": ""})
        self.assertTrue(settings["enabledPlugins"]["development-company@development-company"])
        for path in (project / ".cc-safety-net").rglob("*.json"):
            json.loads(path.read_text(encoding="utf-8"))


class PresetOverlayTest(ScratchProject):
    def test_every_preset_has_expectations(self) -> None:
        self.assertEqual(preset_names(), sorted(EXPECTED), "add new presets to EXPECTED")

    def test_setup_names_every_preset(self) -> None:
        section = setup_section()
        for preset in preset_names():
            self.assertIn(f"`{preset}`", section, f"SKILL.md setup step does not name {preset}")

    def test_preset_md_offers_the_starters(self) -> None:
        for preset in preset_names():
            with self.subTest(preset=preset):
                text = (PRESETS / preset / "PRESET.md").read_text(encoding="utf-8")
                self.assertTrue(text.startswith("# Preset: "))
                for section in PRESET_SECTIONS:
                    self.assertIn(section, text)
                self.assertIn(f"Preset: {preset}", text, "PRESET.md must say which Preset: line setup writes")

    def test_presets_only_touch_team_files(self) -> None:
        # A preset never adds agents or hooks and never changes the guardrails,
        # so its files all live under team/.
        for preset in preset_names():
            with self.subTest(preset=preset):
                for rel in overlay_files(preset):
                    self.assertTrue(rel.startswith("team/"), f"{preset}: {rel} is outside team/")

    def test_overlay_replaces_and_adds_files(self) -> None:
        for preset in preset_names():
            with self.subTest(preset=preset):
                project = self.build(preset)
                overlay = set(overlay_files(preset))
                self.assertEqual(overlay, set(EXPECTED[preset]), f"{preset}: files differ from EXPECTED")
                for rel in overlay:
                    built = (project / rel).read_text(encoding="utf-8")
                    self.assertEqual(built, (PRESETS / preset / rel).read_text(encoding="utf-8"))
                    self.assert_contains(project / rel, EXPECTED[preset][rel])
                for base_file in BASE.rglob("*"):
                    rel = str(base_file.relative_to(BASE))
                    if base_file.is_file() and rel not in overlay and rel != "team/CONVENTIONS.md":
                        self.assertEqual((project / rel).read_bytes(), base_file.read_bytes(), rel)
                self.assert_contains(project / "team" / "CONVENTIONS.md", [f"- Preset: {preset}"])

    def test_overrides_keep_the_base_sections(self) -> None:
        # A preset file that replaces a base file extends it: every `##` heading
        # the base file has is still there, so the team finds what it expects.
        for preset in preset_names():
            for rel in overlay_files(preset):
                base_file = BASE / rel
                if not base_file.is_file():
                    continue
                with self.subTest(preset=preset, file=rel):
                    missing = set(headings(base_file.read_text(encoding="utf-8"))) - set(
                        headings((PRESETS / preset / rel).read_text(encoding="utf-8")))
                    self.assertFalse(missing, f"{preset}/{rel} drops base sections {sorted(missing)}")

    def test_governance_files_feed_the_definition_of_done(self) -> None:
        # TEAM.md adds GOVERNANCE.md's "Definition of Done additions" to the
        # Definition of Done, and agents read the sections marked with their role.
        for preset in preset_names():
            governance = PRESETS / preset / "team" / "GOVERNANCE.md"
            if not governance.is_file():
                continue
            with self.subTest(preset=preset):
                text = governance.read_text(encoding="utf-8")
                self.assertIn("## Definition of Done additions", text)
                additions = text.split("## Definition of Done additions", 1)[1].split("\n## ", 1)[0]
                self.assertRegex(additions, r"- \[ \] ")
                self.assertTrue(ROLE_MARKER_RE.search(text), "no section marked with a role")
                for role in ROLE_MARKER_RE.findall(text):
                    self.assertTrue((ROOT / "agents" / f"{role}.md").is_file(), role)


if __name__ == "__main__":
    unittest.main(verbosity=2)
