"""A COMPOSED set as gesture vectors: every `.note` a compose wrote into one `--out` directory.

The floor's third input, beside Bach's region and the composer regions. A compose writes
`<stem>.note` (the score) and `<stem>.brief` (every field it resolved) side by side (runbook
S1), so the tonic a vector is measured against is READ from the brief's `home_key`, never
assumed. The features are interval shapes and do not in fact move with the tonic, but a
made-up tonic in the data flow is a default every later reader would have to disbelieve.

A piece that is not a clean two-voice texture, or is too short for the vector, is DROPPED by
`feature_vector` and returned by stem, so a set that shrank says so.
"""
from __future__ import annotations

import os

import yaml

from analysis.gesture.gesture_features import feature_vector
from analysis.io.note_reader import load_note
from theory.harmony_scale import parse_key

_NOTE: str = ".note"
_BRIEF: str = ".brief"


def brief_tonic(*, note_path: str) -> int:
    """The tonic pitch class that the compose's own `.brief` states for a `.note`."""
    path = note_path[:-len(_NOTE)] + _BRIEF
    assert os.path.isfile(path), (
        f"{path} is missing: a compose writes <stem>.brief beside every <stem>.note. Point the "
        f"floor at a compose --out directory, not at loose .note files.")
    with open(path, encoding="utf-8") as handle:
        brief = yaml.safe_load(handle)
    assert isinstance(brief, dict) and isinstance(brief.get("home_key"), str), (
        f"{path} states no home_key string, so it is not a compose .brief. Recompose the piece "
        f"rather than hand-writing one.")
    return parse_key(key=brief["home_key"])[0]


def note_set_vectors(*, directory: str) -> tuple[dict[str, list[float]], tuple[str, ...]]:
    """`({stem: 29-d vector}, stems dropped)` over every `.note` directly inside `directory`."""
    assert os.path.isdir(directory), (
        f"{directory!r} is not a directory; pass the --out directory a compose wrote into.")
    names = sorted(name for name in os.listdir(directory) if name.endswith(_NOTE))
    assert names, f"{directory!r} holds no .note file; compose into it first (runbook S1)."
    vectors: dict[str, list[float]] = {}
    dropped: list[str] = []
    for name in names:
        path = os.path.join(directory, name)
        vector = feature_vector(rows=load_note(path=path).rows, tonic=brief_tonic(note_path=path))
        stem = name[:-len(_NOTE)]
        if vector is None:
            dropped.append(stem)
            continue
        vectors[stem] = vector
    return vectors, tuple(dropped)
