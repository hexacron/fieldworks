#!/usr/bin/env python3
"""Prepare a release: pick the next calendar tag and finalize the changelogs for it. Python 3.9+ standard library only.

  python3 tools/release.py          prints the tag (e.g. v2026.12.0) after rewriting the changelogs

- Tag: vYYYY.MM.N for the current UTC month, N one past the highest existing tag of that month.
- CHANGELOG.md: "## Unreleased" becomes "## <tag> — <date>"; without one, a heading noting that only
  content changed is added.
- fieldguide/ and quarry/ changelogs: "## Unreleased" becomes the project's next patch version
  ("## 0.3.1 — <date>"). For a minor or major bump, rename the heading yourself before the release.

It does not commit, tag or push; the Release workflow does that.
"""
import datetime
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PROJECTS = ["fieldguide", "quarry"]
UNRELEASED = re.compile(r"^## Unreleased[ \t]*\n", re.M)
HEADING = re.compile(r"^## ", re.M)
PROJECT_VERSION = re.compile(r"^## (\d+)\.(\d+)\.(\d+) ", re.M)
NO_ROOT_CHANGES = "- No repository-level changes; content changes are in the project changelogs.\n\n"


def next_tag(today: datetime.date) -> str:
    prefix = f"v{today:%Y.%m}."
    tags = subprocess.run(["git", "tag", "--list", prefix + "*"], cwd=ROOT,
                          capture_output=True, text=True, check=True).stdout.split()
    n = max((int(t[len(prefix):]) for t in tags if t[len(prefix):].isdigit()), default=-1) + 1
    return f"{prefix}{n}"


def unreleased(text: str):
    """(heading match, section body) for the Unreleased section, or (None, "")."""
    m = UNRELEASED.search(text)
    if not m:
        return None, ""
    end = HEADING.search(text, m.end())
    return m, text[m.end():end.start() if end else len(text)]


def finalize_root(path: Path, tag: str, date: str) -> None:
    text = path.read_text(encoding="utf-8")
    heading = f"## {tag} — {date}\n"
    m, body = unreleased(text)
    if m and body.strip():
        text = text[:m.start()] + heading + text[m.end():]
    else:
        if m:
            text = text[:m.start()] + text[m.end() + len(body):]
        first = HEADING.search(text)
        at = first.start() if first else len(text)
        text = text[:at] + heading + "\n" + NO_ROOT_CHANGES + text[at:]
    path.write_text(text, encoding="utf-8")


def finalize_project(path: Path, date: str) -> None:
    text = path.read_text(encoding="utf-8")
    m, body = unreleased(text)
    if not m:
        return
    if not body.strip():
        path.write_text(text[:m.start()] + text[m.end() + len(body):], encoding="utf-8")
        return
    last = PROJECT_VERSION.search(text)
    if not last:
        sys.exit(f"{path.relative_to(ROOT)}: no '## X.Y.Z — date' heading to bump; rename '## Unreleased' by hand")
    major, minor, patch = map(int, last.groups())
    heading = f"## {major}.{minor}.{patch + 1} — {date}\n"
    path.write_text(text[:m.start()] + heading + text[m.end():], encoding="utf-8")


def main() -> None:
    today = datetime.datetime.now(datetime.timezone.utc).date()
    tag = next_tag(today)
    finalize_root(ROOT / "CHANGELOG.md", tag, today.isoformat())
    for project in PROJECTS:
        finalize_project(ROOT / project / "CHANGELOG.md", today.isoformat())
    print(tag)


if __name__ == "__main__":
    main()
