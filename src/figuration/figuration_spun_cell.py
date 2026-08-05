"""The spun-gesture cell: one mined head gesture spun -- shape AND coupled rhythm --
through a single chord.

The prelude-arch's HEAD and SPIN realise the invariant cell as the drawn gesture
TILED to fill each bar from the bar's chord anchor: each statement opens on the anchor
chord tone and walks the cell's signed intervals, snapping every strong onset -- and
every note reached or left by a skip -- to the nearest chord tone, so the held support
stays consonant and only a true passing tone (step in AND out) sounds off the chord.
Across bars the harmony travels (descending fifths) and the SAME cell transposes: one
invariant cell over travelling harmony (wtc_prelude_analysis form_dossier S3).

This module is the FIGURE voice's per-bar note-making and the LEAF of the spun family:
nothing here imports another spun module, so the rest of the family can build on it.
Its three neighbours are the other halves of one texture --
``figuration_spun_rosalia`` marches the same cell as a diatonic sequence (the develop
path this module's rotation is the state counterpart of), while
``figuration_spun_vertical``, ``figuration_spun_support`` and ``figuration_spun_peer``
own the SECOND voice sounding against these notes.

The per-statement position walk mirrors melody_fill._head_positions but is kept LOCAL:
importing melody_fill would drag in the gait_renderer facade, and gait_renderer_bass
imports figuration_renderer -- which imports THIS family -- so the top-level reuse would
close an import cycle.

Determinism (A005): every pitch is a function of the drawn cell and the grid; no RNG.
"""

from fractions import Fraction

from common.constants import PIECE_VERTICAL_MIN_DURATION
from common.domain import GestureCell
from figuration._skeleton import PosMidi
from theory.metre import is_strong_beat_onset

# The pre-spelling tuple shape shared with the figuration family: (onset, duration,
# natural-midi, degree).
RawNote = tuple[Fraction, Fraction, int, int]

# The chord tones the SECOND voice draws from, as diatonic offsets above its root base
# (root, third, fifth). Owned here -- the leaf of the spun family -- because the figure's
# own strong-beat snap means exactly the same set, and a constant shared by two sites is
# named once, never re-spelled per module (L002).
_SUPPORT_OFFSETS: tuple[int, ...] = (0, 2, 4)

# The chord-tone offsets a statement rotates through within a bar: root, third, fifth --
# a rising broken chord (so consecutive statements differ), searched an octave either side
# so the rotation can dip below the seated root when the register above is full. The cell's
# snap can round a note ~a third past its raw reach; this cushion keeps a rotated anchor's
# whole cell born in compass.
_ROTATION_OFFSETS: tuple[int, ...] = _SUPPORT_OFFSETS
_ROTATION_OCTAVES: tuple[int, ...] = (-1, 0, 1)
_SNAP_CUSHION: int = 2
# Where the bar's rotation OPENS, as a diatonic offset from the seated root, by which voice the
# figure is. The ROOT belongs to the lower voice and to it alone: two voices both opening on the
# root sound a bare octave, and `_consonance_rank` rightly ranks that under a third/sixth, so an
# upper figure sitting on the root pushes the bass OFF it (measured 2026-08-05: 3.6% of
# soprano-led bars put the root in the bass). An upper figure therefore opens on the THIRD, which
# makes the root the uniquely best bass note -- an imperfect consonance against the figure, where
# every rival is a perfect one.
_BASS_FIGURE_OPENING: int = 0    # the root
_UPPER_FIGURE_OPENING: int = 2   # the third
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
) -> list[int]:
    """One statement's diatonic positions: open on the anchor chord tone, then follow the
    cell's signed intervals LITERALLY. The cell is a VALIDATED subject (subject generator),
    so its real contour sounds -- the figure is NOT re-snapped to chord tones (operator
    2026-07-13, option 2): snapping every note flattened the subject into a chord-tone
    arpeggio and, spun fast, collided adjacent notes into a stutter. The rotation anchor
    still transposes each statement, so the subject spins as a sequence."""
    positions: list[int] = [anchor_pos]
    for k in range(1, len(onsets)):
        step: int = intervals[k - 1] if k - 1 < len(intervals) else 0
        positions.append(positions[-1] + step)
    return positions


def rotation_anchors(
    *, base_pos: int, up_reach: int, down_reach: int, inst_low: int, inst_high: int,
    pos_midi: PosMidi, figure_is_bass: bool,
) -> list[int]:
    """The chord-tone anchors the cell rotates through within a bar so consecutive
    statements open on DIFFERENT chord tones (a spinning broken chord, the 846 texture)
    rather than restating one pitch -- whose frequent recurrence the checker reads as a
    literal loop. Every candidate keeps its WHOLE cell (reach + snap cushion) in compass,
    so the range guard is only a net; the nearest handful to the seated root are taken,
    ascending, preferring the root/third/fifth above but dipping below when the register
    above is full (so there are always at least two distinct anchors while any two fit).

    The list is returned in ROTATION order, because `spin_bar_figure` starts every bar at index 0
    -- so index 0 is the bar's first sounding figure position and, where the figure is the lower
    voice, the bar's BASS. A bass figure opens on the ROOT; an upper figure opens on the THIRD and
    leaves the root to the voice below it (`_BASS_FIGURE_OPENING` / `_UPPER_FIGURE_OPENING`).

    **This ordering was wrong until 2026-08-05 and it inverted every chord in the engine**
    (campaign section 5.14, operator ruling: fix the bass position first). The function chose the three
    candidates NEAREST the seated root and then returned `sorted(...)` -- discarding that order
    for an ascending one, so index 0 was the LOWEST anchor, typically the chord's fifth BELOW the
    root. Measured over 233 composed bars: the figure opened on the root 33% and on the fifth
    48%, and the lowest sounding voice stated the planned chord root on **1.7% of bars**, while
    `spin_bar_figure`'s docstring had asserted "root, third, fifth, rolling over" throughout.

    The ascending sweep is KEPT -- it is what makes the rotation a rising broken chord -- and the
    list is merely ROTATED to its opening, so the cyclic order, and therefore every
    anchor-to-anchor register move, is unchanged; only the bar's starting point moves."""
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
    if not nearest:
        return [base_pos]
    rising: list[int] = sorted(nearest[:_MAX_ROTATION_ANCHORS])
    wanted: int = base_pos + (
        _BASS_FIGURE_OPENING if figure_is_bass else _UPPER_FIGURE_OPENING)
    # Rotate the rising sweep to its opening chord tone -- the exact one where the compass admits
    # it, the nearest kept anchor to it where the compass does not.
    opening: int = min(range(len(rising)), key=lambda i: (abs(rising[i] - wanted), rising[i]))
    return rising[opening:] + rising[:opening]


def _snap_to_chord_tone(*, pos: int, base_pos: int) -> int:
    """The nearest diatonic position to *pos* that is a CHORD TONE (root/third/fifth, any octave)
    of the bar's chord seated at *base_pos* -- the diminution rule (a strong ACCENTED beat carries a
    chord tone; elaboration_rhetoric.md #1). At most a third away, so the cell's shape is essentially
    kept. Deterministic (A005): the search order (0, +1, -1, ...) breaks ties toward the note above."""
    for delta in (0, 1, -1, 2, -2, 3, -3):
        if (pos + delta - base_pos) % 7 in _SUPPORT_OFFSETS:      # {0, 2, 4} = root / third / fifth
            return pos + delta
    return pos


def spin_bar_figure(
    *, cell: GestureCell, anchors: list[int], base_pos: int, bar_start: Fraction,
    bar_end: Fraction, metre: tuple[int, int], pos_midi: PosMidi, snap_strong: bool = False,
) -> list[RawNote]:
    """Tile the drawn cell across [bar_start, bar_end): each statement opens on the NEXT
    rotation anchor, rolling over, the last statement truncated at the bar line. The bar's FIRST
    statement therefore opens on whatever `rotation_anchors` put at index 0 -- the root when this
    figure is the bass, the third when it is the upper voice and the bass owns the root. The
    invariant cell spins up this bar's chord and resets each bar as the harmony travels -- one
    cell over travelling harmony, perpetual motion without a stutter.
    The snap keys off *base_pos* (the chord root) so every statement stays on this chord.

    ``snap_strong`` (device_schedule elaboration only): a figure note that lands on a STRONG beat AND
    is at least an eighth long (a relief-bar note, not a running 16th) is snapped to the nearest chord
    tone -- the diminution rule (elaboration_rhetoric.md #1) that keeps the held support consonant, so
    the support never falls back to a dissonant chord tone (an unprepared strong-beat clash, R015;
    'fallback is a sin'). It touches ONLY the accented long notes -- the running 16ths keep the
    subject's literal contour (operator 2026-07-13: snapping the FAST notes flattened the subject),
    since a 16th is shorter than a beat and R015 exempts it anyway."""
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
            onsets=[o for o, _d in stmt])
        for (onset, dur), p in zip(stmt, positions):
            q: int = (
                _snap_to_chord_tone(pos=p, base_pos=base_pos)
                if snap_strong and dur >= PIECE_VERTICAL_MIN_DURATION
                and is_strong_beat_onset(onset=onset, metre=metre)
                else p
            )
            notes.append((onset, dur, pos_midi(q), (q % 7) + 1))
        t = t + cell_span
        s += 1
    return notes
