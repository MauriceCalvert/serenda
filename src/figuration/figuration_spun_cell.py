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

from checker.piece_checker import find_pair_parallels
from common.constants import (
    PIECE_CONSONANT_SEMITONE_CLASSES,
    PIECE_PERFECT_SEMITONE_CLASSES,
    PIECE_VERTICAL_MIN_DURATION,
)
from common.domain import GestureCell, Note
from figuration._skeleton import PosMidi
from figuration.gait_renderer_melody_walk import _nearest_chord_tone
from theory.metre import is_strong_beat_onset

# The two-voice pair the peer's parallel veto checks: the figure and the peer. Any distinct pair of
# indices works (find_pair_parallels reads pitches from the two lists, not the Note.voice field);
# these name the pair for the shared D013 authority.
_FIG_V: int = 0
_PEER_V: int = 1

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
# The support stays within this many diatonic positions (one octave) of its register SEAT
# (base_pos), so it cannot drift into the deep bass over a long descending-fifths sequence -- it
# re-octaves (an idiomatic octave reset) rather than plunging note-by-note and then leaping back
# at the next section seam. A PREFERENCE (not a hard filter): an out-of-band chord tone is still
# taken when the band + the clear/consonance constraints leave nothing in band.
_SUPPORT_BAND: int = 7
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
    rotation anchor (root, third, fifth, rolling over), the last statement truncated at
    the bar line. The invariant cell spins up this bar's chord and resets each bar as the
    harmony travels -- one cell over travelling harmony, perpetual motion without a stutter.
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


# Each rosalia restatement steps one diatonic degree in the develop direction (a 2nd).
_ROSALIA_STEP: dict[str, int] = {"descend": -1, "ascend": 1}
_ARTIC_LAST: Fraction = Fraction(1, 8)   # the develop motif LEANS on its last note (an 8th)
# Whole-octave wraps the marching anchor may take to stay born-in-compass -- a small bound; a
# compass too narrow for the cell at all is a config error the exit guard then names (L003).
_MAX_OCTAVE_WRAPS: int = 4


def _articulated(durations: tuple[Fraction, ...]) -> tuple[Fraction, ...]:
    """The motif's rhythm with an agogic LEAN on its final note (at least an 8th), so a develop
    rosalia ARTICULATES each restatement instead of running solid 16ths -- a developed rhythm
    (a treatment), not the mined contour changed. A no-op if the last note is already long."""
    assert durations, "cannot articulate an empty rhythm"
    return durations[:-1] + (max(durations[-1], _ARTIC_LAST),)


def _in_compass_anchor(
    *, anchor: int, up_reach: int, down_reach: int, inst_low: int, inst_high: int,
    pos_midi: PosMidi,
) -> int:
    """Wrap *anchor* by whole octaves until the cell's whole reach (anchor + up_reach down to
    anchor - down_reach) fits the instrument compass, so a marching rosalia never overshoots the
    born-in-compass bound (L003): at the ceiling it drops an octave and keeps travelling, at the
    floor it leaps one. Bounded; the exit guard is the final net for a pathologically narrow
    compass."""
    a: int = anchor
    for _ in range(_MAX_OCTAVE_WRAPS):
        if pos_midi(a + up_reach) > inst_high:
            a -= 7
        elif pos_midi(a - down_reach) < inst_low:
            a += 7
        else:
            break
    return a


def _spin_bar_rosalia(
    *, cell: GestureCell, start_anchor: int, bar_start: Fraction, bar_end: Fraction,
    pos_midi: PosMidi, step: int, up_reach: int, down_reach: int, inst_low: int, inst_high: int,
) -> list[RawNote]:
    """Tile the cell across [bar_start, bar_end) as a diatonic SEQUENCE -- a rosalia. Each
    successive statement opens one diatonic *step* from the last (-1 = down, +1 = up), so the
    mined motif MARCHES instead of rotating root/third/fifth in place: the fortspinnung ``follow``
    device (the BWV 779 sequence) in diatonic-position space. Each statement is ARTICULATED (an
    agogic lean on its last note) so the develop sections carry a rhythmic profile, not a
    solid-16th ribbon. The anchor re-seats to *start_anchor* at each bar (this bar's chord seat)
    and octave-wraps to stay in compass, so the directed gesture stays within the bar's harmony
    and its instrument."""
    durs: tuple[Fraction, ...] = _articulated(cell.durations)
    cell_span: Fraction = sum(durs, Fraction(0))
    assert cell_span > 0, f"spun cell has non-positive total duration {cell_span}"
    notes: list[RawNote] = []
    t: Fraction = bar_start
    anchor: int = start_anchor
    while t < bar_end:
        anchor = _in_compass_anchor(
            anchor=anchor, up_reach=up_reach, down_reach=down_reach,
            inst_low=inst_low, inst_high=inst_high, pos_midi=pos_midi)
        stmt: list[tuple[Fraction, Fraction]] = _statement_notes(
            start=t, durations=durs, limit=bar_end)
        positions: list[int] = _cell_positions(
            intervals=cell.intervals, anchor_pos=anchor, onsets=[o for o, _d in stmt])
        for (onset, dur), p in zip(stmt, positions):
            notes.append((onset, dur, pos_midi(p), (p % 7) + 1))
        t = t + cell_span
        anchor = anchor + step
    return notes


def spin_bar_descend(
    *, cell: GestureCell, start_anchor: int, bar_start: Fraction, bar_end: Fraction,
    pos_midi: PosMidi, up_reach: int, down_reach: int, inst_low: int, inst_high: int,
) -> list[RawNote]:
    """A DESCENDING rosalia: each statement opens one diatonic step below the last."""
    return _spin_bar_rosalia(
        cell=cell, start_anchor=start_anchor, bar_start=bar_start, bar_end=bar_end,
        pos_midi=pos_midi, step=_ROSALIA_STEP["descend"], up_reach=up_reach,
        down_reach=down_reach, inst_low=inst_low, inst_high=inst_high)


def spin_bar_ascend(
    *, cell: GestureCell, start_anchor: int, bar_start: Fraction, bar_end: Fraction,
    pos_midi: PosMidi, up_reach: int, down_reach: int, inst_low: int, inst_high: int,
) -> list[RawNote]:
    """The MIRROR rosalia: each statement opens one diatonic step ABOVE the last, so
    D.sequence.up genuinely rises rather than folding onto D.sequence.down."""
    return _spin_bar_rosalia(
        cell=cell, start_anchor=start_anchor, bar_start=bar_start, bar_end=bar_end,
        pos_midi=pos_midi, step=_ROSALIA_STEP["ascend"], up_reach=up_reach,
        down_reach=down_reach, inst_low=inst_low, inst_high=inst_high)


_PEER_STEP: Fraction = Fraction(1, 8)   # the peer's base grid: an 8th note (half the 16th figure)
# Per-bar peer rhythm patterns (present 8th-slots of a bar), cycled by bar index so the counter-
# line is NOT wall-to-wall quavers (operator ear 2026-07-15): running 8ths, calm quarters, a mixed
# bar, a syncopated long-short bar. Position-driven (V001) -> deterministic. Slot 0 (the downbeat)
# is always present; a note is held to the NEXT onset, so the gaps become quarters / dotted values.
_PEER_RHYTHMS: tuple[tuple[int, ...], ...] = (
    (0, 1, 2, 3, 4, 5, 6, 7),   # running 8ths (busy)
    (0, 2, 4, 6),               # quarters (calm, breathing)
    (0, 1, 2, 4, 6, 7),         # mixed: 8-8-q-q-8-8
    (0, 3, 4, 7),               # syncopated: long-short-long-short
)


def peer_onsets_in_bar(*, bar_start: Fraction, bar_end: Fraction) -> list[Fraction]:
    """The peer voice's onsets across one bar, from a per-bar rhythm pattern cycled by bar index
    (V001), so the counter-line varies -- running 8ths, calm quarters, mixed, syncopated -- instead
    of a wall of quavers. Metre-general: slots are 8th positions; only those inside the bar are
    kept and the downbeat is always present, so a note held to the next onset yields the pattern's
    quarter/dotted values."""
    bar_length: Fraction = bar_end - bar_start
    bar_index: int = int(bar_start / bar_length) if bar_length > 0 else 0
    pattern: tuple[int, ...] = _PEER_RHYTHMS[bar_index % len(_PEER_RHYTHMS)]
    onsets: list[Fraction] = [
        bar_start + slot * _PEER_STEP for slot in pattern
        if bar_start + slot * _PEER_STEP < bar_end
    ]
    return onsets or [bar_start]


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


def _ranked_support_positions(
    *, fig_midi: int, clear_midi: int, base_pos: int, fig_is_upper: bool,
    prev_pos: int | None, inst_low: int, inst_high: int, pos_midi: PosMidi,
    raised_pcs: frozenset[int] = frozenset(),
) -> list[int]:
    """The support's candidate chord-tone positions on its side of the figure -- below the figure's
    whole-bar RANGE when the figure leads high, above it when it leads low (*clear_midi* is that bar
    extreme) -- so the two lines never CROSS (L004) however far the figure's rotation sweeps, RANKED
    best-first: a true IMPERFECT CONSONANCE (a third/sixth, any octave -- never a tritone/second/
    seventh) against *fig_midi* first, then near the register seat, then the root, then voice-led
    (nearest the previous support note). ``spin_bar_support`` then takes the first candidate that adds
    no D013 parallel against the running figure (find_pair_parallels), so the held support cannot
    slide into hidden octaves/fifths over a descending spin (#0163 class 1). Register spacing does NOT
    gate -- a low bass-migrated figure under a high slow voice is a wide, idiomatic spacing.

    ``raised_pcs`` are the slot's raised natural pcs -- the leading tone(s) of an APPLIED DOMINANT
    (V/V) the grid stamps on the fifths sequence. The held support NEVER sits on a leading tone: a
    tendency tone must resolve UP in the active figure, not drone in the slow voice (corpus 2026-07-20,
    agent D's guide-tone pair). Excluding it also removes the false relation the drone's natural form
    would make against the figure's raised form (R014) -- fixed at the SOURCE (the support's chord-tone
    choice), not by a spelling patch. Empty (a diatonic slot) leaves the candidate set byte-identical."""
    cands: list[tuple[int, int]] = []   # (pos, consonance rank)
    for o in _SUPPORT_OFFSETS:
        for oc in _SUPPORT_OCTAVES:
            pos: int = base_pos + o + 7 * oc
            m: int = pos_midi(pos)
            if m < inst_low or m > inst_high:
                continue
            if (m >= clear_midi) if fig_is_upper else (m <= clear_midi):
                continue
            if m % 12 in raised_pcs:            # never drone on an applied-dominant leading tone
                continue
            cands.append((pos, _consonance_rank(fig_midi - m)))
    assert cands, (
        f"no support chord tone fits {'below' if fig_is_upper else 'above'} the figure "
        f"range (clear {clear_midi}) in [{inst_low}, {inst_high}] on base {base_pos} -- "
        f"the drawn cell's rotation leaves the support no room; narrow the rotation or "
        f"widen the seat in figuration_spun_gesture"
    )
    target: int = prev_pos if prev_pos is not None else base_pos
    ranked: list[tuple[int, int]] = sorted(cands, key=lambda ps: (
        ps[1],                                          # an imperfect consonance first
        0 if abs(ps[0] - base_pos) <= _SUPPORT_BAND else 1,  # then stay near the register seat
        0 if (ps[0] - base_pos) % 7 == 0 else 1,        # then the root
        abs(ps[0] - target),                            # then voice-led (stepwise)
    ))
    return [pos for pos, _c in ranked]


def spin_bar_support(
    *, fig_notes: list[RawNote], sup_base_pos: int, fig_is_upper: bool,
    strong_onsets: list[Fraction], bar_end: Fraction, inst_low: int, inst_high: int,
    prev_pos: int | None, pos_midi: PosMidi, raised_pcs: frozenset[int] = frozenset(),
) -> tuple[list[RawNote], int]:
    """One bar's support voice: a chord tone per strong beat, held to the next strong beat (or the
    bar line), imperfect against the figure sounding with it AND vetoed against D013 parallels with
    the running figure -- the held support consults the shared find_pair_parallels authority (L017),
    exactly like the moving peer, so a sustained support over a descending spin cannot slide into
    hidden octaves/fifths (#0163 class 1). ``raised_pcs`` (the slot's applied-dominant leading tone)
    is kept out of the drone (see _ranked_support_positions). Returns the notes and the last support
    position (threaded to the next bar for voice-leading)."""
    notes: list[RawNote] = []
    prev: int | None = prev_pos
    # The figure's whole-bar extreme the support must clear so the lines never cross
    # (L004): its LOWEST note when the figure leads high, its HIGHEST when it leads low.
    fig_pitches: list[int] = [m for _o, _d, m, _g in fig_notes]
    clear_midi: int = min(fig_pitches) if fig_is_upper else max(fig_pitches)
    fig_objs: list[Note] = [
        Note(pitch=m, onset=o, duration=d, voice=_FIG_V, degree=0) for o, d, m, _g in fig_notes]
    for j, onset in enumerate(strong_onsets):
        end: Fraction = strong_onsets[j + 1] if j + 1 < len(strong_onsets) else bar_end
        ranked: list[int] = _ranked_support_positions(
            fig_midi=_fig_sounding(fig_notes=fig_notes, onset=onset),
            clear_midi=clear_midi, base_pos=sup_base_pos, fig_is_upper=fig_is_upper,
            prev_pos=prev, inst_low=inst_low, inst_high=inst_high, pos_midi=pos_midi,
            raised_pcs=raised_pcs)
        pos: int = _first_parallel_free(
            ranked=ranked, onset=onset, dur=end - onset, prev_notes=notes,
            fig_objs=fig_objs, pos_midi=pos_midi)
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


def _ranked_peer_positions(
    *, fig_midi: int, clear_midi: int, base_pos: int, fig_is_upper: bool,
    prev_pos: int | None, fig_dir: int, is_strong: bool,
    inst_low: int, inst_high: int, pos_midi: PosMidi,
) -> list[int]:
    """The moving PEER voice's candidate positions, ranked by MUSICAL preference (best first) --
    but WITHOUT parallel avoidance, which spin_bar_peer delegates to the shared D013 authority
    (find_pair_parallels), not a hand-rolled copy (L017: one parallel detector for the whole
    project). Candidates are every diatonic position within a 6th of the previous note (so the line
    STEPS by a 2nd, the backbone of Bach melody, not only arpeggiates 3rds), on the peer's own side
    of the figure so the lines never cross (L004).

    Ranking differs by metric weight. On a STRONG beat the note must be a consonance against the
    figure (a strong-beat clash is a real dissonance), so consonance dominates. On a WEAK 8th,
    voice-leading dominates and consonance is only a tiebreak -- a stepwise PASSING TONE between two
    consonances is admitted (idiomatic). Among equal moves the peer prefers CONTRARY motion to the
    figure then actually moving. A005: pure function of the grid."""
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

    def peer_dir(pos: int) -> int:
        return (pos > prev) - (pos < prev)

    def key(ps: tuple[int, int]) -> tuple:
        pos, cons = ps
        step: int = abs(pos - prev)
        contrary: int = 0 if (fig_dir != 0 and peer_dir(pos) == -fig_dir) else 1
        if is_strong:
            return (cons, step, contrary)              # strong beat: a consonant chord tone, nearest
        melodic: int = 0 if 1 <= step <= 2 else 1      # weak 8th: prefer a real 2nd/3rd step
        return (melodic, step, cons, contrary)         # then smallest, then passing consonance

    return [pos for pos, _c in sorted(cands, key=key)]


def _first_parallel_free(
    *, ranked: list[int], onset: Fraction, dur: Fraction, prev_notes: list[RawNote],
    fig_objs: list[Note], pos_midi: PosMidi,
) -> int:
    """The first ranked peer position whose realised (SUSTAINED) note adds no D013 parallel against
    the figure. The check is the checker's OWN authority (find_pair_parallels), which walks EVERY
    common offset -- including the intervening 16ths where the peer sustains over the moving figure
    -- so no parallel the checker would flag can slip through (the leak the hand-rolled attack-
    sampled veto could not see). Falls back to the best-ranked position if every candidate parallels
    (rare; the checker then logs it and generation continues, D012/D015)."""
    prev_objs: list[Note] = [
        Note(pitch=m, onset=o, duration=d, voice=_PEER_V, degree=0) for o, d, m, _g in prev_notes]
    base: int = len(find_pair_parallels(fig_objs, prev_objs, _FIG_V, _PEER_V))
    for pos in ranked:
        cand = Note(pitch=pos_midi(pos), onset=onset, duration=dur, voice=_PEER_V, degree=0)
        if len(find_pair_parallels(fig_objs, prev_objs + [cand], _FIG_V, _PEER_V)) <= base:
            return pos
    return ranked[0]


def spin_bar_peer(
    *, fig_notes: list[RawNote], peer_base_pos: int, fig_is_upper: bool,
    peer_onsets: list[Fraction], bar_end: Fraction, metre: tuple[int, int],
    inst_low: int, inst_high: int, prev_pos: int | None, pos_midi: PosMidi,
) -> tuple[list[RawNote], int]:
    """One bar's PEER voice for the dialogue texture: a moving melodic line, one note per peer
    onset -- so the second voice runs near the figure's density and interlocks with it, instead of
    a drone. Each note SUSTAINS to its next onset (operator ear 2026-07-15: the former 8th-cap left
    the calm/syncopated bars gappy -- 'crotchets too short, too much breath'), so the calm (0,2,4,6)
    bar flows as crotchets, the syncopated (0,3,4,7) bar breathes as dotted crotchets, the running
    (0..7) bar stays 8ths. Every candidate is parallel-vetoed by the checker's OWN D013 authority
    (find_pair_parallels, sustain-aware, _first_parallel_free) -- the SAME single source of truth
    every other generator uses (L017), so a sustained note over the moving figure cannot slide into
    hidden octaves/fifths. Strong beats land on chord tones consonant with the figure; weak 8ths
    admit stepwise passing tones; the line never crosses the figure. Returns the notes + last pos."""
    notes: list[RawNote] = []
    prev: int | None = prev_pos
    fig_pitches: list[int] = [m for _o, _d, m, _g in fig_notes]
    clear_midi: int = min(fig_pitches) if fig_is_upper else max(fig_pitches)
    fig_objs: list[Note] = [
        Note(pitch=m, onset=o, duration=d, voice=_FIG_V, degree=0) for o, d, m, _g in fig_notes]
    for j, onset in enumerate(peer_onsets):
        end: Fraction = peer_onsets[j + 1] if j + 1 < len(peer_onsets) else bar_end
        prev_onset: "Fraction | None" = peer_onsets[j - 1] if j > 0 else None
        ranked: list[int] = _ranked_peer_positions(
            fig_midi=_fig_sounding(fig_notes=fig_notes, onset=onset), clear_midi=clear_midi,
            base_pos=peer_base_pos, fig_is_upper=fig_is_upper, prev_pos=prev,
            fig_dir=_fig_dir_at(fig_notes=fig_notes, onset=onset, prev_onset=prev_onset),
            is_strong=is_strong_beat_onset(onset, metre),
            inst_low=inst_low, inst_high=inst_high, pos_midi=pos_midi)
        pos: int = _first_parallel_free(
            ranked=ranked, onset=onset, dur=end - onset, prev_notes=notes,
            fig_objs=fig_objs, pos_midi=pos_midi)
        notes.append((onset, end - onset, pos_midi(pos), (pos % 7) + 1))
        prev = pos
    assert prev is not None, "a dialogue bar has no peer onset"
    return notes, prev
