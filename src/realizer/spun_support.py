"""The spun families' HELD support voice: one chord tone per strong beat, held between.

Split out of spun_cell (M008). This is the melody-and-accompaniment second
voice -- the slow line under (or over) the running figure -- as opposed to the moving
counter-line of spun_peer and the locked shadow of spun_parallel.

The support is IMPERFECT (a third or sixth) against the figure note sounding with it and
stays on its own side of the figure (below when the figure leads high, above when it
leads low), so the two lines never cross (L004). The all-imperfect preference is a
RANKING, not an invariant: when the clear/compass constraints leave no imperfect chord
tone the support takes a perfect one, and two such bars in a row plane. Every candidate
is therefore vetoed against the shared D013 authority
(spun_vertical._first_parallel_free) over the running figure -- and, given the
previous bar's closing notes (the SpunCarry, finding 0177), over the pair that STRADDLES
the bar line or the span seam as well.

Determinism (A005): every pitch is a function of the drawn cell and the grid; no RNG.
"""

from fractions import Fraction

from common.domain import Note
from register.skeleton import PosMidi
from realizer.spun_cell import _SUPPORT_OFFSETS, RawNote
from realizer.spun_vertical import (
    _FIG_V,
    _consonance_rank,
    _fig_sounding,
    _first_parallel_free,
    clears_the_figure,
    figure_clear_midi,
    on_own_side,
)

# The support voice's chord-tone offsets are searched an octave either side of its root
# base, so it can sit on the figure's side within compass.
_SUPPORT_OCTAVES: tuple[int, ...] = (-2, -1, 0, 1, 2)
# The support stays within this many diatonic positions (one octave) of its register SEAT
# (base_pos), so it cannot drift into the deep bass over a long descending-fifths sequence -- it
# re-octaves (an idiomatic octave reset) rather than plunging note-by-note and then leaping back
# at the next span seam. A PREFERENCE (not a hard filter): an out-of-band chord tone is still
# taken when the band + the clear/consonance constraints leave nothing in band.
_SUPPORT_BAND: int = 7


def _clearance_rank(*, midi: int, clear_midi: int, fig_is_upper: bool) -> int:
    """The HELD support's clearance rank: 0 preferred, 1 acceptable. SYMMETRIC since #0264.

    It was BASS-LED ONLY, on the premise that "a high figure over a slow bass is already a wide,
    idiomatic spacing and needs no extra gap", and that forcing the gap downward "would deepen
    every soprano-led bass" -- specifically that it demotes A3 under a figure topping at C4 and
    returns A2, a fifteenth down, "deepening the bass for nothing". That premise was reasoned
    from a bar constructed inside its own test and was never measured on a piece.

    Measured on three pieces (`prelude_fortspinnung` G/1000 and Dm/1000, `wtc_prelude` C/1000,
    30 bars, every soprano-led spun bar), bass-led-only against symmetric:

        piece            support min      support mean     tightest sustained pair
        fortspinnung G     38 -> 38        53.8 -> 53.6          2 -> 9 semitones
        fortspinnung Dm    38 -> 38        52.5 -> 52.2          7 -> 10
        wtc_prelude C      35 -> 35        45.2 -> 44.2          2 -> 8

    **No bass gets deeper.** The support's lowest note is identical in all three and its mean
    moves by a tenth of a semitone to a semitone. What moves is the TOP of the left hand
    (wtc_prelude 57 -> 52): the clearance does not push the bass down, it stops the bass riding
    UP into the figure -- which is Bob's own complaint, "already high for a left hand". The
    synthetic bar the old scoping reasoned from is real but unrepresentative: in a piece the
    compass and the seat put the candidates elsewhere.

    So the gap is what #0244 ruled -- a minor sixth, "the two parts stop being two things" below
    it -- and #0244 ruled it about the GAP, not about a direction. The direction scoping was an
    inference laid on top, and it is what left `prelude_fortspinnung` G/1000 bar 15 sounding the
    exact two semitones the blind ear then rejected."""
    return 0 if clears_the_figure(
        midi=midi, clear_midi=clear_midi, fig_is_upper=fig_is_upper) else 1


def _playable_leaps(
    *, cands: list[tuple[int, int]], prev_midi: int | None, max_leap: int | None,
    pos_midi: PosMidi,
) -> list[tuple[int, int]]:
    """*cands* reduced to those the carrying actuator can physically REACH from the previous
    support note (``Instrument.physical_max_leap``, the ceiling the checker's `physical_leap`
    fault enforces).

    The support ranks a clear candidate above a near one (``_clearance_rank``, the #0244 ruling)
    and ranks voice-leading LAST, so with a two-octave candidate window it could answer a
    clearance by leaping 25 semitones -- unplayable, and a hard fault. The generator must
    construct what is playable rather than let the checker find it afterwards (D010, D008); the
    ceiling is a PHYSICAL bound like the compass, not a preference (L003), so it filters rather
    than ranks.

    *prev_midi* is the previous support note's pitch, and it must survive the SPAN SEAM. Measured:
    with it taken from the within-span ``prev_pos`` alone, this filter is disabled on exactly the
    bar where it is needed -- ``prev_pos`` is per-span local state that resets to None at every
    span boundary, and all five unplayable leaps in the sweep were seam leaps, not within-span
    ones. `spin_bar_support` therefore falls back to the SpunCarry's closing note (finding 0177's
    seam context, already threaded for the D013 veto) when there is no within-span predecessor.

    Where NO candidate is reachable the full set is returned: the compass and the figure's own
    sweep have made the decision between them, and the checker then reports one unplayable leap
    rather than the generator asserting mid-piece (D015). Not a quality fallback (L021) -- there
    is no better-sounding option being declined, there is no reachable option at all."""
    if max_leap is None or prev_midi is None:
        return cands
    reachable: list[tuple[int, int]] = [
        c for c in cands if abs(pos_midi(c[0]) - prev_midi) <= max_leap]
    return reachable or cands


def _ranked_support_positions(
    *, fig_midi: int, clear_midi: int, base_pos: int, fig_is_upper: bool,
    prev_pos: int | None, inst_low: int, inst_high: int, pos_midi: PosMidi,
    raised_pcs: frozenset[int] = frozenset(), max_leap: int | None = None,
    prev_midi: int | None = None, want: frozenset[int] = frozenset(),
    state_root: bool = False,
) -> list[int]:
    """The support's candidate chord-tone positions on its side of the figure -- below the figure's
    whole-bar RANGE when the figure leads high, above it when it leads low (*clear_midi* is that bar
    extreme) -- so the two lines never CROSS (L004) however far the figure's rotation sweeps, RANKED
    best-first: a true IMPERFECT CONSONANCE (a third/sixth, any octave -- never a tritone/second/
    seventh) against *fig_midi* first, then a minor sixth clear of that bar extreme rather than
    hugging it (``_clearance_rank``, either direction since #0264), then near the register
    seat, then the root, then voice-led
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
            if not on_own_side(midi=m, clear_midi=clear_midi, fig_is_upper=fig_is_upper):
                continue
            if m % 12 in raised_pcs:            # never drone on an applied-dominant leading tone
                continue
            cands.append((pos, _consonance_rank(fig_midi - m)))
    cands = _playable_leaps(
        cands=cands, prev_midi=prev_midi, max_leap=max_leap, pos_midi=pos_midi)
    assert cands, (
        f"no support chord tone fits {'below' if fig_is_upper else 'above'} the figure "
        f"range (clear {clear_midi}) in [{inst_low}, {inst_high}] on base {base_pos} -- "
        f"the drawn cell's rotation leaves the support no room; narrow the rotation or "
        f"widen the seat in spun_gesture"
    )
    target: int = prev_pos if prev_pos is not None else base_pos
    # The pin is owed only when the FIGURE does not itself state the root this beat: its precise
    # condition is "the figure's sounding pitch-class is not the root", not the `fig_is_upper` proxy
    # the caller uses. Where the figure already sounds the root (a cadential bass, a root-opening
    # figure), forcing the low voice onto it too collapses the two voices into a unison/octave
    # (voice_unison, #0325) -- so the pin stands down, the figure having already discharged it.
    owe_root: bool = state_root and (fig_midi % 12) != (pos_midi(base_pos) % 12)  # lawcheck: L028 midi -> pitch class
    ranked: list[tuple[int, int]] = sorted(cands, key=lambda ps: (
        # The PINNED root, top when this voice owes the slot's root statement (the RootPin,
        # docs/Tier3_Design/root_pin.md): an upper-led figure opens on its THIRD, so the running
        # voices leave the root to this held support, and Bach never omits it (0.00% over 23,470
        # strict-2-voice windows). Owed only on the slot anchor (``state_root``, the caller's j==0)
        # AND only where the figure is not already on the root -- so a support on the root is a
        # 3rd/10th against the figure's third, an imperfect consonance, never a unison. ``base_pos``
        # is this voice's root seat, so a diatonic-octave of it IS the root. Constant 1 when not
        # owed, leaving the sort below byte-identical.
        0 if (owe_root and (ps[0] - base_pos) % 7 == 0) else 1,  # lawcheck: L028 diatonic-octave of the root seat
        ps[1],                                          # an imperfect consonance first
        _clearance_rank(midi=pos_midi(ps[0]), clear_midi=clear_midi,
                        fig_is_upper=fig_is_upper),                 # then clear of the churn
        # then a mandatory QUALITY TONE (a dim/aug 5th or 7th) the figure did not reach this bar:
        # `want` is the still-unstated set, so the held support completes a diminished/altered chord
        # the two moving voices left rootless-of-quality (a bare A+C over a vii-dim states no dim 5th
        # -- #0329 sub-case 3). Ranked UNDER the metric safety (a consonant support, clear of the
        # figure) and OVER the seat/root/line, mirroring the dialogue peer's `states_want`. Empty on
        # a triad (and off the elaborate path), so the term is a constant and the sort byte-identical.
        0 if (pos_midi(ps[0]) % 12) in want else 1,  # lawcheck: L028 midi -> pitch class
        0 if abs(ps[0] - base_pos) <= _SUPPORT_BAND else 1,  # then stay near the register seat
        0 if (ps[0] - base_pos) % 7 == 0 else 1,        # then the root
        abs(ps[0] - target),                            # then voice-led (stepwise)
    ))
    return [pos for pos, _c in ranked]


def spin_bar_support(
    *, fig_notes: list[RawNote], sup_base_pos: int, fig_is_upper: bool,
    strong_onsets: list[Fraction], bar_end: Fraction, inst_low: int, inst_high: int,
    prev_pos: int | None, pos_midi: PosMidi, raised_pcs: frozenset[int] = frozenset(),
    prev_fig: tuple[Note, ...] = (), prev_sup: tuple[Note, ...] = (),
    max_leap: int | None = None,
) -> tuple[list[RawNote], int]:
    """One bar's support voice: a chord tone per strong beat, held to the next strong beat (or the
    bar line), imperfect against the figure sounding with it AND vetoed against D013 parallels with
    the running figure -- the held support consults the shared find_pair_parallels authority (L017),
    exactly like the moving peer, so a sustained support over a descending spin cannot slide into
    hidden octaves/fifths (#0163 class 1). ``raised_pcs`` (the slot's applied-dominant leading tone)
    is kept out of the drone (see _ranked_support_positions). Returns the notes and the last support
    position (threaded to the next bar for voice-leading).

    ``prev_fig`` / ``prev_sup`` are the PREVIOUS bar's (or span's) closing figure and support notes,
    the SpunCarry the span renderer threads. They SEED the detector's two lines, so a support that
    would plane into a parallel fifth ONE BAR apart is vetoed at source instead of reaching the
    whole-piece checker (finding 0177). Empty (the default) restores the within-bar reading."""
    notes: list[RawNote] = []
    prev: int | None = prev_pos
    # The figure's whole-bar extreme the support must clear so the lines never cross
    # (L004): its LOWEST note when the figure leads high, its HIGHEST when it leads low.
    clear_midi: int = figure_clear_midi(fig_notes=fig_notes, fig_is_upper=fig_is_upper)
    fig_objs: list[Note] = list(prev_fig) + [
        Note(pitch=m, onset=o, duration=d, voice=_FIG_V, degree=0) for o, d, m, _g in fig_notes]
    for j, onset in enumerate(strong_onsets):
        end: Fraction = strong_onsets[j + 1] if j + 1 < len(strong_onsets) else bar_end
        ranked: list[int] = _ranked_support_positions(
            fig_midi=_fig_sounding(fig_notes=fig_notes, onset=onset),
            clear_midi=clear_midi, base_pos=sup_base_pos, fig_is_upper=fig_is_upper,
            prev_pos=prev, inst_low=inst_low, inst_high=inst_high, pos_midi=pos_midi,
            raised_pcs=raised_pcs, max_leap=max_leap,
            # Honour the RootPin on the slot ANCHOR only: an upper-led figure opens on its third,
            # so this held low voice owes the root at the bar's first strong beat, where that
            # opening third makes the root a consonant 3rd/10th (spun_support docstring, root_pin.md).
            state_root=(fig_is_upper and j == 0),
            # The leap ceiling must survive the SPAN SEAM: `prev` is None on a span's first bar,
            # so without the carry's closing note the filter is off exactly where every measured
            # unplayable leap sat (finding 0177 already threads this context for D013).
            prev_midi=(pos_midi(prev) if prev is not None
                       else (prev_sup[-1].pitch if prev_sup else None)))
        pos: int = _first_parallel_free(
            ranked=ranked, onset=onset, dur=end - onset, prev_notes=notes,
            fig_objs=fig_objs, pos_midi=pos_midi, seed_objs=prev_sup)
        notes.append((onset, end - onset, pos_midi(pos), (pos % 7) + 1))
        prev = pos
    assert prev is not None, "a spun-gesture bar has no strong beat to support"
    return notes, prev
