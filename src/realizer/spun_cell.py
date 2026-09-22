"""The spun-gesture cell: one mined head gesture spun -- shape AND coupled rhythm --
through a single chord.

The prelude-arch's HEAD and SPIN realise the invariant cell as the drawn gesture
TILED to fill each bar from the bar's chord anchor: each statement opens on the anchor
chord tone and walks the cell's signed intervals LITERALLY. Across bars the harmony
travels (descending fifths) and the SAME cell transposes: one invariant cell over
travelling harmony (WTC 846 prelude family, authored; source dossier retired in the canonical.db rebuild, #0269).

**The passing-tone rule is NOT enforced here, and this module is the one place in the
engine where it is not.** Until 2026-07-13 the walk snapped every strong onset AND every
note reached or left by a skip, leaving only a true passing tone (step in AND out) off the
chord -- `surface.melody_fill._head_positions` still does exactly that. The operator removed
it from the figure that day (option 2, quoted in `_cell_positions`): snapping a fast spun
cell flattened the subject into a chord-tone arpeggio and collided adjacent notes into a
stutter. What survives is ONE clause of it -- `spin_bar_figure` snaps a note that is on a
STRONG beat and at least a sixteenth long (``PIECE_VERTICAL_MIN_DURATION``, lowered from the
eighth on 2026-08-19), on the device_schedule elaboration path alone.

That clause is structurally inert on the running figure, which is why the module docstring
said otherwise for 71 days and #0404 took three sessions to localise. A statement opening is
an anchor, an anchor is already a chord tone, and in a metre with one accent per bar (3/4,
3/8) the bar's only strong beat IS the opening -- so there is nothing for it to pull.
Measured (`tools/probe_skip_chordtone.py`, #0404): of Bach's prelude notes leapt INTO and
OUT OF, 15662/16585 (0.944) are chord tones of the harmony they sound under, against
15799/23312 (0.678) for step-in/step-out; of ours, 1/15 in `toccata_prelude` C/2 and 32/45
in C/1. Restoring the rule is REFUSED by the ruling above; the cost of not having it is
recorded in #0404, not worked around here.

This module is the FIGURE voice's per-bar note-making and the LEAF of the spun family:
nothing here imports another spun module, so the rest of the family can build on it.
Its three neighbours are the other halves of one texture --
``spun_rosalia`` marches the same cell as a diatonic sequence (the develop
path this module's rotation is the state counterpart of), while
``spun_vertical``, ``spun_support`` and ``spun_peer``
own the SECOND voice sounding against these notes.

The per-statement position walk was COPIED from surface.melody_fill._head_positions and is
kept LOCAL, so this module stays the spun family's leaf and does not depend on the gait
surface (melody_fill imports the gait_renderer facade). The import cycle that first forced
the copy ran through figuration_renderer, which T10 excised. The two have since DIVERGED --
see the paragraph above -- so do not read one as a description of the other.

Determinism (A005): every pitch is a function of the drawn cell and the grid; no RNG.
"""

from fractions import Fraction

from common.constants import (
    FIGURE_OPENING_BASS,
    FIGURE_OPENING_UPPER,
    PIECE_VERTICAL_MIN_DURATION,
)
from common.domain import GestureCell, HarmonicSlot
from register.seat_window import anchor_cell_fits
from register.skeleton import PosMidi
from theory.metre import is_strong_beat_onset

# The pre-spelling tuple shape shared with the other emitters (emission.emit.RawVoices):
# (onset, duration, natural-midi, degree).
RawNote = tuple[Fraction, Fraction, int, int]

# The chord tones the SECOND voice draws from, as diatonic offsets above its root base
# (root, third, fifth).
#
# NEITHER of the FIGURE's two ladders reads it any more: the strong-beat snap took the bar
# chord's own degrees at unit 1 and the rotation's candidate sweep took them at unit 3
# (``chord_snap_offsets``; planner_authority.md S11.7d, S11.10). The planner plans four-note
# chords, a triadic snap deleted every seventh they planned, and a triadic ROTATION could not
# open on one at all. The SUPPORT keeps the triad deliberately -- it is the held drone, and
# leaving the seventh to the single moving voice is what keeps it a seventh rather than a
# doubled dissonance.
_SUPPORT_OFFSETS: tuple[int, ...] = (0, 2, 4)
# Degrees in a diatonic octave -- the modulus every position/offset wraps on.
_DIATONIC_DEGREES: int = 7
# Pitch classes in a chromatic octave -- the modulus an ALTERED pc wraps on. Distinct from
# the above on purpose: a degree and a pitch class are different units, and L028 is the law
# that says so.
_CHROMATIC_PCS: int = 12

# The octaves the rotation's candidate sweep searches: an octave either side of the seat, so the
# rotation can dip below the seated root when the register above is full. WHICH offsets it sweeps
# is the bar chord's own (``chord_snap_offsets``), not a constant -- a rising broken chord of
# whatever the planner planned. A candidate keeps its whole cell, snap cushion included, born in
# compass: `register.seat_window.anchor_cell_fits`, the test the planner's opening choice reads
# too (the cushion that stood here as `_SNAP_CUSHION` was the seat window's own, twice).
_ROTATION_OCTAVES: tuple[int, ...] = (-1, 0, 1)
# Where the bar's rotation OPENS when the plan names no opening is `FIGURE_OPENING_BASS` (the root)
# for a bass figure and `FIGURE_OPENING_UPPER` (the third) for an upper one -- measured 2026-08-05
# and promoted to `common.constants_figuration` with its reason: the ROOT belongs to the lower voice
# alone, because an upper figure on it pushes the bass OFF the root (3.6% of soprano-led bars).
# Where the plan DOES name an opening (`planner.figure_anchor_line`, #0415) the rotation opens there.
# The most anchors a bar rotates through: enough to break the literal loop, few enough
# that a short cell does not complete three identical cycles within one bar.
_MAX_ROTATION_ANCHORS: int = 3


def figure_opening_offset(*, figure_is_bass: bool, opens_on_root: bool = False) -> int:
    """The diatonic offset from the seated root the figure OPENS on WHERE THE PLAN NAMES NONE -- the
    root for the bass, the third for an upper figure (the ONE source both ladders read on that
    path). The rotation (`rotation_anchors`) and the develop rosalia (`spun_rosalia`, via `spun_bar`)
    must open on the SAME tone, or the upper figure opens on the root on every develop bar -- a bare
    octave against the bass and the root-doubling `FIGURE_OPENING_UPPER` exists to forbid, and on a
    diminished chord the cell then marches straight into the b5 (the 'turkish' bar 6,
    planner_authority.md S12.6). A spun span whose plan carries `anchor_offsets` does not read this:
    its opening is the planner's (`planner.figure_anchor_line`, #0415), and both ladders read THAT.

    ``opens_on_root`` overrides an UPPER figure onto the root anyway -- for a locked parallel-6th
    span alone (#0329). There the second voice is a diatonic 6th BELOW the lead, so an upper figure
    on the root spells a FIRST-INVERSION 6th (root on top, third a 6th below), Bach's sequence
    idiom, and states the root a two-voice {3rd,5th} pair otherwise leaves unsounded -- the ONE
    texture where the bare-octave the third-opening guards against cannot arise (a 6th below the
    root is the third, never a doubled root)."""
    return FIGURE_OPENING_BASS if (figure_is_bass or opens_on_root) else FIGURE_OPENING_UPPER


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
    pos_midi: PosMidi, figure_is_bass: bool, slot: HarmonicSlot, opens_on_root: bool = False,
    opening: "int | None" = None,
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
    leaves the root to the voice below it (`FIGURE_OPENING_BASS` / `FIGURE_OPENING_UPPER`).

    **Unless the PLAN names the opening** (*opening*, a diatonic position; `planner.figure_anchor_line`,
    #0415, operator ruling 2026-09-22 "re-voice the figure's anchor"). The bar then opens exactly
    there, and the anchors it rotates through are that opening plus the two chord tones nearest the
    seated root on OTHER rungs (`_planned_rotation`) -- which is this function's own kept set
    whenever the opening is the one it would have chosen, and otherwise the same three chord tones
    with the opening's rung voiced where the plan put it (a fifth ABOVE the root instead of below).

    **This ordering was wrong until 2026-08-05 and it inverted every chord in the engine**
    (campaign section 5.14, operator ruling: fix the bass position first). The function chose the three
    candidates NEAREST the seated root and then returned `sorted(...)` -- discarding that order
    for an ascending one, so index 0 was the LOWEST anchor, typically the chord's fifth BELOW the
    root. Measured over 233 composed bars: the figure opened on the root 33% and on the fifth
    48%, and the lowest sounding voice stated the planned chord root on **1.7% of bars**, while
    `spin_bar_figure`'s docstring had asserted "root, third, fifth, rolling over" throughout.

    The ascending sweep is KEPT -- it is what makes the rotation a rising broken chord -- and the
    list is merely ROTATED to its opening, so the cyclic order, and therefore every
    anchor-to-anchor register move, is unchanged; only the bar's starting point moves.

    **The rungs are the BAR CHORD's own degrees** (``chord_snap_offsets``; unit 3 of
    planner_authority.md S11.7c, S11.10), not the fixed triad this swept until 2026-08-13. The
    planner plans four-note chords and a triad-swept rotation could not OPEN on a seventh -- and on
    the drawn cell that is the only way a seventh can arrive, because both strong beats fall on
    statement openings, an opening is an anchor, and an anchor is already a chord tone, so unit 1's
    strong-beat snap has nothing to pull. Ten of the nineteen `chord_not_stated` faults at unit 2
    were seventh-drops in soprano-led bars, one cause (S11.9a).

    What this reaches is the seventh a diatonic second BELOW the seated root: the seventh ABOVE is
    at distance 6 and `_MAX_ROTATION_ANCHORS` keeps distances 0/1/2, so it can never be kept. On a
    TRIAD the derivation returns exactly {0, 2, 4} and the ladder is byte-identical; only a
    four-note chord gains a rung. The opening is unaffected by construction -- it targets a VALUE
    (`base_pos + FIGURE_OPENING_UPPER`, or the plan's), not an index, so a new candidate cannot
    displace it."""
    rungs: frozenset[int] = chord_snap_offsets(
        slot=slot, base_pos=base_pos, pos_midi=pos_midi)
    cands: list[int] = []
    for oc in _ROTATION_OCTAVES:
        for o in sorted(rungs):
            pos: int = base_pos + o + _DIATONIC_DEGREES * oc
            if anchor_cell_fits(pos=pos, up=up_reach, down=down_reach, inst_low=inst_low,
                                inst_high=inst_high, pos_midi=pos_midi):
                cands.append(pos)
    nearest: list[int] = sorted(set(cands), key=lambda p: (abs(p - base_pos), p))
    if opening is not None:
        return _planned_rotation(opening=opening, nearest=nearest)
    if not nearest:
        return [base_pos]
    rising: list[int] = sorted(nearest[:_MAX_ROTATION_ANCHORS])
    wanted: int = base_pos + figure_opening_offset(
        figure_is_bass=figure_is_bass, opens_on_root=opens_on_root)
    # Rotate the rising sweep to its opening chord tone -- the exact one where the compass admits
    # it, the nearest kept anchor to it where the compass does not.
    first: int = min(range(len(rising)), key=lambda i: (abs(rising[i] - wanted), rising[i]))
    return rising[first:] + rising[:first]


def _planned_rotation(*, opening: int, nearest: list[int]) -> list[int]:
    """The rotation of a bar whose opening the PLAN names: *opening* plus the two chord tones
    nearest the seated root (*nearest* is every in-compass candidate, nearest first) that sit on a
    DIFFERENT rung -- so the three anchors are three different chord tones, as they are on the
    legacy path -- rising, rotated to open on *opening*. It throws rather than re-choose: the
    planner and this rotation read the same chord and the same compass test
    (`register.seat_window.anchor_cell_fits`), so a planned opening the rotation cannot sound is a
    disagreement between the two, fixed in the planner (L025: the octave and the anchor are the
    caller's), never re-decided here."""
    assert opening in nearest, (
        f"the plan opens this bar's figure on diatonic position {opening}, which is not a chord "
        f"tone the rotation can sound in compass (its candidates: {nearest}). "
        f"planner.figure_anchor_line must name only an opening whose cell anchor_cell_fits admits "
        f"on the bar's own chord -- fix the plan, never re-choose the opening here.")
    others: list[int] = [
        p for p in nearest if (p - opening) % _DIATONIC_DEGREES][:_MAX_ROTATION_ANCHORS - 1]
    rising: list[int] = sorted([opening] + others)
    return rising[rising.index(opening):] + rising[:rising.index(opening)]


def _sounding_pc(*, natural_midi: int, slot: HarmonicSlot) -> int:
    """The pitch class *natural_midi* SOUNDS as in *slot*, after the slot's declared
    alterations. It mirrors ``grid_harmony_spelling.spell_line``'s own test -- a pitch-class
    lookup against ``raised_natural_pcs``, deliberately NOT a degree lookup in ``local_key``
    -- so this reads a note exactly as the speller will, even where the span's frame key and
    the slot's local key differ. There is ONE alteration channel, not two (#0360).

    The speller's melodic exceptions (a raise suppressed on a stepwise descent, the
    cross-voice false-relation suppression) are NOT reproduced here and must not be: those
    decide how one NOTE is spelled in its line, while this decides which DEGREES the chord
    offers -- the planner's declared harmony, which is also what `chord_not_stated` measures
    the piece against."""
    pc: int = natural_midi % 12
    if pc in slot.raised_natural_pcs:
        return (pc + 1) % _CHROMATIC_PCS
    return pc


def chord_snap_offsets(
    *, slot: HarmonicSlot, base_pos: int, pos_midi: PosMidi,
) -> frozenset[int]:
    """Which diatonic offsets above *base_pos* are CHORD TONES of *slot* -- the rungs the
    strong-beat snap may land on, derived from the chord instead of assumed to be a triad.

    **Why this exists** (planner_authority.md S11.7a, corrected 2026-08-07). The planner plans
    four-note chords and this renderer could state three: the snap read `_SUPPORT_OFFSETS`,
    so a strong beat landing on the chord's SEVENTH was pushed off it to the root. Measured on
    prelude/C/1000, the drawn cell (2, 2, 1) opened on the third and walked to offsets
    [2, 4, 6, 7] in EVERY bar -- offset 6 is the seventh, it lands on beat 3, and the snap
    deleted it every time. Twelve of the body's `chord_not_stated` faults, one cause.

    Two diatonic degrees can never share a pitch class in a natural scale, so for a TRIAD this
    returns exactly {0, 2, 4} and the snap is byte-identical -- including for an altered triad,
    whose alteration is declared on the natural pc and therefore maps back to the degree it
    alters. Only a four-note chord gains a rung.

    It THROWS on a chord tone no degree can reach. That is the failure this campaign has now
    met four times in other guises -- a rung silently absent, the tone quietly dropped, and the
    checker reporting it bars away from the cause. A pitch class outside the frame's naturals
    with no alteration declared for it is a disagreement between the planner and the slot, and
    it is fixed in the planner that built the slot, never inferred around here."""
    reached: dict[int, int] = {
        d: _sounding_pc(natural_midi=pos_midi(base_pos + d), slot=slot)
        for d in range(_DIATONIC_DEGREES)
    }
    unreachable: frozenset[int] = slot.chord_pcs - frozenset(reached.values())
    assert not unreachable, (
        f"slot at {slot.start} ({slot.numeral} in {slot.local_key!r}) plans pitch class(es) "
        f"{sorted(unreachable)} that no diatonic degree of the span's frame reaches, even "
        f"after its declared alterations (raised {sorted(slot.raised_natural_pcs)}). The chord "
        f"and the alteration channel disagree: a chord tone off the frame's naturals must be "
        f"declared as a RAISE of the natural it alters -- there is no lowering channel (#0360). "
        f"Fix the planner that built this slot -- the degrees reachable "
        f"here are {sorted(set(reached.values()))}."
    )
    return frozenset(d for d, pc in reached.items() if pc in slot.chord_pcs)


def _snap_to_chord_tone(*, pos: int, base_pos: int, offsets: frozenset[int]) -> int:
    """The nearest diatonic position to *pos* whose offset from the bar's chord seated at
    *base_pos* is one of *offsets* -- the diminution rule (a strong ACCENTED beat carries a
    chord tone; elaboration_rhetoric.md #1). *offsets* comes from ``chord_snap_offsets``, so
    on a seventh chord the seventh IS a landing place and the rule is satisfied rather than
    loosened. At most a third away, so the cell's shape is essentially kept. Deterministic
    (A005): the search order (0, +1, -1, ...) breaks ties toward the note above."""
    for delta in (0, 1, -1, 2, -2, 3, -3):
        if (pos + delta - base_pos) % _DIATONIC_DEGREES in offsets:
            return pos + delta
    return pos


def spin_bar_figure(
    *, cell: GestureCell, anchors: list[int], base_pos: int, bar_start: Fraction,
    bar_end: Fraction, metre: tuple[int, int], pos_midi: PosMidi,
    snap_offsets: frozenset[int] | None = None,
    window: "tuple[Fraction, Fraction] | None" = None,
) -> list[RawNote]:
    """Tile the drawn cell across [bar_start, bar_end): each statement opens on the NEXT
    rotation anchor, rolling over, the last statement truncated at the bar line. The bar's FIRST
    statement therefore opens on whatever `rotation_anchors` put at index 0 -- the root when this
    figure is the bass, the third when it is the upper voice and the bass owns the root. The
    invariant cell spins up this bar's chord and resets each bar as the harmony travels -- one
    cell over travelling harmony, perpetual motion without a stutter.
    The snap keys off *base_pos* (the chord root) so every statement stays on this chord.

    ``snap_offsets`` (device_schedule elaboration only): the bar chord's own diatonic offsets, from
    ``chord_snap_offsets``. A figure note that lands on a STRONG beat AND is at least
    ``PIECE_VERTICAL_MIN_DURATION`` long (a sixteenth since 2026-08-19; this said "an eighth" after
    the floor moved) is snapped to the nearest of them -- the diminution rule
    (elaboration_rhetoric.md #1) that keeps the held support consonant, so the support never falls
    back to a dissonant chord tone (an unprepared strong-beat clash, R015; 'fallback is a sin'). It
    touches ONLY the accented notes -- the notes off the beat keep the subject's literal contour
    (operator 2026-07-13: snapping the FAST notes flattened the subject).

    It carries the OFFSETS rather than a `snap_strong` flag so the snap cannot run without the chord
    it snaps to: the caller that wants the rule must supply the harmony that defines it, and there is
    no state in which this function must guess a chord (S3.1, a gate that cannot check must refuse).
    ``None`` is the non-elaborate path -- no snap at all, byte-unchanged.

    ``window`` is ONE CHORD WINDOW of the bar (prelude_break_plan.md S5.3 B3), None for the whole
    bar. The cell still tiles from the BARLINE, so its rhythm is the bar's; only the statements that
    START inside the window are made here, the first of them opening on ``anchors[0]`` (this
    window's chord), each truncated at the window's end. A statement that began in an earlier
    window is not this function's: its tail is its literal continuation re-fitted onto the new
    chord strand by strand (`spun_refit`, the B3 refit) -- the re-seat of that tail's first note
    that stood here left a whole strand a step off the chord. The whole bar is the one-window case
    and tiles exactly as before."""
    cell_span: Fraction = sum(cell.durations, Fraction(0))
    assert cell_span > 0, f"spun cell has non-positive total duration {cell_span}"
    win_start, win_end = window if window is not None else (bar_start, bar_end)
    notes: list[RawNote] = []
    t: Fraction = bar_start
    s: int = 0
    while t < win_end:
        stmt: list[tuple[Fraction, Fraction]] = _statement_notes(
            start=t, durations=cell.durations, limit=bar_end)
        inside: list[tuple[Fraction, Fraction]] = (
            [(o, d) for o, d in stmt if o < win_end] if t >= win_start else [])
        t = t + cell_span
        if not inside:
            continue
        positions: list[int] = _cell_positions(
            intervals=cell.intervals, anchor_pos=anchors[s % len(anchors)],
            onsets=[o for o, _d in inside])
        for (onset, dur), p in zip(inside, positions):
            q: int = (
                _snap_to_chord_tone(pos=p, base_pos=base_pos, offsets=snap_offsets)
                if snap_offsets is not None and dur >= PIECE_VERTICAL_MIN_DURATION
                and is_strong_beat_onset(onset=onset, metre=metre)
                else p
            )
            notes.append((onset, dur, pos_midi(q), (q % 7) + 1))
        s += 1
    return notes
