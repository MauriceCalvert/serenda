# Degree convention: 1-based (tonic=1). Duration convention: whole-note units.

"""Shadowing priced on the countersubject solve (counterpoint.law_shadow, solve_class.solve_lexicographic).

Must-pass: the solved-pair reader counts an attack of either voice on the octave class and nothing else; on the
layered reference pair the priced solve, over the SAME rhythm draws (the price consumes no randomness), never shadows
more than the plain solve on any draw. Falsifier (E007): the plain draws do shadow, so the price is measured, not
vacuous -- and the priced total is strictly below the plain one.
"""

import random

from common.constants import LIBRARY_LINE_RESTRIKE_MAX
from counterpoint.extract import SolvedPair
from counterpoint.law_shadow import shadow_count
from counterpoint.solve_layered import solve_layered
from counterpoint.duration_window import default_window
from counterpoint.frame import SolveFrame
from subject_generator.subject_dcp_bridge import _solver_ranges, resolve_slots
from tests.counterpoint.solve_layered_test import _CS1, _SUBJECT, _Brief, _frame


def check_the_reader_counts_attacks_on_the_octave_class() -> None:
    """Cell 0: both attack a unison (a shadow); cell 1: held octave, nobody attacks (none); cell 2: the lower voice
    attacks an octave below (a shadow); cell 3: a third (none)."""
    midi = [[60, 60, 72, 72], [60, 48, 60, 69]]
    attack = [[1, 0, 1, 0], [1, 0, 1, 1]]
    assert shadow_count(midi=midi, attack=attack, hi=0, lo=1) == 2


def _shadows(pair: SolvedPair, hi: int, lo: int) -> int:
    """A solved pair's shadows, read from its voice lines (merged onsets where either attacks)."""
    a, b = pair.voices[hi], pair.voices[lo]
    starts_a, starts_b = dict(zip(a.onsets, a.midis)), dict(zip(b.onsets, b.midis))

    def sounding(starts: dict, at) -> int:
        return starts[max(o for o in starts if o <= at)]
    return sum(1 for at in sorted(set(starts_a) | set(starts_b))
               if (sounding(starts_a, at) - sounding(starts_b, at)) % 12 == 0)


def _major_frame() -> SolveFrame:
    """The reference material in C major (it carries no alteration, so it is key-agnostic): a MAJOR draw takes the
    full price, with no class-only alternative kept."""
    slots = resolve_slots(home_key="C", skeleton=["I"], n_bars=1, metre=(4, 4))
    return SolveFrame(metre=(4, 4), window=default_window(), slots=slots, voice_ranges=_solver_ranges(brief=_Brief()),
                      n_bars=1, n_voices=3)


def _solved(price: bool, frame: SolveFrame | None = None) -> list[SolvedPair]:
    return solve_layered(frame=frame or _frame(_solver_ranges(brief=_Brief())), subject=_SUBJECT, cs1=_CS1,
                         distances=(7, 7), rng=random.Random(1000), limit=10, restrike_max=LIBRARY_LINE_RESTRIKE_MAX,
                         price_shadow=price)


def check_a_minor_draw_keeps_every_unpriced_candidate() -> None:
    """In minor the priced run keeps master's unpriced CS2 beside the priced one: nothing the plain run admits is lost
    (the grail rung cannot shrink), and the priced run adds candidates that shadow less."""
    plain, priced = _solved(False), _solved(True)
    kept = [[v.midis for v in p.voices] for p in priced]
    assert all([v.midis for v in p.voices] in kept for p in plain), "a minor draw lost its unpriced candidate"
    assert min(_shadows(p, 0, 2) for p in priced) <= min(_shadows(p, 0, 2) for p in plain)


def check_the_price_never_shadows_more_on_the_same_draws() -> None:
    plain, priced = _solved(False, _major_frame()), _solved(True, _major_frame())
    assert len(plain) == len(priced), "the price changed which draws are feasible"
    plain_counts = [_shadows(p, 0, 2) for p in plain]
    priced_counts = [_shadows(p, 0, 2) for p in priced]
    assert sum(plain_counts) > 0, "the reference draws never shadow: the price is untested"
    assert all(q <= p for p, q in zip(plain_counts, priced_counts)), (plain_counts, priced_counts)
    assert sum(priced_counts) < sum(plain_counts), (plain_counts, priced_counts)
