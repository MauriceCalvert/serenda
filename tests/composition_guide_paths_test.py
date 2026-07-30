"""Guard: every repo path the composer's guide names must exist (#0213).

`docs/Tier5_Guides/composition_guide.html` is GENERATED from
`tools/composition_guide/digests.json` + `frag/*.html`. Nothing used to check that
the paths it names still exist, so two whole rename waves -- verb->figure and
74c4d55's section->span / ambitus->compass / forces->instrumentation -- landed in the
code and never reached the generator source. The guide and its source then drifted in
OPPOSITE directions and running the generator REGRESSED the guide by ~100 lines.

This is the cheap half of the fix: a stale path is mechanical to detect, and it is
what would have caught `src/grammar/verbs/ritornello/model.py` the day the rename
landed. A stale *identifier* (build_spans, F.arpeggio) is not detectable this way and
still relies on review -- a known limit, stated rather than implied.
"""
from __future__ import annotations

import json
import os

_HERE = os.path.dirname(os.path.abspath(__file__))
_REPO = os.path.dirname(_HERE)
_DIGESTS = os.path.join(_REPO, "tools", "composition_guide", "digests.json")
# A table entry names a file, optionally with a ' : symbol' suffix
# ("src/corpus/pipeline/mine.py : mine_openings").
_SPLIT = " : "
_CODE_EXT = (".py", ".yaml", ".yml", ".json", ".cmd", ".sql")


def _load() -> dict:
    with open(_DIGESTS, encoding="utf-8") as handle:
        return json.load(handle)


def _is_path(name: str) -> bool:
    """A repo path, as opposed to a prose pair of filenames.

    The discriminator is the FIRST segment: a real path starts with a directory, so
    it carries no file extension. 'arioso.yaml/continuo.yaml' and
    'cells.yaml/skeletons.yaml' are two filenames a sentence joined with a slash and
    must not be looked up. Deliberately NOT a whitelist of current top-level dirs:
    the whole point is to flag a path under a directory that no longer exists, and
    'gestures/pipeline/mine.py' -- the real staleness here -- would be skipped by one.
    """
    if "/" not in name or not name.endswith(_CODE_EXT):
        return False
    return "." not in name.split("/")[0]


def _declared_paths(digests: dict) -> list[tuple[str, str]]:
    """(section id, repo-relative path) for every path the guide asserts exists: the
    `source_files` lists, plus any table entry whose name is a code path. Free prose
    (`overview`, `notes_for_author`, `how_to_use`) is deliberately NOT scanned -- it
    carries illustrative fragments and elided paths like 'docs/.../figuration.md'."""
    out: list[tuple[str, str]] = []
    for sid, section in digests.items():
        out += [(sid, p) for p in section.get("source_files", [])]
        for entry in section.get("table", []):
            name = str(entry.get("name", "")).split(_SPLIT)[0].strip()
            if _is_path(name):
                out.append((sid, name))
    return out


def check_every_declared_path_exists() -> None:
    """The guard proper. Names the section too -- a bare path is not enough to find
    the offending entry in a 400KB JSON file."""
    missing = [(sid, p) for sid, p in _declared_paths(_load())
               if not os.path.exists(os.path.join(_REPO, p))]
    assert not missing, (
        f"{len(missing)} path(s) named in digests.json do not exist. The guide is "
        f"GENERATED -- fix digests.json (and tools/composition_guide/frag/*.html if "
        f"the term appears there too), then rerun tools/composition_guide/build.py. "
        f"Do NOT hand-edit composition_guide.html.\n  "
        + "\n  ".join(f"[{sid}] {p}" for sid, p in missing))


def check_the_guard_rejects_a_planted_missing_path() -> None:
    """REJECT fixture: the checker must FAIL on a fabricated stale entry. Without
    this, a guard that silently collects nothing (a renamed key, a changed schema)
    would pass forever and prove nothing -- which is how #0213 survived two renames."""
    planted = {"fake": {"source_files": ["src/grammar/verbs/ritornello/model.py"]}}
    found = [p for _sid, p in _declared_paths(planted)
             if not os.path.exists(os.path.join(_REPO, p))]
    assert found == ["src/grammar/verbs/ritornello/model.py"], (
        f"the guard failed to flag a known-missing path; it is not falsifiable "
        f"({found!r})")


def check_table_names_are_harvested_not_just_source_files() -> None:
    """REJECT fixture for the extraction: the `gestures/...` staleness lived in table
    NAMES, not in source_files. A guard reading only source_files would have missed
    every one of them."""
    planted = {"fake": {"table": [{"name": "gestures/pipeline/mine.py : mine_openings"},
                                  {"name": "collapse_by_contour(table)"},
                                  {"name": "arioso.yaml/continuo.yaml"}]}}
    got = [p for _sid, p in _declared_paths(planted)]
    assert got == ["gestures/pipeline/mine.py"], (
        f"expected the ' : symbol' suffix stripped, a bare identifier ignored and a "
        f"prose pair ignored; got {got!r}")


def check_the_guide_is_generated_not_hand_written() -> None:
    """The generator and its inputs must be present: if `build.py` or the fragments
    go missing, the guard above still passes while the guide silently becomes a
    hand-maintained copy again."""
    for rel in ("tools/composition_guide/build.py", "tools/composition_guide/digests.json",
                "tools/composition_guide/frag", "docs/Tier5_Guides/composition_guide.html"):
        assert os.path.exists(os.path.join(_REPO, rel)), f"missing {rel}"
