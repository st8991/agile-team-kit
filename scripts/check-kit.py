#!/usr/bin/env python3
"""Self-checks for the development-company plugin (maintainers and CI).

Run from anywhere inside the repo:

    python3 scripts/check-kit.py                      # every check
    python3 scripts/check-kit.py --base origin/main   # also compare the version with a base ref

Standard library only, so the same command runs on a laptop and in CI. Each
check prints `ok` or `FAIL` with the reasons; the exit code is 1 if any check
failed. The checks:

  json        every tracked .json file parses
  shell       every shell script passes `bash -n` and shellcheck
  python      every tracked .py file compiles
  frontmatter agents/*.md and skills/*/SKILL.md carry the required keys
  registry    every skill folder has a row in SKILLS.md, and vendored ones keep a LICENSE
  links       relative links in tracked Markdown point at files that exist
  counts      the skill and agent counts in the docs match the folders
  manifest    plugin.json and marketplace.json agree
  release     plugin.json has a semver version, CHANGELOG.md has an entry for it,
              and (with --base) the version did not go backwards

This file is a maintainer tool: it is not part of what /development-company
copies into a project.
"""

from __future__ import annotations

import argparse
import json
import os
import re
import shutil
import subprocess
import sys
from pathlib import Path
from urllib.parse import unquote

ROOT = Path(__file__).resolve().parent.parent

# Required frontmatter keys, taken from what every existing file already has.
# Agents: Claude Code needs name and description; every agent in this kit also
# sets its tool list and model on purpose (no agent may inherit every tool).
AGENT_KEYS = ("name", "description", "tools", "model")
# Skills: the Agent Skills format needs name and description.
SKILL_KEYS = ("name", "description")

# skills/development-company is the /development-company command itself, not a
# team skill, so SKILLS.md and the skill counts leave it out.
COMMAND_SKILL = "development-company"

# Shellcheck findings in vendored scripts that we keep unchanged on purpose.
# Each entry names the file, the codes, and why. Fix upstream, then re-pin.
SHELLCHECK_EXCEPTIONS = {
    # Upstream (addyosmani) has double quotes inside a JavaScript comment in a
    # double-quoted `node -e` string; bash drops the quotes and the comment
    # still reads fine. Harmless, but not ours to edit.
    "skills/accessibility-engineering/scripts/audit-a11y.sh": ("SC2140",),
}

# Relative links in vendored files that point at upstream files we did not
# copy. Each entry names the file, the targets, and why it stays as it is.
LINK_EXCEPTIONS = {
    # obra/superpowers links to its Codex and Gemini notes; the skill's
    # "In this repo" note tells readers to ignore those references.
    "skills/writing-skills/SKILL.md": (
        "../using-superpowers/references/codex-tools.md",
        "../using-superpowers/references/gemini-tools.md",
    ),
}

# Docs that state how many skills and agents ship, and the phrases they use.
COUNT_FILES = (
    "README.md",
    "docs/GETTING_STARTED.md",
    "skills/development-company/SKILL.md",
    "skills/development-company/templates/project/team/SETUP.md",
)
SKILL_COUNT_RE = re.compile(r"\b(\d+) (?:team )?skills\b")
AGENT_COUNT_RE = re.compile(r"\b(\d+) (?:specialist )?agents\b|\bthe (\d+) specialists\b")

SEMVER_RE = re.compile(r"^(0|[1-9]\d*)\.(0|[1-9]\d*)\.(0|[1-9]\d*)(?:-[0-9A-Za-z.-]+)?$")


class Report:
    """Collects one result per check and prints it as it goes."""

    def __init__(self) -> None:
        self.failed: list[str] = []

    def result(self, name: str, problems: list[str], notes: list[str] | None = None) -> None:
        for note in notes or []:
            print(f"  note: {note}")
        if problems:
            self.failed.append(name)
            print(f"FAIL {name} ({len(problems)})")
            for problem in problems:
                print(f"  - {problem}")
        else:
            print(f"ok   {name}")


def repo_files() -> list[str]:
    """Tracked files plus new, not-ignored ones, so local runs see work in progress."""
    out = subprocess.run(
        ["git", "ls-files", "--cached", "--others", "--exclude-standard", "-z"],
        cwd=ROOT, check=True, capture_output=True,
    ).stdout.decode()
    return sorted(p for p in set(out.split("\0")) if p and (ROOT / p).is_file())


def read(path: str | Path) -> str:
    return (ROOT / path).read_text(encoding="utf-8")


# ---------------------------------------------------------------- json

def check_json(files: list[str]) -> list[str]:
    problems = []
    for path in files:
        if not path.endswith(".json"):
            continue
        try:
            json.loads(read(path))
        except (ValueError, UnicodeDecodeError) as err:
            problems.append(f"{path}: {err}")
    return problems


# ---------------------------------------------------------------- shell

def shell_scripts(files: list[str]) -> list[str]:
    scripts = []
    for path in files:
        if path.endswith((".sh", ".bash")):
            scripts.append(path)
            continue
        try:
            with open(ROOT / path, "rb") as handle:
                first = handle.readline(200)
        except OSError:
            continue
        if re.match(rb"^#!\s*\S*(?:/env\s+)?(?:ba)?sh\b", first):
            scripts.append(path)
    return scripts


def check_shell(files: list[str], require_shellcheck: bool) -> tuple[list[str], list[str]]:
    problems, notes = [], []
    scripts = shell_scripts(files)
    for path in scripts:
        run = subprocess.run(["bash", "-n", path], cwd=ROOT, capture_output=True, text=True)
        if run.returncode:
            problems.append(f"{path}: bash -n: {run.stderr.strip()}")
    shellcheck = shutil.which("shellcheck")
    if not shellcheck:
        message = "shellcheck not found; install it (apt-get install shellcheck, brew install shellcheck)"
        if require_shellcheck:
            problems.append(message)
        else:
            notes.append(message + "; skipped here, CI runs it")
        return problems, notes
    for path in scripts:
        command = [shellcheck, "--format=gcc"]
        excluded = SHELLCHECK_EXCEPTIONS.get(path)
        if excluded:
            command.append("--exclude=" + ",".join(excluded))
        run = subprocess.run(command + [path], cwd=ROOT, capture_output=True, text=True)
        if run.returncode:
            problems.extend(line for line in run.stdout.splitlines() if line.strip())
    notes.append(f"{len(scripts)} shell scripts")
    return problems, notes


# ---------------------------------------------------------------- python

def check_python(files: list[str]) -> list[str]:
    problems = []
    for path in files:
        if not path.endswith(".py"):
            continue
        try:
            compile(read(path), path, "exec")
        except (SyntaxError, ValueError, UnicodeDecodeError) as err:
            problems.append(f"{path}: {err}")
    return problems


# ---------------------------------------------------------------- frontmatter

def frontmatter(path: Path) -> dict[str, str] | None:
    """Top-level keys of a YAML frontmatter block, with their raw values.

    A tiny reader for the shapes this repo uses (scalars, block scalars and
    lists), not a YAML parser. Continuation lines are joined to their key.
    """
    lines = path.read_text(encoding="utf-8").splitlines()
    if not lines or lines[0].strip() != "---":
        return None
    keys: dict[str, str] = {}
    current = None
    for line in lines[1:]:
        if line.strip() == "---":
            return keys
        match = re.match(r"^([A-Za-z0-9_-]+):\s*(.*)$", line)
        if match:
            current = match.group(1)
            keys[current] = match.group(2).strip()
        elif current and line.strip():
            keys[current] = (keys[current] + "\n" + line.strip()).strip()
    return None  # no closing ---


def yaml_list(raw: str) -> list[str]:
    raw = raw.strip()
    if raw.startswith("[") and raw.endswith("]"):
        return [item.strip().strip("'\"") for item in raw[1:-1].split(",") if item.strip()]
    return [line[1:].strip().strip("'\"") for line in raw.splitlines() if line.startswith("-")]


def value_present(raw: str) -> bool:
    text = raw.strip()
    if text in (">", ">-", "|", "|-", ">+", "|+"):
        return False
    return bool(re.sub(r"^[>|][+-]?\s*", "", text).strip().strip("'\""))


def check_frontmatter() -> list[str]:
    problems = []
    skill_dirs = {p.parent.name for p in (ROOT / "skills").glob("*/SKILL.md")}
    for path in sorted((ROOT / "agents").glob("*.md")):
        rel = path.relative_to(ROOT)
        meta = frontmatter(path)
        if meta is None:
            problems.append(f"{rel}: no frontmatter block between --- lines")
            continue
        for key in AGENT_KEYS:
            if key not in meta or not value_present(meta[key]):
                problems.append(f"{rel}: missing or empty `{key}`")
        name = meta.get("name", "").strip("'\"")
        if name and name != path.stem:
            problems.append(f"{rel}: name `{name}` does not match the file name `{path.stem}`")
        for skill in yaml_list(meta.get("skills", "")):
            if skill not in skill_dirs:
                problems.append(f"{rel}: preloads skill `{skill}`, but skills/{skill}/SKILL.md does not exist")
    for path in sorted((ROOT / "skills").glob("*/SKILL.md")):
        rel = path.relative_to(ROOT)
        meta = frontmatter(path)
        if meta is None:
            problems.append(f"{rel}: no frontmatter block between --- lines")
            continue
        for key in SKILL_KEYS:
            if key not in meta or not value_present(meta[key]):
                problems.append(f"{rel}: missing or empty `{key}`")
        name = meta.get("name", "").strip("'\"")
        if name and name != path.parent.name:
            problems.append(f"{rel}: name `{name}` does not match the folder `{path.parent.name}`")
    for folder in sorted((ROOT / "skills").iterdir()):
        if folder.is_dir() and not (folder / "SKILL.md").is_file():
            problems.append(f"skills/{folder.name}/: no SKILL.md")
    return problems


# ---------------------------------------------------------------- registry

def registry_rows() -> dict[str, str]:
    """Skill name -> Source cell, from the table under `## Skills` in SKILLS.md."""
    rows: dict[str, str] = {}
    in_section = False
    for line in read("SKILLS.md").splitlines():
        if line.startswith("## "):
            in_section = line.strip() == "## Skills"
            continue
        if not in_section or not line.startswith("|"):
            continue
        cells = [cell.strip() for cell in line.strip().strip("|").split("|")]
        if len(cells) < 2 or cells[0] in ("Skill", "") or set(cells[0]) <= set("-: "):
            continue
        rows[cells[0].strip("`")] = cells[1]
    return rows


def check_registry() -> list[str]:
    problems = []
    rows = registry_rows()
    folders = {p.parent.name for p in (ROOT / "skills").glob("*/SKILL.md")} - {COMMAND_SKILL}
    for name in sorted(folders - rows.keys()):
        problems.append(f"skills/{name}/ has no row in the `## Skills` table of SKILLS.md")
    for name in sorted(rows.keys() - folders):
        problems.append(f"SKILLS.md lists `{name}`, but skills/{name}/SKILL.md does not exist")
    for name in sorted(folders & rows.keys()):
        if rows[name].lower().startswith("own"):
            continue
        if not any((ROOT / "skills" / name).glob("LICENSE*")):
            problems.append(f"skills/{name}/ is vendored ({rows[name]}) but has no LICENSE file")
    return problems


# ---------------------------------------------------------------- links

FENCE_RE = re.compile(r"^\s*(```|~~~)")
INLINE_LINK_RE = re.compile(r"!?\[[^\]]*\]\(\s*<?([^)\s>]+)>?(?:\s+[\"'][^)]*[\"'])?\s*\)")
REF_LINK_RE = re.compile(r"^\s{0,3}\[[^\]]+\]:\s*<?(\S+?)>?(?:\s|$)")
SKIP_TARGET_RE = re.compile(r"^(?:[a-z][a-z0-9+.-]*:|#|//)", re.IGNORECASE)


def markdown_targets(text: str) -> list[str]:
    """Link targets outside code fences, inline code and HTML comments."""
    text = re.sub(r"<!--.*?-->", "", text, flags=re.DOTALL)
    targets, in_fence = [], False
    for line in text.splitlines():
        if FENCE_RE.match(line):
            in_fence = not in_fence
            continue
        if in_fence:
            continue
        line = re.sub(r"`[^`]*`", "", line)
        targets.extend(INLINE_LINK_RE.findall(line))
        match = REF_LINK_RE.match(line)
        if match:
            targets.append(match.group(1))
    return targets


def check_links(files: list[str]) -> tuple[list[str], list[str]]:
    problems, checked = [], 0
    for path in files:
        if not path.endswith(".md"):
            continue
        base = (ROOT / path).parent
        for target in markdown_targets(read(path)):
            if SKIP_TARGET_RE.match(target) or any(ch in target for ch in "<>{}$*"):
                continue
            file_part = unquote(target.split("#", 1)[0].split("?", 1)[0])
            if not file_part or target in LINK_EXCEPTIONS.get(path, ()):
                continue
            checked += 1
            resolved = (ROOT / file_part.lstrip("/")) if file_part.startswith("/") else (base / file_part)
            if not resolved.exists():
                problems.append(f"{path}: link to `{target}` does not resolve")
    return problems, [f"{checked} relative links"]


# ---------------------------------------------------------------- counts

def check_counts() -> list[str]:
    problems = []
    skills = len([p for p in (ROOT / "skills").glob("*/SKILL.md") if p.parent.name != COMMAND_SKILL])
    agents = len(list((ROOT / "agents").glob("*.md")))
    for path in COUNT_FILES:
        if not (ROOT / path).is_file():
            continue
        for number, line in enumerate(read(path).splitlines(), 1):
            for match in SKILL_COUNT_RE.finditer(line):
                if int(match.group(1)) != skills:
                    problems.append(f"{path}:{number}: says {match.group(1)} skills; skills/ has {skills} besides the command")
            for match in AGENT_COUNT_RE.finditer(line):
                stated = int(match.group(1) or match.group(2))
                if stated != agents:
                    problems.append(f"{path}:{number}: says {stated} agents; agents/ has {agents}")
    return problems


# ---------------------------------------------------------------- manifest and release

def plugin_manifest() -> dict:
    return json.loads(read(".claude-plugin/plugin.json"))


def check_manifest() -> list[str]:
    problems = []
    plugin = plugin_manifest()
    market = json.loads(read(".claude-plugin/marketplace.json"))
    names = [entry.get("name") for entry in market.get("plugins", [])]
    if plugin.get("name") not in names:
        problems.append(f"marketplace.json lists {names}, not plugin.json's name `{plugin.get('name')}`")
    for key in ("name", "version", "description", "license"):
        if not plugin.get(key):
            problems.append(f"plugin.json: missing `{key}`")
    return problems


def semver_key(version: str) -> tuple:
    major, minor, patch = (int(part) for part in version.split("-", 1)[0].split("."))
    # A pre-release sorts before its release (1.0.0-rc.1 < 1.0.0).
    return (major, minor, patch, "-" not in version)


def check_release(base: str | None) -> tuple[list[str], list[str]]:
    problems, notes = [], []
    version = str(plugin_manifest().get("version", ""))
    if not SEMVER_RE.match(version):
        return [f"plugin.json version `{version}` is not semver (MAJOR.MINOR.PATCH)"], notes
    heading = re.compile(rf"^## {re.escape(version)}(?:\s|$)", re.MULTILINE)
    if not heading.search(read("CHANGELOG.md")):
        problems.append(f"CHANGELOG.md has no `## {version} · YYYY-MM-DD` entry for plugin.json's version")
    if base:
        shown = subprocess.run(
            ["git", "show", f"{base}:.claude-plugin/plugin.json"],
            cwd=ROOT, capture_output=True, text=True,
        )
        if shown.returncode:
            problems.append(f"cannot read plugin.json at base `{base}`: {shown.stderr.strip()}")
        else:
            old = str(json.loads(shown.stdout).get("version", ""))
            if old == version:
                notes.append(f"version unchanged from {base} ({version})")
            elif SEMVER_RE.match(old) and semver_key(version) < semver_key(old):
                problems.append(f"version went backwards: {old} on {base}, {version} here")
            else:
                notes.append(f"version bump {old} -> {version}")
    return problems, notes


# ---------------------------------------------------------------- main

def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("--base", help="git ref to compare the plugin version with (for pull requests)")
    parser.add_argument(
        "--require-shellcheck", action="store_true",
        default=os.environ.get("CI", "").lower() == "true",
        help="fail when shellcheck is missing (default on when CI=true)",
    )
    args = parser.parse_args()

    os.chdir(ROOT)
    files = repo_files()
    report = Report()
    report.result("json", check_json(files))
    problems, notes = check_shell(files, args.require_shellcheck)
    report.result("shell", problems, notes)
    report.result("python", check_python(files))
    report.result("frontmatter", check_frontmatter())
    report.result("registry", check_registry())
    problems, notes = check_links(files)
    report.result("links", problems, notes)
    report.result("counts", check_counts())
    report.result("manifest", check_manifest())
    problems, notes = check_release(args.base)
    report.result("release", problems, notes)

    if report.failed:
        print(f"\n{len(report.failed)} check(s) failed: {', '.join(report.failed)}")
        return 1
    print("\nall kit checks passed")
    return 0


if __name__ == "__main__":
    sys.exit(main())
