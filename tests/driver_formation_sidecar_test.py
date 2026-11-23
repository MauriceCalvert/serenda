"""The `.formation` sidecar (docs/Tier3_Design/nvoice_parts.md S8.3, the parts core's K9c): the driver writes the
piece's FORMATION line beside its `.note`, from the binding and placeholders compose resolved
(`driver_resolve._resolve_scoring`), never re-loaded and never by hand.

Composes nothing: each check resolves a real binding the way compose does and calls the writer. The shipped
consorts named here are data, not genres (M010); the genre is whatever the roster offers, moved onto the consort.
Must-reject first (E007): the writer marks the placeholders it is GIVEN, so a binding written without them prints
no `(placeholder)` -- it re-derives nothing from the consort.
"""
from __future__ import annotations

import dataclasses
from pathlib import Path

from brief.brief_resolver import resolve
from common.domain_formation_binding import FormationBinding
from driver_outputs import _write_formation
from driver_resolve import _resolve_scoring
from driver_scoring import AFFECTS_DIR, GENRES_DIR
from tests.genre_fixture import a_composable_genre

_DOT: str = " " + chr(0x00B7) + " "     # the groups' separator, built from its code point (L026)
_STEM: str = "piece_C_1"
_ONE_PART: str = "formation: track 0 cello"
_PLACEHOLDER: str = f"formation: track 0 violin (player 1){_DOT}track 1 cello (player 2) (placeholder)"
_DEFAULT: str = "formation: tracks 0-1 harpsichord (one player: right hand, left hand)"


def _resolved(*, consort: str | None, voice_count: int) -> tuple[FormationBinding, frozenset[int]]:
    """The binding and placeholders compose resolves for a roster brief moved onto *consort* (None: the default
    binding) -- `_resolve_scoring`'s own, the values the driver threads to the writer."""
    brief = resolve(genres_dir=GENRES_DIR, affects_dir=AFFECTS_DIR,
                    brief={"genre": a_composable_genre(), "home_key": "C", "seed": 1})
    brief = dataclasses.replace(brief, consort=consort, voice_count=voice_count, consort_layout=None)
    _scoring, _mix, _profile, binding, placeholders = _resolve_scoring(brief=brief, humanise_profile=None)
    return binding, placeholders


def _written(tmp_path: Path, binding: FormationBinding, placeholders: frozenset[int]) -> str:
    path = _write_formation(output_dir=tmp_path, trace_name=_STEM, binding=binding, placeholders=placeholders)
    assert path == tmp_path / f"{_STEM}.formation", path
    return path.read_text(encoding="utf-8")


def check_the_writer_marks_only_the_placeholders_it_is_given(tmp_path: Path) -> None:
    binding, placeholders = _resolved(consort="violin_isolation", voice_count=2)
    assert placeholders, "fixture: violin_isolation marks its cello a placeholder"
    text = _written(tmp_path, binding, frozenset())
    assert "(placeholder)" not in text and text != _PLACEHOLDER + "\n", text


def check_a_one_part_piece_names_its_one_track(tmp_path: Path) -> None:
    binding, placeholders = _resolved(consort="cello", voice_count=1)
    assert _written(tmp_path, binding, placeholders) == _ONE_PART + "\n"


def check_a_consort_placeholder_is_marked(tmp_path: Path) -> None:
    binding, placeholders = _resolved(consort="violin_isolation", voice_count=2)
    assert placeholders == frozenset({1}), placeholders
    assert _written(tmp_path, binding, placeholders) == _PLACEHOLDER + "\n"


def check_the_default_binding_has_no_placeholder(tmp_path: Path) -> None:
    binding, placeholders = _resolved(consort=None, voice_count=2)
    assert placeholders == frozenset()
    assert _written(tmp_path, binding, placeholders) == _DEFAULT + "\n"


def check_the_sidecar_is_utf8_with_the_middle_dot(tmp_path: Path) -> None:
    binding, placeholders = _resolved(consort="violin_isolation", voice_count=2)
    _written(tmp_path, binding, placeholders)
    raw = (tmp_path / f"{_STEM}.formation").read_bytes()
    assert chr(0x00B7).encode("utf-8") in raw and raw.decode("utf-8").splitlines() == [_PLACEHOLDER], raw
