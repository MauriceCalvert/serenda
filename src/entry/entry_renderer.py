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

from common.domain import (
    EntrySpec,
    GeneratedSubjectPair,
    HarmonicGrid,
    Note,
    Scoring,
)
from common.treatment_table import (
    fragment_follower_delay,
    fragment_head_size,
)
from episode.episode_renderer import (
    interior_outer_from_line,
    layer_interior_voice,
)
from episode.render_grids import best_octave_shift_into_compass
from planner.harmonic_planner import spell_lines
from subject_generator.harmony import (
    MAJOR_SCALE_ST,
    MINOR_SCALE_ST,
    diatonic_pos_to_midi,
    parse_key,
)

_logger: logging.Logger = logging.getLogger(__name__)

# Treatment parameters come from data/treatments/treatments.yaml
# (v1_4 M7, OD-6) — they were duplicated here as literals (L017).
FRAGMENT_NOTES: int = fragment_head_size()
FRAGMENT_FOLLOWER_DELAY: Fraction = fragment_follower_delay()
FRAGMENT_SEQUENCE_SHIFT: int = -1             # diatonic steps per repetition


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

    anacrusis (v1.2 Phase R item 6): the entrance breath — the FIRST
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


def render_entry(
    spec: EntrySpec,
    pair: GeneratedSubjectPair,
    bar_length: Fraction,
    harmonic_grid: HarmonicGrid | None = None,
    anacrusis: Fraction = Fraction(0),
    scoring: Scoring | None = None,
    interior_voices: list[int] | None = None,
) -> list[Note]:
    """Render a development/peroration EntrySpec into Notes.

    anacrusis applies to SUBJECT-bearing lines only (the entrance
    gesture); the counter-subject keeps flowing.

    `interior_voices` (with `scoring`) names voices that have already entered
    but do not state the subject in THIS entry (a three-voice stretto states
    the subject in two voices, #0081). Each is filled by `layer_interior_voice`
    as a free line against the two frozen subject statements, so the consort
    sounds all its voices through a development entry instead of leaving one
    silent. None/empty (exposition statements, two-voice genres) is
    byte-identical."""
    start: Fraction = (spec.bar - 1) * bar_length
    end: Fraction = start + spec.entry_bars * bar_length
    key: str = spec.local_key
    lead: int = spec.lead_voice
    other_voices: list[int] = [v for v in spec.octaves if v != lead]
    assert len(other_voices) <= 1, "v1 renders at most one counter voice"
    cs_voice: int | None = other_voices[0] if other_voices else None

    raw_by_voice: dict[int, list[tuple[Fraction, Fraction, int, int]]] = {}

    def _add(voice: int, line: list[tuple[Fraction, Fraction, int, int]]) -> None:
        raw_by_voice.setdefault(voice, []).extend(line)

    if spec.treatment == "statement":
        _add(lead, _emit_line(
            degrees=pair.subject_degrees,
            durations=pair.subject_durations,
            octaves=spec.octaves[lead],
            key=key, start=start, end=end,
            anacrusis=anacrusis,
        ))
        if cs_voice is not None:
            _add(cs_voice, _emit_line(
                degrees=pair.cs1_degrees,
                durations=pair.cs1_durations,
                octaves=spec.octaves[cs_voice],
                key=key, start=start, end=end,
            ))

    elif spec.treatment == "inversion":
        _add(lead, _emit_line(
            degrees=_inverted_degrees(pair=pair),
            durations=pair.subject_durations,
            octaves=spec.octaves[lead],
            key=key, start=start, end=end,
            anacrusis=anacrusis,
        ))
        if cs_voice is not None:
            _add(cs_voice, _emit_line(
                degrees=pair.cs1_degrees,
                durations=pair.cs1_durations,
                octaves=spec.octaves[cs_voice],
                key=key, start=start, end=end,
            ))

    elif spec.treatment == "stretto":
        assert spec.delay is not None, "stretto entry without delay"
        _add(lead, _emit_line(
            degrees=pair.subject_degrees,
            durations=pair.subject_durations,
            octaves=spec.octaves[lead],
            key=key, start=start, end=end,
            anacrusis=anacrusis,
        ))
        if cs_voice is not None:
            # The imitating voice plays the subject at the stretto delay
            # (octaves were assigned over the subject in the CS register).
            _add(cs_voice, _emit_line(
                degrees=pair.subject_degrees,
                durations=pair.subject_durations,
                octaves=spec.octaves[cs_voice],
                key=key, start=start + spec.delay, end=end,
                anacrusis=anacrusis,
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
            # Finding #0010: both lines are truncated to the repetition
            # window, not the entry window — a CS head longer than
            # head_span - delay otherwise bleeds into the next
            # repetition and breaks per-voice monophony.
            rep_end: Fraction = min(rep_start + head_span, end)
            _add(lead, _emit_line(
                degrees=head_deg,
                durations=head_dur,
                octaves=head_oct,
                key=key, start=rep_start, end=rep_end,
                pos_shift=FRAGMENT_SEQUENCE_SHIFT * rep,
            ))
            if cs_voice is not None:
                _add(cs_voice, _emit_line(
                    degrees=cs_head_deg,
                    durations=cs_head_dur,
                    octaves=spec.octaves[cs_voice][:FRAGMENT_NOTES],
                    key=key,
                    start=rep_start + FRAGMENT_FOLLOWER_DELAY, end=rep_end,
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

    # Chromatic spelling across ALL voices together (item 4): with a
    # grid the voices agree on one mode per slot; without one (the
    # pre-grid realisation gate) natural pitches stand.
    # Seat each stated line inside its voice's instrument compass (#0079): a
    # transposed development/peroration entry whose planned octaves drive the
    # subject off a narrow consort instrument is shifted by whole octaves into
    # compass — the contour and the degrees are preserved (L025), the placement
    # moves (D010 prevent, A006). Applied to raw_by_voice so BOTH the emitted
    # outer lines AND the interior voice layered against them see the corrected
    # register. Gated on `scoring` (the realisation gate calls render_entry
    # without it, and the keyboard's wide single-body compass yields a zero
    # shift), so both stay byte-identical.
    if scoring is not None:
        compass_of: dict[int, tuple[int, int]] = scoring.voice_compass()
        for voice in list(raw_by_voice):
            items = raw_by_voice[voice]
            shift: int = 12 * best_octave_shift_into_compass(
                pitches=[m for _o, _d, _g, m in items],
                compass=compass_of[voice],
            )
            if shift:
                raw_by_voice[voice] = [
                    (o, d, g, m + shift) for o, d, g, m in items
                ]

    notes: list[Note] = []
    ordered: list[tuple[int, list[tuple[Fraction, Fraction, int, int]]]] = (
        sorted(raw_by_voice.items())
    )
    for _voice, items in ordered:
        items.sort(key=lambda t: t[0])
    if harmonic_grid is not None:
        spelled_lines: list[list[int]] = spell_lines(
            lines=[
                ([m for _o, _d, _g, m in items],
                 [o for o, _d, _g, _m in items])
                for _voice, items in ordered
            ],
            grid=harmonic_grid,
        )
    else:
        spelled_lines = [
            [m for _o, _d, _g, m in items] for _voice, items in ordered
        ]
    for (voice, items), pitches in zip(ordered, spelled_lines):
        for (onset, dur, deg, _nat), pitch in zip(items, pitches):
            notes.append(Note(
                pitch=pitch, onset=onset, duration=dur,
                voice=voice, degree=deg,
            ))

    # Interior voice(s) for a three-voice development entry (#0081): the
    # subject is stated in two voices (frozen, prior); fill the already-entered
    # non-stating voice(s) as a free line against them so the consort sounds
    # all three voices through the entry. Needs the harmonic grid and the
    # rendered subject lines; the exposition (statement) entries and two-voice
    # genres pass none and are byte-identical.
    if interior_voices and scoring is not None and harmonic_grid is not None:
        _rp, e_mode = parse_key(key=key)
        stated_voices: list[int] = sorted(raw_by_voice)
        outers = [
            interior_outer_from_line(
                voice=v,
                raw_line=[(o, nat, deg, dur) for o, dur, deg, nat in raw_by_voice[v]],
                key=key,
            )
            for v in stated_voices
        ]
        top_voice: int = min(scoring.assignments)
        for iv in interior_voices:
            if iv in raw_by_voice:
                continue
            inst = scoring.assignments[iv]
            notes.extend(layer_interior_voice(
                outers=outers, interior_voice=iv,
                interior_compass=(inst.sounding_low, inst.sounding_high),
                key=key, metre=pair.metre, mode=e_mode,
                harmonic_grid=harmonic_grid, top_voice=top_voice,
                phrase_start=0.0, phrase_end=1.0,
            ))

    # Tie suspensions (#0037, A007): the CS may carry a re-articulated
    # suspension repeat; merge it into the sustained note here -- the same
    # shared tie the statement realiser (the CS gate) and the episode
    # renderer use -- so the rendered entry shows the suspension the gate
    # approved, not an R015 re-articulation. Off the suspension path no
    # equal-pitch strong-beat repeat exists, so this is byte-identical.
    from subject_generator.harmony import tie_suspensions
    notes = tie_suspensions(notes=notes, metre=pair.metre)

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
