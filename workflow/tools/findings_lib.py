"""Parse and represent workflow/findings/*.md finding files.

Ported from the Brava compiler's workflow tooling 2026-06-10. The one
adaptation: rule ids in finding front-matter resolve against the law ids
declared in docs/Tier1_Normative/laws.md (A001, L025, R014, ...) rather
than spec markers.
"""

from __future__ import annotations

import re
from dataclasses import dataclass
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[2]
FINDINGS_DIR = REPO_ROOT / "workflow" / "findings"
LAWS_GLOB = "docs/Tier1_Normative/laws.md"
FILENAME_RE = re.compile(r"^(\d{4})-[a-z0-9-]+\.md$")
LAW_ID_RE = re.compile(r"^- \*\*([A-Z]\d{3})\*\*", re.MULTILINE)
FENCE = "---"
SEVERITIES = ("high", "medium", "low")
DISPOSITIONS = ("open", "implemented", "wontfix", "duplicate", "superseded")
RESOLUTION_HEADING = "## Resolution"


@dataclass
class Finding:
    """One finding parsed from a finding file."""
    id: int
    slug: str
    severity: str
    disposition: str
    scope: str
    rules: list[str]
    blocked_by: list[int]
    assignee: str | None
    has_resolution: bool
    path: Path

    def is_open(self) -> bool:
        """True when the finding is not yet closed."""
        return self.disposition == "open"


class FindingStore:
    """Load every finding file and answer queries over the set."""

    def __init__(
        self,
        findings_dir: Path = FINDINGS_DIR,
    ) -> None:
        assert findings_dir.is_dir(), f"no findings dir: {findings_dir}"
        self._by_id: dict[int, Finding] = {}
        for path in sorted(findings_dir.iterdir()):
            if FILENAME_RE.match(path.name):
                found = self._parse(path)
                assert found.id not in self._by_id, f"duplicate id {found.id}"
                self._by_id[found.id] = found

    def all(self) -> list[Finding]:
        """Every finding, ordered by id."""
        return [self._by_id[i] for i in sorted(self._by_id)]

    def get(
        self,
        finding_id: int,
    ) -> Finding | None:
        """The finding with this id, or None if absent."""
        return self._by_id.get(finding_id)

    def open_blockers(
        self,
        finding: Finding,
    ) -> list[int]:
        """Blocker ids that are missing or still open."""
        out: list[int] = []
        for dep in finding.blocked_by:
            blocker = self._by_id.get(dep)
            if blocker is None or blocker.is_open():
                out.append(dep)
        return out

    @staticmethod
    def spec_rule_ids() -> set[str]:
        """Every law id declared in Tier1 laws.md."""
        ids: set[str] = set()
        for law_path in sorted(REPO_ROOT.glob(LAWS_GLOB)):
            text = law_path.read_text(encoding="utf-8")
            ids.update(LAW_ID_RE.findall(text))
        return ids

    @staticmethod
    def _front_and_body(
        text: str,
    ) -> tuple[list[str], str]:
        """Split a finding file into front-matter lines and body text."""
        lines = text.splitlines()
        assert lines and lines[0].strip() == FENCE, "missing front-matter fence"
        end = next(i for i in range(1, len(lines)) if lines[i].strip() == FENCE)
        return lines[1:end], "\n".join(lines[end + 1:])

    @staticmethod
    def _list(
        raw: str,
    ) -> list[str]:
        """Parse a [a, b] front-matter list into stripped items."""
        inner = raw.strip()
        assert inner.startswith("[") and inner.endswith("]"), f"bad list: {raw}"
        inner = inner[1:-1].strip()
        return [item.strip() for item in inner.split(",")] if inner else []

    @staticmethod
    def _parse(
        path: Path,
    ) -> Finding:
        """Read one finding file into a Finding."""
        front, body = FindingStore._front_and_body(path.read_text(encoding="utf-8"))
        fields: dict[str, str] = {}
        for line in front:
            if ":" in line:
                key, _, value = line.partition(":")
                fields[key.strip()] = value.strip()
        return Finding(
            id=int(fields.get("id", FILENAME_RE.match(path.name).group(1))),
            slug=fields.get("slug", ""),
            severity=fields.get("severity", ""),
            disposition=fields.get("disposition", ""),
            scope=fields.get("scope", ""),
            rules=FindingStore._list(fields.get("rules", "[]")),
            blocked_by=[int(x) for x in FindingStore._list(fields.get("blocked_by", "[]"))],
            assignee=fields.get("assignee") or None,
            has_resolution=RESOLUTION_HEADING in body,
            path=path,
        )
