"""Ritornello prepared-suspension tests (finding #0145, E004/E007).

The renderer vocabulary added by #0145 gives the ritornello upper strand its
first true suspensions -- a chord-tone preparation HELD across a strong beat
into a dissonance resolving DOWN by step, in the B2 axis engine and the Epilog
P/K cells. Every positive check is paired with the fixture its predicate must
reject (a re-struck dissonance, not a held one) so the checks are falsifiable.
"""

from fractions import Fraction
from pathlib import Path

import pytest
import yaml

import grammar.figures.ritornello.figure_registry  # noqa: F401 (registers the figures)
from common.constants import (
    PIECE_CONSONANT_SEMITONE_CLASSES,
    PIECE_STEP_MAX_SEMITONES,
)
from common.domain import CadenceSpec, Note
from grammar.render_dispatch import render_segment
from grammar.tables import parse_cells
from grammar.figures.ritornello.grid_builder import build_grid
from grammar.figures.ritornello.plan_builder import plan_movement
from grammar.figures.ritornello.suspension import emit_suspension

_HOME = "G"
_SEED = 42
_METRE = (4, 4)
_SEMITONES_PER_OCTAVE = 12
_DATA_DIR = Path(__file__).resolve().parents[1] / "data" / "grammars" / "ritornello"


def _plan():
    return plan_movement(seed=_SEED, home_key=_HOME, requested=None)


def _grid(plan):
    final = CadenceSpec(bar=plan.total_bars + 2, cadence_type="PAC",  # appended past the body
                        local_key=plan.home_key, suspension=None, bars=2,
                        octaves={})
    return build_grid(plan=plan, final_cadence=final)


def _segment(kind: str):
    plan = _plan()
    grid = _grid(plan)
    seg = next(s for s in plan.a_segments + plan.b_segments if s.kind == kind)
    return render_segment(seg=seg, grid=grid)


# --- the suspension predicate (used by every check) -------------------------

def _is_strong(onset: Fraction) -> bool:
    """Beat 1 or 3 of a 4/4 bar (the accents R015 audits)."""
    beat = (onset % Fraction(1)) / Fraction(1, 4)
    return beat == int(beat) and int(beat) % 2 == 0


def _resolves_down(vnotes: list[Note], held: Note) -> bool:
    end = held.onset + held.duration
    return any(0 < held.pitch - n.pitch <= PIECE_STEP_MAX_SEMITONES
               for n in vnotes if n.onset == end)


def _has_prepared_suspension(notes: list[Note]) -> bool:
    """True if some voice HOLDS a note across a strong beat (onset < t <
    onset+dur) into a dissonance against a note STRUCK (onset == t) in another
    voice, then resolves DOWN by step. A note re-attacked ON the beat (onset ==
    t) is not held, so it fails -- the property that separates a suspension from
    the struck monoculture."""
    by_voice: dict[int, list[Note]] = {}
    for n in notes:
        by_voice.setdefault(n.voice, []).append(n)
    strong = sorted({n.onset for n in notes if _is_strong(n.onset)})
    for t in strong:
        for va, a_notes in by_voice.items():
            held = next((n for n in a_notes
                         if n.onset < t < n.onset + n.duration), None)
            if held is None or not _resolves_down(a_notes, held):
                continue
            for vb, b_notes in by_voice.items():
                if vb == va:
                    continue
                struck = [n for n in b_notes if n.onset == t]
                if any(abs(held.pitch - n.pitch) % _SEMITONES_PER_OCTAVE
                       not in PIECE_CONSONANT_SEMITONE_CLASSES for n in struck):
                    return True
    return False


def _genuine_suspension_fixture() -> list[Note]:
    """A held 4-3: RH holds 72 from beat 2.5 across beat 3, resolves down to
    71; LH strikes 55 on beat 3 (interval class 5, dissonant)."""
    return [
        Note(pitch=72, onset=Fraction(3, 8), duration=Fraction(3, 16), voice=0, degree=1),
        Note(pitch=71, onset=Fraction(9, 16), duration=Fraction(1, 16), voice=0, degree=7),
        Note(pitch=55, onset=Fraction(1, 2), duration=Fraction(1, 4), voice=1, degree=1),
    ]


def _reattacked_fixture() -> list[Note]:
    """The same pitches, but 72 is RE-STRUCK on beat 3 instead of held across
    it (two notes meeting at the beat) -- an appoggiatura/struck clash, not a
    suspension."""
    return [
        Note(pitch=72, onset=Fraction(3, 8), duration=Fraction(1, 8), voice=0, degree=1),
        Note(pitch=72, onset=Fraction(1, 2), duration=Fraction(1, 16), voice=0, degree=1),
        Note(pitch=71, onset=Fraction(9, 16), duration=Fraction(1, 16), voice=0, degree=7),
        Note(pitch=55, onset=Fraction(1, 2), duration=Fraction(1, 4), voice=1, degree=1),
    ]


# --- musical: positive + the fixture the predicate must reject --------------

def check_predicate_is_falsifiable() -> None:
    assert _has_prepared_suspension(_genuine_suspension_fixture()), (
        "the predicate missed a genuine held 4-3 suspension"
    )
    assert not _has_prepared_suspension(_reattacked_fixture()), (
        "the predicate accepted a RE-STRUCK dissonance as a suspension -- it "
        "proves nothing (E007): a suspension must be HELD across the beat"
    )


def check_axis_engine_carries_a_suspension() -> None:
    assert _has_prepared_suspension(_segment("B2")), (
        "the B2 axis engine has no prepared suspension -- finding #0145's "
        "inner-strand suspension chain is missing"
    )


def check_epilog_carries_a_suspension() -> None:
    assert _has_prepared_suspension(_segment("R1")), (
        "the R1 Epilog (P + K/Z close) has no prepared suspension -- the "
        "cadential ache of finding #0145 is missing"
    )


# --- technical: determinism (positive) + hold guards (negative) -------------

def check_suspension_render_is_deterministic() -> None:
    assert _segment("B2") == _segment("B2"), (
        "the suspension renderer is not a pure function (A005): two renders "
        "of B2 differ"
    )


def check_loader_rejects_a_hold_that_cannot_cross_the_beat() -> None:
    with (_DATA_DIR / "cells.yaml").open(encoding="ascii") as fh:
        data = yaml.safe_load(fh)
    data["suspension_timing"] = [6, 1, 1]   # hold of 1 sixteenth cannot cross
    with pytest.raises(AssertionError, match="cross the accent"):
        parse_cells(data=data, source="doctored")


def check_emit_suspension_rejects_a_non_crossing_hold() -> None:
    with pytest.raises(AssertionError, match="appoggiatura"):
        emit_suspension([], frame=None, prep_onset=Fraction(0), hold16=1,
                        resolve_dur16=1, prep_pos=10, resolve_pos=9)
