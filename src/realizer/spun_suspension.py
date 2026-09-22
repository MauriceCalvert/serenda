"""The spun_suspension figuration family: the spun cell over a slow support that leans into a
SUSPENSION at each bar's downbeat -- harmonic enrichment (elaboration_rhetoric.md #2, the suspension
the "primary engine of beat-level tension").

Over a plain descending-fifths / modulating skeleton a competent baroque hand adds the ACHE of a
prepared suspension: a voice held from the previous (consonant) chord is momentarily DISSONANT against
the new chord on the downbeat, then resolves DOWN by step to a chord tone; each resolution prepares
the next -- a 7-6 / 4-3 chain (corpus: BWV860 bars 11-13, BWV889). Because the harmonic rhythm is one
chord per bar, a held tone only turns dissonant ACROSS a barline, so the suspension lives at the
downbeat and uses the threaded previous support pitch as its preparation. On the harpsichord (no true
sustain) the prep is RE-STRUCK on the beat -- the idiomatic realisation -- which the dissonance
checker credits as an accented dissonance resolving down by step (piece_checker_dissonance).

This is the sustaining-texture enrichment: it enriches the spun_gesture (melody+accompaniment) spans,
NOT the running parallel/dialogue textures (a suspension needs a voice with something to hold). When
the held pitch would not be dissonant, or cannot resolve to a chord tone, the bar falls back to the
plain held support (no forced fallback dissonance, L021). Shares the whole spin engine with the other
spun families via ``render_spun_span`` (A007); only the second voice differs. Deterministic (A005).
"""
from fractions import Fraction

from common.domain import FigurationSpec, HarmonicGrid, Note, RootPin, Scoring
from register.skeleton import PosMidi
from realizer.spun_carry import EMPTY_SPUN_CARRY, SpunCarry
from realizer.spun_cell import RawNote, _SUPPORT_OFFSETS
from realizer.spun_gesture import render_spun_span
from realizer.spun_request import SecondVoiceRequest, owes_root, window_strikes
from checker.piece_checker_parallels import is_parallel_perfect_pair
from realizer.spun_support import _ranked_support_positions
from realizer.spun_vertical import (
    DISSONANT_RANK,
    _FIG_V,
    _consonance_rank,
    _fig_sounding,
    _first_parallel_free,
    clears_the_figure,
    figure_clear_midi,
)
from tracer import NULL_TRACER, Tracer

# A dissonance (`spun_vertical.DISSONANT_RANK`, a 2nd/4th/7th/tritone) is the only interval a real
# suspension leans on; a 6th/3rd (rank 0) or an octave/5th (rank 1) is no ache. The resolution must
# land on a chord tone that is NOT a dissonance (rank 0/1) so the lean truly releases. This module
# held its own copy of the rank's value, `_DISSONANT = 2`, until the peer needed it too (#0415).
_DISSONANT: int = DISSONANT_RANK


def _is_chord_tone(*, pos: int, base_pos: int) -> bool:
    """True if *pos* is a chord tone (root/third/fifth) of the bar's chord seated at *base_pos* --
    the same root/third/fifth offsets the support voice draws from, any octave."""
    return (pos - base_pos) % 7 in _SUPPORT_OFFSETS  # lawcheck: L028 diatonic-octave residue


def _resolution_planes_a_parallel(
    *, suspended: "tuple[list[RawNote], int]", fig_notes: list[RawNote],
) -> bool:
    """True if the suspension's RESOLUTION planes a D013 parallel against the figure. The support
    moves lean -> resolution at the resolution onset; the figure moves across the same onset from
    the note that ends there (the last one before it) to the note that sounds at it. Read through
    the one parallel detector (L017), never a local rule -- the plain-support path checks the same
    thing via ``_first_parallel_free``; the suspension owed it too."""
    lean, res = suspended[0][0], suspended[0][1]
    prev_m, res_m, res_onset = lean[2], res[2], res[0]
    fig_to: int = _fig_sounding(fig_notes=fig_notes, onset=res_onset)
    before: list[RawNote] = [n for n in fig_notes if n[0] < res_onset]
    if not before:
        return False
    fig_from: int = max(before, key=lambda n: n[0])[2]
    return is_parallel_perfect_pair(prev_m, fig_from, res_m, fig_to)


def _suspension(
    *, onset: Fraction, end: Fraction, prev: int, fig_midi: int, base_pos: int,
    fig_is_upper: bool, clear_midi: int, inst_low: int, inst_high: int, pos_midi: PosMidi,
) -> "tuple[list[RawNote], int] | None":
    """A prepared suspension on this downbeat, or None to fall back to a plain support. The held
    previous pitch *prev* leans as a DISSONANCE against *fig_midi* and resolves DOWN one diatonic step
    to a chord tone: prep (prev, re-struck) for the first half of the span, resolution for the second.
    None unless prev CLEARS the figure's bar extreme by the ruled gap, is truly dissonant, and its
    downward step is an in-compass chord tone that releases the dissonance.

    The clearance is a FILTER here rather than a ranking (#0264), and that is the honest shape: the
    suspended pitch is CARRIED from the previous bar, so there is no candidate set to re-rank -- the
    only choice is whether to lean on it at all. A suspension is a dissonance in interval CLASS, which
    an octave and a second satisfies as well as a second does; sitting inside the figure's own churn
    is not what makes it ache, it is what makes it inaudible. Declining leaves the plain support path,
    which ranks for the same clearance."""
    prev_m: int = pos_midi(prev)
    if prev_m < inst_low or prev_m > inst_high:
        return None
    if not clears_the_figure(midi=prev_m, clear_midi=clear_midi, fig_is_upper=fig_is_upper):
        return None
    if _consonance_rank(fig_midi - prev_m) != _DISSONANT:
        return None                                       # not a real ache -> plain support
    res: int = prev - 1                                   # resolve DOWN one diatonic step
    res_m: int = pos_midi(res)
    if not _is_chord_tone(pos=res, base_pos=base_pos):
        return None
    if res_m < inst_low or res_m > inst_high:
        return None
    if not clears_the_figure(midi=res_m, clear_midi=clear_midi, fig_is_upper=fig_is_upper):
        return None
    if _consonance_rank(fig_midi - res_m) == _DISSONANT:
        return None                                       # the resolution must release the dissonance
    half: Fraction = (end - onset) / 2                    # lean, then release at the beat's midpoint
    return (
        # (x % 7) + 1 is a diatonic position read as the RawNote's own 1-based degree.
        [(onset, half, prev_m, (prev % 7) + 1),  # lawcheck: L028 position -> degree
         (onset + half, end - onset - half, res_m, (res % 7) + 1)],  # lawcheck: L028 ditto
        res,
    )


def spin_bar_suspension(
    *, fig_notes: list[RawNote], sup_base_pos: int, fig_is_upper: bool,
    strong_onsets: list[Fraction], bar_end: Fraction, inst_low: int, inst_high: int,
    prev_pos: "int | None", pos_midi: PosMidi, root_pin: "RootPin | None",
    raised_pcs: frozenset[int] = frozenset(),
    prev_fig: tuple[Note, ...] = (), prev_sup: tuple[Note, ...] = (),
    quality_pcs: frozenset[int] = frozenset(),
) -> tuple[list[RawNote], int]:
    """One bar's support voice, leaning into a suspension at the downbeat: the threaded previous
    pitch is re-struck as an accented dissonance against the figure and resolves down by step, else a
    plain parallel-vetoed held chord tone (exactly spin_bar_support). ``raised_pcs`` keeps the plain
    held support off the applied-dominant leading tone (see _ranked_support_positions; the
    suspension path itself needs it not -- it re-strikes a carried pitch and resolves one step, so
    it neither leaps nor chooses a new chord tone). Returns notes + last position.

    ``root_pin`` is the PLAN's root statement for this window's support voice, or None where it
    owes none (#0381) -- the same stamped rule the plain held support reads, since the fall-through
    path here IS that support.

    ``prev_fig`` / ``prev_sup`` (the SpunCarry) seed the D013 detector with the previous bar's / span's
    closing pair, so the PLAIN-support path cannot plane into a parallel across the bar line -- where
    every live parallel_perfect of finding 0177 sits. The suspension path needs no seeding: it
    RE-STRIKES the carried pitch, so the support does not move at the boundary and D013 (which
    requires both voices to move) cannot fire there."""
    notes: list[RawNote] = []
    prev: "int | None" = prev_pos
    clear_midi: int = figure_clear_midi(fig_notes=fig_notes, fig_is_upper=fig_is_upper)
    fig_objs: list[Note] = list(prev_fig) + [
        Note(pitch=m, onset=o, duration=d, voice=_FIG_V, degree=0) for o, d, m, _g in fig_notes]
    # The mandatory quality tones (a dim/aug 5th or 7th) the FIGURE did not sound this bar: the held
    # support completes a diminished/altered chord the two moving voices left stated only in root +
    # third (#0329 sub-case 3). Shrinks as the support states them, so a tone is grabbed once.
    want: set[int] = set(quality_pcs) - {m % 12 for _o, _d, m, _g in fig_notes}  # lawcheck: L028 midi -> pitch class
    for j, onset in enumerate(strong_onsets):
        end: Fraction = strong_onsets[j + 1] if j + 1 < len(strong_onsets) else bar_end
        fig_midi: int = _fig_sounding(fig_notes=fig_notes, onset=onset)
        suspended: "tuple[list[RawNote], int] | None" = (
            _suspension(
                onset=onset, end=end, prev=prev, fig_midi=fig_midi, base_pos=sup_base_pos,
                fig_is_upper=fig_is_upper, clear_midi=clear_midi, inst_low=inst_low,
                inst_high=inst_high, pos_midi=pos_midi)
            if (j == 0 and prev is not None) else None)
        if suspended is not None and _resolution_planes_a_parallel(
                suspended=suspended, fig_notes=fig_notes):
            # The resolution MOVES the support down a step (the lean only re-strikes a held pitch);
            # if the figure descends WITH it into a perfect, the resolution planes a parallel the
            # plain-support path would have vetoed. Decline to that parallel-checked path (C/17 b18:
            # bass A2->G2 under soprano A5->G5). Routed through the ONE D013 detector (L017).
            suspended = None
        if suspended is not None:
            notes.extend(suspended[0])
            prev = suspended[1]
            continue
        ranked: list[int] = _ranked_support_positions(
            fig_midi=fig_midi, clear_midi=clear_midi, base_pos=sup_base_pos,
            fig_is_upper=fig_is_upper, prev_pos=prev, inst_low=inst_low,
            inst_high=inst_high, pos_midi=pos_midi, raised_pcs=raised_pcs,
            want=frozenset(want),
            # Honour the planned RootPin on a PLAIN window start (spun_support): a suspension owns
            # that onset when it fires (j==0 with a carried pitch, handled above), but a
            # suspension-span's first bar has no carried pitch, falls through here, and owes the
            # root like any held support. Which windows and which voice is the planner's (#0381).
            state_root=owes_root(pin=root_pin, onset_index=j))
        pos: int = _first_parallel_free(
            ranked=ranked, onset=onset, dur=end - onset, prev_notes=notes,
            fig_objs=fig_objs, pos_midi=pos_midi, seed_objs=prev_sup)
        notes.append((onset, end - onset, pos_midi(pos), (pos % 7) + 1))
        want.discard(pos_midi(pos) % 12)   # a quality tone now stated -- do not chase it again
        prev = pos
    assert prev is not None, "a spun-suspension bar has no strong beat to support"
    return notes, prev


def _suspension_support(req: SecondVoiceRequest) -> tuple[list[RawNote], int]:
    """The spun_suspension second voice: the held support that leans into a downbeat suspension.
    The suspension path re-strikes the carried pitch and resolves it one diatonic step. It strikes
    each strong beat of the request's chord window and the window's own start (`window_strikes`)."""
    return spin_bar_suspension(
        fig_notes=req.fig_notes, sup_base_pos=req.base_pos, fig_is_upper=req.fig_is_upper,
        strong_onsets=window_strikes(req),
        bar_end=req.bar_end, inst_low=req.inst_low, inst_high=req.inst_high,
        prev_pos=req.prev_pos, pos_midi=req.pos_midi, root_pin=req.root_pin,
        raised_pcs=req.raised_pcs, prev_fig=req.prev_fig, prev_sup=req.prev_sup,
        quality_pcs=req.quality_pcs)


def _render_spun_suspension_span(
    spec: FigurationSpec,
    scoring: Scoring,
    bar_length: Fraction,
    metre: tuple[int, int],
    harmonic_grid: HarmonicGrid,
    tracer: Tracer = NULL_TRACER,
    spun_carry: SpunCarry = EMPTY_SPUN_CARRY,
) -> list[Note]:
    """Render one suspension span: the cell-tiled lead over a support that leans into 4-3/7-6 aches."""
    return render_spun_span(
        spec, scoring, bar_length, metre, harmonic_grid,
        second_voice=_suspension_support, label="SpunSuspension", tracer=tracer,
        carry=spun_carry)
