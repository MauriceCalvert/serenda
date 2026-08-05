"""The spun dialogue's MOVING peer counter-line: a second voice that runs near the
figure's own density and interlocks with it, instead of holding under it.

Split out of figuration_spun_cell (M008). Where figuration_spun_support holds one chord
tone per strong beat (melody + accompaniment), the peer attacks on its own per-bar rhythm
pattern, steps by 2nds and 3rds within a register band, prefers CONTRARY motion to the
figure, and admits stepwise passing tones on weak 8ths -- free two-part counterpoint.

It stays on its own side of the figure (L004) and every candidate is vetoed by the shared
D013 authority (figuration_spun_vertical._first_parallel_free), so a sustained peer note
over the moving figure cannot slide into hidden octaves/fifths.

Determinism (A005): the rhythm pattern is chosen by BAR INDEX (V001), never by RNG.
"""

from fractions import Fraction

from common.domain import Note
from figuration._skeleton import PosMidi
from figuration.figuration_spun_cell import RawNote
from figuration.figuration_spun_vertical import (
    _FIG_V,
    _consonance_rank,
    _fig_sounding,
    _first_parallel_free,
    clears_the_figure,
    figure_clear_midi,
    on_own_side,
)
from theory.metre import is_strong_beat_onset

# The peer counter-line moves at most a 6th (5 diatonic steps) per onset, so it steps/
# arpeggiates within a register band instead of leaping octaves between chord tones.
_PEER_MAX_STEP: int = 5
# The peer stays within an octave of its register SEAT (base_pos), so it cannot drift into
# the deep bass following a long descending sequence -- which would leap at the next phase
# seam. It voice-leads from its previous note but is pulled back toward its register target.
_PEER_BAND: int = 7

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
    prev_pos: int | None, fig_dir: int, is_strong: bool, is_downbeat: bool,
    inst_low: int, inst_high: int, pos_midi: PosMidi, prev_dir: int = 0,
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
    figure then actually moving. A005: pure function of the grid.

    **On the BAR'S DOWNBEAT, when the peer is the LOWER voice, it states the chord's ROOT IN ITS
    OWN REGISTER** -- the functional bass, added 2026-08-05 (campaign section 5.15). This ranking had no
    root term at all, so the bass took whichever chord tone voice-led most smoothly and the
    engine's harmony was heard permanently inverted: the lowest sounding voice stated the planned
    root on 1.7% of bars, which is Bob's blind "functional support is absent throughout, which is
    why no interior arrival is audible".

    Two keys, in this order, and the second exists because the first alone spawned a fault. `root`
    sits UNDER the two safety keys (a consonant strong beat, clear of the figure) and over the
    melodic tie-breaks, so it can never buy a bass note by admitting a strong-beat clash. `seat`
    then picks WHICH octave of that root: the one nearest `base_pos`, the bass's own seat for this
    bar. Ranking roots by distance to the PREVIOUS note instead let the line climb to whichever
    octave voice-led most cheaply and stay there -- the right pitch class in the wrong register,
    measured at 4.1% -> 23.9% of bars sitting at G3 or above. Both apply to the downbeat ONLY,
    leaving the rest of the bar the free counter-line it was.

    ``prev_dir`` is the peer's OWN previous direction, and it is what makes that free counter-line
    a LINE. Everywhere the root branch does not reach, every objective here was local to one onset
    and ``step`` was MINIMISED, with ``prev`` itself a candidate: a strong beat whose previous note
    is consonant and clear took step 0, the weak 8th stepped one away (``melodic`` prefers a real
    2nd), and the next strong beat minimised straight back onto the note it just left. The result
    was a forced two-pitch alternation -- B-C-B-C, F-E-F-E -- which a blind read of the 2026-08-05
    inventions audition called "not a companion, a pitched metronome".

    It is deliberately a TIE-BREAK, ranked under the metric primary and under ``clear``, so it can
    never make a strong beat dissonant or push the peer onto the figure. And it is deliberately
    ABSENT from the downbeat-bass branch above: stating the root is a harmonic obligation, not a
    melodic preference, and a line that wants to keep travelling must not be able to pull the bass
    off its root. The two terms therefore never compete -- the downbeat belongs to the harmony, the
    rest of the bar to the line. Runaway is bounded by the existing ``_PEER_BAND`` window, and the
    term is scoped WITHIN the bar (``spin_bar_peer`` restarts it), so no cross-bar state is
    threaded and the first onset of each bar keeps its free choice."""
    prev: int = prev_pos if prev_pos is not None else base_pos
    cands: list[tuple[int, int]] = []
    for pos in range(prev - _PEER_MAX_STEP, prev + _PEER_MAX_STEP + 1):
        if abs(pos - base_pos) > _PEER_BAND:      # stay near the register seat, no deep drift
            continue
        m: int = pos_midi(pos)
        if m < inst_low or m > inst_high:
            continue
        if not on_own_side(midi=m, clear_midi=clear_midi, fig_is_upper=fig_is_upper):
            continue
        cands.append((pos, _consonance_rank(fig_midi - m)))
    if not cands:                       # window fully blocked -- fall back to the seat
        cands = [(base_pos, _consonance_rank(fig_midi - pos_midi(base_pos)))]

    def peer_dir(pos: int) -> int:
        return (pos > prev) - (pos < prev)

    # The peer is the BASS exactly when the figure is the upper voice. `base_pos` is the peer's
    # ROOT seat (`figuration_spun_seat._bar_bases`), so a root position is any octave of it.
    peer_is_bass: bool = fig_is_upper

    def key(ps: tuple[int, int]) -> tuple:
        pos, cons = ps
        step: int = abs(pos - prev)
        contrary: int = 0 if (fig_dir != 0 and peer_dir(pos) == -fig_dir) else 1
        root: int = 0 if (pos - base_pos) % 7 == 0 else 1
        # Clear of the figure's bar EXTREME by the ruled gap, not merely above/below it (#0264).
        # Every peer note sustains to the next peer onset -- an 8th over a 16th figure -- so a
        # peer sitting just past the extreme is the sustained collision the ear rejected, not a
        # passing brush. It ranks under the metric primary and over the melodic tie-breaks: the
        # texture's job (a consonant strong beat, a stepwise weak one) still comes first.
        clear: int = 0 if clears_the_figure(
            midi=pos_midi(pos), clear_midi=clear_midi, fig_is_upper=fig_is_upper) else 1
        if is_downbeat and peer_is_bass:
            # `seat` before `step`: state the root NEAREST THE REGISTER SEAT, not the one nearest
            # the previous note. `base_pos` is the bass's own seat for this bar's chord, chosen in
            # this voice's compass, so it IS the register authority; ranking roots by distance to
            # `prev` instead let the bass climb to whichever octave of the root voice-led most
            # cheaply and sit there (measured 2026-08-05: bars whose lower voice sits at G3 or
            # above went 4.1% -> 23.9%, and Bob named it blind in four of five seeds).
            #
            # NO `persist` here, deliberately: the downbeat root is a harmonic obligation, and a
            # travelling line must not be able to pull the bass off it. The line term owns the
            # rest of the bar instead.
            seat: int = abs(pos - base_pos)
            return (cons, clear, root, seat, step, contrary)   # the functional bass: ROOT, in register
        # Continue the peer's OWN line before minimising the interval: a reversal back onto the
        # note just left is what the old key preferred, and it is the two-pitch metronome.
        persist: int = 0 if (prev_dir != 0 and peer_dir(pos) == prev_dir) else 1
        if is_strong:
            return (cons, clear, persist, step, contrary)   # consonant + clear first, then the line
        melodic: int = 0 if 1 <= step <= 2 else 1           # weak 8th: prefer a real 2nd/3rd step
        return (melodic, clear, persist, step, cons, contrary)

    return [pos for pos, _c in sorted(cands, key=key)]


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
    hidden octaves/fifths. The DOWNBEAT states the chord's ROOT when the peer is the lower voice
    (the functional bass, 2026-08-05); other strong beats land on chord tones consonant with the
    figure; weak 8ths admit stepwise passing tones; the line never crosses the figure. Returns the
    notes + last pos."""
    notes: list[RawNote] = []
    prev: int | None = prev_pos
    # The peer's own direction, restarted each bar so no cross-bar state is threaded: the first
    # onset of a bar chooses freely and the rest of the bar continues the line it starts.
    prev_dir: int = 0
    clear_midi: int = figure_clear_midi(fig_notes=fig_notes, fig_is_upper=fig_is_upper)
    fig_objs: list[Note] = [
        Note(pitch=m, onset=o, duration=d, voice=_FIG_V, degree=0) for o, d, m, _g in fig_notes]
    for j, onset in enumerate(peer_onsets):
        end: Fraction = peer_onsets[j + 1] if j + 1 < len(peer_onsets) else bar_end
        prev_onset: "Fraction | None" = peer_onsets[j - 1] if j > 0 else None
        ranked: list[int] = _ranked_peer_positions(
            fig_midi=_fig_sounding(fig_notes=fig_notes, onset=onset), clear_midi=clear_midi,
            base_pos=peer_base_pos, fig_is_upper=fig_is_upper, prev_pos=prev,
            fig_dir=_fig_dir_at(fig_notes=fig_notes, onset=onset, prev_onset=prev_onset),
            is_strong=is_strong_beat_onset(onset, metre), is_downbeat=(j == 0),
            inst_low=inst_low, inst_high=inst_high, pos_midi=pos_midi, prev_dir=prev_dir)
        pos: int = _first_parallel_free(
            ranked=ranked, onset=onset, dur=end - onset, prev_notes=notes,
            fig_objs=fig_objs, pos_midi=pos_midi)
        notes.append((onset, end - onset, pos_midi(pos), (pos % 7) + 1))
        prev_dir = 0 if prev is None else (pos > prev) - (pos < prev)
        prev = pos
    assert prev is not None, "a dialogue bar has no peer onset"
    return notes, prev
