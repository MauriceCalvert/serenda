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
(spun_vertical.parallel_veto) over the running figure -- and, seeded with the window's two tails
(``prev_runner`` / ``prev_second``, finding 0177), over the pair that STRADDLES the bar line or the span seam as
well, so a support that would plane into a parallel fifth one bar apart is vetoed at source.

The family as per-onset functions (docs/Tier3_Design/figure_memory.md S6): its onsets are ``window_strikes`` (its
strong beats and its own start), its per-onset context ``spun_vertical.sustained_onset`` (each strike held to the
next), its candidates ``support_candidates``, its order ``support_ordered`` (over ``_ranked_support_positions``,
which the leaping bass and the suspension rank with too) and its state ``SupportState`` with ``support_start`` /
``support_advance``: the previous strike and the window's QUALITY WANT -- the quality tones its figure did not sound
(`spun_request.unstated_quality`), shrinking as the support states them, the peer's and the suspension's rule
(figure_memory.md S8.6, M1h). The leaping bass and the suspension thread ``HeldState`` (``held_start`` /
``held_advance``). Fill 2 walks them (`planner.spun_line_families`): G is the line kernel's greedy walk, the
window's first strike stating the PLAN's pinned root (#0381).

Determinism (A005): every pitch is a function of the drawn cell and the grid; no RNG.
"""

from dataclasses import dataclass

from common.constants import DIATONIC_DEGREE_COUNT
from realizer.spun_cell import _SUPPORT_OFFSETS
from realizer.spun_request import SpunOnset, SpunWindow, unstated_quality
from realizer.spun_vertical import _consonance_rank, clears_the_figure, on_own_side

# The support voice's chord-tone offsets are searched an octave either side of its root
# base, so it can sit on the figure's side within compass.
_SUPPORT_OCTAVES: tuple[int, ...] = (-2, -1, 0, 1, 2)
# The support stays within this many diatonic positions (one octave) of its register SEAT
# (base_pos), so it cannot drift into the deep bass over a long descending-fifths sequence -- it
# re-octaves (an idiomatic octave reset) rather than plunging note-by-note and then leaping back
# at the next span seam. A PREFERENCE (not a hard filter): an out-of-band chord tone is still
# taken when the band + the clear/consonance constraints leave nothing in band.
_SUPPORT_BAND: int = 7


@dataclass(frozen=True)
class HeldState:
    """The leaping bass's and the suspension's ranker state: its previous position, None at a span start (it then
    ranks from its seat, and the leaping bass's first strike has no move class). They thread nothing else."""
    prev_pos: int | None


@dataclass(frozen=True)
class SupportState:
    """The held SUPPORT's ranker state: its previous position (None at a span start) and ``want``, the window's
    quality tones neither its figure nor its own strikes have stated yet (M1h)."""
    prev_pos: int | None
    want: frozenset[int]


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


def support_candidates(onset: SpunOnset) -> list[int]:
    """The support's candidate chord-tone positions at *onset*: every chord-tone offset in every searched octave of
    the seat, in compass, on the support's
    own side of the figure's window extreme (L004), and never on an APPLIED DOMINANT's leading tone (a raised pc):
    a tendency tone must resolve UP in the active figure, not drone in the slow voice (corpus 2026-07-20, agent D's
    guide-tone pair), and excluding it removes the false relation the drone's natural form would make against the
    figure's raised form (R014) -- fixed at the SOURCE, not by a spelling patch. Empty raised pcs (a diatonic slot)
    leave the set byte-identical. Refused where nothing fits."""
    window = onset.window
    seat = window.seat
    cands: list[int] = []
    for o in _SUPPORT_OFFSETS:
        for oc in _SUPPORT_OCTAVES:
            pos: int = seat.base_pos + o + DIATONIC_DEGREE_COUNT * oc
            m: int = seat.pos_midi(pos)
            if m < seat.compass[0] or m > seat.compass[1]:
                continue
            if not on_own_side(midi=m, clear_midi=window.clear_midi, fig_is_upper=window.runner_above):
                continue
            if m % 12 in window.chord.raised_pcs:  # lawcheck: L028 midi -> pitch class
                continue
            cands.append(pos)
    assert cands, (
        f"no support chord tone fits {'below' if window.runner_above else 'above'} the figure "
        f"range (clear {window.clear_midi}) in [{seat.compass[0]}, {seat.compass[1]}] on base {seat.base_pos} -- "
        f"the drawn cell's rotation leaves the support no room; narrow the rotation or "
        f"widen the seat in spun_gesture"
    )
    return cands


def _ranked_support_positions(*, onset: SpunOnset, prev_pos: int | None, want: frozenset[int]) -> list[int]:
    """The support's candidates (`support_candidates`) RANKED best-first by `support_key`, voice-led from *prev_pos*
    (else the seat). The walk then takes the first candidate that adds no D013 parallel against the running figure
    (find_pair_parallels), so the held support cannot slide into hidden octaves/fifths over a descending spin (#0163
    class 1). Register spacing does NOT gate -- a low bass-migrated figure under a high slow voice is a wide,
    idiomatic spacing."""
    target: int = prev_pos if prev_pos is not None else onset.window.seat.base_pos
    return sorted(support_candidates(onset),
                  key=lambda pos: support_key(onset=onset, pos=pos, target=target, want=want))


def support_key(*, onset: SpunOnset, pos: int, target: int, want: frozenset[int]) -> tuple[int, ...]:
    """The held support's ranker key for candidate *pos* at *onset* -- its ONE home (L017), which the support, the
    leaping bass and the suspension sort by and the line kernel's held prefix cuts (`planner.spun_line_families`):
    the pinned root where this voice owes it, then a true IMPERFECT CONSONANCE (a third/sixth, any octave -- never a
    tritone/second/seventh) against the figure note, then a minor sixth clear of the window extreme rather than
    hugging it (``_clearance_rank``, either direction since #0264), then a quality tone still in *want*, then near the
    register seat, then the root, then voice-led (nearest *target*)."""
    window = onset.window
    seat = window.seat
    base_pos, pos_midi = seat.base_pos, seat.pos_midi
    # The pin is owed only when the FIGURE does not itself state the root this beat: its precise
    # condition is "the figure's sounding pitch-class is not the root", not the register proxy the
    # plan's pin answers. Where the figure already sounds the root (a cadential bass, a root-opening
    # figure), forcing the low voice onto it too collapses the two voices into a unison/octave
    # (voice_unison, #0325) -- so the pin stands down, the figure having already discharged it.
    owe_root: bool = onset.states_root and (onset.fig_midi % 12) != (pos_midi(base_pos) % 12)  # lawcheck: L028 midi -> pitch class
    return (
        # The PINNED root, top when this voice owes the slot's root statement (the RootPin,
        # docs/Tier3_Design/root_pin.md): an upper-led figure opens on its THIRD, so the running
        # voices leave the root to this held support, and Bach never omits it (0.00% over 23,470
        # strict-2-voice windows). Owed only on the slot anchor (``states_root``, the window's first onset)
        # AND only where the figure is not already on the root -- so a support on the root is a
        # 3rd/10th against the figure's third, an imperfect consonance, never a unison. ``base_pos``
        # is this voice's root seat, so a diatonic-octave of it IS the root. Constant 1 when not
        # owed, leaving the sort below byte-identical. ``states_root`` is the PLAN's pin read
        # through ``owes_root``, never a register test re-derived here (#0381).
        0 if (owe_root and (pos - base_pos) % DIATONIC_DEGREE_COUNT == 0) else 1,  # lawcheck: L028 diatonic-octave of the root seat
        _consonance_rank(onset.fig_midi - pos_midi(pos)),   # an imperfect consonance first
        _clearance_rank(midi=pos_midi(pos), clear_midi=window.clear_midi,
                        fig_is_upper=window.runner_above),          # then clear of the churn
        # then a mandatory QUALITY TONE (a dim/aug 5th or 7th) the figure did not reach this window:
        # `want` is the still-unstated set, so the held support completes a diminished/altered chord
        # the two moving voices left rootless-of-quality (a bare A+C over a vii-dim states no dim 5th
        # -- #0329 sub-case 3). Ranked UNDER the metric safety (a consonant support, clear of the
        # figure) and OVER the seat/root/line, mirroring the dialogue peer's `states_want`. Empty on
        # a triad, so the term is a constant and the sort byte-identical there.
        0 if (pos_midi(pos) % 12) in want else 1,  # lawcheck: L028 midi -> pitch class
        0 if abs(pos - base_pos) <= _SUPPORT_BAND else 1,  # then stay near the register seat
        0 if (pos - base_pos) % DIATONIC_DEGREE_COUNT == 0 else 1,  # lawcheck: L028 diatonic-octave residue: the root
        abs(pos - target),                            # then voice-led (stepwise)
    )


def support_ordered(onset: SpunOnset, state: SupportState) -> list[int]:
    """The held support's order at *onset*: the shared ranking voice-led from its previous strike, reaching for a
    quality tone still in its want (the key's fourth term, under the pinned root, consonance and clearance)."""
    return _ranked_support_positions(onset=onset, prev_pos=state.prev_pos, want=state.want)


def support_start(window: SpunWindow, prev_pos: int | None) -> SupportState:
    """The held support's state at *window*'s start: *prev_pos* threaded from the span's previous window (None at a
    span start), and the window's unstated quality tones as its want."""
    _assert_held(window)
    return SupportState(prev_pos=prev_pos, want=unstated_quality(window))


def support_advance(state: SupportState, onset: SpunOnset, pos: int) -> SupportState:
    """The state after the held support sounds *pos*: the position threads on, and a quality tone now stated leaves
    the want -- grabbed once, never chased twice."""
    stated: int = onset.window.seat.pos_midi(pos) % 12  # lawcheck: L028 midi -> pitch class
    return SupportState(prev_pos=pos, want=state.want - {stated})


def held_start(window: SpunWindow, prev_pos: int | None) -> HeldState:
    """The leaping bass's state at *window*'s start: *prev_pos* threaded from the span's previous window, None at a
    span start (the reset, figure_memory.md S4.3 "The span start")."""
    _assert_held(window)
    return HeldState(prev_pos=prev_pos)


def _assert_held(window: SpunWindow) -> None:
    """A held voice (the support, the leaping bass) has no drawn rhythm, so its window carries no peer's
    (`SpunWindow.peer` None, asserted per family, S6)."""
    assert window.peer is None, (
        f"window {window.key}: a held second voice was handed the moving peer's rhythm ({window.peer}) -- only the "
        f"dialogue binds one (spun_dialogue.peer_window), so this window was built for another family")


def held_advance(state: HeldState, onset: SpunOnset, pos: int) -> HeldState:
    """The state after a held voice sounds *pos*: the position threads on."""
    return HeldState(prev_pos=pos)
