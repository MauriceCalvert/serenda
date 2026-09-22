"""The spun dialogue's MOVING peer counter-line: a second voice that runs near the
figure's own density and interlocks with it, instead of holding under it.

Split out of spun_cell (M008). Where spun_support holds one chord
tone per strong beat (melody + accompaniment), the peer attacks on its own per-bar rhythm
pattern, steps by 2nds and 3rds within a register band, prefers CONTRARY motion to the
figure, and admits stepwise passing tones on weak 8ths -- free two-part counterpoint.

It stays on its own side of the figure (L004) and every candidate is vetoed by the shared
D013 authority (spun_vertical._first_parallel_free), so a sustained peer note
over the moving figure cannot slide into hidden octaves/fifths.

Determinism (A005): the peer's rhythm is DRAWN in the planner -- one per-piece density off the
mined population -- and REALISED here as a pure function of that density, the bar's figure and
the metre's mined slot-weight profile (V001), never by render-time RNG.

On a HAND-OVER bar (its successor spun span rides the figure in the OTHER voice, stamped as
``PeerBarGrammar.handover_bars``) the peer carries ONE seam gesture (#0333 Part 2): its FINAL
onset leans toward the next bar's PLANNED figure entry, because the peer BECOMES that figure and
leads its close into its own register -- Bach's prelude seam-rise. It reads a planned target
(``register_targets``), never a rendered pitch (L025), and ranks UNDER the safety keys, so it
only ever chooses which SAFE octave to approach by. Off a hand-over bar the term is absent and
the peer is byte-identical.
"""

from fractions import Fraction

from common.domain import Note, RootPin
from register.skeleton import PosMidi
from realizer.spun_cell import RawNote
from realizer.spun_peer_change import change_rank
from realizer.spun_request import owes_root
from realizer.spun_vertical import (
    DISSONANT_RANK,
    _FIG_V,
    _consonance_rank,
    _fig_sounding,
    _first_parallel_free,
    clears_the_figure,
    figure_clear_midi,
    on_own_side,
)
from theory.metre import is_strong_beat_onset

# The peer attacks on the bar-relative 16th grid the mined metre profile is measured on
# (extract_peer_rhythm._SLOT): slot i is the onset at bar_start + i * _SLOT.
_SLOT: Fraction = Fraction(1, 16)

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


def peer_onsets_in_bar(
    *, bar_start: Fraction, bar_end: Fraction, metre: tuple[int, int],
    fig_notes: list[RawNote], pattern: tuple[int, ...], rates: tuple[float, ...],
) -> list[Fraction]:
    """The peer voice's onsets across one bar, from the planner's STOCHASTIC per-bar draw rather
    than an authored shape (peer_rhythm_grammar.md, ruling 2026-08-14; the old `_PEER_SHAPE_CYCLE`
    on a 7-bar clock at `_peer_step`'s 8th floor is gone).

    `pattern` is this bar's drawn 16th slots -- an independent weighted coin per slot, thrown in
    the planner (A005), so EVERY bar's rhythm differs (the corpus's bar-to-bar variance) and the
    peer runs at the corpus's ABSOLUTE per-slot rate. That absolute rate is SPARSER than a dense
    running figure, so the peer CONTRASTS it (a real two-voice texture) instead of doubling it --
    the fault the fraction-of-figure draw made audible (operator ear 2026-08-14, "one rhythm
    repeated ad nauseam"). `rates[i]` is slot i's corpus attack rate, kept only to prioritise the
    cap below.

    Two figure-dependent bounds are applied here (they need this bar's figure, which the planner
    draw is blind to). It ARTICULATES THE METRE: every figure onset on a STRONG beat is a
    MANDATORY peer attack (R015), so a sustained peer note never ties across an accent the figure
    moved under. And the peer NEVER out-moves the figure (`<= figure onsets`): where a sparse
    figure would be out-run, the drawn slots are trimmed lowest-rate-first to fit. A note is held
    to its next onset."""
    fig_onsets: list[Fraction] = sorted(
        {o for o, _d, _m, _g in fig_notes if bar_start <= o < bar_end})
    if not fig_onsets:
        return [bar_start]
    assert len(rates) * _SLOT == bar_end - bar_start, (
        f"the peer profile has {len(rates)} slots but the bar spans "
        f"{(bar_end - bar_start) / _SLOT} sixteenths; the drawn grammar's metre disagrees with "
        f"the bar it is realising. Fix the planner's metre lookup, never the grid here.")
    # Mandatory: re-attack every figure onset on a strong beat (R015 metre articulation).
    onsets: set[Fraction] = {o for o in fig_onsets if is_strong_beat_onset(o, metre)}
    # Add the planner's drawn slots, highest-rate first, until the peer would out-move the figure
    # (the trim only bites when a sparse figure is fewer than the drawn slots -- rare).
    for slot in sorted(pattern, key=lambda s: (-rates[s], s)):
        if len(onsets) >= len(fig_onsets):
            break
        onsets.add(bar_start + slot * _SLOT)
    assert len(onsets) <= len(fig_onsets), (
        f"the peer drew {len(onsets)} onsets against a figure of {len(fig_onsets)}: the "
        f"accompaniment is out-moving the melody. The mandatory accents are figure onsets and "
        f"the drawn slots stop at the figure's count, so an exceedance means the grammar was "
        f"looked up against a different bar than the notes came from.")
    return sorted(onsets) or [bar_start]


def _fig_dir_at(*, fig_notes: list[RawNote], onset: Fraction, prev_onset: "Fraction | None") -> int:
    """The figure's melodic DIRECTION across [prev_onset, onset]: +1 rising, -1 falling,
    0 level/unknown -- the sign the peer is asked to move OPPOSITE to (contrary motion)."""
    if prev_onset is None:
        return 0
    then: int = _fig_sounding(fig_notes=fig_notes, onset=prev_onset)
    now: int = _fig_sounding(fig_notes=fig_notes, onset=onset)
    return (now > then) - (now < then)


def _band_candidates(
    *, fig_midi: int, clear_midi: int, base_pos: int, fig_is_upper: bool,
    inst_low: int, inst_high: int, pos_midi: PosMidi, raised_pcs: frozenset[int],
) -> list[tuple[int, int]]:
    """Every diatonic position in the peer's whole register band (`_PEER_BAND`, an octave either
    side of the seat, #0278 -- not a 6th of the previous note), on the peer's own side of the
    figure and in compass, each paired with its consonance rank against the figure. A to-be-raised
    chromatic (an applied dominant's leading tone) is excluded (the drone/peer exclusion). The
    near-a-6th preference is a ranked tier in the caller, so the wider band is only the fallback
    tail `_first_parallel_free` walks onto. Falls back to the seat when the band is wholly
    off-side/out-of-compass."""
    cands: list[tuple[int, int]] = []
    for pos in range(base_pos - _PEER_BAND, base_pos + _PEER_BAND + 1):
        m: int = pos_midi(pos)
        if m < inst_low or m > inst_high or not on_own_side(
                midi=m, clear_midi=clear_midi, fig_is_upper=fig_is_upper):
            continue
        if m % 12 in raised_pcs:  # lawcheck: L028 m % 12 reduces a MIDI note to its pitch class
            continue
        cands.append((pos, _consonance_rank(fig_midi - m)))
    return cands or [(base_pos, _consonance_rank(fig_midi - pos_midi(base_pos)))]


def _ranked_peer_positions(
    *, fig_midi: int, clear_midi: int, base_pos: int, fig_is_upper: bool,
    prev_pos: int | None, fig_dir: int, is_strong: bool, states_root: bool,
    inst_low: int, inst_high: int, pos_midi: PosMidi, prev_dir: int = 0,
    raised_pcs: frozenset[int] = frozenset(), want: frozenset[int] = frozenset(),
    approach_midi: int | None = None, window: "tuple[int, int] | None" = None,
    change_pcs: frozenset[int] = frozenset(),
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

    **On the PINNED onset -- the bar-starting window's first, when the peer is the plan's root
    voice -- it states the chord's ROOT IN ITS OWN REGISTER** -- the functional bass, added
    2026-08-05 (campaign section 5.15); ``states_root`` is that pin, resolved once by the span
    renderer and read here, never re-derived from a register name (#0381, D011). This ranking had no
    root term at all, so the bass took whichever chord tone voice-led most smoothly and the
    engine's harmony was heard permanently inverted: the lowest sounding voice stated the planned
    root on 1.7% of bars, which is Bob's blind "functional support is absent throughout, which is
    why no interior arrival is audible".

    Two keys, in this order, and the second exists because the first alone spawned a fault. `root`
    sits UNDER the two safety keys (no strong-beat CLASH with the figure, clear of it) and over the
    melodic tie-breaks, so it can never buy a bass note by admitting a strong-beat clash. `seat`
    then picks WHICH octave of that root: the one nearest `base_pos`, the bass's own seat for this
    bar. Ranking roots by distance to the PREVIOUS note instead let the line climb to whichever
    octave voice-led most cheaply and stay there -- the right pitch class in the wrong register,
    measured at 4.1% -> 23.9% of bars sitting at G3 or above. Both apply to the PINNED onset
    ONLY, leaving the rest of the bar the free counter-line it was.

    **The safety key is a CLASH, not a consonance ranking (#0415, 2026-09-23).** It was ``cons``,
    the three-way rank (imperfect 0, perfect 1, dissonant 2), and that ranked the root UNDER every
    third and sixth whenever the root made a PERFECT interval with the figure. Under a figure
    opening on its third that never happened -- the root is a third or sixth below it -- which is
    why the upper figure was hard-set to the third (2026-08-05: on the root, the bass root was an
    octave and lost). Once the figure's anchor is re-voiced (`planner.figure_anchor_line`, operator
    ruling 2026-09-22) it opens on the FIFTH too, the root is a perfect fifth under it, and the peer
    stated the root in 0 of 88 such bars -- a non-chord sixth below the figure in 83 of them. So
    only a DISSONANCE outranks the root; perfect-against-imperfect is a preference UNDER it, among
    the non-roots. Where the figure opens on its third the root is imperfect and wins exactly as it
    did; the one other reorder is that, where no clear root exists, a CLEAR perfect interval now
    beats an unclear imperfect one (the #0264 clearance before consonance colour).

    This is not #0404's refuted ``bar_change_rank``. That added a chord-membership term to the
    UNPINNED whole-bar onset of a BASS-led span (``peer.free``, which no pin reaches) and moved it
    over or under the REGISTER keys (``tier``, ``in_window``) -- over them it bought the chord with
    a 21-semitone lurch, under them it was inert. This adds no term and moves no register key: it
    swaps two keys this pinned branch already had, so the root's OCTAVE is still chosen by ``seat``
    (the bass's own register seat, 2026-08-05) and ``tier`` stays where #0329 put it; and it acts
    only where the plan already owes the root (#0381) -- it keeps a ruled obligation working under
    a new figure opening, it does not raise the root rate past what the pin already asked for.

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
    threaded and the first onset of each bar keeps its free choice.

    ``change_pcs`` (non-empty only for the first onset of a chord window that starts INSIDE the bar, the
    half-bar clock) makes that onset a LINE onset onto the new chord, not a second downbeat: no root
    obligation, no melodic tritone, a tone of the window's chord reached by a second or a third
    (`spun_peer_change.change_rank`; prelude_break_plan.md S5.3 B3 refit (f)). Empty everywhere else, so
    every other onset ranks byte-identically."""
    prev: int = prev_pos if prev_pos is not None else base_pos
    cands: list[tuple[int, int]] = _band_candidates(
        fig_midi=fig_midi, clear_midi=clear_midi, base_pos=base_pos, fig_is_upper=fig_is_upper,
        inst_low=inst_low, inst_high=inst_high, pos_midi=pos_midi, raised_pcs=raised_pcs)

    def peer_dir(pos: int) -> int:
        return (pos > prev) - (pos < prev)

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
        root: int = 0 if (pos - base_pos) % 7 == 0 else 1  # lawcheck: L028 diatonic-octave residue: a root is any 7-position octave of the seat
        # State a mandatory quality tone (a 7th or dim/aug 5th) the figure did not reach this bar:
        # `want` is the still-unstated set, so this term is the harmonic obligation the checker holds
        # beyond the root -- ranked UNDER the metric safety (a consonant strong beat, clear of the
        # figure) and OVER the melodic line, mirroring the downbeat root. `want` is EMPTY on a triad
        # (and off the elaborate path), so the term is a constant 1 and the sort is byte-identical.
        states_want: int = 0 if (pos_midi(pos) % 12) in want else 1  # lawcheck: L028 midi -> pitch class
        # Clear of the figure's bar EXTREME by the ruled gap, not merely above/below it (#0264).
        # Every peer note sustains to the next peer onset -- an 8th over a 16th figure -- so a
        # peer sitting just past the extreme is the sustained collision the ear rejected, not a
        # passing brush. It ranks under the metric primary and over the melodic tie-breaks: the
        # texture's job (a consonant strong beat, a stepwise weak one) still comes first.
        clear: int = 0 if clears_the_figure(
            midi=pos_midi(pos), clear_midi=clear_midi, fig_is_upper=fig_is_upper) else 1
        # Seam APPROACH (#0333 Part 2): on the FINAL onset of a hand-over bar, lean toward the next
        # bar's PLANNED figure entry -- the peer becomes that figure, so it leads its close INTO its
        # own entry (Bach's prelude seam-rise). Raw distance (the `seat` precedent), ranked under the
        # safety+obligation keys and over the melodic line, so it chooses WHICH safe stepwise octave
        # to approach by -- never a clash, collision, or a swallowed quality tone. 0 (unset -- every
        # non-final onset and non-hand-over bar) is a constant, so the sort is byte-identical there.
        approach: int = abs(pos_midi(pos) - approach_midi) if approach_midi is not None else 0
        # In the SCRIPTED register window (register_authority_specs.md S13.7): a RANKED preference,
        # not a hard bound -- ranked UNDER the safety keys (a consonant strong beat, clear of the
        # figure) and OVER the melodic line, so the peer stays in the planned register (the owed-ears
        # Bb/15 seam) but the parallel veto (_first_parallel_free, applied after) still walks OUT of
        # it when every in-window candidate parallels (a wider leap beats a parallel perfect, #0278).
        # 0 (unset -- off the scripted path) is a constant, so the sort is byte-identical there.
        in_window: int = 0 if (window is None or window[0] <= pos_midi(pos) <= window[1]) else 1
        if states_root:   # the plan pinned this onset's root to THIS voice (the functional bass)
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
            # ROOT ABOVE TIER (#0329 sub-case 2). `tier` (the near-a-6th step window) was the
            # OUTERMOST key, so where the chord root sat more than a 6th from the previous bass note
            # it took tier=1 and lost to a closer chord tone -- defeating the very root obligation
            # this branch exists for (seed 8 b15: VII/F, root F a wide step below, so the bass took
            # the fifth C and, the figure missing F too, the root went unstated). The docstring's own
            # rule is "a travelling line must not pull the bass off its root"; the step tier is that
            # line's preference and must not either. cons/clear stay first (never a strong-beat clash
            # or a collision), then the root, then tier as a MILD tie-break among equal-root octaves
            # (the near band before the fallback tail, #0278). A wide leap to the root is bounded by
            # `_playable` and vetoed by `_first_parallel_free`, both AFTER this ranking, so lifting
            # the root over the step window cannot buy an unplayable or parallel bass.
            clash: int = 1 if cons == DISSONANT_RANK else 0   # a strong-beat clash is never bought
            return (clash, clear, root, cons, tier, approach, seat, step,
                    contrary)  # functional bass: ROOT, in register, whatever consonance it makes
        # Continue the peer's OWN line before minimising the interval: a reversal back onto the
        # note just left is what the old key preferred, and it is the two-pitch metronome.
        persist: int = 0 if (prev_dir != 0 and peer_dir(pos) == prev_dir) else 1
        if change_pcs:   # a chord change inside the bar: a line onset onto the new chord (B3 refit)
            return change_rank(pos=pos, prev=prev, pos_midi=pos_midi, chord_pcs=change_pcs, cons=cons,
                               clear=clear, tier=tier, in_window=in_window, states_want=states_want,
                               approach=approach, persist=persist, contrary=contrary)
        if is_strong:
            return (tier, cons, clear, in_window, states_want, approach, persist, step, contrary)  # consonant + clear, then in-window, then the quality tone, seam, line
        melodic: int = 0 if 1 <= step <= 2 else 1           # weak 8th: prefer a real 2nd/3rd step
        return (tier, melodic, clear, in_window, states_want, approach, persist, step, cons, contrary)

    return [pos for pos, _c in sorted(cands, key=key)]


def spin_bar_peer(
    *, fig_notes: list[RawNote], peer_base_pos: int, fig_is_upper: bool,
    peer_onsets: list[Fraction], bar_end: Fraction, metre: tuple[int, int],
    inst_low: int, inst_high: int, prev_pos: int | None, pos_midi: PosMidi,
    root_pin: "RootPin | None", raised_pcs: frozenset[int] = frozenset(),
    quality_pcs: frozenset[int] = frozenset(),
    approach_midi: int | None = None, window: "tuple[int, int] | None" = None,
    change_pcs: frozenset[int] = frozenset(),
) -> tuple[list[RawNote], int]:
    """One bar's PEER voice for the dialogue texture: a moving melodic line, one note per peer
    onset -- so the second voice runs near the figure's DRAWN density and interlocks with it,
    instead of a drone. Each note SUSTAINS to its next onset (operator ear 2026-07-15). Every
    candidate is parallel-vetoed by the checker's OWN D013 authority (find_pair_parallels,
    sustain-aware, _first_parallel_free) -- the SAME single source of truth every other generator
    uses (L017), so a sustained note over the moving figure cannot slide into hidden
    octaves/fifths. The PINNED onset states the chord's ROOT (``root_pin``, the
    plan's own functional bass, 2026-08-05); other strong beats land on chord tones
    consonant with the figure; weak 8ths admit stepwise passing tones; the line never crosses the
    figure. Returns the notes + last pos.

    ``raised_pcs`` (the slot's raised natural pcs -- a chromaticised chord's leading tone) are
    EXCLUDED from every peer candidate. The peer used to leave them unread, on the reasoning that a
    moving line may pass THROUGH a leading tone (the speller raises it in step); operator ear
    2026-08-13 REFUTED that -- prelude/C/1000 bar 10 sustained the peer's contrary-motion PEAK on a
    natural C the chord raised to C#6 (planner_authority.md S12.7), which is an ARRIVAL on the
    tendency tone, not a pass-through. A sustained peer note is exposed exactly as the held drone is,
    so the peer now shares the drone's exclusion (spun_support): it never sounds the raised tone,
    and the line takes the diatonic chord tone instead. Empty (a diatonic slot) leaves the peer
    byte-identical.

    ``change_pcs`` is the chord of a window that starts INSIDE the bar (the half-bar clock): its first
    onset is then a line onset onto that chord, not the bar's downbeat (`_ranked_peer_positions`).
    Empty for a window that starts the bar, which ranks exactly as before.

    ``root_pin`` is the PLAN's root statement for this window's peer, or None where it owes none
    (#0381). The moving peer's rule is stamped as "only a window that STARTS its bar", which is
    exactly what the B3 refit's ``change_pcs`` test used to say inline, so a mid-bar window arrives
    with no pin and its first onset stays a line onset."""
    notes: list[RawNote] = []
    prev: int | None = prev_pos
    # The peer's own direction, restarted each bar so no cross-bar state is threaded: the first
    # onset of a bar chooses freely and the rest of the bar continues the line it starts.
    prev_dir: int = 0
    clear_midi: int = figure_clear_midi(fig_notes=fig_notes, fig_is_upper=fig_is_upper)
    fig_objs: list[Note] = [
        Note(pitch=m, onset=o, duration=d, voice=_FIG_V, degree=0) for o, d, m, _g in fig_notes]
    # The mandatory quality tones (7th, dim/aug 5th) the FIGURE did not sound this bar: what the peer
    # is biased to reach for so a planned seventh/altered chord is actually heard. `want` shrinks as
    # the peer states them, so it grabs each once and no more (a doubled 7th is not the goal). Empty
    # on a triad / off the elaborate path, so the peer is byte-unchanged there.
    want: set[int] = set(quality_pcs) - {m % 12 for _o, _d, m, _g in fig_notes}  # lawcheck: L028 midi -> pitch class
    for j, onset in enumerate(peer_onsets):
        end: Fraction = peer_onsets[j + 1] if j + 1 < len(peer_onsets) else bar_end
        prev_onset: "Fraction | None" = peer_onsets[j - 1] if j > 0 else None
        ranked: list[int] = _ranked_peer_positions(
            fig_midi=_fig_sounding(fig_notes=fig_notes, onset=onset), clear_midi=clear_midi,
            base_pos=peer_base_pos, fig_is_upper=fig_is_upper, prev_pos=prev,
            fig_dir=_fig_dir_at(fig_notes=fig_notes, onset=onset, prev_onset=prev_onset),
            is_strong=is_strong_beat_onset(onset, metre),
            states_root=owes_root(pin=root_pin, onset_index=j),
            inst_low=inst_low, inst_high=inst_high, pos_midi=pos_midi, prev_dir=prev_dir,
            raised_pcs=raised_pcs, want=frozenset(want),
            approach_midi=approach_midi if j == len(peer_onsets) - 1 else None, window=window,
            change_pcs=change_pcs if j == 0 else frozenset())
        pos: int = _first_parallel_free(
            ranked=ranked, onset=onset, dur=end - onset, prev_notes=notes,
            fig_objs=fig_objs, pos_midi=pos_midi)
        notes.append((onset, end - onset, pos_midi(pos), (pos % 7) + 1))
        want.discard(pos_midi(pos) % 12)   # a quality tone now stated -- do not chase it again
        prev_dir = 0 if prev is None else (pos > prev) - (pos < prev)
        prev = pos
    assert prev is not None, "a dialogue bar has no peer onset"
    return notes, prev
