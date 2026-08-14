"""The spun dialogue's MOVING peer counter-line: a second voice that runs near the
figure's own density and interlocks with it, instead of holding under it.

Split out of spun_cell (M008). Where spun_support holds one chord
tone per strong beat (melody + accompaniment), the peer attacks on its own per-bar rhythm
pattern, steps by 2nds and 3rds within a register band, prefers CONTRARY motion to the
figure, and admits stepwise passing tones on weak 8ths -- free two-part counterpoint.

It stays on its own side of the figure (L004) and every candidate is vetoed by the shared
D013 authority (spun_vertical._first_parallel_free), so a sustained peer note
over the moving figure cannot slide into hidden octaves/fifths.

Determinism (A005): the rhythm pattern is chosen by BAR INDEX (V001), never by RNG.
"""

from fractions import Fraction
from math import ceil

from common.constants_two_voice_texture import PEER_RHYTHM_CYCLE_BARS
from common.domain import Note
from register.skeleton import PosMidi
from realizer.spun_cell import RawNote
from realizer.spun_vertical import (
    _FIG_V,
    _consonance_rank,
    _fig_sounding,
    _first_parallel_free,
    clears_the_figure,
    figure_clear_midi,
    on_own_side,
)
from theory.metre import is_strong_beat_onset

# The peer counter-line PREFERS to move at most a 6th (5 diatonic steps) per onset, so it steps/
# arpeggiates instead of leaping octaves between chord tones. Since #0278 it is a RANKED near-tier,
# not a hard window: candidates within a 6th of the previous note sort FIRST and are chosen exactly
# as before whenever one is parallel-free, but when EVERY near candidate would add a D013 parallel
# the ranking falls through to the wider register band (`_PEER_BAND`) instead of emitting the
# parallel -- a wider leap is a lesser fault than a parallel perfect, and it is what keeps
# `spun_vertical._first_parallel_free`'s candidate set from emptying (the illegal fallback #0278).
_PEER_MAX_STEP: int = 5
# The peer stays within an octave of its register SEAT (base_pos), so it cannot drift into
# the deep bass following a long descending sequence -- which would leap at the next phase
# seam. It voice-leads from its previous note but is pulled back toward its register target.
_PEER_BAND: int = 7

_PEER_FLOOR_STEP: Fraction = Fraction(1, 8)   # the peer never attacks faster than an 8th
# How much slower than the figure the peer runs. The module's shipped constant said this in words
# -- "the peer's base grid: an 8th note (half the 16th figure)" -- and then hard-coded the 1/8
# rather than the relationship, so it only held for a 16th figure and a bar whose cell ran quarters
# got eight quavers of accompaniment under four crotchets.
#
# **It is 1, not 2, and the difference is hard faults.** At 2 the peer's density lands almost
# exactly on Bach -- 0.602 / 0.257 / 0.141 upper/lower/equal against his 0.605 / 0.267 / 0.136,
# every class inside 0.01 -- and adds a parallel octave and a 25-semitone physical leap over the
# 12-seed sweep, where 1 adds none. Halving the attack rate doubles how long each peer note
# SUSTAINS, and a longer sustained note over a moving figure spans more of its motion than
# `_first_parallel_free` will REFUSE -- it returns the parallel instead (finding #0278). The fault
# is not in the ratio, which is what the corpus asks for; it is that the peer cannot hold a long
# note against a moving line. Until #0278 is fixed this stays at 1 and the equal class stays
# 0.233 against Bach's 0.136 (campaign section 5.24).
_PEER_CURRENCY_RATIO: int = 1
# The four per-bar peer rhythm SHAPES (present slots of the peer's grid, read cyclically mod 8),
# so the counter-line is NOT wall-to-wall quavers (operator ear 2026-07-15): running 8ths, calm
# quarters, a mixed bar, a syncopated long-short bar. Slot 0 (the downbeat) is always present; a
# note is held to the NEXT onset, so the gaps become quarters / dotted values.
_PEER_RUNNING: tuple[int, ...] = (0, 1, 2, 3, 4, 5, 6, 7)   # every slot (busy)
_PEER_CALM: tuple[int, ...] = (0, 2, 4, 6)                  # quarters (calm, breathing)
_PEER_MIXED: tuple[int, ...] = (0, 1, 2, 4, 6, 7)           # 8-8-q-q-8-8
_PEER_SYNCOPATED: tuple[int, ...] = (0, 3, 4, 7)            # long-short-long-short

# The SCHEDULE the four shapes are cycled on, by bar index (V001) -> deterministic (A005). SEVEN
# bars, and the reason is a measured FLOOR rather than a target.
#
# On a bar whose figure is slower than an 8th, the peer's grid is the figure's own currency, so the
# RUNNING shape puts an attack under every figure note: note-against-note, first-species
# counterpoint, every vertical exposed with no passing notes to hide the motion. The peer cannot
# reliably write that, and the reason is a defect one module over:
# `spun_vertical._first_parallel_free` RETURNS `ranked[0]` when every candidate
# parallels -- an illegal fallback (L021), emitting a note it has just proved bad instead of
# fixing feasibility at the draw. At first-species density that path stops being rare. Measured
# over the 12-seed sweep: running the shape one bar in FOUR adds a parallel octave; one in SEVEN
# adds none. SEVEN IS THEREFORE A FLOOR AROUND FINDING #0278, not a musical result -- when the
# peer's candidate set is made unable to empty, re-derive this schedule, do not keep it.
#
# Seven is also COPRIME to every role period the carrier swap produces, which matters because
# section 5.18 measured 100% of this engine's 85 verbatim bar pairs sharing (planned root, led
# role, bar index mod 4) -- every distance a multiple of 4, ZERO residue -- from the shape cycle
# and the role period both being 4. `device_isa._bass_led_bars` prefers a coprime period from its
# own end too; the two guards are independent and both cheap.
#
# **What this schedule is NOT is a way of setting the "equal" share.** That was the first reading
# and it is refuted: one shape in seven is 0.143 and Bach's pooled equal share is 0.136, which
# looks like agreement and is a coincidence -- per movement the share is median 0.094 with p10
# 0.000 and p90 0.320 and an overdispersion of 11.35, so it is not a rate a cycle length can
# express at all (`constants_two_voice_texture`). The engine reaches 0.233 against his 0.136 and
# the residual is sparse-figure bars, where the metrical articulation below ties the count and
# strictly-fewer is not available. Closing it needs the peer to hold a long note against a moving
# line, which is the same capability gap as above.
_PEER_SHAPE_CYCLE: tuple[tuple[int, ...], ...] = (
    _PEER_CALM, _PEER_MIXED, _PEER_SYNCOPATED, _PEER_RUNNING,
    _PEER_MIXED, _PEER_CALM, _PEER_SYNCOPATED,
)
assert len(_PEER_SHAPE_CYCLE) == PEER_RHYTHM_CYCLE_BARS, (
    f"the peer's shape schedule is {len(_PEER_SHAPE_CYCLE)} bars long but the shared constant "
    f"says {PEER_RHYTHM_CYCLE_BARS}. `device_isa._bass_led_bars` PREFERS a carrier-swap role "
    f"period coprime to that constant, so a schedule that disagrees with it silently weakens the "
    f"guard on the four-bar lock-step section 5.18 measured at 100% of 85 verbatim pairs.")


def _note_value_at_or_above(value: Fraction) -> Fraction:
    """The smallest NOTE VALUE (a power-of-two fraction of a whole note) no SMALLER than *value*.

    **The direction is up, and it is not arbitrary.** Resolving down also yields a legal note
    value, but a smaller step is a FASTER grid: it hands a 6-note figure an 8-onset accompaniment
    and restores the density inversion `_peer_step` exists to prevent. Up means fewer, slower peer
    attacks, so the guarantee "the peer moves slower than the figure" survives the resolution.

    Exact Fraction arithmetic, never `float` -- a rounding error on a musical grid would be silent
    and wrong. Halving from the whole note terminates because *value* is positive."""
    assert value > 0, f"a note value must be positive, got {value}"
    note_value: Fraction = Fraction(1)
    while note_value / 2 >= value:
        note_value = note_value / 2
    return note_value


def _peer_step(*, bar_length: Fraction, fig_onsets: int) -> Fraction:
    """The NON-interlocking peer's attack grid for one bar: no faster than an 8th, and no faster
    than HALF the figure's currency.

    A bar whose cell ran QUARTERS used to get an accompaniment of eight quavers under four
    crotchets -- Bob's "the accompanying voice out-moves the melody" (section 8 #7) and, measured,
    the larger half of the density inversion: the engine's led-role share was already 59.2% soprano
    against Bach's 60.5% upper-busy, so the ratio was not being lost at the swap, it was being lost
    inside the bar.

    Halving rather than merely bounding is what makes the class DETERMINED: at half the figure's
    currency the slot count is strictly below the figure's note count, so a non-interlock bar
    cannot tie by accident and the equal class is exactly the drawn one. A 16th-note figure keeps
    the shipped 1/8 grid to the note (max(1/8, 2/16) = 1/8), so the fast-figure case -- the one the
    constant was written for and the ear approved -- is untouched.

    **The result is a NOTE VALUE, and that is a DEFINITION rather than a clamp** (ruling
    2026-08-08). `bar_length / fig_onsets` is the figure's AVERAGE currency, and an average is
    not a note value: a 6-note bar averages 1/6, which no notation can express and the dyadic
    `.note` writer rightly refuses. The peer attacks on a grid of real note values, so its step is
    the smallest note value at or ABOVE that average. Read as a rounding it looks deletable; read
    as a definition it is the only thing this line ever meant.

    **UP, not down** -- and the failed first attempt is why that is stated rather than implied.
    Resolving downward is equally legal and inverts the guarantee: a smaller step is a faster grid,
    so a 6-note figure drew EIGHT peer onsets and the accompaniment out-moved the melody. Only the
    upward resolution keeps the slot count strictly below the figure's note count.

    Measured, it changes NOTHING that composes today. The average is always a unit fraction, and
    across the fifteen cells drawable at 4/4 it takes {1/3, 1/4, 1/6, 1/8, 1/16, 1/32} -- eleven
    are already note values and are returned unchanged, so the ear-approved upper/lower/equal
    split (0.602/0.257/0.141 against Bach's 0.605/0.267/0.136) covers no case this touches. The
    two unwritable values become 1/3 -> 1/2 and 1/6 -> 1/4. Four of the fifteen could not compose
    at all before this, and THREE of the four are whole-bar cells the rotating-first ranking
    DEMOTES -- which is how we know this was reachable long before that ranking existed."""
    assert fig_onsets >= 1, (
        f"a dialogue bar was handed {fig_onsets} figure notes; the peer's density is bounded by "
        f"the figure's, so a bar with no figure has nothing to bound it. Fix the figure builder.")
    average: Fraction = _PEER_CURRENCY_RATIO * bar_length / fig_onsets
    return max(_PEER_FLOOR_STEP, _note_value_at_or_above(average))


def peer_onsets_in_bar(
    *, bar_start: Fraction, bar_end: Fraction, metre: tuple[int, int],
    fig_notes: list[RawNote],
) -> list[Fraction]:
    """The peer voice's onsets across one bar: a rhythm SHAPE cycled by bar index (V001) over a
    grid bounded by the figure's currency (`_peer_step`), so the counter-line varies -- running,
    calm quarters, mixed, syncopated -- and never carries more notes than the figure. A note is
    held to its next onset, so the gaps become the shape's quarter/dotted values.

    **The INTERLOCK bar is designed, measured and NOT built here** -- see the campaign's section
    5.17. Bach carries the same note count in both voices on 13.6% of his two-voice bars, and this
    engine reaches that class only by accident (a bar whose figure is sparse enough that the
    metrical articulation below ties it). The corpus says how to build it -- the share is a
    per-piece draw, median 0.094 with p10 0.000 / p90 0.320 and an overdispersion of 11.35, and
    52.0% of his equal bars are in FULL rhythmic unison -- and building it that way emits parallel
    octaves, because rhythmic unison is FIRST-SPECIES counterpoint and
    `spun_vertical._first_parallel_free` RETURNS `ranked[0]` when no candidate is free.
    That is an illegal fallback (L021, "fallback is a sin"): feasibility belongs at the draw, and
    emitting a note it has just proved bad is why the fault surfaces in the checker instead of
    being refused upstream. The class is right and the realisation is right; the peer cannot write
    it until that fallback is replaced by a candidate set that cannot empty.

    **And the peer ARTICULATES THE METRE.** It re-attacks wherever the figure attacks
    on a strong beat, whatever the shape says. That was silently true before and is not any more:
    the four shapes are authored over an EIGHT-slot bar, where slots 0 and 4 are the strong beats
    of every metre this engine composes, so every shape contained them and a peer note could never
    span an accent the figure had moved under. On the halved grid a coarser bar re-indexes them --
    the syncopated shape (0,3,4,7) over a four-slot bar keeps slots 0 and 3 and DROPS the beat-3
    accent -- and a peer note ranked consonant at its own onset then sustains into a chord it was
    never ranked against. Measured directly: 13 R015 `unprepared_dissonance` warnings over the
    12-seed sweep, interval classes 1, 2 and 5, none present before.

    Restoring the accent is the fix rather than restoring the 8th grid, because it states the thing
    the grid was accidentally providing: a two-voice texture re-articulates its metre, and an
    accompaniment that ties over the accent while the melody moves is the unprepared strong-beat
    dissonance R015 names. Where the FIGURE does not attack on that beat the sounding pair is
    unchanged from the peer's own last onset, so nothing needs re-ranking and no onset is added."""
    bar_length: Fraction = bar_end - bar_start
    bar_index: int = int(bar_start / bar_length) if bar_length > 0 else 0
    step: Fraction = _peer_step(bar_length=bar_length, fig_onsets=len(fig_notes))
    shape: tuple[int, ...] = _PEER_SHAPE_CYCLE[bar_index % len(_PEER_SHAPE_CYCLE)]
    slots: int = ceil(bar_length / step)             # every slot onset that lands inside the bar
    onsets: set[Fraction] = {
        bar_start + i * step for i in range(slots) if i % 8 in shape
    }
    onsets |= {
        o for o, _d, _m, _g in fig_notes
        if bar_start <= o < bar_end and is_strong_beat_onset(o, metre)
    }
    assert len(onsets) <= len(fig_notes), (
        f"the peer drew {len(onsets)} onsets against a figure of {len(fig_notes)}: the "
        f"accompaniment is out-moving the melody, which is the defect `_peer_step` exists to make "
        f"impossible. The shape SUBSETS the halved grid and the accents it adds are the figure's "
        f"own, so neither term can push the count past the figure's -- an exceedance means the "
        f"step is being derived from a different bar than the notes came from.")
    return sorted(onsets) or [bar_start]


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
    raised_pcs: frozenset[int] = frozenset(),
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
    # Generate the WHOLE register band (`_PEER_BAND`, an octave either side of the seat), not just a
    # 6th of the previous note (#0278). The near-a-6th preference is a ranked tier below (`step`/
    # `tier`), so the near candidates are still chosen first; the wider band positions are the tail
    # `_first_parallel_free` walks onto only when every near candidate would add a D013 parallel,
    # which is what stops its candidate set from emptying. `_PEER_BAND` stays the hard register
    # bound -- the deep-bass drift it prevents is a register fault, not a lesser one.
    cands: list[tuple[int, int]] = []
    for pos in range(base_pos - _PEER_BAND, base_pos + _PEER_BAND + 1):
        m: int = pos_midi(pos)
        if m < inst_low or m > inst_high:
            continue
        if not on_own_side(midi=m, clear_midi=clear_midi, fig_is_upper=fig_is_upper):
            continue
        # Never sound a to-be-raised chromatic tone (the exclusion spin_bar_peer documents).
        if m % 12 in raised_pcs:  # lawcheck: L028 m % 12 reduces a MIDI note to its pitch class
            continue
        cands.append((pos, _consonance_rank(fig_midi - m)))
    if not cands:                       # band fully off-side/out-of-compass -- fall back to the seat
        cands = [(base_pos, _consonance_rank(fig_midi - pos_midi(base_pos)))]

    def peer_dir(pos: int) -> int:
        return (pos > prev) - (pos < prev)

    # The peer is the BASS exactly when the figure is the upper voice. `base_pos` is the peer's
    # ROOT seat (`spun_seat._bar_bases`), so a root position is any octave of it.
    peer_is_bass: bool = fig_is_upper

    def key(ps: tuple[int, int]) -> tuple:
        pos, cons = ps
        step: int = abs(pos - prev)
        # The near-a-6th window is a TIER, ranked ahead of everything, so the candidates the old
        # hard window admitted sort first and are chosen byte-for-byte as before whenever one is
        # parallel-free; the wider band (`_PEER_MAX_STEP < step <= _PEER_BAND`) is reached only when
        # every near candidate parallels (#0278). It is the OUTERMOST key precisely so widening the
        # band never changes a near choice -- it only appends a fallback tail.
        tier: int = 0 if step <= _PEER_MAX_STEP else 1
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
            return (tier, cons, clear, root, seat, step, contrary)  # functional bass: ROOT, in register
        # Continue the peer's OWN line before minimising the interval: a reversal back onto the
        # note just left is what the old key preferred, and it is the two-pitch metronome.
        persist: int = 0 if (prev_dir != 0 and peer_dir(pos) == prev_dir) else 1
        if is_strong:
            return (tier, cons, clear, persist, step, contrary)  # consonant + clear first, then line
        melodic: int = 0 if 1 <= step <= 2 else 1           # weak 8th: prefer a real 2nd/3rd step
        return (tier, melodic, clear, persist, step, cons, contrary)

    return [pos for pos, _c in sorted(cands, key=key)]


def spin_bar_peer(
    *, fig_notes: list[RawNote], peer_base_pos: int, fig_is_upper: bool,
    peer_onsets: list[Fraction], bar_end: Fraction, metre: tuple[int, int],
    inst_low: int, inst_high: int, prev_pos: int | None, pos_midi: PosMidi,
    raised_pcs: frozenset[int] = frozenset(),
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
    notes + last pos.

    ``raised_pcs`` (the slot's raised natural pcs -- a chromaticised chord's leading tone) are
    EXCLUDED from every peer candidate. The peer used to leave them unread, on the reasoning that a
    moving line may pass THROUGH a leading tone (the speller raises it in step); operator ear
    2026-08-13 REFUTED that -- prelude/C/1000 bar 10 sustained the peer's contrary-motion PEAK on a
    natural C the chord raised to C#6 (planner_authority.md S12.7), which is an ARRIVAL on the
    tendency tone, not a pass-through. A sustained peer note is exposed exactly as the held drone is,
    so the peer now shares the drone's exclusion (spun_support): it never sounds the raised tone,
    and the line takes the diatonic chord tone instead. Empty (a diatonic slot) leaves the peer
    byte-identical."""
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
            inst_low=inst_low, inst_high=inst_high, pos_midi=pos_midi, prev_dir=prev_dir,
            raised_pcs=raised_pcs)
        pos: int = _first_parallel_free(
            ranked=ranked, onset=onset, dur=end - onset, prev_notes=notes,
            fig_objs=fig_objs, pos_midi=pos_midi)
        notes.append((onset, end - onset, pos_midi(pos), (pos % 7) + 1))
        prev_dir = 0 if prev is None else (pos > prev) - (pos < prev)
        prev = pos
    assert prev is not None, "a dialogue bar has no peer onset"
    return notes, prev
