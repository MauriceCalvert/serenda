# Degree convention: 1-based (tonic=1, leading tone=7)
# Duration convention: whole-note units (Fraction(1,4) = crotchet)

"""The head-first contract (law_head): a pinned head IS the subject's opening -- its
onsets, durations and contour realised exactly -- while the tail and CS stay free."""

from fractions import Fraction

from counterpoint.head import Head
from counterpoint.solve import enumerate_pairs
from tests.counterpoint.support import make_frame, tonic_slot

_HEAD = Head(
    degrees=(1, 2, 4),
    pitch_levels=(0, 1, 3),
    durations=(Fraction(1, 8), Fraction(1, 8), Fraction(1, 4)),
)


def _framed(head: Head, n_bars: int = 1):
    slots = (tonic_slot("C", 0, Fraction(0), Fraction(n_bars)),)
    frame = make_frame(slots=slots, n_bars=n_bars)
    return frame.__class__(**{**frame.__dict__, "head": head, "opening_degree": 1})


def check_pinned_head_is_realised() -> None:
    pairs = enumerate_pairs(frame=_framed(_HEAD), limit=12)
    assert pairs, "a plain head on a tonic frame must be feasible"
    for p in pairs:
        subj = p.voices[0]
        assert tuple(subj.durations[:3]) == _HEAD.durations, "head rhythm must be pinned"
        assert tuple(subj.degrees[:3]) == _HEAD.degrees, "head degrees must be pinned"
        assert tuple(subj.pitch_levels[:3]) == _HEAD.pitch_levels, (
            "head contour must be pinned (pitch levels, not wrapped degrees)"
        )
        assert subj.onsets[0] == Fraction(0)


def check_tail_stays_free() -> None:
    # The head spans 1/2 whole note of a 1-bar 4/4 frame; the tail must remain the
    # solver's: forbid the first solution's tail-opening pitch and the model must
    # still solve (a pinned tail would go infeasible).
    from counterpoint.laws import build_legal_model
    from counterpoint.solve import enumerate_model

    first = enumerate_pairs(frame=_framed(_HEAD), limit=1)
    assert first, "the pinned head must be feasible"
    tail_cell = 8  # the head spans 8 sixteenth cells; the tail attacks here
    tail_midi = first[0].voices[0].midis[3]
    gm, _vt, _md = build_legal_model(frame=_framed(_HEAD))
    gm.model.add(gm.midi[0][tail_cell] != tail_midi)
    assert enumerate_model(gm=gm, limit=1), (
        "another tail pitch must remain reachable behind the pinned head"
    )


def check_head_may_fill_the_whole_frame() -> None:
    whole = Head(
        degrees=(1, 3, 2, 5),
        pitch_levels=(0, 2, 1, 4),
        durations=(Fraction(1, 4),) * 4,
    )
    pairs = enumerate_pairs(frame=_framed(whole), limit=3)
    assert pairs, "a head spanning the whole window is the debug case and must solve"
    assert all(len(p.voices[0].degrees) == 4 for p in pairs)
