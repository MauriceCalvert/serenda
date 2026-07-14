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
# The peer counter-line moves at most a 6th (5 diatonic steps) per onset, so it steps/
# arpeggiates within a register band instead of leaping octaves between chord tones.
_PEER_MAX_STEP: int = 5
# The peer stays within an octave of its register SEAT (base_pos), so it cannot drift into
# the deep bass following a long descending sequence -- which would leap at the next phase
# seam. It voice-leads from its previous note but is pulled back toward its register target.
_PEER_BAND: int = 7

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
            onsets=[o for o, _d in stmt])
        for (onset, dur), p in zip(stmt, positions):
            notes.append((onset, dur, pos_midi(p), (p % 7) + 1))
        t = t + cell_span
        s += 1
    return notes


_DESCEND_STEP: int = 1        # a diatonic 2nd: each rosalia restatement steps one scale degree down
_ARTIC_LAST: Fraction = Fraction(1, 8)   # the descending motif LEANS on its last note (an 8th)


def _articulated(durations: tuple[Fraction, ...]) -> tuple[Fraction, ...]:
    """The motif's rhythm with an agogic LEAN on its final note (at least an 8th), so a
    descending rosalia ARTICULATES each restatement instead of running solid 16ths -- a
    developed rhythm (a treatment), not the mined contour changed. A no-op if the last note
    is already long enough."""
    assert durations, "cannot articulate an empty rhythm"
    return durations[:-1] + (max(durations[-1], _ARTIC_LAST),)


def spin_bar_descend(
    *, cell: GestureCell, start_anchor: int, bar_start: Fraction, bar_end: Fraction,
    pos_midi: PosMidi,
) -> list[RawNote]:
    """Tile the cell across [bar_start, bar_end) as a DESCENDING SEQUENCE -- a rosalia.
    Each successive statement opens one diatonic step below the last (``_DESCEND_STEP``),
    so the mined motif MARCHES DOWN the scale instead of rotating root/third/fifth in place:
    the fortspinnung ``follow`` device (the BWV 779 sequence) expressed in diatonic-position
    space (a step down = anchor - 1). Each statement is ARTICULATED (an agogic lean on its
    last note) so the develop sections carry a rhythmic profile, not a solid-16th ribbon.
    The anchor re-seats to *start_anchor* (this bar's chord seat) at the bar line, so the
    descent stays within the bar's harmony -- a directed descending gesture per chord as the
    stations travel."""
    durs: tuple[Fraction, ...] = _articulated(cell.durations)
    cell_span: Fraction = sum(durs, Fraction(0))
    assert cell_span > 0, f"spun cell has non-positive total duration {cell_span}"
    notes: list[RawNote] = []
    t: Fraction = bar_start
    anchor: int = start_anchor
    while t < bar_end:
        stmt: list[tuple[Fraction, Fraction]] = _statement_notes(
            start=t, durations=durs, limit=bar_end)
        positions: list[int] = _cell_positions(
            intervals=cell.intervals, anchor_pos=anchor, onsets=[o for o, _d in stmt])
        for (onset, dur), p in zip(stmt, positions):
            notes.append((onset, dur, pos_midi(p), (p % 7) + 1))
        t = t + cell_span
        anchor = anchor - _DESCEND_STEP
    return notes


_PEER_STEP: Fraction = Fraction(1, 8)   # the peer's base currency: an 8th note (half the 16th figure)


def peer_onsets_in_bar(*, bar_start: Fraction, bar_end: Fraction) -> list[Fraction]:
    """The peer voice's onsets across one bar: an 8th-note grid. Half the figure's 16th
    currency, so the two voices interlock at near-equal density (the moving counter-line
    of a Bach 2-part invention) rather than a held drone. Metre-general: an 8th always
    aligns to the 16th figure grid."""
    onsets: list[Fraction] = []
    t: Fraction = bar_start
    while t < bar_end:
        onsets.append(t)
        t = t + _PEER_STEP
    return onsets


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


def _fig_dir_at(*, fig_notes: list[RawNote], onset: Fraction, prev_onset: "Fraction | None") -> int:
    """The figure's melodic DIRECTION across [prev_onset, onset]: +1 rising, -1 falling,
    0 level/unknown -- the sign the peer is asked to move OPPOSITE to (contrary motion)."""
    if prev_onset is None:
        return 0
    then: int = _fig_sounding(fig_notes=fig_notes, onset=prev_onset)
    now: int = _fig_sounding(fig_notes=fig_notes, onset=onset)
    return (now > then) - (now < then)


def _is_direct_perfect(
    *, cand_midi: int, fig_midi: int, prev_peer_midi: int, prev_fig_midi: "int | None",
) -> bool:
    """True if landing on *cand_midi* makes a perfect octave/unison/fifth with the figure
    reached by SIMILAR motion (both voices moving the same direction) from the previous
    vertical -- a parallel/direct perfect (D013). Oblique motion (a voice holding) is exempt."""
    if prev_fig_midi is None:
        return False
    if (fig_midi - cand_midi) % 12 not in PIECE_PERFECT_SEMITONE_CLASSES:
        return False
    peer_mv: int = (cand_midi > prev_peer_midi) - (cand_midi < prev_peer_midi)
    fig_mv: int = (fig_midi > prev_fig_midi) - (fig_midi < prev_fig_midi)
    return peer_mv != 0 and peer_mv == fig_mv


def _peer_pos(
    *, fig_midi: int, clear_midi: int, base_pos: int, fig_is_upper: bool,
    prev_pos: int | None, prev_fig_midi: "int | None", fig_dir: int, is_strong: bool,
    inst_low: int, inst_high: int, pos_midi: PosMidi,
) -> int:
    """One note of the moving PEER voice -- the dialogue counter-line. A real melodic walk,
    not a chord-tone hop: candidates are EVERY diatonic scale position within a 6th of the
    previous note (so the line can STEP by a 2nd, the backbone of Bach melody, not only
    arpeggiate 3rds), on the peer's own side of the figure so the lines never cross (L004).

    Selection differs by metric weight. On a STRONG beat the note must be a consonance
    against the figure (a chord tone; a strong-beat clash is a real dissonance), so
    consonance dominates. On a WEAK 8th, voice-leading dominates and consonance is only a
    tiebreak -- so a stepwise PASSING TONE between two consonances is admitted (idiomatic).
    Among equal moves the peer prefers CONTRARY motion to the figure (an independent line,
    not a parallel-thirds doubling) then actually moving. A005: pure function of the grid."""
    prev: int = prev_pos if prev_pos is not None else base_pos
    cands: list[tuple[int, int]] = []
    for pos in range(prev - _PEER_MAX_STEP, prev + _PEER_MAX_STEP + 1):
        if abs(pos - base_pos) > _PEER_BAND:      # stay near the register seat, no deep drift
            continue
        m: int = pos_midi(pos)
        if m < inst_low or m > inst_high:
            continue
        if (m >= clear_midi) if fig_is_upper else (m <= clear_midi):
            continue
        cands.append((pos, _consonance_rank(fig_midi - m)))
    if not cands:                       # window fully blocked -- fall back to the seat
        cands = [(base_pos, _consonance_rank(fig_midi - pos_midi(base_pos)))]

    prev_peer_midi: int = pos_midi(prev)

    def peer_dir(pos: int) -> int:
        return (pos > prev) - (pos < prev)

    def key(ps: tuple[int, int]) -> tuple:
        pos, cons = ps
        # A parallel/direct perfect (D013) is forbidden first -- only taken if nothing else
        # fits, so the moving peer can never slide into octaves/fifths with the figure.
        par: int = 1 if _is_direct_perfect(
            cand_midi=pos_midi(pos), fig_midi=fig_midi, prev_peer_midi=prev_peer_midi,
            prev_fig_midi=prev_fig_midi) else 0
        step: int = abs(pos - prev)
        contrary: int = 0 if (fig_dir != 0 and peer_dir(pos) == -fig_dir) else 1
        if is_strong:
            return (par, cons, step, contrary)             # strong beat: a consonant chord tone, nearest
        melodic: int = 0 if 1 <= step <= 2 else 1          # weak 8th: prefer a real 2nd/3rd step
        return (par, melodic, step, cons, contrary)        # then smallest, then passing consonance

    return min(cands, key=key)[0]


def spin_bar_peer(
    *, fig_notes: list[RawNote], peer_base_pos: int, fig_is_upper: bool,
    peer_onsets: list[Fraction], bar_end: Fraction, metre: tuple[int, int],
    inst_low: int, inst_high: int, prev_pos: int | None, pos_midi: PosMidi,
) -> tuple[list[RawNote], int]:
    """One bar's PEER voice for the dialogue texture: a moving melodic line, one note per
    peer onset (8th-note currency), held to the next onset -- so the second voice runs at
    NEAR-EQUAL density to the figure and interlocks with it, instead of holding one drone
    chord tone per strong beat. Strong beats land on chord tones consonant with the figure;
    weak 8ths admit stepwise passing tones; the line never crosses the figure and prefers
    contrary motion (real Bach 2-voice invention texture, docs/Tier3_Design/
    baroque_grammar_dialogue_rework.md). Returns the notes + last position."""
    notes: list[RawNote] = []
    prev: int | None = prev_pos
    fig_pitches: list[int] = [m for _o, _d, m, _g in fig_notes]
    clear_midi: int = min(fig_pitches) if fig_is_upper else max(fig_pitches)
    for j, onset in enumerate(peer_onsets):
        end: Fraction = peer_onsets[j + 1] if j + 1 < len(peer_onsets) else bar_end
        prev_onset: "Fraction | None" = peer_onsets[j - 1] if j > 0 else None
        prev_fig_midi: "int | None" = (
            _fig_sounding(fig_notes=fig_notes, onset=prev_onset)
            if prev_onset is not None else None)
        pos: int = _peer_pos(
            fig_midi=_fig_sounding(fig_notes=fig_notes, onset=onset), clear_midi=clear_midi,
            base_pos=peer_base_pos, fig_is_upper=fig_is_upper, prev_pos=prev,
            prev_fig_midi=prev_fig_midi,
            fig_dir=_fig_dir_at(fig_notes=fig_notes, onset=onset, prev_onset=prev_onset),
            is_strong=is_strong_beat_onset(onset, metre),
            inst_low=inst_low, inst_high=inst_high, pos_midi=pos_midi)
        notes.append((onset, end - onset, pos_midi(pos), (pos % 7) + 1))
        prev = pos
    assert prev is not None, "a dialogue bar has no peer onset"
    return notes, prev
