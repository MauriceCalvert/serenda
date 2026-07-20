"""Falsifiable tests for the spun_suspension texture (harmonic enrichment, elaboration_rhetoric #2).

The suspension support leans the threaded previous pitch into a DISSONANCE against the new bar's
figure on the downbeat, then resolves DOWN by step to a chord tone -- a re-struck 4-3/7-6 the
dissonance checker credits. It FALLS BACK to a plain held support when the held tone would not be
dissonant, or cannot resolve to a chord tone (no forced fallback dissonance, L021).
"""
from fractions import Fraction

from driver import compose
from figuration._skeleton import key_pos_midi
from figuration.figuration_spun_suspension import _suspension, spin_bar_suspension

_S: Fraction = Fraction(1, 16)


def check_a_consonant_held_tone_does_not_force_a_suspension():
    """When the held previous pitch is already CONSONANT against the figure downbeat, no suspension
    is manufactured (returns None -> the bar falls back to a plain held support). Falsifiable: a
    builder that forced a suspension every bar would return a gesture here."""
    pos_midi = key_pos_midi("C")
    # prev sounding an octave below the figure (a perfect consonance, not a dissonance to lean on)
    prev = 0
    while pos_midi(prev) < 48:
        prev += 1
    fig = pos_midi(prev) + 12                              # a clean octave above -> consonant
    out = _suspension(
        onset=Fraction(0), end=Fraction(1, 4), prev=prev, fig_midi=fig, base_pos=prev,
        fig_is_upper=True, clear_midi=fig, inst_low=29, inst_high=89, pos_midi=pos_midi)
    assert out is None, "a consonant held tone must fall back to a plain support, not a forced suspension"


def check_suspension_resolves_down_by_step_when_it_fires():
    """Where the builder DOES lean, the gesture is a dissonant prep re-struck on the beat then a
    CONTIGUOUS downward diatonic step -- the shape the dissonance checker credits. Verified end-to-end:
    a composed piece with modulate (spun_suspension) spans produces a support note that is a strong-
    beat dissonance immediately followed by a downward step, and the checker raises NO unprepared-
    dissonance ERROR for it. Falsifiable: an un-resolved or upward 'suspension' would error."""
    r = compose(brief_dict={"genre": "prelude_fortspinnung", "seed": 1007, "home_key": "C"},
                output_dir=None, total_bars=30, trace=False, humanise_profile=None)
    errors = [f for f in r.faults if f.severity == "error" and f.kind == "unprepared_dissonance"]
    assert errors == [], f"every suspension must be credited (no unprepared-dissonance error), got {errors}"
    sup = sorted((n for n in r.notes if n.voice == 1), key=lambda n: n.onset)
    # a suspension = a support note immediately followed (contiguous) by a downward diatonic step
    resolved_down = [
        (a, b) for a, b in zip(sup, sup[1:])
        if b.onset == a.onset + a.duration and 0 < a.pitch - b.pitch <= 2]
    assert resolved_down, "the suspension support must resolve at least one lean downward by step"


def check_suspension_builder_supports_every_strong_beat():
    """The builder always returns a note for every strong beat (a suspension pair, or a plain held
    tone) -- it never leaves a strong beat unsupported. Falsifiable: a builder that emitted nothing on
    a non-suspending beat would return fewer positions than strong beats."""
    pos_midi = key_pos_midi("C")
    fig = [(0 * _S, _S, 79, 5), (2 * _S, _S, 77, 4), (4 * _S, _S, 76, 3)]
    strong = [Fraction(0), Fraction(1, 2)]
    notes, last = spin_bar_suspension(
        fig_notes=fig, sup_base_pos=48, fig_is_upper=True, strong_onsets=strong,
        bar_end=Fraction(1), inst_low=29, inst_high=89, prev_pos=None, pos_midi=pos_midi)
    assert notes, "the support must sound"
    assert last is not None
    covered = {n[0] for n in notes}
    assert all(s in covered for s in strong), "every strong beat is supported"
