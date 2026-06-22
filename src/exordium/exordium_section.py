"""Exordium section renderer — the imitative model's exposition.

Renders the resolved exordium recipe into Notes, R016-bounded to the
exposition window. Lifted out of the driver (it was driver-local only by
history) so the imitative composition_model strategy can import it without
a driver import cycle. The exposition is imitative-specific: the subject /
answer / counter-subject are stated through the recipe here, then the
development entries and episodes are rendered downstream.
"""

from fractions import Fraction

from common.domain import (
    ExordiumEvent,
    GeneratedSubjectPair,
    HarmonicGrid,
    Note,
    ResolvedBrief,
)
from exordium.exordium_recipe import load_recipe, resolve_recipe
from exordium.exordium_writer import (
    _Event,
    _find_safe_octave,
    _pick_voice_octave,
)
from planner.harmonic_planner import spell_lines
from subject_generator.harmony import tie_suspensions
from subject_generator.subject_writer import (
    VOICE_VELOCITIES,
    degrees_to_midi_with_octave,
)


def render_exordium(
    pair: GeneratedSubjectPair,
    brief: ResolvedBrief,
    exposition_end: Fraction,
    harmonic_grid: HarmonicGrid,
) -> list[Note]:
    """Render the exordium recipe into Notes, R016-bounded to the
    exposition window [0, exposition_end).

    Octave choice reuses the exordium machinery's deterministic
    pickers (collision/crossing-aware); degrees are preserved from the
    resolved recipe events so the .note carries them. Chromatic
    spelling runs over ALL voices together at the end (spell_lines,
    v1_3_plan item 4): the exposition's voices agree on one mode per
    slot — the bar-4 false relation of the v1.2 Am pieces (#0014)
    cannot recur.
    """
    recipe = load_recipe(name=brief.exordium)
    resolved: list[ExordiumEvent] = resolve_recipe(
        recipe=recipe, pair=pair, brief=brief,
    )
    key: str = pair.home_key
    raw_by_voice: dict[int, list[tuple[Fraction, Fraction, int, int]]] = {}
    voice_octaves: dict[int, int] = {}
    voice_events: dict[int, list[_Event]] = {}

    for rev in resolved:
        if rev.material == "silent":
            continue
        if rev.voice not in voice_octaves:
            if not voice_octaves:
                octave: int = _pick_voice_octave(
                    degrees=rev.degrees,
                    pitch_levels=rev.pitch_levels,
                    home_key=key,
                    opening_degree=rev.degrees[0],
                    default_octave=brief.opening_octave,
                )
            else:
                first_voice: int = min(voice_octaves)
                octave = voice_octaves[first_voice] - (rev.voice - first_voice)
        else:
            octave = voice_octaves[rev.voice]

        other_events: list[_Event] = []
        for v, evs in voice_events.items():
            if v != rev.voice:
                other_events.extend(evs)
        rev_end: Fraction = rev.onset + sum(rev.durations, Fraction(0))
        overlapping: list[_Event] = [
            e for e in other_events
            if e.onset < rev_end and rev.onset < e.onset + e.duration
        ]
        if overlapping:
            octave = _find_safe_octave(
                degrees=rev.degrees,
                pitch_levels=rev.pitch_levels,
                durations=rev.durations,
                other_events=overlapping,
                home_key=key,
                default_octave=octave,
                start=rev.onset,
            )
        voice_octaves[rev.voice] = octave

        pitches: list[int] = degrees_to_midi_with_octave(
            degrees=rev.degrees,
            pitch_levels=rev.pitch_levels,
            home_key=key,
            opening_degree=rev.degrees[0],
            opening_octave=octave,
        )
        # Anacrusis (v1.2 Phase R item 6): subject/answer entrances
        # take the breath — first note delayed and shortened; later
        # onsets unchanged so the recipe's event chaining holds.
        breath: Fraction = Fraction(0)
        if (
            rev.material in ("subject", "answer", "subject_inverted")
            and rev.durations
            and brief.anacrusis > 0
        ):
            breath = (
                brief.anacrusis if rev.durations[0] > brief.anacrusis
                else rev.durations[0] / 2
            )

        onset: Fraction = rev.onset
        for i, (degree, dur, pitch) in enumerate(
            zip(rev.degrees, rev.durations, pitches)
        ):
            note_onset: Fraction = onset + breath if i == 0 else onset
            note_dur: Fraction = dur - breath if i == 0 else dur
            if note_onset >= exposition_end:
                break  # R016: drop
            actual: Fraction = min(note_dur, exposition_end - note_onset)
            raw_by_voice.setdefault(rev.voice, []).append(
                (note_onset, actual, degree, pitch)
            )
            # Octave bookkeeping uses natural pitches; the +/-1 of a
            # later raise cannot change a collision-avoidance octave.
            voice_events.setdefault(rev.voice, []).append(_Event(
                onset=note_onset, duration=actual, pitch=pitch,
                channel=rev.voice, velocity=VOICE_VELOCITIES[rev.voice],
            ))
            onset += dur

    notes: list[Note] = []
    ordered: list[tuple[int, list[tuple[Fraction, Fraction, int, int]]]] = (
        sorted(raw_by_voice.items())
    )
    for _voice, items in ordered:
        items.sort(key=lambda t: t[0])
    spelled_lines: list[list[int]] = spell_lines(
        lines=[
            ([m for _o, _d, _g, m in items], [o for o, _d, _g, _m in items])
            for _voice, items in ordered
        ],
        grid=harmonic_grid,
    )
    for (voice, items), pitches_v in zip(ordered, spelled_lines):
        for (note_onset, actual, degree, _nat), pitch in zip(items, pitches_v):
            notes.append(Note(
                pitch=pitch, onset=note_onset, duration=actual,
                voice=voice, degree=degree,
            ))

    # Tie suspensions (#0037, A007): the exposition's counter-subject may
    # carry a re-articulated suspension repeat; merge it through the same
    # shared tie the statement realiser (the CS gate) and the entry/
    # episode renderers use, so the exposition shows the suspension the
    # gate approved rather than an R015 re-articulation. Byte-identical
    # off the suspension path (no equal-pitch strong-beat repeat to merge).
    notes = tie_suspensions(notes=notes, metre=brief.metre)
    return notes
