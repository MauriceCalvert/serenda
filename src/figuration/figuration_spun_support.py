"""The spun families' HELD support voice: one chord tone per strong beat, held between.

Split out of figuration_spun_cell (M008). This is the melody-and-accompaniment second
voice -- the slow line under (or over) the running figure -- as opposed to the moving
counter-line of figuration_spun_peer and the locked shadow of figuration_spun_parallel.

The support is IMPERFECT (a third or sixth) against the figure note sounding with it and
stays on its own side of the figure (below when the figure leads high, above when it
leads low), so the two lines never cross (L004). The all-imperfect preference is a
RANKING, not an invariant: when the clear/compass constraints leave no imperfect chord
tone the support takes a perfect one, and two such bars in a row plane. Every candidate
is therefore vetoed against the shared D013 authority
(figuration_spun_vertical._first_parallel_free) over the running figure -- and, given the
previous bar's closing notes (the SpunCarry, finding 0177), over the pair that STRADDLES
the bar line or the span seam as well.

Determinism (A005): every pitch is a function of the drawn cell and the grid; no RNG.
"""

from fractions import Fraction

from common.domain import Note
from figuration._skeleton import PosMidi
from figuration.figuration_spun_cell import _SUPPORT_OFFSETS, RawNote
from figuration.figuration_spun_vertical import (
    _FIG_V,
    _consonance_rank,
    _fig_sounding,
    _first_parallel_free,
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
# Semitones of REGISTER GAP the slow line prefers to open over a BASS-LED figure. Clearing the
# figure's bar-extreme by a semitone satisfies L004 (no crossing) and nothing else: a held note
# sitting a tone above thirty-two re-articulations a bar is not heard as a voice, it is heard as
# part of the churn -- on a plucked keyboard it has largely decayed before the next attack, so a
# melody placed inside the figure's own octave "is a shape you can see and cannot hear" (Bob,
# blind A/B, 2026-08-01). ``figuration_spun_seat._BASS_LED_SUPPORT_LIFT`` already states the
# intent -- the bass-led support is SEATED an octave above its target so it sings "clear of the
# low figure, not hugging just above it" -- but the seat only AIMS, and the note is chosen here.
#
# A MINOR SIXTH, and the number is the ear's, read off a blind A/B over the pair of readings this
# preference does and does not change: gaps of 1, 2 and 5 semitones were rejected ("the two parts
# stop being two things"), a gap of 8 accepted without comment ("a clear minor sixth below").
# An octave was tried first and REFUSED on the same evidence -- it lifts lines that were already
# clear, breaking a descending sequence at its seam and spending the piece's ceiling mid-episode.
# The smallest imperfect consonance that reads as separation rather than adjacency.
#
# A PREFERENCE, ranked below consonance and never a filter, so a bar with no clear candidate
# still sounds rather than asserting. Bass-led only, mirroring the lift's own asymmetry: a high
# figure over a slow bass is already a wide, idiomatic spacing and needs no extra gap.
_BASS_LED_SUPPORT_CLEARANCE: int = 8


def _clears_the_figure(*, midi: int, clear_midi: int, fig_is_upper: bool) -> bool:
    """Whether a support pitch opens the full register gap over a BASS-LED figure. Always true
    where the figure leads high -- that texture's spacing is the seat's business, not this
    ranking's, and forcing a gap DOWNWARD would deepen every soprano-led bass."""
    return fig_is_upper or midi >= clear_midi + _BASS_LED_SUPPORT_CLEARANCE


def _ranked_support_positions(
    *, fig_midi: int, clear_midi: int, base_pos: int, fig_is_upper: bool,
    prev_pos: int | None, inst_low: int, inst_high: int, pos_midi: PosMidi,
    raised_pcs: frozenset[int] = frozenset(),
) -> list[int]:
    """The support's candidate chord-tone positions on its side of the figure -- below the figure's
    whole-bar RANGE when the figure leads high, above it when it leads low (*clear_midi* is that bar
    extreme) -- so the two lines never CROSS (L004) however far the figure's rotation sweeps, RANKED
    best-first: a true IMPERFECT CONSONANCE (a third/sixth, any octave -- never a tritone/second/
    seventh) against *fig_midi* first, then -- under a BASS-LED figure -- a minor sixth clear of that
    bar extreme rather than hugging it, then near the register seat, then the root, then voice-led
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
        0 if _clears_the_figure(midi=pos_midi(ps[0]), clear_midi=clear_midi,
                                fig_is_upper=fig_is_upper) else 1,   # then clear of the churn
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
    fig_pitches: list[int] = [m for _o, _d, m, _g in fig_notes]
    clear_midi: int = min(fig_pitches) if fig_is_upper else max(fig_pitches)
    fig_objs: list[Note] = list(prev_fig) + [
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
            fig_objs=fig_objs, pos_midi=pos_midi, seed_objs=prev_sup)
        notes.append((onset, end - onset, pos_midi(pos), (pos % 7) + 1))
        prev = pos
    assert prev is not None, "a spun-gesture bar has no strong beat to support"
    return notes, prev
