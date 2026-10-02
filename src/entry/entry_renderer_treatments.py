"""Per-voice raw-line emission for entry treatments.

Split out of entry_renderer.py (M008 size): holds the pitch-realisation
primitives (_emit_line, _inverted_degrees), the treatment emitters
(statement / inversion / stretto, fragmentation through entry_renderer_fragment and
mirror_stretto through entry_renderer_mirror), and the _emit_treatment
dispatcher that render_entry calls. Pitch realisation stays L025-explicit:
MIDI comes from (degree, octave) arithmetic only.
"""

import logging
from fractions import Fraction

from common.domain import (
    EntrySpec,
    GeneratedSubjectPair,
)
from counterpoint.stretto_tail import lead_line_alteration, lead_line_with_continuation
from entry.entry_alteration import in_mode_alteration
from counterpoint.inversion_counter import CounterLine, inversion_counter, inverted_subject_degrees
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
    alteration: list[int] | None = None,
) -> list[tuple[Fraction, Fraction, int, int]]:
    """Emit one voice line as raw (onset, duration, degree,
    natural_midi) tuples, R016-truncated to [start, end). Chromatic
    spelling happens at render_entry level across ALL voices
    (spell_lines, v1_3_plan item 4) so the voices agree on one mode
    per slot. *alteration* (None: diatonic) is the row line's stored
    per-note semitones, added to each step's natural pitch as the
    exposition adds it (M3c.3, `entry.entry_alteration`)."""
    assert len(degrees) == len(durations) == len(octaves), (
        f"line lengths differ: {len(degrees)} degrees, {len(durations)} "
        f"durations, {len(octaves)} octaves"
    )
    assert alteration is None or len(alteration) == len(degrees), (
        f"alteration length {len(alteration or [])} != {len(degrees)} degrees: a stored alteration is per note "
        f"of the row line it colours"
    )
    root_pc, mode = parse_key(key=key)
    scale: tuple[int, ...] = MAJOR_SCALE_ST if mode == "major" else MINOR_SCALE_ST
    emitted: list[tuple[Fraction, Fraction, int, int]] = []
    onset: Fraction = start
    for i, (degree, dur, octave) in enumerate(zip(degrees, durations, octaves)):
        if onset >= end:
            onset += dur
            continue  # R016: dropped entirely
        pos: int = octave * 7 + (degree - 1) + pos_shift
        midi: int = diatonic_pos_to_midi(pos=pos, root_pc=root_pc, scale=scale) + (alteration[i] if alteration else 0)
        actual_degree: int = (pos % 7) + 1
        actual_dur: Fraction = min(dur, end - onset)  # R016: truncate
        emitted.append((onset, actual_dur, actual_degree, midi))
        onset += dur
    return emitted


def _inverted_degrees(pair: GeneratedSubjectPair) -> list[int]:
    """Same formula the planner used to assign inversion octaves, and the subject the counter-line is built against."""
    return inverted_subject_degrees(list(pair.subject_degrees))


def _emit_statement(
    *,
    spec: EntrySpec,
    pair: GeneratedSubjectPair,
    lead: int,
    cs_voice: int | None,
    key: str,
    start: Fraction,
    end: Fraction,
) -> RawByVoice:
    """statement: lead states the subject; the CS voice (if any) plays cs1 -- each with the row's stored
    alterations where the local key has the row's mode (M3c.3)."""
    raw_by_voice: RawByVoice = {}
    _add(raw_by_voice=raw_by_voice, voice=lead, line=_emit_line(
        degrees=pair.subject_degrees,
        durations=pair.subject_durations,
        octaves=spec.octaves[lead],
        key=key, start=start, end=end,
        alteration=in_mode_alteration(home_key=pair.home_key, local_key=key, alteration=pair.subject_alteration),
    ))
    if cs_voice is not None:
        _add(raw_by_voice=raw_by_voice, voice=cs_voice, line=_emit_line(
            degrees=pair.cs1_degrees,
            durations=pair.cs1_durations,
            octaves=spec.octaves[cs_voice],
            key=key, start=start, end=end,
            alteration=in_mode_alteration(home_key=pair.home_key, local_key=key, alteration=pair.cs1_alteration),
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
) -> RawByVoice:
    """inversion: lead states the inverted subject; the CS voice plays the free counter-line constructed against it
    (counterpoint.inversion_counter, #0368) -- Bach's practice, never the countersubject."""
    raw_by_voice: RawByVoice = {}
    _add(raw_by_voice=raw_by_voice, voice=lead, line=_emit_line(
        degrees=_inverted_degrees(pair=pair),
        durations=pair.subject_durations,
        octaves=spec.octaves[lead],
        key=key, start=start, end=end,
    ))
    if cs_voice is not None:
        counter: CounterLine | None = inversion_counter(pair)
        assert counter is not None, "an inversion entry was planned for a pair that admits none (treatment_for)"
        _add(raw_by_voice=raw_by_voice, voice=cs_voice, line=_emit_line(
            degrees=list(counter.degrees),
            durations=list(counter.durations),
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
) -> RawByVoice:
    """stretto: the CS voice restates the subject at spec.delay."""
    assert spec.delay is not None, "stretto entry without delay"
    raw_by_voice: RawByVoice = {}
    lead_degrees, lead_durations = lead_line_with_continuation(
        pair=pair, delay=spec.delay, carry=spec.carry)
    lead_alteration = lead_line_alteration(pair=pair, delay=spec.delay)
    _add(raw_by_voice=raw_by_voice, voice=lead, line=_emit_line(
        degrees=lead_degrees,
        durations=lead_durations,
        octaves=spec.octaves[lead],
        key=key, start=start, end=end,
        alteration=in_mode_alteration(home_key=pair.home_key, local_key=key, alteration=lead_alteration),
    ))
    if cs_voice is not None:
        # The imitating voice plays the subject at the stretto delay
        # (octaves were assigned over the subject in the CS register).
        _add(raw_by_voice=raw_by_voice, voice=cs_voice, line=_emit_line(
            degrees=pair.subject_degrees,
            durations=pair.subject_durations,
            octaves=spec.octaves[cs_voice],
            key=key, start=start + spec.delay, end=end,
            alteration=in_mode_alteration(home_key=pair.home_key, local_key=key, alteration=pair.subject_alteration),
        ))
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
) -> dict[int, list[tuple[Fraction, Fraction, int, int]]]:
    """The per-voice raw (onset, dur, degree, midi) lines for an entry
    treatment (A001: early-return dispatch, not an if/elif chain). The planner
    emits only the TREATMENT_VOCABULARY -- statement / inversion / stretto /
    mirror_stretto (the duetto) / fragmentation; any other treatment is a
    planner error."""
    if spec.treatment == "statement":
        return _emit_statement(
            spec=spec, pair=pair, lead=lead, cs_voice=cs_voice,
            key=key, start=start, end=end,
        )
    if spec.treatment == "inversion":
        return _emit_inversion(
            spec=spec, pair=pair, lead=lead, cs_voice=cs_voice,
            key=key, start=start, end=end,
        )
    if spec.treatment == "stretto":
        return _emit_stretto(
            spec=spec, pair=pair, lead=lead, cs_voice=cs_voice,
            key=key, start=start, end=end,
        )
    if spec.treatment == "mirror_stretto":
        from entry.entry_renderer_mirror import _emit_mirror_stretto
        return _emit_mirror_stretto(
            spec=spec, pair=pair, lead=lead, cs_voice=cs_voice,
            key=key, start=start, end=end,
        )
    if spec.treatment == "fragmentation":
        from entry.entry_renderer_fragment import _emit_fragmentation
        return _emit_fragmentation(
            spec=spec, pair=pair, lead=lead, cs_voice=cs_voice,
            key=key, start=start, end=end,
        )
    assert False, (
        f"Treatment {spec.treatment!r} is not renderable in v1; "
        f"the entry planner only emits statement/inversion/stretto/"
        f"mirror_stretto/fragmentation"
    )
