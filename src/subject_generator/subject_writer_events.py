"""Demo-section event assembly for the subject writer.

Split out of subject_writer.py under M008. The oversized _build_events was
decomposed into one helper per demo section; each helper APPENDS to the shared
events list and RETURNS the running onset position, so the append order and
control flow are preserved exactly (a pure size refactor). The public entry
point _build_events is re-exported from the subject_writer facade.
"""
from fractions import Fraction

from common.domain import GeneratedSubjectPair, ResolvedBrief
from subject_generator.subject_writer_events_cells import _emit_cell_pairs
from subject_generator.subject_writer_shared import (
    _Event,
    _add_voice,
    CS1_OCTAVE_OFFSET,
    CS2_OCTAVE_OFFSET,
    FRAGMENT_SHIFTS,
    GAP_BARS,
    VOICE_VELOCITIES,
)
from theory.harmony import degrees_to_midi_with_octave
from theory.metre import bar_length as _bar_length


def _emit_subject_and_cs1(
    *,
    events: list[_Event], pair: GeneratedSubjectPair, key: str,
    subj_deg: int, subj_oct: int, cs1_deg: int, cs1_oct: int,
    pos: Fraction, gap: Fraction,
) -> Fraction:
    """Sections 1, 3, 4: subject solo, CS1 solo, then subject + CS1 together."""
    # Section 1: Subject solo
    pos = _add_voice(
        events=events, degrees=pair.subject_degrees, durations=pair.subject_durations,
        pitch_levels=pair.subject_pitch_levels, home_key=key,
        opening_degree=subj_deg, opening_octave=subj_oct,
        start=pos, channel=0, velocity=VOICE_VELOCITIES[0],
    )
    pos += gap

    # Section 3: CS1 solo
    pos = _add_voice(
        events=events, degrees=pair.cs1_degrees, durations=pair.cs1_durations,
        pitch_levels=pair.cs1_pitch_levels, home_key=key,
        opening_degree=cs1_deg, opening_octave=cs1_oct,
        start=pos, channel=1, velocity=VOICE_VELOCITIES[1],
    )
    pos += gap

    # Section 4: Subject + CS1
    e0: Fraction = _add_voice(
        events=events, degrees=pair.subject_degrees, durations=pair.subject_durations,
        pitch_levels=pair.subject_pitch_levels, home_key=key,
        opening_degree=subj_deg, opening_octave=subj_oct,
        start=pos, channel=0, velocity=VOICE_VELOCITIES[0],
    )
    e1: Fraction = _add_voice(
        events=events, degrees=pair.cs1_degrees, durations=pair.cs1_durations,
        pitch_levels=pair.cs1_pitch_levels, home_key=key,
        opening_degree=cs1_deg, opening_octave=cs1_oct,
        start=pos, channel=1, velocity=VOICE_VELOCITIES[1],
    )
    return max(e0, e1) + gap


def _emit_cs2_sections(
    *,
    events: list[_Event], pair: GeneratedSubjectPair, brief: ResolvedBrief, key: str,
    subj_deg: int, subj_oct: int, cs1_deg: int, cs1_oct: int,
    pos: Fraction, gap: Fraction,
) -> Fraction:
    """Sections 5-6 (3-voice only): CS2 solo, then all three voices together."""
    if pair.cs2_degrees:
        assert pair.cs2_durations is not None
        assert pair.cs2_pitch_levels is not None
        cs2_deg: int = pair.cs2_degrees[0]
        cs2_oct: int = brief.opening_octave + CS2_OCTAVE_OFFSET
        # Section 5: CS2 solo
        pos = _add_voice(
            events=events, degrees=pair.cs2_degrees, durations=pair.cs2_durations,
            pitch_levels=pair.cs2_pitch_levels, home_key=key,
            opening_degree=cs2_deg, opening_octave=cs2_oct,
            start=pos, channel=2, velocity=VOICE_VELOCITIES[2],
        )
        pos += gap
        # Section 6: all three
        e0 = _add_voice(
            events=events, degrees=pair.subject_degrees, durations=pair.subject_durations,
            pitch_levels=pair.subject_pitch_levels, home_key=key,
            opening_degree=subj_deg, opening_octave=subj_oct,
            start=pos, channel=0, velocity=VOICE_VELOCITIES[0],
        )
        e1 = _add_voice(
            events=events, degrees=pair.cs1_degrees, durations=pair.cs1_durations,
            pitch_levels=pair.cs1_pitch_levels, home_key=key,
            opening_degree=cs1_deg, opening_octave=cs1_oct,
            start=pos, channel=1, velocity=VOICE_VELOCITIES[1],
        )
        e2: Fraction = _add_voice(
            events=events, degrees=pair.cs2_degrees, durations=pair.cs2_durations,
            pitch_levels=pair.cs2_pitch_levels, home_key=key,
            opening_degree=cs2_deg, opening_octave=cs2_oct,
            start=pos, channel=2, velocity=VOICE_VELOCITIES[2],
        )
        pos = max(e0, e1, e2) + gap
    return pos


def _emit_stretto(
    *,
    events: list[_Event], pair: GeneratedSubjectPair, brief: ResolvedBrief, key: str,
    subj_deg: int, subj_oct: int, pos: Fraction, gap: Fraction,
) -> Fraction:
    """Section 7: stretto -- subject vs itself, follower one octave below."""
    if brief.stretto in ("required", "expected", "optional"):
        leader_end: Fraction = _add_voice(
            events=events, degrees=pair.subject_degrees, durations=pair.subject_durations,
            pitch_levels=pair.subject_pitch_levels, home_key=key,
            opening_degree=subj_deg, opening_octave=subj_oct,
            start=pos, channel=0, velocity=VOICE_VELOCITIES[0],
        )
        follower_end: Fraction = _add_voice(
            events=events, degrees=pair.subject_degrees, durations=pair.subject_durations,
            pitch_levels=pair.subject_pitch_levels, home_key=key,
            opening_degree=subj_deg, opening_octave=subj_oct - 1,
            start=pos + sum(pair.subject_durations[:pair.zones.kopfmotiv_end], Fraction(0)),
            channel=1, velocity=VOICE_VELOCITIES[1],
        )
        pos = max(leader_end, follower_end) + gap
    return pos


def _emit_fragments(
    *,
    events: list[_Event], pair: GeneratedSubjectPair, brief: ResolvedBrief, key: str,
    subj_deg: int, subj_oct: int, pos: Fraction, gap: Fraction,
) -> Fraction:
    """Section 8: fragments -- Kopfmotiv in descending diatonic sequence."""
    kp_end: int = pair.zones.kopfmotiv_end
    kopf_deg: list[int] = pair.subject_degrees[:kp_end]
    kopf_dur: list[Fraction] = pair.subject_durations[:kp_end]
    kopf_pls: list[int] = pair.subject_pitch_levels[:kp_end]
    for shift in FRAGMENT_SHIFTS:
        abs_start: int = subj_oct * 7 + (subj_deg - 1) + shift
        shifted_oct: int = abs_start // 7
        shifted_deg: int = (abs_start % 7) + 1
        shifted_degrees: list[int] = [((d - 1 + shift) % 7) + 1 for d in kopf_deg]
        pitches: list[int] = degrees_to_midi_with_octave(
            degrees=shifted_degrees, pitch_levels=kopf_pls,
            home_key=key, opening_degree=shifted_deg, opening_octave=shifted_oct,
        )
        for pitch, dur in zip(pitches, kopf_dur):
            events.append(_Event(onset=pos, duration=dur, pitch=pitch,
                                 channel=0, velocity=VOICE_VELOCITIES[0]))
            pos += dur
    pos += gap
    return pos


def _build_events(pair: GeneratedSubjectPair, brief: ResolvedBrief) -> list[_Event]:
    """Assemble the full event list for all demo sections."""
    bar: Fraction = _bar_length(metre=pair.metre)
    gap: Fraction = bar * GAP_BARS
    events: list[_Event] = []
    key: str = pair.home_key
    subj_deg: int = brief.opening_degree
    subj_oct: int = brief.opening_octave
    cs1_deg: int = pair.cs1_degrees[0]
    cs1_oct: int = brief.opening_octave + CS1_OCTAVE_OFFSET

    pos: Fraction = Fraction(0)

    pos = _emit_subject_and_cs1(
        events=events, pair=pair, key=key, subj_deg=subj_deg, subj_oct=subj_oct,
        cs1_deg=cs1_deg, cs1_oct=cs1_oct, pos=pos, gap=gap,
    )
    pos = _emit_cs2_sections(
        events=events, pair=pair, brief=brief, key=key, subj_deg=subj_deg, subj_oct=subj_oct,
        cs1_deg=cs1_deg, cs1_oct=cs1_oct, pos=pos, gap=gap,
    )
    pos = _emit_stretto(
        events=events, pair=pair, brief=brief, key=key,
        subj_deg=subj_deg, subj_oct=subj_oct, pos=pos, gap=gap,
    )
    pos = _emit_fragments(
        events=events, pair=pair, brief=brief, key=key,
        subj_deg=subj_deg, subj_oct=subj_oct, pos=pos, gap=gap,
    )
    pos = _emit_cell_pairs(events=events, pair=pair, brief=brief, key=key, pos=pos, gap=gap)

    return events
