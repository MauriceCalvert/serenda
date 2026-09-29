"""The spun_leapbass family: an unbroken running figure over a bass that STRIKES one chord tone
per beat, by leap, and never takes the figure -- BWV 850's texture, the `praeludium` genre
(docs/Tier3_Design/prelude_break_plan.md S3.5, S5.3 B1a; the opening dossier's "fixed-division
leaping-bass toccata": treble:bass about 4:1, the bass entirely by leap, no hand-exchange).

The fifth second voice on `render_spun_span`'s seam (A007). It differs from the held support
(spun_support) on exactly two axes: it attacks on EVERY beat, not the strong beats, and each
attack is a SHORT strike -- an eighth per quarter beat in 4/4, as 850 notates its bass (eighth,
eighth rest) -- so the bass kicks rather than holds. It chooses its pitches with the support's own
candidate authority (`_ranked_support_positions`: compass, own side of the figure, the applied-
dominant leading-tone exclusion, imperfect consonance first, the planned RootPin on the window's
first beat)
re-ordered so a LEAP from the previous strike comes before a step, and vetoes every candidate
against the checker's parallel authority exactly as the support does (`_first_parallel_free`,
seeded with the seam carry) -- the design's own first follow-on fault, closed at source.

Determinism (A005): a pure function of the figure, the seat and the grid; no RNG.
"""
from __future__ import annotations

from fractions import Fraction

from common.domain import FigurationSpec, HarmonicGrid, Note, Scoring
from realizer.seam_carry import SeamCarry
from realizer.spun_cell import RawNote
from realizer.spun_gesture import render_spun_span
from realizer.spun_request import SecondVoiceRequest, SpunSpanRender, owes_root
from realizer.spun_support import _ranked_support_positions
from realizer.spun_vertical import _FIG_V, _fig_sounding, _first_parallel_free, figure_clear_midi
from register.skeleton import PosMidi
from theory.metre_beats import beat_onsets_in_range
from tracer import NULL_TRACER, Tracer

# A strike sounds for this share of its beat: an eighth per quarter beat in 4/4, BWV 850's own
# notation (eighth + eighth rest), so the bass articulates the beat and lets the running line
# carry the fabric between beats.
_STRIKE_SHARE: Fraction = Fraction(1, 2)
# A move of at least this many semitones is a LEAP -- the corpus reading's own boundary
# (analysis.features.feature_calc.bass_step_profile: step <= 2, leap >= 3) -- and a leap wider than
# an octave is not the idiom. Measured on BWV 850's bass (canonical.db movement 1569 since the rebuild
# renumbered it -- 1533 is now BWV 831's Sarabande -- 152 moves, 2026-09-16): a leap of a third to an octave 82%, the octave itself the single commonest move (26%),
# a step 14.5%, beyond an octave 3.3% (five seam bars), a repeated pitch never. So a strike prefers
# a leap within the octave, then a step, then a leap beyond it, and never repeats the pitch. The
# first draft ranked every leap alike and let candidate order pick the lowest octave: the bass fell
# two octaves in a bar ("a chord root in a random octave", Bob, blind, 2026-09-16).
_LEAP_SEMITONES: int = 3
_LEAP_CEILING_SEMITONES: int = 12


def _move_class(distance: int) -> int:
    """0 a leap within the octave, 1 a step, 2 a leap beyond the octave, 3 a repeat (850's order)."""
    if distance == 0:
        return 3
    if distance < _LEAP_SEMITONES:
        return 1
    return 0 if distance <= _LEAP_CEILING_SEMITONES else 2


def _strike_order(*, ranked: list[int], prev_midi: int | None, seat_midi: int, pos_midi: PosMidi) -> list[int]:
    """The support's ranked candidates re-ordered for a STRIKE: by the move from the previous strike
    (`_move_class`), then at-or-above the register authority's seat before below it -- the seat is
    the bass's FLOOR, as 850's low root is its (the bounce goes up from the low root, never under
    it) -- and stable within, so the support's own preferences (root pin, imperfect consonance,
    clearance, band) decide inside a class. The first strike of a span (no previous) keeps the
    support's order but for the floor."""
    order: dict[int, int] = {pos: i for i, pos in enumerate(ranked)}

    def key(pos: int) -> tuple[int, int, int]:
        midi: int = pos_midi(pos)
        move: int = 0 if prev_midi is None else _move_class(abs(midi - prev_midi))
        return (move, 1 if midi < seat_midi else 0, order[pos])

    return sorted(ranked, key=key)


def _leaping_bass(req: SecondVoiceRequest) -> tuple[list[RawNote], int]:
    """One bar's leaping bass: a short chord-tone strike on every beat, chosen by leap from the
    previous strike and vetoed against the running figure's parallels."""
    beats: list[Fraction] = beat_onsets_in_range(start=req.bar_start, end=req.bar_end, metre=req.metre)
    clear_midi: int = figure_clear_midi(fig_notes=req.fig_notes, fig_is_upper=req.fig_is_upper)
    fig_objs: list[Note] = list(req.prev_fig) + [
        Note(pitch=m, onset=o, duration=d, voice=_FIG_V, degree=0) for o, d, m, _g in req.fig_notes]
    notes: list[RawNote] = []
    prev: int | None = req.prev_pos
    for j, onset in enumerate(beats):
        beat_end: Fraction = beats[j + 1] if j + 1 < len(beats) else req.bar_end
        dur: Fraction = (beat_end - onset) * _STRIKE_SHARE
        ranked: list[int] = _ranked_support_positions(
            fig_midi=_fig_sounding(fig_notes=req.fig_notes, onset=onset), clear_midi=clear_midi,
            base_pos=req.base_pos, fig_is_upper=req.fig_is_upper, prev_pos=prev,
            inst_low=req.inst_low, inst_high=req.inst_high, pos_midi=req.pos_midi,
            raised_pcs=req.raised_pcs, want=req.quality_pcs,
            # The planned RootPin on this window's first beat only, as the held support honours it
            # at its first strike: an upper-led figure opens on its third, so the bass owes the
            # root there. The rule is the planner's stamp, read here, never re-derived (#0381).
            state_root=owes_root(pin=req.root_pin, onset_index=j))
        ordered: list[int] = _strike_order(
            ranked=ranked, prev_midi=None if prev is None else req.pos_midi(prev),
            seat_midi=req.pos_midi(req.base_pos), pos_midi=req.pos_midi)
        pos: int = _first_parallel_free(
            ranked=ordered, onset=onset, dur=dur, prev_notes=notes, fig_objs=fig_objs,
            pos_midi=req.pos_midi, seed_objs=req.prev_sup)
        notes.append((onset, dur, req.pos_midi(pos), (pos % 7) + 1))
        prev = pos
    assert prev is not None, "a leaping-bass bar has no beat to strike on"
    return notes, prev


def _render_spun_leapbass_span(
    *,
    spec: FigurationSpec,
    scoring: Scoring,
    bar_length: Fraction,
    metre: tuple[int, int],
    harmonic_grid: HarmonicGrid,
    seed_pos: int | None,
    carry: SeamCarry,
    tracer: Tracer = NULL_TRACER,
) -> SpunSpanRender:
    """Render one toccata span: the drawn cell tiled per chord in the running voice over the
    leaping bass, every bar soprano-led (the fixed-division contract never swaps)."""
    return render_spun_span(
        spec=spec, scoring=scoring, bar_length=bar_length, metre=metre, harmonic_grid=harmonic_grid,
        second_voice=_leaping_bass, seed_pos=seed_pos, label="SpunLeapbass", tracer=tracer,
        carry=carry)
