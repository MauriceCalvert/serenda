"""#0506: a written `.brief` re-resolves to the brief that wrote it.

`brief_dump` writes every ResolvedBrief field, because the file is the piece's provenance record as
well as its input (D003/#0377). Before #0506 the resolver refused every such file on nineteen keys
at once -- `composition_model:` (the Form axis's retired input name) plus eighteen the allowlist did
not carry -- so the "faithful, reproducible snapshot" its own docstring promises could not be
composed at all, and nothing tested the round trip.

The keys the seed DERIVES are legal and non-authoritative: `brief_recorded.assert_recorded_agree`
refuses a brief whose recorded value disagrees with what the resolution derived, so the file cannot
contradict its own seed. Both directions are asserted here, and the reject fixture edits a derived
field to prove the verification is not vacuous.
"""
from __future__ import annotations

import dataclasses
from pathlib import Path

import pytest
import yaml

from brief.brief_dump import brief_mapping, dump_brief
from brief.brief_keys import BRIEF_KEYS, RECORDED_KEYS
from brief.brief_resolver import resolve
from common.domain import ResolvedBrief
from driver_scoring import AFFECTS_DIR, GENRES_DIR

# One per Form family the dump has to survive: imitative, the device_schedule prelude, a periodic
# dance, the canon engine, a CONSORT-scored trio and the solo line.
_GENRES: tuple[str, ...] = (
    "invention", "prelude", "minuet", "canon", "sinfonia", "cello_prelude",
)
_SEED: int = 1000


def _resolved(brief: dict) -> ResolvedBrief:
    return resolve(genres_dir=GENRES_DIR, affects_dir=AFFECTS_DIR, brief=brief)


def _written(genre: str, tmp_path: Path) -> tuple[ResolvedBrief, dict]:
    """The resolved brief for *genre*, and the mapping `dump_brief` writes for it."""
    first: ResolvedBrief = _resolved({"genre": genre, "seed": _SEED, "home_key": "C"})
    path: Path = dump_brief(first, tmp_path / f"{genre}.brief", drawn_subject=None)
    loaded: object = yaml.safe_load(path.read_text(encoding="utf-8"))
    assert isinstance(loaded, dict), f"{genre}: the dump is not a YAML mapping"
    return first, loaded


@pytest.mark.parametrize("genre", _GENRES)
def check_a_written_brief_re_resolves_to_the_brief_that_wrote_it(genre: str, tmp_path: Path) -> None:
    """THE ROUND TRIP, and the fixture that fails on the pre-#0506 dump: every key it writes is
    legal input, and re-resolving it reproduces the brief field for field."""
    first, loaded = _written(genre, tmp_path)
    illegal: list[str] = sorted(set(loaded) - BRIEF_KEYS)
    assert not illegal, f"{genre}: the dump writes {illegal}, which the resolver refuses as input"
    second: ResolvedBrief = _resolved(loaded)
    assert dataclasses.asdict(second) == dataclasses.asdict(first), (
        f"{genre}: re-resolving the written brief did not reproduce it")


@pytest.mark.parametrize("genre", _GENRES)
def check_the_written_brief_is_a_fixpoint(genre: str, tmp_path: Path) -> None:
    """Re-dumping the re-resolved brief writes the same mapping, so the file is stable under any
    number of round trips -- a record that drifts each time it is read is not a record."""
    first, loaded = _written(genre, tmp_path)
    assert brief_mapping(_resolved(loaded)) == brief_mapping(first)


@pytest.mark.parametrize("override, expected", [(None, 59), (48, 59), (59, 59), (72, 72)])
def check_ornament_tempo_round_trips(override: int | None, expected: int) -> None:
    brief = _resolved({"genre": "cello_prelude", "seed": 1006, "home_key": "Fm",
                       "ornamentation": "ornate", "playback_tempo_bpm": override})
    assert brief.tempo_bpm == 59
    assert brief.ornament_tempo_bpm(score_tempo_bpm=brief.tempo_bpm) == expected
    replay = _resolved(brief_mapping(brief))
    assert replay.ornament_tempo_bpm(score_tempo_bpm=replay.tempo_bpm) == expected


@pytest.mark.parametrize("override", [0, -1, True, 59.5, "59"])
def check_invalid_playback_tempo_is_refused(override: object) -> None:
    with pytest.raises(AssertionError, match="playback_tempo_bpm must be a positive integer"):
        _resolved({"genre": "cello_prelude", "playback_tempo_bpm": override})


def check_a_hand_edited_derived_field_is_refused(tmp_path: Path) -> None:
    """THE REJECT FIXTURE. The recorded keys are verified, not obeyed: a brief that states a tempo
    the seed does not derive is refused naming the field and both values. A resolver that merely
    tolerated the extra keys would compose this happily at the derived tempo."""
    _first, loaded = _written("prelude", tmp_path)
    assert loaded["tempo_bpm"] != 999
    loaded["tempo_bpm"] = 999
    with pytest.raises(AssertionError, match=r"tempo_bpm.*999"):
        _resolved(loaded)


def check_every_recorded_key_is_written_by_the_dump(tmp_path: Path) -> None:
    """The recorded set is not stale: each key it declares is one the dump really writes (across
    the genre families above), so a field that leaves ResolvedBrief cannot sit here unnoticed."""
    written: set[str] = set()
    for genre in _GENRES:
        _first, loaded = _written(genre, tmp_path)
        written |= set(loaded)
    unwritten: list[str] = sorted(RECORDED_KEYS - written)
    assert not unwritten, f"declared RECORDED but never written: {unwritten}"
