"""Entry renderer — stamps an EntrySpec into absolute-time Notes.

Renders development and peroration entries (the exposition is rendered
by the exordium recipe machinery). Pitch realisation is L025-explicit:
the planner stored one octave per note per active voice
(EntrySpec.octaves); MIDI comes from (degree, octave) arithmetic only.

Treatments rendered in v1: statement, inversion, stretto,
fragmentation. R016 is enforced: notes crossing the entry's end are
truncated, notes starting on or after it are dropped, and the
invariant is asserted before returning.

Spec: docs/Tier4_Specs/entry_renderer.md.
"""

import logging
from fractions import Fraction

from common.domain import EntrySpec, GeneratedSubjectPair, Note
from subject_generator.harmony import (
    MAJOR_SCALE_ST,
    MINOR_SCALE_ST,
    diatonic_pos_to_midi,
    parse_key,
)

_logger: logging.Logger = logging.getLogger(__name__)

FRAGMENT_NOTES: int = 4                       # treatments.yaml: head size 4
FRAGMENT_FOLLOWER_DELAY: Fraction = Fraction(1, 8)
FRAGMENT_SEQUENCE_SHIFT: int = -1             # diatonic steps per repetition


def _emit_line(
    degrees: list[int],
    durations: list[Fraction],
    octaves: list[int],
    key: str,
    voice: int,
    start: Fraction,
    end: Fraction,
    pos_shift: int = 0,
) -> list[Note]:
    """Emit one voice line with explicit octaves, R016-truncated to [start, end)."""
    assert len(degrees) == len(durations) == len(octaves), (
        f"line lengths differ: {len(degrees)} degrees, {len(durations)} "
        f"durations, {len(octaves)} octaves"
    )
    root_pc, mode = parse_key(key=key)
    scale: tuple[int, ...] = MAJOR_SCALE_ST if mode == "major" else MINOR_SCALE_ST
    notes: list[Note] = []
    onset: Fraction = start
    for degree, dur, octave in zip(degrees, durations, octaves):
        if onset >= end:
            break  # R016: dropped entirely
        pos: int = octave * 7 + (degree - 1) + pos_shift
        midi: int = diatonic_pos_to_midi(pos=pos, root_pc=root_pc, scale=scale)
        actual_degree: int = (pos % 7) + 1
        actual_dur: Fraction = min(dur, end - onset)  # R016: truncate
        notes.append(Note(
            pitch=midi,
            onset=onset,
            duration=actual_dur,
            voice=voice,
            degree=actual_degree,
        ))
        onset += dur
    return notes


def _inverted_degrees(pair: GeneratedSubjectPair) -> list[int]:
    """Same formula the planner used to assign inversion octaves."""
    anchor: int = pair.subject_degrees[0]
    return [((2 * anchor - d - 1) % 7) + 1 for d in pair.subject_degrees]


def render_entry(
    spec: EntrySpec,
    pair: GeneratedSubjectPair,
    bar_length: Fraction,
) -> list[Note]:
    """Render a development/peroration EntrySpec into Notes."""
    start: Fraction = (spec.bar - 1) * bar_length
    end: Fraction = start + spec.entry_bars * bar_length
    key: str = spec.local_key
    lead: int = spec.lead_voice
    other_voices: list[int] = [v for v in spec.octaves if v != lead]
    assert len(other_voices) <= 1, "v1 renders at most one counter voice"
    cs_voice: int | None = other_voices[0] if other_voices else None

    notes: list[Note] = []

    if spec.treatment == "statement":
        notes.extend(_emit_line(
            degrees=pair.subject_degrees,
            durations=pair.subject_durations,
            octaves=spec.octaves[lead],
            key=key, voice=lead, start=start, end=end,
        ))
        if cs_voice is not None:
            notes.extend(_emit_line(
                degrees=pair.cs1_degrees,
                durations=pair.cs1_durations,
                octaves=spec.octaves[cs_voice],
                key=key, voice=cs_voice, start=start, end=end,
            ))

    elif spec.treatment == "inversion":
        notes.extend(_emit_line(
            degrees=_inverted_degrees(pair=pair),
            durations=pair.subject_durations,
            octaves=spec.octaves[lead],
            key=key, voice=lead, start=start, end=end,
        ))
        if cs_voice is not None:
            notes.extend(_emit_line(
                degrees=pair.cs1_degrees,
                durations=pair.cs1_durations,
                octaves=spec.octaves[cs_voice],
                key=key, voice=cs_voice, start=start, end=end,
            ))

    elif spec.treatment == "stretto":
        assert spec.delay is not None, "stretto entry without delay"
        notes.extend(_emit_line(
            degrees=pair.subject_degrees,
            durations=pair.subject_durations,
            octaves=spec.octaves[lead],
            key=key, voice=lead, start=start, end=end,
        ))
        if cs_voice is not None:
            # The imitating voice plays the subject at the stretto delay
            # (octaves were assigned over the subject in the CS register).
            notes.extend(_emit_line(
                degrees=pair.subject_degrees,
                durations=pair.subject_durations,
                octaves=spec.octaves[cs_voice],
                key=key, voice=cs_voice, start=start + spec.delay, end=end,
            ))

    elif spec.treatment == "fragmentation":
        # Head cells sequenced downward until the window is full
        # (treatments.yaml: head size 4, follower delayed 1/8).
        head_deg: list[int] = pair.subject_degrees[:FRAGMENT_NOTES]
        head_dur: list[Fraction] = pair.subject_durations[:FRAGMENT_NOTES]
        head_oct: list[int] = spec.octaves[lead][:FRAGMENT_NOTES]
        cs_head_deg: list[int] = pair.cs1_degrees[:FRAGMENT_NOTES]
        cs_head_dur: list[Fraction] = pair.cs1_durations[:FRAGMENT_NOTES]
        head_span: Fraction = sum(head_dur, Fraction(0))
        assert head_span > Fraction(0), "empty fragmentation head"
        rep: int = 0
        rep_start: Fraction = start
        while rep_start < end:
            notes.extend(_emit_line(
                degrees=head_deg,
                durations=head_dur,
                octaves=head_oct,
                key=key, voice=lead, start=rep_start, end=end,
                pos_shift=FRAGMENT_SEQUENCE_SHIFT * rep,
            ))
            if cs_voice is not None:
                notes.extend(_emit_line(
                    degrees=cs_head_deg,
                    durations=cs_head_dur,
                    octaves=spec.octaves[cs_voice][:FRAGMENT_NOTES],
                    key=key, voice=cs_voice,
                    start=rep_start + FRAGMENT_FOLLOWER_DELAY, end=end,
                    pos_shift=FRAGMENT_SEQUENCE_SHIFT * rep,
                ))
            rep += 1
            rep_start = start + head_span * rep

    else:
        assert False, (
            f"Treatment {spec.treatment!r} is not renderable in v1; "
            f"the entry planner only emits statement/inversion/stretto/"
            f"fragmentation"
        )

    # R016 invariant.
    for n in notes:
        assert start <= n.onset < end, (
            f"R016: entry note onset {n.onset} outside [{start}, {end})"
        )
        assert n.onset + n.duration <= end, (
            f"R016: entry note {n.onset}+{n.duration} crosses {end}"
        )
    notes.sort(key=lambda n: (n.onset, n.voice))
    _logger.debug(
        "rendered %s entry at bar %d (%s): %d notes",
        spec.treatment, spec.bar, key, len(notes),
    )
    return notes
