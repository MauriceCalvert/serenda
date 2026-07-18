"""Per-voice raw-line emission for entry treatments.

Split out of entry_renderer.py (M008 size): holds the pitch-realisation
primitives (_emit_line, _inverted_degrees), the four v1 treatment emitters
(statement / inversion / stretto / fragmentation), and the _emit_treatment
dispatcher that render_entry calls. Pitch realisation stays L025-explicit:
MIDI comes from (degree, octave) arithmetic only.
"""

import logging
from fractions import Fraction

from common.domain import (
    EntrySpec,
    GeneratedSubjectPair,
)
from common.treatment_table import (
    fragment_follower_delay,
    fragment_head_size,
)
from theory.harmony import (
    MAJOR_SCALE_ST,
    MINOR_SCALE_ST,
    diatonic_pos_to_midi,
    parse_key,
)

_logger: logging.Logger = logging.getLogger(__name__)

# Treatment parameters come from data/treatments/treatments.yaml
# (v1_4 M7, OD-6) -- they were duplicated here as literals (L017).
FRAGMENT_NOTES: int = fragment_head_size()
FRAGMENT_FOLLOWER_DELAY: Fraction = fragment_follower_delay()
FRAGMENT_SEQUENCE_SHIFT: int = -1             # diatonic steps per repetition

RawByVoice = dict[int, list[tuple[Fraction, Fraction, int, int]]]


def _emit_line(
    degrees: list[int],
    durations: list[Fraction],
    octaves: list[int],
    key: str,
    start: Fraction,
    end: Fraction,
    pos_shift: int = 0,
    anacrusis: Fraction = Fraction(0),
) -> list[tuple[Fraction, Fraction, int, int]]:
    """Emit one voice line as raw (onset, duration, degree,
    natural_midi) tuples, R016-truncated to [start, end). Chromatic
    spelling happens at render_entry level across ALL voices
    (spell_lines, v1_3_plan item 4) so the voices agree on one mode
    per slot.

    anacrusis (v1.2 Phase R item 6): the entrance breath -- the FIRST
    note is delayed and shortened by this amount; every later onset is
    unchanged, so line totals and two-voice alignment are preserved.
    A first note no longer than the breath takes a half-length breath
    (16th rest + 16th pickup on an eighth-note opening)."""
    assert len(degrees) == len(durations) == len(octaves), (
        f"line lengths differ: {len(degrees)} degrees, {len(durations)} "
        f"durations, {len(octaves)} octaves"
    )
    breath: Fraction = anacrusis
    if breath > 0 and durations and durations[0] <= breath:
        breath = durations[0] / 2
    root_pc, mode = parse_key(key=key)
    scale: tuple[int, ...] = MAJOR_SCALE_ST if mode == "major" else MINOR_SCALE_ST
    emitted: list[tuple[Fraction, Fraction, int, int]] = []
    onset: Fraction = start
    for i, (degree, dur, octave) in enumerate(zip(degrees, durations, octaves)):
        note_onset: Fraction = onset + breath if i == 0 else onset
        note_dur: Fraction = dur - breath if i == 0 else dur
        if note_onset >= end:
            onset += dur
            continue  # R016: dropped entirely
        pos: int = octave * 7 + (degree - 1) + pos_shift
        midi: int = diatonic_pos_to_midi(pos=pos, root_pc=root_pc, scale=scale)
        actual_degree: int = (pos % 7) + 1
        actual_dur: Fraction = min(note_dur, end - note_onset)  # R016: truncate
        emitted.append((note_onset, actual_dur, actual_degree, midi))
        onset += dur
    return emitted


def _inverted_degrees(pair: GeneratedSubjectPair) -> list[int]:
    """Same formula the planner used to assign inversion octaves."""
    anchor: int = pair.subject_degrees[0]
    return [((2 * anchor - d - 1) % 7) + 1 for d in pair.subject_degrees]


def _emit_statement(
    *,
    spec: EntrySpec,
    pair: GeneratedSubjectPair,
    lead: int,
    cs_voice: int | None,
    key: str,
    start: Fraction,
    end: Fraction,
    anacrusis: Fraction,
) -> RawByVoice:
    """statement: lead states the subject; the CS voice (if any) plays cs1."""
    raw_by_voice: RawByVoice = {}
    _add(raw_by_voice=raw_by_voice, voice=lead, line=_emit_line(
        degrees=pair.subject_degrees,
        durations=pair.subject_durations,
        octaves=spec.octaves[lead],
        key=key, start=start, end=end,
        anacrusis=anacrusis,
    ))
    if cs_voice is not None:
        _add(raw_by_voice=raw_by_voice, voice=cs_voice, line=_emit_line(
            degrees=pair.cs1_degrees,
            durations=pair.cs1_durations,
            octaves=spec.octaves[cs_voice],
            key=key, start=start, end=end,
        ))
    return raw_by_voice


def _emit_inversion(
    *,
    spec: EntrySpec,
    pair: GeneratedSubjectPair,
    lead: int,
    cs_voice: int | None,
    key: str,
    start: Fraction,
    end: Fraction,
    anacrusis: Fraction,
) -> RawByVoice:
    """inversion: lead states the inverted subject; the CS voice plays cs1."""
    raw_by_voice: RawByVoice = {}
    _add(raw_by_voice=raw_by_voice, voice=lead, line=_emit_line(
        degrees=_inverted_degrees(pair=pair),
        durations=pair.subject_durations,
        octaves=spec.octaves[lead],
        key=key, start=start, end=end,
        anacrusis=anacrusis,
    ))
    if cs_voice is not None:
        _add(raw_by_voice=raw_by_voice, voice=cs_voice, line=_emit_line(
            degrees=pair.cs1_degrees,
            durations=pair.cs1_durations,
            octaves=spec.octaves[cs_voice],
            key=key, start=start, end=end,
        ))
    return raw_by_voice


def _emit_stretto(
    *,
    spec: EntrySpec,
    pair: GeneratedSubjectPair,
    lead: int,
    cs_voice: int | None,
    key: str,
    start: Fraction,
    end: Fraction,
    anacrusis: Fraction,
) -> RawByVoice:
    """stretto: the CS voice restates the subject at spec.delay."""
    assert spec.delay is not None, "stretto entry without delay"
    raw_by_voice: RawByVoice = {}
    # The lead strikes beat 1 -- NO entrance breath (finding 0170). A stretto
    # states the subject in BOTH voices, so unlike a statement/inversion entry
    # there is no free counter-subject flowing across the entry-bar downbeat to
    # cover it. If the lead also breathed, beat 1 would be bare (both voices
    # delayed off the downbeat) -- which Bach never does at an off-beat entry
    # (0/22 bare downbeats in the two-part inventions; beat 1 always carries a
    # fresh onset). The imitating voice keeps its breath at the delayed entry,
    # which the lead now covers.
    _add(raw_by_voice=raw_by_voice, voice=lead, line=_emit_line(
        degrees=pair.subject_degrees,
        durations=pair.subject_durations,
        octaves=spec.octaves[lead],
        key=key, start=start, end=end,
        anacrusis=Fraction(0),
    ))
    if cs_voice is not None:
        # The imitating voice plays the subject at the stretto delay
        # (octaves were assigned over the subject in the CS register).
        _add(raw_by_voice=raw_by_voice, voice=cs_voice, line=_emit_line(
            degrees=pair.subject_degrees,
            durations=pair.subject_durations,
            octaves=spec.octaves[cs_voice],
            key=key, start=start + spec.delay, end=end,
            anacrusis=anacrusis,
        ))
    return raw_by_voice


def _emit_fragmentation(
    *,
    spec: EntrySpec,
    pair: GeneratedSubjectPair,
    lead: int,
    cs_voice: int | None,
    key: str,
    start: Fraction,
    end: Fraction,
) -> RawByVoice:
    """fragmentation: head cells sequenced downward until the window is full
    (treatments.yaml: head size 4, follower delayed 1/8)."""
    raw_by_voice: RawByVoice = {}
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
        # Finding #0010: both lines are truncated to the repetition
        # window, not the entry window -- a CS head longer than
        # head_span - delay otherwise bleeds into the next
        # repetition and breaks per-voice monophony.
        rep_end: Fraction = min(rep_start + head_span, end)
        _add(raw_by_voice=raw_by_voice, voice=lead, line=_emit_line(
            degrees=head_deg,
            durations=head_dur,
            octaves=head_oct,
            key=key, start=rep_start, end=rep_end,
            pos_shift=FRAGMENT_SEQUENCE_SHIFT * rep,
        ))
        if cs_voice is not None:
            _add(raw_by_voice=raw_by_voice, voice=cs_voice, line=_emit_line(
                degrees=cs_head_deg,
                durations=cs_head_dur,
                octaves=spec.octaves[cs_voice][:FRAGMENT_NOTES],
                key=key,
                start=rep_start + FRAGMENT_FOLLOWER_DELAY, end=rep_end,
                pos_shift=FRAGMENT_SEQUENCE_SHIFT * rep,
            ))
        rep += 1
        rep_start = start + head_span * rep
    return raw_by_voice


def _add(
    *,
    raw_by_voice: RawByVoice,
    voice: int,
    line: list[tuple[Fraction, Fraction, int, int]],
) -> None:
    raw_by_voice.setdefault(voice, []).extend(line)


def _emit_treatment(
    spec: EntrySpec,
    pair: GeneratedSubjectPair,
    *,
    lead: int,
    cs_voice: int | None,
    key: str,
    start: Fraction,
    end: Fraction,
    anacrusis: Fraction,
) -> dict[int, list[tuple[Fraction, Fraction, int, int]]]:
    """The per-voice raw (onset, dur, degree, midi) lines for an entry
    treatment (A001: early-return dispatch, not an if/elif chain). The v1
    planner emits only statement / inversion / stretto / fragmentation; any
    other treatment is a planner error."""
    if spec.treatment == "statement":
        return _emit_statement(
            spec=spec, pair=pair, lead=lead, cs_voice=cs_voice,
            key=key, start=start, end=end, anacrusis=anacrusis,
        )
    if spec.treatment == "inversion":
        return _emit_inversion(
            spec=spec, pair=pair, lead=lead, cs_voice=cs_voice,
            key=key, start=start, end=end, anacrusis=anacrusis,
        )
    if spec.treatment == "stretto":
        return _emit_stretto(
            spec=spec, pair=pair, lead=lead, cs_voice=cs_voice,
            key=key, start=start, end=end, anacrusis=anacrusis,
        )
    if spec.treatment == "fragmentation":
        return _emit_fragmentation(
            spec=spec, pair=pair, lead=lead, cs_voice=cs_voice,
            key=key, start=start, end=end,
        )
    assert False, (
        f"Treatment {spec.treatment!r} is not renderable in v1; "
        f"the entry planner only emits statement/inversion/stretto/"
        f"fragmentation"
    )
