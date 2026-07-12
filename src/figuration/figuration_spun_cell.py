"""The spun-gesture cell: one mined head gesture spun -- shape AND coupled rhythm --
through a single chord, plus its consonant support voice.

The prelude-arch's HEAD and SPIN realise the invariant cell as the drawn gesture
TILED to fill each bar from the bar's chord anchor: each statement opens on the anchor
chord tone and walks the cell's signed intervals, snapping every strong onset -- and
every note reached or left by a skip -- to the nearest chord tone, so the held support
stays consonant and only a true passing tone (step in AND out) sounds off the chord.
Across bars the harmony travels (descending fifths) and the SAME cell transposes: one
invariant cell over travelling harmony (wtc_prelude_analysis form_dossier S3).

The support voice is a chord tone per strong beat, held between, IMPERFECT (a third or
sixth) against the figure note sounding with it and on its own side of the figure (below
when the figure leads high, above when it leads low). Because every simultaneous-attack
vertical is imperfect and the support is otherwise held (oblique motion), no bar boundary
or span seam can complete a parallel perfect (D013) -- the all-imperfect invariant the
arpeggio family also closes every bar on.

The per-statement position walk mirrors melody_fill._head_positions but is kept LOCAL:
importing melody_fill would drag in the gait_renderer facade, and gait_renderer_bass
imports figuration_renderer -- which imports THIS family -- so the top-level reuse would
close an import cycle. The leaf helper _nearest_chord_tone (no such dependency) is reused.

Determinism (A005): every pitch is a function of the drawn cell and the grid; no RNG.
"""

from fractions import Fraction

from common.constants import (
    PIECE_CONSONANT_SEMITONE_CLASSES,
    PIECE_PERFECT_SEMITONE_CLASSES,
)
from common.domain import GestureCell
from figuration._skeleton import PosMidi
from figuration.gait_renderer_melody_walk import _nearest_chord_tone
from theory.metre import is_strong_beat_onset

# The pre-spelling tuple shape shared with the figuration family: (onset, duration,
# natural-midi, degree).
RawNote = tuple[Fraction, Fraction, int, int]

# The imperfect CONSONANCES (a third or sixth, any octave): the consonant intervals that
# are not perfect. The support forms one of these against the figure -- a true third/sixth,
# never merely "not a fifth" (which would admit the dissonant tritone/second/seventh and
# leave a strong-beat clash the grid speller then mis-raises).
_IMPERFECT_CONSONANCES: frozenset[int] = (
    PIECE_CONSONANT_SEMITONE_CLASSES - PIECE_PERFECT_SEMITONE_CLASSES
)

# The support voice's chord-tone offsets above its root base (root, third, fifth),
# searched an octave either side so it can sit on the figure's side within compass.
_SUPPORT_OFFSETS: tuple[int, ...] = (0, 2, 4)
_SUPPORT_OCTAVES: tuple[int, ...] = (-2, -1, 0, 1, 2)

# The chord-tone offsets a statement rotates through within a bar: root, third, fifth --
# a rising broken chord (so consecutive statements differ), searched an octave either side
# so the rotation can dip below the seated root when the register above is full. The cell's
# snap can round a note ~a third past its raw reach; this cushion keeps a rotated anchor's
# whole cell born in compass.
_ROTATION_OFFSETS: tuple[int, ...] = (0, 2, 4)
_ROTATION_OCTAVES: tuple[int, ...] = (-1, 0, 1)
_SNAP_CUSHION: int = 2
# The most anchors a bar rotates through: enough to break the literal loop, few enough
# that a short cell does not complete three identical cycles within one bar.
_MAX_ROTATION_ANCHORS: int = 3


def _statement_notes(
    *, start: Fraction, durations: tuple[Fraction, ...], limit: Fraction,
) -> list[tuple[Fraction, Fraction]]:
    """One cell statement's (onset, duration) pairs laid from *start*, the final note
    truncated at *limit* (the bar line) so the tiled figure fills the bar exactly."""
    out: list[tuple[Fraction, Fraction]] = []
    t: Fraction = start
    for d in durations:
        if t >= limit:
            break
        out.append((t, min(t + d, limit) - t))
        t = t + d
    return out


def _cell_positions(
    *, intervals: tuple[int, ...], anchor_pos: int, onsets: list[Fraction],
    metre: tuple[int, int], base_pos: int, pos_midi: PosMidi,
) -> list[int]:
    """One statement's diatonic positions: open on the anchor chord tone, then follow
    the cell's signed intervals; a strong onset, or a note reached/left by a skip, SNAPS
    to the nearest chord tone (a true passing tone -- step in AND out -- stays literal).
    Mirrors melody_fill._head_positions (kept local -- see the module docstring)."""
    positions: list[int] = [anchor_pos]
    for k in range(1, len(onsets)):
        in_step: int = intervals[k - 1] if k - 1 < len(intervals) else 0
        out_step: int = intervals[k] if k < len(intervals) else 0
        nxt: int = positions[-1] + in_step
        passing: bool = abs(in_step) == 1 and abs(out_step) == 1
        if is_strong_beat_onset(onset=onsets[k], metre=metre) or not passing:
            nxt = _nearest_chord_tone(base_pos=base_pos, target_pos=nxt, pos_midi=pos_midi)
        positions.append(nxt)
    return positions


def rotation_anchors(
    *, base_pos: int, up_reach: int, down_reach: int, inst_low: int, inst_high: int,
    pos_midi: PosMidi,
) -> list[int]:
    """The chord-tone anchors the cell rotates through within a bar so consecutive
    statements open on DIFFERENT chord tones (a spinning broken chord, the 846 texture)
    rather than restating one pitch -- whose frequent recurrence the checker reads as a
    literal loop. Every candidate keeps its WHOLE cell (reach + snap cushion) in compass,
    so the range guard is only a net; the nearest handful to the seated root are taken,
    ascending, preferring the root/third/fifth above but dipping below when the register
    above is full (so there are always at least two distinct anchors while any two fit)."""
    cands: list[int] = []
    for oc in _ROTATION_OCTAVES:
        for o in _ROTATION_OFFSETS:
            pos: int = base_pos + o + 7 * oc
            if pos_midi(pos - down_reach - _SNAP_CUSHION) < inst_low:
                continue
            if pos_midi(pos + up_reach + _SNAP_CUSHION) > inst_high:
                continue
            cands.append(pos)
    nearest: list[int] = sorted(set(cands), key=lambda p: (abs(p - base_pos), p))
    return sorted(nearest[:_MAX_ROTATION_ANCHORS]) or [base_pos]


def spin_bar_figure(
    *, cell: GestureCell, anchors: list[int], base_pos: int, bar_start: Fraction,
    bar_end: Fraction, metre: tuple[int, int], pos_midi: PosMidi,
) -> list[RawNote]:
    """Tile the drawn cell across [bar_start, bar_end): each statement opens on the NEXT
    rotation anchor (root, third, fifth, rolling over), the last statement truncated at
    the bar line. The invariant cell spins up this bar's chord and resets each bar as the
    harmony travels -- one cell over travelling harmony, perpetual motion without a stutter.
    The snap keys off *base_pos* (the chord root) so every statement stays on this chord."""
    cell_span: Fraction = sum(cell.durations, Fraction(0))
    assert cell_span > 0, f"spun cell has non-positive total duration {cell_span}"
    notes: list[RawNote] = []
    t: Fraction = bar_start
    s: int = 0
    while t < bar_end:
        stmt: list[tuple[Fraction, Fraction]] = _statement_notes(
            start=t, durations=cell.durations, limit=bar_end)
        positions: list[int] = _cell_positions(
            intervals=cell.intervals, anchor_pos=anchors[s % len(anchors)],
            onsets=[o for o, _d in stmt], metre=metre, base_pos=base_pos,
            pos_midi=pos_midi)
        for (onset, dur), p in zip(stmt, positions):
            notes.append((onset, dur, pos_midi(p), (p % 7) + 1))
        t = t + cell_span
        s += 1
    return notes


def _fig_sounding(*, fig_notes: list[RawNote], onset: Fraction) -> int:
    """The figure MIDI sounding at *onset* -- the last figure note attacking no later
    (the bar opens on its first note, so a strong beat always has one)."""
    cur: int = fig_notes[0][2]
    for o, _d, m, _g in fig_notes:
        if o > onset:
            break
        cur = m
    return cur


def _consonance_rank(interval: int) -> int:
    """0 for an imperfect consonance (a third/sixth), 1 for a perfect one (octave/fifth),
    2 for a dissonance (tritone/second/seventh) -- the support's preference order."""
    ic: int = abs(interval) % 12
    if ic in _IMPERFECT_CONSONANCES:
        return 0
    return 1 if ic in PIECE_PERFECT_SEMITONE_CLASSES else 2


def _support_pos(
    *, fig_midi: int, clear_midi: int, base_pos: int, fig_is_upper: bool,
    prev_pos: int | None, inst_low: int, inst_high: int, pos_midi: PosMidi,
) -> int:
    """A chord tone entirely on the SUPPORT's side of the figure -- below the figure's
    whole-bar RANGE when the figure leads high, above it when the figure leads low
    (*clear_midi* is that bar extreme) -- so the two lines never CROSS (L004) however far
    the figure's rotation sweeps. Among those it prefers a true IMPERFECT CONSONANCE (a
    third/sixth, any octave -- never a tritone/second/seventh) against *fig_midi*, the note
    sounding at this strong beat, so the vertical is consonant and no bar boundary or seam
    completes a parallel perfect (D013); a perfect consonance (octave/fifth) is a fallback
    only, a dissonance a last resort. Then the root, and the nearest to the previous support
    note (voice-led). Register spacing does NOT gate here -- a low bass-migrated figure under
    a high slow voice is a wide, idiomatic spacing (the operator removed the spacing ceiling),
    and pulling the support down to hug the figure would break voice 0's register continuity
    into the GATHER."""
    cands: list[tuple[int, int]] = []   # (pos, consonance rank)
    for o in _SUPPORT_OFFSETS:
        for oc in _SUPPORT_OCTAVES:
            pos: int = base_pos + o + 7 * oc
            m: int = pos_midi(pos)
            if m < inst_low or m > inst_high:
                continue
            if (m >= clear_midi) if fig_is_upper else (m <= clear_midi):
                continue
            cands.append((pos, _consonance_rank(fig_midi - m)))
    assert cands, (
        f"no support chord tone fits {'below' if fig_is_upper else 'above'} the figure "
        f"range (clear {clear_midi}) in [{inst_low}, {inst_high}] on base {base_pos} -- "
        f"the drawn cell's rotation leaves the support no room; narrow the rotation or "
        f"widen the seat in figuration_spun_gesture"
    )
    target: int = prev_pos if prev_pos is not None else base_pos
    return min(cands, key=lambda ps: (
        ps[1],                                     # an imperfect consonance first
        0 if (ps[0] - base_pos) % 7 == 0 else 1,   # then the root
        abs(ps[0] - target),                       # then voice-led (stepwise)
    ))[0]


def spin_bar_support(
    *, fig_notes: list[RawNote], sup_base_pos: int, fig_is_upper: bool,
    strong_onsets: list[Fraction], bar_end: Fraction, inst_low: int, inst_high: int,
    prev_pos: int | None, pos_midi: PosMidi,
) -> tuple[list[RawNote], int]:
    """One bar's support voice: a chord tone per strong beat, held to the next strong
    beat (or the bar line), imperfect against the figure sounding with it. Returns the
    notes and the last support position (threaded to the next bar for voice-leading)."""
    notes: list[RawNote] = []
    prev: int | None = prev_pos
    # The figure's whole-bar extreme the support must clear so the lines never cross
    # (L004): its LOWEST note when the figure leads high, its HIGHEST when it leads low.
    fig_pitches: list[int] = [m for _o, _d, m, _g in fig_notes]
    clear_midi: int = min(fig_pitches) if fig_is_upper else max(fig_pitches)
    for j, onset in enumerate(strong_onsets):
        end: Fraction = strong_onsets[j + 1] if j + 1 < len(strong_onsets) else bar_end
        pos: int = _support_pos(
            fig_midi=_fig_sounding(fig_notes=fig_notes, onset=onset),
            clear_midi=clear_midi, base_pos=sup_base_pos, fig_is_upper=fig_is_upper,
            prev_pos=prev, inst_low=inst_low, inst_high=inst_high, pos_midi=pos_midi)
        notes.append((onset, end - onset, pos_midi(pos), (pos % 7) + 1))
        prev = pos
    assert prev is not None, "a spun-gesture bar has no strong beat to support"
    return notes, prev
