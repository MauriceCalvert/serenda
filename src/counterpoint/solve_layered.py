# Degree convention: 1-based (tonic=1, leading tone=7)
# Duration convention: whole-note units (Fraction(1,4) = crotchet)

"""The layered CS2 solve (design S8 sec 3, nvoice_cs2_source.md): the third invertible line.

Additive on the committed 2-voice library (approach B / TV-2): S and CS1 are FROZEN to a
certified survivor's realised material (law_freeze) and only CS2 (voice 2) is solved -- the
"fixed voices" of the retired _cand_cs2, expressed as pinned grid variables. CS2's rhythm is
drawn from the slower BASS mix (rhythm_draw) and pinned, its span bound drawn from Bach's
countersubject spans (span_draw, law_span), then one maximised solve grows its pitch clean and
octave-invertible against BOTH frozen neighbours, inside the register-neutral domain
(solve_register). The two new sounding pairs (0,2) and (1,2) each carry the subject-hard laws
(beat octaves among them, W4) and per-pair invertibility; the frozen home pair (0,1) is already
library-certified, so it is only ORDERED (CS1 at its highest octave never above S, law_freeze) --
and a library pair swept before law_beat_octaves keeps any beat octaves it has until its frame is
re-swept. Each draw's grid gives every voice
only the range its part of the stack needs (solve_register.stack_ranges): a draw over the whole shared
domain timed out on nearly every 2-bar survivor. An infeasible draw yields nothing -- reject-on-infeasible
keeps a 3-voice library to admitted triples only (#0076).
"""

import random
from dataclasses import dataclass, replace
from fractions import Fraction

from ortools.sat.python import cp_model

from counterpoint.duration_window import CS_NOTE_VALUE_SHARE, DurationWindow
from counterpoint.extract import SolvedPair, extract_pair
from counterpoint.frame import (
    MODE_OCTAVE, MODE_TENTH, MODE_TWELFTH, SolveFrame, VOICE_CS2,
)
from counterpoint.invertibility import add_invertibility
from counterpoint.law_beat_octaves import add_beat_octaves
from counterpoint.law_crossing import add_voice_crossing
from counterpoint.law_dissonance import add_unprepared_dissonance
from counterpoint.law_exposed import add_exposed_second
from counterpoint.law_freeze import Seat, add_frozen_voice, seat_top, seat_under
from counterpoint.law_leading_tone import add_leading_tone
from counterpoint.law_parallels import add_parallel_perfect
from counterpoint.law_rhythm import add_attack_pattern
from counterpoint.law_span import add_line_span
from counterpoint.melodic import build_melodic
from counterpoint.melodic_types import Melodic
from counterpoint.model_grid import GridModel, build_grid
from counterpoint.objective_attack import attack_melodic_terms
from counterpoint.objective_attack_duet import duet_attack_terms
from counterpoint.rhythm_draw import draw_durations
from counterpoint.solve_pref import max_solver
from counterpoint.solve_register import shared_domain, stack_ranges
from counterpoint.span_draw import draw_span_bound
from counterpoint.vertical import build_verticals
from theory.harmony_scale import parse_key

# CS2 (voice 2) sounds against S (0) and CS1 (1); the frozen home pair (0,1) is not here.
_NEW_PAIRS: tuple[tuple[int, int], ...] = ((0, VOICE_CS2), (1, VOICE_CS2))
# Diatonic distance (7/9/11 steps) -> invertibility mode; the design default [7,7] makes
# both new pairs octave-invertible (the freedom the rotating-subject exposition needs).
_MODE_FOR_DISTANCE: dict[int, str] = {7: MODE_OCTAVE, 9: MODE_TENTH, 11: MODE_TWELFTH}


@dataclass(frozen=True)
class FrozenVoice:
    """A committed line to pin (the library's S or CS1): degrees + rhythm + contour + colour.
    Its octave is decided at freeze time by the voices' order (law_freeze)."""
    degrees: list[int]
    durations: list[Fraction]
    pitch_levels: list[int]
    alteration: list[int] | None = None


def _draw_cs2(*, frame: SolveFrame, rng: random.Random, window: DurationWindow) -> tuple[list[Fraction], int]:
    """CS2's drawn bass-mix rhythm and the span bound drawn for a line of its note count."""
    durations: list[Fraction] = draw_durations(
        rng=rng, budget=frame.span_end, window=window, note_value_share=CS_NOTE_VALUE_SHARE)
    return durations, draw_span_bound(rng=rng, n_bars=frame.n_bars, notes=len(durations))


def _seat_pair(*, frame: SolveFrame, subject: FrozenVoice, cs1: FrozenVoice) -> list[Seat]:
    """S at its highest placement in the shared domain, CS1 at its highest placement never above S."""
    domain: tuple[int, int] = shared_domain(frame)
    s: Seat = seat_top(degrees=subject.degrees, durations=subject.durations, pitch_levels=subject.pitch_levels,
                       alteration=subject.alteration, key=frame.key, domain=domain, unit=frame.window.unit)
    return [s, seat_under(degrees=cs1.degrees, durations=cs1.durations, pitch_levels=cs1.pitch_levels,
                          alteration=cs1.alteration, key=frame.key, domain=domain, unit=frame.window.unit,
                          above=s)]


def _new_pair_terms(*, gm: GridModel, md: Melodic, distances: tuple[int, int]) -> list[cp_model.LinearExpr]:
    """The subject-hard laws and per-pair invertibility on the two new sounding pairs (0,2) and (1,2), and their
    duet objective terms."""
    terms: list[cp_model.LinearExpr] = []
    for (hi, lo), dist in zip(_NEW_PAIRS, distances):
        vt = build_verticals(gm=gm, hi=hi, lo=lo, tag=f"h{hi}{lo}")
        # The third sounding voice -- the chord context the fourth relaxation reads
        # (R2.6(a)): a fourth over its third is a 6/3 triad, spared exactly as the checker
        # spares it. In the home order CS2 (voice 2) is the bottom, so no voice sits below a
        # CS2-fourth's lower member and the relaxation cannot fire -- a faithful mirror of the
        # checker that keeps solver == checker for the joint-3 upgrade.
        others: tuple[int, ...] = tuple(v for v in range(gm.n_voices) if v not in (hi, lo))
        add_parallel_perfect(gm=gm, vt=vt, md=md, hi=hi, lo=lo)
        add_beat_octaves(gm=gm, vt=vt, md=md, hi=hi, lo=lo)
        add_unprepared_dissonance(gm=gm, vt=vt, md=md, hi=hi, lo=lo, others=others)
        add_exposed_second(gm=gm, vt=vt, md=md, hi=hi, lo=lo)
        add_voice_crossing(gm=gm, vt=vt)
        add_invertibility(gm=gm, vt=vt, md=md, hi=hi, lo=lo,
                          mode=_MODE_FOR_DISTANCE[dist], clamp_span=False)
        terms.extend(duet_attack_terms(gm=gm, vt=vt, md=md, hi=hi, lo=lo))
    return terms


def solve_layered(
    *, frame: SolveFrame, subject: FrozenVoice, cs1: FrozenVoice,
    distances: tuple[int, int], rng: random.Random, limit: int,
) -> list[SolvedPair]:
    """*limit* draws of the layered CS2 fill. Returns the feasible SolvedPairs (voices
    0=S, 1=CS1, 2=CS2); an infeasible draw is simply skipped."""
    assert frame.n_voices == 3, "the layered CS2 solve needs a 3-voice frame"
    cs_longest: Fraction = max(CS_NOTE_VALUE_SHARE)
    cs_window = DurationWindow(longest=cs_longest, ratiospan=frame.window.unit / cs_longest)
    # CS1 (frozen, drawn from the bass mix) and CS2 (drawn here from the bass mix) can hold
    # notes longer than the subject window's cap, so both voices' sustain caps are lifted to
    # the bass window -- exactly the cs_frame widening solve_complex applies to its CS1. The
    # subject (voice 0) keeps the default cap. Without this a held bass minim is illegal.
    cs_frame: SolveFrame = replace(frame, voice_max_cells={
        **(frame.voice_max_cells or {}), 1: cs_window.max_cells, VOICE_CS2: cs_window.max_cells})
    seats: list[Seat] = _seat_pair(frame=frame, subject=subject, cs1=cs1)
    out: list[SolvedPair] = []
    for _ in range(limit):
        durations, bound = _draw_cs2(frame=frame, rng=rng, window=cs_window)
        gm: GridModel = build_grid(frame=replace(cs_frame, voice_ranges=stack_ranges(
            frozen=seats, bound=bound, domain=shared_domain(frame))))
        md = build_melodic(gm=gm)
        add_frozen_voice(gm, 0, durations=subject.durations, seat=seats[0])
        add_frozen_voice(gm, 1, durations=cs1.durations, seat=seats[1])
        add_attack_pattern(gm=gm, v=VOICE_CS2, durations=durations)
        add_line_span(gm=gm, v=VOICE_CS2, bound=bound)
        # CS2 is the one freely-spelled voice; S and CS1 keep their library-certified spelling
        # (law_leading_tone clause C spans only the pairs with CS2). A minor frame only.
        if parse_key(frame.key)[1] == "minor":
            add_leading_tone(gm=gm, solved_voices=(VOICE_CS2,))
        terms = attack_melodic_terms(gm=gm, md=md) + _new_pair_terms(gm=gm, md=md, distances=distances)
        gm.model.maximize(sum(terms))
        solver = max_solver()
        if solver.solve(gm.model) in (cp_model.OPTIMAL, cp_model.FEASIBLE):
            out.append(extract_pair(gm=gm, value=solver.value))
    return out


