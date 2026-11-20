"""Q1's confirming sets (`data/selection/q1_sets.yaml`) -> {name: set}, every malformed set refused by name.

A set is `why` plus ONE of `composes` (a list of {genre, seeds, key?, consort?, subject?, affect?, idiom?, variant?}) or
`briefs: published`. A compose's `consort` overrides the genre's (the compose's `--consort`), so a consort no genre
binds can still be composed; `subject` and `affect` pin a DCP row and an affect (the compose's `--subject` /
`--affect`), as D/37's recipe does (set DA); `idiom` names a body the genre does not default to (the compose's
`--idiom`: the capriccio's chordal and arioso bodies, set G3D). External data is faulty until proven otherwise
(CLAUDE.md, Coding): exact keys, a typo refused rather than read as absent.
"""
from __future__ import annotations

from pathlib import Path

import yaml

SETS_FILE = Path(__file__).resolve().parents[1] / "data" / "selection" / "q1_sets.yaml"
SCHEMA = "q1_sets/1"
BRIEFS_PUBLISHED = "published"
_OPTIONAL = {"key", "consort", "subject", "affect", "idiom", "variant"}


def load_sets(path: Path = SETS_FILE) -> dict[str, dict]:
    data = yaml.safe_load(path.read_text(encoding="utf-8"))
    assert isinstance(data, dict) and set(data) == {"schema", "sets"}, f"{path}: exactly `schema` and `sets`"
    assert data["schema"] == SCHEMA, f"{path}: schema {data['schema']!r}, expected {SCHEMA!r}"
    sets = data["sets"]
    assert isinstance(sets, dict) and sets, f"{path}: `sets` is a non-empty mapping"
    for name, body in sets.items():
        assert isinstance(body, dict) and set(body) in ({"why", "composes"}, {"why", "briefs"}), (
            f"{path}: set {name!r} holds `why` and ONE of `composes` / `briefs`, got {sorted(body or {})}")
        assert body.get("briefs", BRIEFS_PUBLISHED) == BRIEFS_PUBLISHED, f"{path}: set {name!r}: briefs is `published`"
        for item in body.get("composes", []):
            assert isinstance(item, dict) and set(item) - _OPTIONAL == {"genre", "seeds"}, (
                f"{path}: set {name!r}: a compose is {{genre, seeds, key?, consort?, subject?, affect?, idiom?, variant?}}, "
                f"got {item!r}")
            seeds = item["seeds"]
            assert isinstance(seeds, list) and seeds and all(isinstance(s, int) and not isinstance(s, bool)
                                                             for s in seeds), f"{path}: set {name!r}: seeds {seeds!r}"
            for text_key in sorted(_OPTIONAL & set(item) - {"key"}):
                assert isinstance(item[text_key], str) and item[text_key], (
                    f"{path}: set {name!r}: `{text_key}` is non-empty text (a consort file stem, a DCP row stem, "
                    f"an affect name, an idiom), got {item[text_key]!r}")
    return sets
