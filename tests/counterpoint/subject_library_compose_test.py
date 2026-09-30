# Degree convention: 1-based (tonic=1, leading tone=7)
# Duration convention: whole-note units; a draft's values are grid cells of _UNIT

"""The LIBRARY subject composer (counterpoint.subject_library_compose, subject_library_draft;
subject_quality_first.md P6 and addendum A7/A8, 2026-09-29): a property batch over the
sweep's own units on the committed tables, the whole-line refusals' must-reject fixtures -- each a hand-built
draft that breaks exactly one rule, beside the clean draft that proves the refusal is that rule's -- and the
streams. Properties only, never past output (E008)."""
from __future__ import annotations

import random
from dataclasses import replace
from fractions import Fraction

import pytest

from common.constants import LIBRARY_LINE_RESTRIKE_MAX, SEQUENCE_STATEMENTS_MAX
from common.domain import Subject
from counterpoint import subject_library_compose
from counterpoint.gesture_legal import legality_faults, zones_developable
from counterpoint.gesture_rhythm import RhythmDraw, RhythmSource
from counterpoint.gesture_source import classify
from counterpoint.line_restrikes import restrikes, sounding_pitches
from counterpoint.spin_seam import SpinContext
from counterpoint.spin_table import spin_tables
from counterpoint.subject_library_compose import (
    BROKEN_CHORDS, DRAFT_FAULTS, LEADING_NOTE, LEGALITY, METRE, RESTRUCK, SEAM, SEQUENCED, TRITONE, compose_batch,
    compose_library_subject, draft_faults, library_attempts, subject_of, unit_calls)
from counterpoint.subject_library_draft import DRAFT_REFUSALS, DraftOperation, LibraryDraft
from theory.cell_sequence import longest_sequence_statements
from theory.metre_beats import is_beat_onset
from theory.metric_grid import seats

_UNIT: Fraction = Fraction(1, 16)
_METRE: tuple[int, int] = (4, 4)
_INVENTIONS: RhythmSource = RhythmSource(name="inventions", metre=_METRE)
_POLICY: dict[int, str] = {1: "corpus", 2: "distinctive"}   # subject_dcp_brief.sweep_head_rhythm_policy
_CELLS: tuple[tuple[str, int], ...] = (("C", 1), ("C", 5), ("Am", 1), ("Am", 5))
_UNITS: range = range(4)
_PER_UNIT: int = 12


# ---- the property batch: the sweep's own units, both frame lengths -------------------------------------------

def _admitted(*, bars: int, key: str, opening: int, seed: int) -> list[LibraryDraft]:
    """The draft each of a unit's calls admits (the composer's own attempt loop), in batch order."""
    out: list[LibraryDraft] = []
    for cls, rng in unit_calls(n=_PER_UNIT, archetype="mixed", home_key=key, opening_degree=opening, seed=seed):
        for draft, faults in library_attempts(cls=cls, metre=_METRE, n_bars=bars, home_key=key,
                                              opening_degree=opening, rng=rng, rhythm=_INVENTIONS,
                                              head_rhythm_policy=_POLICY[bars], attempts=16):
            if not isinstance(draft, str) and not faults:
                out.append(draft)
                break
    return out


@pytest.fixture(scope="module", params=(1, 2), ids=("1bar", "2bar"))
def batch(request: pytest.FixtureRequest) -> tuple[int, list[LibraryDraft]]:
    bars: int = request.param
    return bars, [draft for seed in _UNITS for key, opening in _CELLS
                  for draft in _admitted(bars=bars, key=key, opening=opening, seed=seed)]


def check_the_batch_composes_nearly_every_call(batch: tuple[int, list[LibraryDraft]]) -> None:
    bars, drafts = batch
    calls: int = len(_UNITS) * len(_CELLS) * _PER_UNIT
    assert len(drafts) >= 0.9 * calls, f"{bars}-bar: only {len(drafts)} of {calls} calls composed a subject"


def check_at_most_one_restrike_and_only_inside_the_head(batch: tuple[int, list[LibraryDraft]]) -> None:
    """R1 by construction: the only re-strike a library subject can carry is its head's own."""
    for draft in batch[1]:
        subject: Subject = subject_of(draft)
        pitches = sounding_pitches(subject.pitch_levels, subject.alteration)
        sites = [i for i in range(1, len(pitches)) if pitches[i] == pitches[i - 1]]
        assert restrikes(subject.pitch_levels, subject.alteration) <= LIBRARY_LINE_RESTRIKE_MAX, draft.gesture
        assert all(i < subject.zones.kopfmotiv_end for i in sites), (draft.gesture, sites)


def check_no_cell_is_stated_three_times(batch: tuple[int, list[LibraryDraft]]) -> None:
    assert all(longest_sequence_statements(d.levels) <= SEQUENCE_STATEMENTS_MAX for d in batch[1])


def check_every_subject_is_legal_developable_and_budget_exact(batch: tuple[int, list[LibraryDraft]]) -> None:
    bars, drafts = batch
    for draft in drafts:
        s: Subject = subject_of(draft)
        assert not legality_faults(s.degrees, s.pitch_levels, s.durations, key=s.home_key, metre=s.metre)
        assert zones_developable(kopfmotiv_end=s.zones.kopfmotiv_end, fortspinnung_end=s.zones.fortspinnung_end,
                                 note_count=len(s.degrees))
        assert sum(s.durations) == bars and s.sounding is None and s.degrees[0] == draft.ctx.opening_degree
        assert s.zones.kopfmotiv_end == draft.ctx.h < s.zones.fortspinnung_end == len(s.degrees) - 2


def check_no_admitted_draft_carries_a_whole_line_fault(batch: tuple[int, list[LibraryDraft]]) -> None:
    """A7 over the finished line, and the metre re-read independently: every value after the head seats from
    the state the head leaves, so the whole rhythm seats whenever the head's own does."""
    for draft in batch[1]:
        assert draft_faults(draft) == ()
        values: tuple[Fraction, ...] = tuple(c * _UNIT for c in draft.cells)
        assert seats(values=values, metre=_METRE) or not seats(values=values[:draft.ctx.h], metre=_METRE)
        assert "'" not in draft.gesture and draft.gesture.startswith(f"{draft.ctx.head_class}{draft.ctx.head_levels}")


def check_the_chain_keeps_its_drawn_k_and_its_hold_is_the_breath(batch: tuple[int, list[LibraryDraft]]) -> None:
    """At most k distinct operations (A6); a hold lengthens exactly one chain note, on a beat, to the drawn breath
    (A2), and the recipe names it."""
    breath: int = _INVENTIONS.draw(rng=random.Random(0)).breath_cells
    for draft in batch[1]:
        assert 1 <= len({operation.kind for operation in draft.operations}) <= draft.k, draft.gesture
        assert (draft.hold is None) == ("+hold(" not in draft.gesture), draft.gesture
        if draft.hold is None:
            continue
        onset: Fraction = sum(draft.cells[:draft.hold]) * _UNIT
        assert draft.cells[draft.hold] == breath and is_beat_onset(onset=onset, metre=_METRE), (draft.gesture, onset)


def check_the_batch_is_the_composers_own_and_deterministic() -> None:
    """compose_batch returns exactly the drafts its attempt loop admits, and twice the same (A005/A008)."""
    for bars in (1, 2):
        kw = dict(n=_PER_UNIT, metre=_METRE, n_bars=bars, home_key="Am", opening_degree=5, archetype="mixed",
                  seed=1, rhythm=_INVENTIONS, head_rhythm_policy=_POLICY[bars])
        first: list[Subject] = compose_batch(**kw)
        assert first == compose_batch(**kw)
        assert first == [subject_of(d) for d in _admitted(bars=bars, key="Am", opening=5, seed=1)]


def check_unit_streams_differ_across_key_and_opening_degree() -> None:
    """A8: subject i of a unit draws on its own stream of (home_key, opening_degree, seed, i) -- any coordinate
    changed, another stream."""
    firsts = {(key, opening, seed, i): rng.random() for key, opening in _CELLS for seed in (0, 1)
              for i, (_cls, rng) in enumerate(unit_calls(n=_PER_UNIT, archetype="mixed", home_key=key,
                                                         opening_degree=opening, seed=seed))}
    assert len(set(firsts.values())) == len(firsts)
    again = unit_calls(n=_PER_UNIT, archetype="mixed", home_key="C", opening_degree=1, seed=0)
    assert [rng.random() for _cls, rng in again] == [firsts[("C", 1, 0, i)] for i in range(_PER_UNIT)]


# ---- the whole-line refusals: must-reject fixtures -----------------------------------------------------------

def _draft(head: tuple[int, ...], operations: tuple[tuple[str, int], ...], rest: tuple[int, ...],
           rest_cells: tuple[int, ...], head_cells: tuple[int, ...] = (2, 1, 1)) -> LibraryDraft:
    """A hand-built C major 1-bar draft opening on degree 1: *head* on *head_cells*, then *operations* (kind, notes)
    tiling *rest* but its last two notes, the lead and the final."""
    ctx = SpinContext(head_levels=head, head_values=tuple(c * _UNIT for c in head_cells), head_class=classify(head),
                      opening_degree=1, home_key="C", metre=_METRE, h=len(head), table=spin_tables()[len(head)],
                      unit=_UNIT)
    starts: list[int] = [len(head)]
    for _kind, notes in operations:
        starts.append(starts[-1] + notes)
    return LibraryDraft(ctx=ctx, levels=(*head, *rest), cells=(*head_cells, *rest_cells), gesture="fixture",
                        operations=tuple(DraftOperation(kind=k, start=s, notes=n) for (k, n), s in zip(operations, starts)),
                        k=len({kind for kind, _ in operations}), hold=None)


_RUN_NEIGH: tuple[tuple[str, int], ...] = (("run", 4), ("neigh", 3))
_EVEN: tuple[int, ...] = (1, 1, 1, 1, 1, 1, 2, 2, 2)
# C D E | G F E D | C B C | E G -- scale head, run, neighbour, a third up to the lead and to the final.
_CLEAN: LibraryDraft = _draft((0, 1, 2), _RUN_NEIGH, (4, 3, 2, 1, 0, -1, 0, 2, 4), _EVEN)
_FIXTURES: dict[str, LibraryDraft] = {
    # C C D | F E E D | C B C | E G: the head's repeat and one inside the run.
    RESTRUCK: _draft((0, 0, 1), _RUN_NEIGH, (3, 2, 2, 1, 0, -1, 0, 2, 4), _EVEN),
    # C D C | E F E | G A G | E G: the neighbour cell stated three times, a third apart (prize_C_82_00's shape).
    SEQUENCED: _draft((0, 1, 0), (("seq", 3), ("neigh", 3)), (2, 3, 2, 4, 5, 4, 2, 4), (1, 1, 2, 1, 1, 2, 2, 2)),
    # C D E | D' C' B A | G F G | E G: the run entered by a SEVENTH ("figures restarted by a drop of a seventh").
    SEAM: _draft((0, 1, 2), _RUN_NEIGH, (8, 7, 6, 5, 4, 3, 4, 2, 4), _EVEN),
    # The clean line with the neighbour's middle 8th on an odd 16th (M1).
    METRE: _draft((0, 1, 2), _RUN_NEIGH, (4, 3, 2, 1, 0, -1, 0, 2, 4), (1, 1, 1, 1, 1, 2, 1, 2, 2)),
    # C D E | F G A B | A G A | F A: the leading note climbed to a peak and walked away from.
    LEADING_NOTE: _draft((0, 1, 2), _RUN_NEIGH, (3, 4, 5, 6, 5, 4, 5, 3, 5), _EVEN),
    # C D E | G E C | D F A | G E: two broken chords in one chain.
    BROKEN_CHORDS: _draft((0, 1, 2), (("arp", 3), ("arp", 3)), (4, 2, 0, 1, 3, 5, 4, 2), (1, 1, 2, 1, 1, 2, 2, 2)),
    # The clean line with a C D C oscillation in the neighbour (D006, a legality check).
    LEGALITY: _draft((0, 1, 2), _RUN_NEIGH, (4, 3, 2, 1, 0, 1, 0, 2, 4), _EVEN),
}


def check_the_clean_fixture_passes_every_refusal() -> None:
    """Without this the must-rejects below would pass on a checker that refused everything."""
    assert draft_faults(_CLEAN) == ()
    assert draft_faults(_draft((0, 0, 1), _RUN_NEIGH, (3, 2, 1, 0, -1, -2, -1, 1, 3), _EVEN)) == ()


@pytest.mark.parametrize("fault", sorted(_FIXTURES))
def check_each_fixture_breaks_exactly_its_rule(fault: str) -> None:
    assert draft_faults(_FIXTURES[fault]) == (fault,)


def check_a_tritone_into_the_final_is_refused() -> None:
    """F then B: the augmented fourth into the final (an unclean seam too, which it always is)."""
    faults = draft_faults(_draft((0, 1, 2), _RUN_NEIGH, (4, 3, 2, 1, 0, -1, 0, 3, 6), _EVEN))
    assert TRITONE in faults and set(faults) <= {TRITONE, SEAM}


def check_every_named_refusal_is_ordered_and_distinct() -> None:
    assert len(set(DRAFT_FAULTS)) == len(DRAFT_FAULTS) and len(set(DRAFT_REFUSALS)) == len(DRAFT_REFUSALS)
    assert not set(DRAFT_FAULTS) & set(DRAFT_REFUSALS)


def check_a_draft_whose_operations_do_not_tile_its_line_is_refused() -> None:
    with pytest.raises(AssertionError, match="tile"):
        replace(_CLEAN, operations=_CLEAN.operations[:1])


# ---- the composer returns None on a stubbed faulty draft, and the first admitted one -------------------------

def _stubbed(monkeypatch: pytest.MonkeyPatch, draft: LibraryDraft) -> Subject | None:
    monkeypatch.setattr(subject_library_compose, "library_draft", lambda **_kw: draft)
    return compose_library_subject(cls="scale", metre=_METRE, n_bars=1, home_key="C", opening_degree=1,
                                   rng=random.Random(0), rhythm=_INVENTIONS, head_rhythm_policy="corpus")


@pytest.mark.parametrize("fault", (RESTRUCK, SEQUENCED, SEAM))
def check_the_composer_refuses_a_faulty_draft(monkeypatch: pytest.MonkeyPatch, fault: str) -> None:
    assert _stubbed(monkeypatch, _FIXTURES[fault]) is None


def check_the_composer_admits_a_one_restrike_head_draft(monkeypatch: pytest.MonkeyPatch) -> None:
    one = _draft((0, 0, 1), _RUN_NEIGH, (3, 2, 1, 0, -1, -2, -1, 1, 3), _EVEN)
    subject = _stubbed(monkeypatch, one)
    assert subject is not None and subject.pitch_levels == one.levels
    assert restrikes(subject.pitch_levels, subject.alteration) == LIBRARY_LINE_RESTRIKE_MAX


def check_a_resting_rhythm_envelope_is_refused() -> None:
    """The library's hold is a lengthening, never a rest (A2): an envelope that rests is refused by name."""
    class _Resting:
        def draw(self, *, rng: random.Random) -> RhythmDraw:
            return replace(_INVENTIONS.draw(rng=rng), rest_cells=1)
    with pytest.raises(AssertionError, match="never a rest"):
        compose_library_subject(cls="scale", metre=_METRE, n_bars=1, home_key="C", opening_degree=1,
                                rng=random.Random(0), rhythm=_Resting(), head_rhythm_policy="corpus")
