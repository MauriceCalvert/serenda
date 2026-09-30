# Degree convention: 1-based (tonic=1, leading tone=7)

"""THE CANON ISOLATION GUARD (subject_quality_first.md P6, 2026-09-29): the closed canons' on-demand subject
(DcpSubjectSource.generate_subject -> counterpoint.gesture_compose) reaches NONE of the library composer's
machinery -- its heads, spin table, endings and close, operation chain, seam predicate, laying, metric grid, streams
or entry points. Every such callable is made to raise wherever a loaded module binds it; the canon still
composes for every archetype, both rhythm sources and seeds 0-5. The companion must-reject proves the patch
bites: under it the library's compose_batch raises. Structural, never a byte comparison (E008); the canons'
byte-identity is the gate's before/after screen."""
from __future__ import annotations

import dataclasses
import sys
from collections.abc import Callable
from fractions import Fraction

import pytest

import common.hashdraw as hashdraw
import counterpoint.gesture_head as gesture_head
import counterpoint.library_close as library_close
import counterpoint.spin_chain as spin_chain
import counterpoint.spin_lay as spin_lay
import counterpoint.spin_seam as spin_seam
import counterpoint.spin_table as spin_table
import counterpoint.subject_endings as subject_endings
import counterpoint.subject_heads_library as subject_heads_library
import counterpoint.subject_library_compose as subject_library_compose
import counterpoint.subject_library_draft as subject_library_draft
import theory.metric_grid as metric_grid
from common.constants import (
    INTRICACY_SOLO, SUBJECT_RHYTHM_SOURCES, VALID_ARCHETYPES)
from common.domain import Subject
from common.testing.dto_builders import a_brief
from counterpoint.gesture_rhythm import RhythmSource
from subject_source_dcp import DcpSubjectSource

_LIBRARY_ONLY: tuple[tuple[object, str], ...] = (
    (library_close, "draw_close_values"), (library_close, "library_close"), (library_close, "close_seats"),
    (spin_chain, "draw_chain"), (spin_seam, "admissible"), (spin_lay, "lay_values"),
    (metric_grid, "admits"), (metric_grid, "seats"),
    (subject_heads_library, "read_table"), (subject_heads_library, "library_shapes_by_count"),
    (subject_heads_library, "library_rhythms_by_count"), (subject_heads_library, "library_weighted_rhythms_by_count"),
    (subject_heads_library, "library_prior"), (subject_heads_library, "library_schedule"),
    (subject_endings, "read_endings"), (subject_endings, "read_close"), (subject_endings, "ending_weights"),
    (subject_endings, "close_approaches"), (subject_endings, "close_value_pairs"),
    (spin_table, "read_spin"), (spin_table, "spin_tables"), (gesture_head, "draw_library_head"),
    (hashdraw, "stream_rng"),
    (subject_library_compose, "compose_library_subject"),
    (subject_library_draft, "library_draft"),
)
_ARCHETYPES: tuple[str, ...] = tuple(sorted(VALID_ARCHETYPES | {"mixed"}))
_SEEDS: range = range(6)


class _LibraryReached(AssertionError):
    """A library-only callable was reached."""


def _raiser(name: str) -> Callable[..., object]:
    def reached(*_args: object, **_kwargs: object) -> object:
        raise _LibraryReached(f"the library-only {name} was reached")
    return reached


@pytest.fixture
def isolated(monkeypatch: pytest.MonkeyPatch) -> int:
    """Every binding of a library-only callable, in every loaded module, made to raise; the number patched."""
    originals: dict[int, str] = {id(getattr(module, name)): f"{module.__name__}.{name}"
                                 for module, name in _LIBRARY_ONLY}
    patched: int = 0
    for module in list(sys.modules.values()):
        for attr, value in list(vars(module).items()) if hasattr(module, "__dict__") else ():
            if id(value) in originals and callable(value):
                monkeypatch.setattr(module, attr, _raiser(originals[id(value)]))
                patched += 1
    return patched


def _brief(*, archetype: str, seed: int, n_bars: int, home_key: str, rhythm: str):
    return dataclasses.replace(
        a_brief(mode="minor" if home_key.endswith("m") else "major", home_key=home_key, metre=(4, 4),
                subject_length_bars=n_bars, harmonic_rhythm="bar", seed=seed, archetype=archetype,
                opening_degree=1),
        intricacy=INTRICACY_SOLO, subject_rhythm_source=rhythm)


def check_the_patch_covers_every_library_only_callable(isolated: int) -> None:
    assert isolated >= len(_LIBRARY_ONLY)


@pytest.mark.parametrize("rhythm", SUBJECT_RHYTHM_SOURCES)
@pytest.mark.parametrize("n_bars", (1, 2))
def check_the_canon_composes_without_the_library(isolated: int, rhythm: str, n_bars: int) -> None:
    source = DcpSubjectSource()
    for archetype in _ARCHETYPES:
        for seed in _SEEDS:
            for key in ("C", "Am"):
                subject = source.generate_subject(brief=_brief(archetype=archetype, seed=seed, n_bars=n_bars,
                                                               home_key=key, rhythm=rhythm))
                assert isinstance(subject, Subject) and sum(subject.durations) == Fraction(n_bars)


def check_the_library_batch_raises_under_the_patch(isolated: int) -> None:
    """MUST-REJECT: the same patch stops the library composer, so the canon passing above is not vacuous."""
    with pytest.raises(_LibraryReached):
        subject_library_compose.compose_batch(
            n=12, metre=(4, 4), n_bars=1, home_key="C", opening_degree=1, archetype="mixed", seed=0,
            rhythm=RhythmSource(name="inventions", metre=(4, 4)), head_rhythm_policy="corpus")
