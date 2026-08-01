"""The suspension-chain figuration family: durezze e ligature.

genre_taxonomy.md idiom ``suspension_chain`` (S5.2) -- the sustained,
dissonant-sweet idiom of the early-Baroque toccata di durezze e ligature. A
descending chain of prepared suspensions: one voice HOLDS a note across the
downbeat as a dissonance (the ligatura -- the durezza), then resolves DOWN a step
(the dolcezza) and holds that across the next downbeat as the following
suspension.

Real Bach suspension chains never go static: SOMETHING is always moving, and the
running (diminution) role SWAPS between the voices (Sinfonia 2 BWV788 b22 -- the
top holds while the bass runs 16ths, then they trade; see the
bach-suspension-chain-surface analysis). So here, per short segment (3-4 links,
Bach's length), the two voices CARRIER-SWAP between two suspension geometries:

  * **7-6** (odd... even segments): the UPPER voice suspends a SEVENTH over the
    bass and resolves to a sixth; the LOWER voice runs the complement below.
  * **2-3** (the swap): the LOWER voice (bass) suspends a SECOND under the upper
    and resolves down to a third; the UPPER voice runs the complement above.

Both are derived from ONE descending structural line ``pos[k]``: the 7-6 holds
``pos[k]`` over a bass at ``pos[k]-6th``; the 2-3 holds ``pos[k]-6th`` under an
upper at ``pos[k]-6th+3rd``. The running voice is a fast-pulse diminution anchored
on its structural note at the downbeat, the resolution beat and the last pulse (so
those verticals stay the dissonance / its resolution / an imperfect boundary), and
moving AWAY from the held voice on the weak pulses (the bass dips below; the upper
arches above -- no crossing, no parallel PERFECT, D013).

This is a LINEAR device: the two lines ARE the harmony, so -- like the pedal drone
(``tonic_pedal_midi``) -- the family drives its own diatonic descent from the span
key rather than voicing each grid slot's root (``harmonic_grid`` is unused for
pitch; ``from_key`` frames the scale). Determinism (A005): every pitch and onset is
a direct function of the key, register and bar index -- no RNG. Legal by
construction (R015): each suspension is held across the strong beat and resolves
DOWN a diatonic step to a contiguous successor -- genuinely checked now, as the
running voice is not a whole-bar pedal.
"""

from fractions import Fraction

from common.constants import FIGURATION_FIGURE_NOTE_VALUE
from common.domain import FigurationSpec, HarmonicGrid, Note, Scoring
from figuration._skeleton import PosMidi, key_pos_midi
from common import voice_layout
from figuration.figuration_span_frame import SpanRoles, span_roles
from tracer import NULL_TRACER, Tracer

# The bass sits a diatonic SIXTH (5 steps) below the 7-6 upper; the 2-3 upper sits
# a diatonic THIRD (2 steps) above the bass. These frame the two swap geometries.
_SIXTH_STEPS: int = 5
_THIRD_STEPS: int = 2
# One octave, in diatonic positions -- the reach of the octave placement search.
_OCTAVE_STEPS: int = 7
# The scale degree (diatonic offset above the tonic) each successive descending
# segment OPENS on: tonic, dominant, mediant -- all tonic-triad members, so every
# segment's fresh downbeat is consonant and stays tonally grounded. Cycling the
# head degree per reset stops the descent reproducing one segment verbatim.
_SEGMENT_TOP_DEGREES: tuple[int, ...] = (0, 4, 2)
# The suspension holds this fraction of the bar across the downbeat before
# resolving down by step; the resolution sustains the rest of the bar and ties
# across the next downbeat. Half a bar gives a long, singing durezza.
_HOLD_FRACTION: Fraction = Fraction(1, 2)
# The chain's register band: heads seat near _HEAD_TARGET_MIDI; the descent resets
# once a step would fall below _DESCENT_FLOOR_MIDI. Kept high so a span ends near
# the cadence's (template-fixed, high) register, within the actuator leap ceiling.
_HEAD_TARGET_MIDI: int = 67    # ~G4
_DESCENT_FLOOR_MIDI: int = 60  # ~C4
# Bach's chains run 3-4 links before the sequence turns; also the segment on which
# the carrier swaps. Reset the head (and swap geometry) after at most this many bars.
_MAX_SEGMENT_BARS: int = 4
# The running complement's per-pulse diatonic MAGNITUDE from its structural note
# (strong-beat + last-pulse anchors override to 0). Applied with the mode's
# direction (bass runs DOWN, upper runs UP). The two halves differ so it is not a
# repeated half-bar cell (a hard literal_repeat), and it never reaches the held
# voice (the held partner is a sixth/third away).
_RUN_MAGNITUDE: tuple[int, ...] = (0, 1, 2, 1, 0, 2, 1, 1)


def _top_pos(*, pos_midi: PosMidi, upper_high: int, degree_offset: int) -> int:
    """The diatonic position of a segment's opening note (scale degree
    ``degree_offset`` above the tonic): the octave placing it nearest the head
    register target while a step above it still clears the instrument ceiling."""
    best: int | None = None
    best_dist: int | None = None
    for octave in range(0, 9):
        pos: int = octave * _OCTAVE_STEPS + degree_offset
        if pos_midi(pos + 1) > upper_high:
            continue
        dist: int = abs(pos_midi(pos) - _HEAD_TARGET_MIDI)
        if best_dist is None or dist < best_dist:
            best_dist, best = dist, pos
    assert best is not None, (
        f"no octave places segment head degree-offset {degree_offset} under the "
        f"ceiling {upper_high}; widen the upper voice's range"
    )
    return best


def _chain_plan(
    *, tops: list[int], bars: int, pos_midi: PosMidi, bass_low: int,
) -> list[tuple[int, bool, int]]:
    """Per-bar (structural position, is_fresh_start, segment index). The line
    descends one diatonic step per bar from a segment head; it starts the NEXT
    segment (a FRESH start -- the chain breaks AND the carrier swaps, no suspension
    crosses it) after _MAX_SEGMENT_BARS bars, or once a further step would fall
    below _DESCENT_FLOOR_MIDI / sink the bass under *bass_low*. Bar 0 is fresh;
    *tops* is cycled so successive short chains fall through different bands."""
    plan: list[tuple[int, bool, int]] = []
    segment: int = 0
    seg_bars: int = 0
    pos: int = tops[0]
    for bar in range(bars):
        fresh: bool = bar == 0
        if bar > 0:
            underflow: bool = (
                pos_midi(pos - 1) < _DESCENT_FLOOR_MIDI
                or pos_midi((pos - 1) - _SIXTH_STEPS) < bass_low
            )
            if underflow or seg_bars + 1 >= _MAX_SEGMENT_BARS:
                segment += 1
                pos = tops[segment % len(tops)]
                seg_bars, fresh = 0, True
            else:
                pos -= 1
                seg_bars += 1
        plan.append((pos, fresh, segment))
    return plan


def _run_line(
    *, struct: int, direction: int, bar_start: Fraction, bar_end: Fraction,
    hold: Fraction, pos_midi: PosMidi, voice: int,
) -> list[Note]:
    """The running complement for one bar: a fast-pulse line that sounds the
    STRUCTURAL note on the downbeat, the resolution beat and the last pulse (so
    those verticals and every boundary stay correct/imperfect) and moves
    *direction* * _RUN_MAGNITUDE away from the held voice on the weak pulses. Keeps
    the texture running while its partner holds."""
    notes: list[Note] = []
    i: int = 0
    onset: Fraction = bar_start
    anchors: tuple[Fraction, Fraction] = (bar_start, bar_start + hold)
    while onset < bar_end:
        dur: Fraction = min(FIGURATION_FIGURE_NOTE_VALUE, bar_end - onset)
        is_last: bool = onset + FIGURATION_FIGURE_NOTE_VALUE >= bar_end
        mag: int = 0 if (onset in anchors or is_last) else _RUN_MAGNITUDE[
            i % len(_RUN_MAGNITUDE)]
        pos: int = struct + direction * mag
        notes.append(Note(pitch=pos_midi(pos), onset=onset, duration=dur,
                          voice=voice, degree=(pos % 7) + 1))
        onset += FIGURATION_FIGURE_NOTE_VALUE
        i += 1
    return notes


def _bar_roles(
    *, pos: int, segment: int, upper_voice: int, lower_voice: int,
) -> tuple[int, int, int, int, int]:
    """(suspension voice, suspension pos, running voice, running struct, run
    direction) for this bar's carrier-swap mode. Even segment = 7-6 (upper
    suspends a seventh over the bass, bass runs DOWN below); odd = 2-3 (bass
    suspends a second under the upper, upper runs UP above). Both off one line."""
    if segment % 2 == 0:
        return upper_voice, pos, lower_voice, pos - _SIXTH_STEPS, -1
    bass: int = pos - _SIXTH_STEPS
    return lower_voice, bass, upper_voice, bass + _THIRD_STEPS, +1


def _render_suspension_span(
    spec: FigurationSpec,
    scoring: Scoring,
    bar_length: Fraction,
    harmonic_grid: HarmonicGrid,
    tracer: Tracer = NULL_TRACER,
) -> list[Note]:
    """The suspension-chain family: a descending chain of prepared suspensions
    that CARRIER-SWAPS the held/running roles between the voices each short
    segment; no figure-trading input, so lead_role must be soprano."""
    assert spec.lead_role == "soprano", (
        f"the suspension-chain family has no trading figure; lead_role must be "
        f"'soprano', got {spec.lead_role!r}. Fix the model."
    )
    roles: SpanRoles = span_roles(
        spec=spec, layout=voice_layout.from_scoring(scoring=scoring))
    upper_voice: int = roles.fig_voice
    lower_voice: int = roles.walk_voice
    pos_midi: PosMidi = key_pos_midi(key=spec.from_key)
    plan: list[tuple[int, bool, int]] = _chain_plan(
        tops=[_top_pos(pos_midi=pos_midi,
                       upper_high=scoring.assignments[upper_voice].sounding_high,
                       degree_offset=d)
              for d in _SEGMENT_TOP_DEGREES],
        bars=spec.bars, pos_midi=pos_midi,
        bass_low=scoring.assignments[lower_voice].sounding_low,
    )
    span_start: Fraction = (spec.start_bar - 1) * bar_length
    span_end: Fraction = span_start + spec.bars * bar_length
    hold: Fraction = bar_length * _HOLD_FRACTION

    notes: list[Note] = []
    for bar, (pos, fresh, segment) in enumerate(plan):
        bar_start: Fraction = span_start + bar * bar_length
        s_voice, s_pos, r_voice, r_struct, direction = _bar_roles(
            pos=pos, segment=segment, upper_voice=upper_voice, lower_voice=lower_voice,
        )
        notes.extend(_run_line(
            struct=r_struct, direction=direction, bar_start=bar_start,
            bar_end=min(bar_start + bar_length, span_end), hold=hold,
            pos_midi=pos_midi, voice=r_voice,
        ))
        # The held (suspension) voice: a fresh-start bar attacks ON the downbeat
        # (a consonance); a chained bar attacks at the resolution beat, where the
        # incoming suspension resolves down by step. It ties across the next
        # downbeat (as that bar's suspension) unless the next bar is a fresh
        # reset/swap or this is the last bar (then it ends at the boundary).
        onset: Fraction = bar_start if fresh else bar_start + hold
        ties_over: bool = bar + 1 < len(plan) and not plan[bar + 1][1]
        end: Fraction = bar_start + bar_length + hold if ties_over else min(
            bar_start + bar_length, span_end)
        notes.append(Note(
            pitch=pos_midi(s_pos), onset=onset, duration=end - onset,
            voice=s_voice, degree=(s_pos % 7) + 1,
        ))

    tracer.trace_decision(
        f"L2f Figuration bars {spec.start_bar}-{spec.start_bar + spec.bars - 1} "
        f"in {spec.from_key}: carrier-swapping 7-6/2-3 suspension chain "
        f"(v{upper_voice}/v{lower_voice})"
    )
    notes.sort(key=lambda n: (n.onset, n.voice))
    return notes
