"""The walking_bass figuration family: a stepwise walking bass under a held chord.

genre_taxonomy.md idiom `walking_bass` (S5.2), promoted from an accompaniment
subsystem to a selectable LEAD idiom (Phase 2 / finding 0135): a steady stepwise
bass line is the featured element, walking through the harmony under a sustained
upper chord tone. Determinism (A005): every pitch is a direct function of the grid
and the fixed pace -- no RNG.

Consonance is guaranteed by construction, not repair (D013): the walking bass
lands the chord ROOT on every downbeat and the held upper voice is the chord THIRD
(an imperfect tenth above the root), so every bar-start vertical is a consonant
imperfect interval -- never a parallel perfect (the upper is stationary within the
bar, so no within-bar parallel can arise). The bass walks by DIATONIC step between
downbeats, so its mid-bar tones are stepwise passing motion under the held third.
"""

from fractions import Fraction

from common.domain import (
    FigurationSpec,
    HarmonicGrid,
    HarmonicSlot,
    Note,
    Scoring,
)
from figuration.figuration_chromatic import _spell_chord_tone
from common import voice_layout
from figuration.figuration_span_frame import SpanRoles, _bar_base_positions, span_roles
from figuration._skeleton import PosMidi, key_pos_midi
from theory.grid_harmony import slot_at
from tracer import NULL_TRACER, Tracer

# The held upper voice sits a chord THIRD above the bass root (diatonic offset 2):
# a consonant imperfect tenth on every downbeat, so no bar-seam parallel perfect.
_UPPER_HELD_OFFSET: int = 2
# The walking bass steps in quarter notes (one per beat): the classic walking pace.
_WALK_BEAT: Fraction = Fraction(1, 4)


def _walk_positions(root_pos: int, next_root_pos: int, beats: int) -> list[int]:
    """A stepwise diatonic walk of `beats` notes: the chord ROOT on beat 1, then a
    straight-line diatonic descent/ascent toward the NEXT bar's root, so the line
    connects roots by step and arrives on the next downbeat. One note per beat."""
    if beats <= 1:
        return [root_pos]
    span: int = next_root_pos - root_pos
    return [root_pos + round(i * span / beats) for i in range(beats)]


def _render_walk_span(
    spec: FigurationSpec,
    scoring: Scoring,
    bar_length: Fraction,
    harmonic_grid: HarmonicGrid,
    tracer: Tracer = NULL_TRACER,
) -> list[Note]:
    """The walking_bass family: a stepwise quarter-note walk (lower voice) under a
    held chord third (upper voice). Held-upper, so no figure-trading: lead_role
    must be soprano (voice 0 above voice 1)."""
    assert spec.lead_role == "soprano", (
        f"the walking_bass family has a held upper, not a trading figure; "
        f"lead_role must be 'soprano', got {spec.lead_role!r}. Fix the model."
    )
    roles: SpanRoles = span_roles(
        spec=spec, layout=voice_layout.from_scoring(scoring=scoring))
    upper_voice: int = roles.fig_voice     # the held chord tone (high)
    lower_voice: int = roles.walk_voice    # the walking bass (low)
    frame_key: str = spec.from_key
    pos_midi: PosMidi = key_pos_midi(key=frame_key)
    beats: int = max(1, int(bar_length / _WALK_BEAT))
    last_bar: int = spec.start_bar + spec.bars - 1

    notes: list[Note] = []
    for bar in range(spec.start_bar, spec.start_bar + spec.bars):
        bar_start: Fraction = (bar - 1) * bar_length
        bar_end: Fraction = bar * bar_length
        slot, _upper_fig_pos, lower_base_pos = _bar_base_positions(
            bar=bar, roles=roles, scoring=scoring, bar_length=bar_length,
            harmonic_grid=harmonic_grid, frame_key=frame_key,
            max_offset=_UPPER_HELD_OFFSET,
        )
        # The next bar's root (for the walk target); the last bar walks toward its
        # own root (a settled close, no leap into a bar that does not exist).
        next_bar: int = min(bar + 1, last_bar)
        next_slot: HarmonicSlot = slot_at(
            grid=harmonic_grid, onset=(next_bar - 1) * bar_length)
        _n, _u, next_lower_pos = _bar_base_positions(
            bar=next_bar, roles=roles, scoring=scoring, bar_length=bar_length,
            harmonic_grid=harmonic_grid, frame_key=frame_key,
            max_offset=_UPPER_HELD_OFFSET,
        )

        # Held upper: the chord third above the bass root, struck at the downbeat
        # and sustained for the whole bar.
        upper_pos: int = lower_base_pos + _UPPER_HELD_OFFSET
        upper_midi: int = _spell_chord_tone(natural_midi=pos_midi(upper_pos), slot=slot)
        notes.append(Note(
            pitch=upper_midi, onset=bar_start, duration=bar_end - bar_start,
            voice=upper_voice, degree=(upper_pos % 7) + 1,
        ))

        # Walking bass: root on beat 1, stepwise toward the next root.
        walk: list[int] = _walk_positions(lower_base_pos, next_lower_pos, beats)
        for i, pos in enumerate(walk):
            onset: Fraction = bar_start + i * _WALK_BEAT
            dur: Fraction = min(_WALK_BEAT, bar_end - onset)
            bar_slot: HarmonicSlot = slot if i == 0 else next_slot
            midi: int = _spell_chord_tone(natural_midi=pos_midi(pos), slot=bar_slot)
            notes.append(Note(
                pitch=midi, onset=onset, duration=dur, voice=lower_voice,
                degree=(pos % 7) + 1,
            ))

    tracer.trace_decision(
        f"L2f Figuration bars {spec.start_bar}-{last_bar} in {frame_key}: "
        f"walking bass (v{lower_voice}) under held chord third (v{upper_voice})"
    )
    notes.sort(key=lambda n: (n.onset, n.voice))
    return notes
