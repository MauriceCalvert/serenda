"""Guard: every repo path the composer's guide names must exist (#0213, #0202).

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

Two extractions, because the guide names a path in two registers and they have
different conventions (#0202):

- a LIST entry (`source_files`, a table `name`) is repo-root-exact;
- a table/example `detail` is a SENTENCE, and its house style writes a module
  relative to the import root (`common/domain.py` means `src/common/domain.py`),
  so a cited path there resolves under either root.

The `detail` register is the one #0202 was filed on: the stale
`grammar/verbs/ritornello/model.py` sat in `forms.table[12].detail`, invisible to a
guard that read only lists, and the #0213 sweep repaired the directory while leaving
the basename wrong (`model.py`, renamed to `ritornello_model.py` by #0197).

Free prose (`overview`, `notes_for_author`, `how_to_use`) stays DELIBERATELY
unscanned. It carries elided paths (`docs/.../figuration.md`) and, worse for a
checker, deliberate quotations of paths that do NOT exist -- three
`notes_for_author` entries flag a stale Tier-3/4 spec by naming the wrong path it
gives. Scanning those would turn a correct annotation into a permanent failure.
"""
from __future__ import annotations

import json
import os
import re

_HERE = os.path.dirname(os.path.abspath(__file__))
_REPO = os.path.dirname(_HERE)
_DIGESTS = os.path.join(_REPO, "tools", "composition_guide", "digests.json")
# A table entry names a file, optionally with a ' : symbol' suffix
# ("src/corpus/pipeline/mine.py : mine_openings").
_SPLIT = " : "
_CODE_EXT = (".py", ".yaml", ".yml", ".json", ".cmd", ".sql")
# A path inside a sentence. Widened over _CODE_EXT by `.md`, because a detail cites a
# design doc as readily as a module. `*` is outside the class on purpose, so a glob
# ("vocab/*_gestures.yaml") is not mistaken for a file that must exist.
_PROSE_PATH = re.compile(r"[A-Za-z0-9_./-]*[A-Za-z0-9_-]\.(?:py|yaml|yml|json|cmd|sql|md)")
# The import root. `pyproject.toml` maps exactly one, so this is the single fallback.
_IMPORT_ROOT = "src"
# The two entry lists whose `detail` is harvested prose about the code.
_DETAIL_KEYS = ("table", "examples")


def _load() -> dict:
    with open(_DIGESTS, encoding="utf-8") as handle:
        return json.load(handle)


def _looks_like_a_path(name: str) -> bool:
    """A repo path, as opposed to a prose pair of filenames.

    The discriminator is the FIRST segment: a real path starts with a directory, so
    it carries no file extension. 'arioso.yaml/continuo.yaml' and
    'cells.yaml/skeletons.yaml' are two filenames a sentence joined with a slash and
    must not be looked up. Deliberately NOT a whitelist of current top-level dirs:
    the whole point is to flag a path under a directory that no longer exists, and
    'gestures/pipeline/mine.py' -- the real staleness here -- would be skipped by one.
    """
    if "/" not in name:
        return False
    return "." not in name.split("/")[0]


def _is_path(name: str) -> bool:
    """A list entry that is a code path (the `.md` docs in `source_files` are not
    reached through here -- they are taken verbatim)."""
    return name.endswith(_CODE_EXT) and _looks_like_a_path(name)


def _resolves(path: str) -> bool:
    """Does a path cited in a SENTENCE resolve, at the repo root or under `src/`?"""
    return any(os.path.exists(os.path.join(_REPO, root, path))
               for root in ("", _IMPORT_ROOT))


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


def _cited_paths(digests: dict) -> list[tuple[str, str]]:
    """(section id, path) for every repo path named inside a table/example `detail`.

    This is the register #0202 was filed on. A `detail` is published into the guide
    verbatim, so a stale path in one reaches the reader exactly as a stale table name
    does -- but it is a sentence, so the path must be dug out of prose rather than
    read off a field."""
    out: list[tuple[str, str]] = []
    for sid, section in digests.items():
        for key in _DETAIL_KEYS:
            for entry in section.get(key, []):
                out += [(sid, m.group(0))
                        for m in _PROSE_PATH.finditer(str(entry.get("detail", "")))
                        if _looks_like_a_path(m.group(0))]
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


def check_every_path_cited_in_a_detail_exists() -> None:
    """The widened half (#0202): a path inside a published `detail` sentence."""
    missing = [(sid, p) for sid, p in _cited_paths(_load()) if not _resolves(p)]
    assert not missing, (
        f"{len(missing)} path(s) cited in a digests.json `detail` resolve neither at "
        f"the repo root nor under src/. Re-harvest the entry against the current tree "
        f"-- a renamed parent often hides a renamed basename too -- then rerun "
        f"tools/composition_guide/build.py.\n  "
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


def check_the_detail_guard_rejects_the_pre_fix_ritornello_path() -> None:
    """REJECT fixture for the widened half, replaying the EXACT pre-fix value.

    Until 2026-08-01 `forms.table[12].detail` read 'RitornelloModel
    (grammar/figures/ritornello/model.py)'. #0213 had already repaired the directory
    (verbs->figures) but left the basename #0197 renamed, so the guide shipped a path
    that opens nothing. The narrow extraction cannot see it -- a `detail` is neither a
    `source_files` entry nor a table `name` -- which is exactly why #0202 outlived the
    #0213 sweep; asserting that here keeps the widening honest rather than decorative.
    """
    stale = "grammar/figures/ritornello/model.py"
    planted = {"fake": {"table": [
        {"name": "ritornello", "detail": f"RitornelloModel ({stale}). Stateless."}]}}
    assert not _declared_paths(planted), (
        "the narrow extraction saw a `detail`; the widening below then proves nothing")
    assert [p for _sid, p in _cited_paths(planted) if not _resolves(p)] == [stale], (
        f"the widened guard failed to flag {stale!r}; it is not falsifiable")


def check_the_detail_guard_accepts_house_style_and_ignores_prose_pairs() -> None:
    """The two ways the widened guard could be USELESS instead of wrong.

    Too strict (rejecting the import-root-relative spelling every detail uses, or a
    slash-joined pair of filenames) and it fails on correct data until someone
    deletes it. Both are pinned here, on live values."""
    planted = {"fake": {"examples": [
        {"detail": "common/domain.py and tools/compose.py; a pair: cells.yaml/skeletons.yaml"}]}}
    got = [p for _sid, p in _cited_paths(planted)]
    assert got == ["common/domain.py", "tools/compose.py"], (
        f"expected the slash-joined filename pair ignored; got {got!r}")
    assert all(_resolves(p) for p in got), (
        "an import-root-relative path the guide really uses was reported missing")


def check_the_guide_is_generated_not_hand_written() -> None:
    """The generator and its inputs must be present: if `build.py` or the fragments
    go missing, the guard above still passes while the guide silently becomes a
    hand-maintained copy again."""
    for rel in ("tools/composition_guide/build.py", "tools/composition_guide/digests.json",
                "tools/composition_guide/frag", "docs/Tier5_Guides/composition_guide.html"):
        assert os.path.exists(os.path.join(_REPO, rel)), f"missing {rel}"
