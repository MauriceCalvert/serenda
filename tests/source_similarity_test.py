"""The source-similarity gate (`checker.source_similarity`, chaconne/_readme.md S8.6) and the fingerprint a slice names
(`driver_similarity`).

The must-reject half: a line is refused by a fingerprint of itself, and so is its transposition (a token is an interval
and a time, never a pitch); a re-rhythmed copy is not. The committed fingerprints are found through the slices that
state a similarity rule (M010: no genre named), and each must load with its rule's run.
"""
from __future__ import annotations

from fractions import Fraction
from pathlib import Path

import pytest
import yaml

from checker.source_similarity import (KIND, Fingerprint, load_fingerprint, run_hashes, similarity_faults, tokens)
from common.testing.dto_builders import a_note
from driver_similarity import source_fingerprint

_GRAMMARS: Path = Path(__file__).resolve().parents[1] / "data" / "grammars"
_RULED: tuple[str, ...] = tuple(sorted(p.parent.name for p in _GRAMMARS.glob("*/similarity.yaml")))
_RUN = 12
_SIXTEENTH = Fraction(1, 16)
_LINE = (62, 65, 69, 74, 72, 70, 69, 67, 65, 64, 62, 61, 62, 64, 65, 67, 69, 70, 72, 74, 69, 65)


def _notes(*, pitches: tuple[int, ...], step: Fraction, shift: int = 0) -> list:
    return [a_note(pitch=p + shift, onset=i * step, duration=step) for i, p in enumerate(pitches)]


def _fingerprint_of(notes: list) -> Fingerprint:
    toks = tokens(events=[(n.onset * 4, n.pitch) for n in notes])
    return Fingerprint(run=_RUN, hashes=frozenset(run_hashes(toks=toks, run=_RUN)))


def check_a_line_is_refused_by_its_own_fingerprint() -> None:
    line = _notes(pitches=_LINE, step=_SIXTEENTH)
    faults = similarity_faults(notes=line, fingerprint=_fingerprint_of(line))
    assert [f.kind for f in faults] == [KIND] and faults[0].severity == "error", faults


def check_a_transposed_copy_is_refused() -> None:
    fingerprint = _fingerprint_of(_notes(pitches=_LINE, step=_SIXTEENTH))
    assert similarity_faults(notes=_notes(pitches=_LINE, step=_SIXTEENTH, shift=5), fingerprint=fingerprint)


def check_a_rerhythmed_copy_passes() -> None:
    fingerprint = _fingerprint_of(_notes(pitches=_LINE, step=_SIXTEENTH))
    assert not similarity_faults(notes=_notes(pitches=_LINE, step=2 * _SIXTEENTH), fingerprint=fingerprint)


def check_the_run_is_the_boundary() -> None:
    """Exactly `run` copied tokens are refused; the same notes with their last move changed share only `run - 1`."""
    fingerprint = _fingerprint_of(_notes(pitches=_LINE, step=_SIXTEENTH))
    exact = _LINE[:_RUN + 1]
    assert similarity_faults(notes=_notes(pitches=exact, step=_SIXTEENTH), fingerprint=fingerprint)
    moved = exact[:-1] + (exact[-1] + 1,)
    assert not similarity_faults(notes=_notes(pitches=moved, step=_SIXTEENTH), fingerprint=fingerprint)


def check_no_fingerprint_checks_nothing() -> None:
    assert similarity_faults(notes=_notes(pitches=_LINE, step=_SIXTEENTH), fingerprint=None) == []


@pytest.mark.parametrize("doc, message", [
    ({"run": 12, "source": "x"}, "holds exactly"),
    ({"run": 0, "source": "x", "hashes": ["0" * 16]}, "positive count"),
    ({"run": 12, "source": "x", "hashes": ["short"]}, "16-character"),
], ids=["missing_hashes", "zero_run", "short_hash"])
def check_a_malformed_fingerprint_is_refused(tmp_path: Path, doc: dict, message: str) -> None:
    path = tmp_path / "fingerprint.yaml"
    path.write_text(yaml.safe_dump(doc), encoding="utf-8")
    with pytest.raises(AssertionError, match=message):
        load_fingerprint(path=path)


def check_there_is_a_ruled_slice() -> None:
    assert _RULED, "no slice states a similarity rule: the gate is tested on no committed fingerprint"


@pytest.mark.parametrize("slice_name", _RULED)
def check_a_ruled_slice_loads_its_fingerprint(slice_name: str) -> None:
    fingerprint = source_fingerprint(plan_models=slice_name)
    assert fingerprint is not None and fingerprint.hashes


def check_a_genre_with_no_slice_has_no_fingerprint() -> None:
    assert source_fingerprint(plan_models="") is None


def check_every_genre_slice_resolves() -> None:
    """Every `plan_models` on the roster resolves -- a slice under data/grammars with or without a rule, or one
    elsewhere -- without throwing; only a ruled slice yields a fingerprint."""
    genres = [yaml.safe_load(p.read_text(encoding="utf-8")) for p in (_GRAMMARS.parents[0] / "genres").glob("*.yaml")]
    named = {g["plan_models"] for g in genres if isinstance(g, dict) and g.get("plan_models")}
    assert named, "no genre names a plan slice"
    assert {n for n in named if source_fingerprint(plan_models=n) is not None} == set(_RULED) & named


@pytest.mark.parametrize("name", ["../genres", "a/b", "a\\b", ".."])
def check_a_path_for_a_slice_is_refused(name: str) -> None:
    with pytest.raises(AssertionError, match="one plain directory name"):
        source_fingerprint(plan_models=name)
