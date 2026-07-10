"""Falsifiable guards for the broken bass's anti-parallel voice-leading
(2026-07-10, the Vordersatz debt: the arpeggiated bass and the running figure
both ride the chord's tones, so a bare descent parallels the soprano in octaves
and fifths -- #0122 class, now under the fore-statement).

``render_bass`` voice-leads the arpeggiated intensities against the lead the same
way the walking bass does (the D013 predicate ``is_parallel_perfect_pair`` /
``find_pair_parallels``): an INTERIOR rung that would parallel the figure steps to
another chord tone; a SEAT that would parallel across the chord seam re-octaves,
or (root position only) falls to another chord tone. Each test ships the fixture
the veto must reject -- a lead the bare descent parallels -- and proves the vetoed
bass is clean by the checker's own authority, so the guard is not vacuous.
"""

from fractions import Fraction

from checker.piece_checker import find_pair_parallels, is_parallel_perfect_pair
from common.domain import Note

from figuration.fortspinnung.bass import render_bass
from figuration.fortspinnung.engine_library import RegisterProfile
from figuration.fortspinnung.events import PeriodEvent

# A synthetic C-major register: the bass ladder is the chord tones of {0,4,7} in
# [bass_anchor - ladder_half, bass_anchor + ladder_half] = [36, 60] =
# C2/E2/G2/C3/E3/G3/C4 (36,40,43,48,52,55,60). bass_base is unused by the
# arpeggiated intensities (only the held pedal reads it).
_REG: RegisterProfile = RegisterProfile(
    soprano_anchor=72, arch=0, ladder_half=12, bass_base=0, bass_anchor=48,
    leap_threshold=3, leap_reach=1, step_reach=1)
_C_MAJOR: frozenset[int] = frozenset({0, 4, 7})
_SIXTEENTH: Fraction = Fraction(1, 16)
# A descending figure C4->G3->E3 (three 16ths): a bare descending broken bass an
# octave/fifth below it moves in lockstep -- the parallel the veto must break.
_LEAD_MIDS: list[int] = [60, 55, 52]
_LEAD_DURS: list[Fraction] = [_SIXTEENTH, _SIXTEENTH, _SIXTEENTH]
_SPAN: Fraction = Fraction(3, 16)


def _lead_notes() -> list[Note]:
    t = Fraction(0)
    out: list[Note] = []
    for m, d in zip(_LEAD_MIDS, _LEAD_DURS):
        out.append(Note(pitch=m, onset=t, duration=d, voice=0, degree=0))
        t += d
    return out


def _bass_notes(events: list[PeriodEvent]) -> list[Note]:
    return [Note(pitch=e.midi, onset=e.onset, duration=e.duration, voice=1, degree=0)
            for e in events]


def check_bare_broken_bass_parallels_the_descending_figure() -> None:
    """CONTROL (non-vacuous): with no lead supplied, ``render_bass`` renders the
    bare descending broken chord -- and against the lockstep descending figure it
    DOES log parallel perfects. If this fixture did not parallel, the veto test
    below would prove nothing."""
    bare = render_bass(intensity="broken", pcs=_C_MAJOR, root_pc=0, reg=_REG,
                       onset=Fraction(0), span=_SPAN)
    parallels = find_pair_parallels(_lead_notes(), _bass_notes(bare))
    assert parallels, (
        "the bare descending broken bass must parallel the lockstep descending "
        "figure -- otherwise the veto guard is vacuous; got a clean bass"
    )


def check_broken_bass_voice_leads_interior_rungs_off_the_figure() -> None:
    """With the lead supplied, every INTERIOR broken-chord rung is voice-led off
    the figure: the rendered bass logs ZERO parallel perfects against it, while
    still sounding only chord tones. Falsifiable: drop the interior veto and the
    control fixture's parallels return."""
    voiced = render_bass(intensity="broken", pcs=_C_MAJOR, root_pc=0, reg=_REG,
                        onset=Fraction(0), span=_SPAN,
                        lead_mids=_LEAD_MIDS, lead_durs=_LEAD_DURS,
                        prev_bass=None, prev_lead=None)
    assert not find_pair_parallels(_lead_notes(), _bass_notes(voiced)), (
        f"the voice-led broken bass must be parallel-clean against the figure, "
        f"got {[e.midi for e in voiced]}"
    )
    assert all(e.midi % 12 in _C_MAJOR for e in voiced), (
        f"the voice-led bass must sound only chord tones, got {[e.midi for e in voiced]}"
    )
    bare = render_bass(intensity="broken", pcs=_C_MAJOR, root_pc=0, reg=_REG,
                       onset=Fraction(0), span=_SPAN)
    assert [e.midi for e in voiced] != [e.midi for e in bare], (
        "the veto must actually change the paralleling descent (it did not)"
    )


def check_broken_bass_reseats_a_paralleling_chord_seam() -> None:
    """A SEAT that would complete a parallel perfect across the chord seam
    (``prev_lead`` over ``prev_bass`` -> the figure's first note over the seat)
    re-seats to a clean chord tone. Setup: the prior vertical is D4(62)/D3(50);
    the figure opens on C4(60); the bare root seat C3(48) makes a parallel octave
    (both fall a whole step, both an octave apart). The veto must move the seat off
    that parallel while keeping it a chord tone.

    Falsifiable control: the bare root seat IS a genuine parallel by the authority,
    and the re-seat clears it."""
    prev_lead, prev_bass = 62, 50
    bare = render_bass(intensity="broken", pcs=_C_MAJOR, root_pc=0, reg=_REG,
                       onset=Fraction(0), span=_SPAN)
    assert is_parallel_perfect_pair(prev_lead, prev_bass, _LEAD_MIDS[0], bare[0].midi), (
        f"control: the bare root seat {bare[0].midi} must parallel the seam "
        f"({prev_lead}/{prev_bass} -> {_LEAD_MIDS[0]}/{bare[0].midi}) or the test is vacuous"
    )
    voiced = render_bass(intensity="broken", pcs=_C_MAJOR, root_pc=0, reg=_REG,
                        onset=Fraction(0), span=_SPAN, pin_pc=0,
                        lead_mids=_LEAD_MIDS, lead_durs=_LEAD_DURS,
                        prev_bass=prev_bass, prev_lead=prev_lead)
    assert not is_parallel_perfect_pair(prev_lead, prev_bass, _LEAD_MIDS[0], voiced[0].midi), (
        f"the re-seated bass must clear the seam parallel, got seat {voiced[0].midi}"
    )
    assert voiced[0].midi % 12 in _C_MAJOR, (
        f"the re-seated bass must stay a chord tone, got {voiced[0].midi}"
    )


def check_broken_bass_is_unchanged_when_the_figure_does_not_parallel() -> None:
    """When the lead never moves into a parallel (a static figure), the veto never
    fires and the bass is byte-identical to the bare descent -- the property that
    keeps the clean keys (the C audition) untouched. Falsifiable: a veto that
    fired spuriously would perturb this."""
    static = [60, 60, 60]
    bare = render_bass(intensity="broken", pcs=_C_MAJOR, root_pc=0, reg=_REG,
                       onset=Fraction(0), span=_SPAN)
    voiced = render_bass(intensity="broken", pcs=_C_MAJOR, root_pc=0, reg=_REG,
                        onset=Fraction(0), span=_SPAN,
                        lead_mids=static, lead_durs=_LEAD_DURS,
                        prev_bass=None, prev_lead=None)
    assert [e.midi for e in voiced] == [e.midi for e in bare], (
        f"a non-paralleling figure must leave the descent untouched, got "
        f"{[e.midi for e in voiced]} vs bare {[e.midi for e in bare]}"
    )
