# Degree convention: 1-based (tonic=1, leading tone=7)
# Duration convention: whole-note units (Fraction(1,4) = crotchet)

"""The layered CS2 solve (design S8 sec 3, nvoice_cs2_source.md): the third invertible line.

Additive on the committed 2-voice library (approach B / TV-2): S and CS1 are FROZEN to a
certified survivor's realised material (law_freeze) and only CS2 (voice 2) is solved -- the
"fixed voices" of the retired _cand_cs2, expressed as pinned grid variables. CS2's rhythm is
drawn from the slower BASS mix (rhythm_draw) and pinned, then one maximised solve grows its
pitch clean and octave-invertible against BOTH frozen neighbours. The two new sounding pairs
(0,2) and (1,2) each carry the subject-hard laws and per-pair invertibility; the frozen home
pair (0,1) is already library-certified and is not re-constrained. An infeasible draw yields
nothing -- reject-on-infeasible keeps a 3-voice library to admitted triples only (#0076).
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
from counterpoint.law_crossing import add_voice_crossing
from counterpoint.law_dissonance import add_unprepared_dissonance
from counterpoint.law_exposed import add_exposed_second
from counterpoint.law_freeze import add_frozen_voice
from counterpoint.law_parallels import add_parallel_perfect
from counterpoint.law_rhythm import add_attack_pattern
from counterpoint.melodic import build_melodic
from counterpoint.model_grid import GridModel, build_grid
from counterpoint.objective_duet import duet_terms
from counterpoint.objective_melodic import melodic_terms
from counterpoint.rhythm_draw import draw_durations
from counterpoint.solve_pref import max_solver
from counterpoint.vertical import build_verticals

# CS2 (voice 2) sounds against S (0) and CS1 (1); the frozen home pair (0,1) is not here.
_NEW_PAIRS: tuple[tuple[int, int], ...] = ((0, VOICE_CS2), (1, VOICE_CS2))
# Diatonic distance (7/9/11 steps) -> invertibility mode; the design default [7,7] makes
# both new pairs octave-invertible (the freedom the rotating-subject exposition needs).
_MODE_FOR_DISTANCE: dict[int, str] = {7: MODE_OCTAVE, 9: MODE_TENTH, 11: MODE_TWELFTH}


@dataclass(frozen=True)
class FrozenVoice:
    """A committed line to pin (the library's S or CS1): degrees + rhythm + contour + colour.
    The seating octave is chosen at freeze time (law_freeze) to the voice's concert band."""
    degrees: list[int]
    durations: list[Fraction]
    pitch_levels: list[int]
    alteration: list[int] | None = None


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
    # the bass window -- exactly the cs_frame widening solve_drawn applies to voice 1. The
    # subject (voice 0) keeps the default cap. Without this a held bass minim is illegal.
    cs_frame: SolveFrame = replace(frame, voice_max_cells={
        **(frame.voice_max_cells or {}), 1: cs_window.max_cells, VOICE_CS2: cs_window.max_cells})
    out: list[SolvedPair] = []
    for _ in range(limit):
        gm: GridModel = build_grid(frame=cs_frame)
        md = build_melodic(gm=gm)
        add_frozen_voice(gm, 0, degrees=subject.degrees, durations=subject.durations,
                         pitch_levels=subject.pitch_levels, alteration=subject.alteration)
        add_frozen_voice(gm, 1, degrees=cs1.degrees, durations=cs1.durations,
                         pitch_levels=cs1.pitch_levels, alteration=cs1.alteration)
        add_attack_pattern(gm=gm, v=VOICE_CS2, start_cell=0, durations=draw_durations(
            rng=rng, budget=frame.span_end, window=cs_window,
            note_value_share=CS_NOTE_VALUE_SHARE))
        terms = melodic_terms(gm=gm, md=md)
        for (hi, lo), dist in zip(_NEW_PAIRS, distances):
            vt = build_verticals(gm=gm, hi=hi, lo=lo, tag=f"h{hi}{lo}")
            # The third sounding voice -- the chord context the fourth relaxation reads
            # (R2.6(a)): a fourth over its third is a 6/3 triad, spared exactly as the checker
            # spares it. In the home band arrangement CS2 (voice 2) is the bottom, so no voice
            # sits below a CS2-fourth's lower member and the relaxation cannot fire -- a
            # faithful mirror of the checker that keeps solver == checker for the joint-3 upgrade.
            others: tuple[int, ...] = tuple(v for v in range(frame.n_voices) if v not in (hi, lo))
            add_parallel_perfect(gm=gm, vt=vt, md=md, hi=hi, lo=lo)
            add_unprepared_dissonance(gm=gm, vt=vt, md=md, hi=hi, lo=lo, others=others)
            add_exposed_second(gm=gm, vt=vt, md=md, hi=hi, lo=lo)
            add_voice_crossing(gm=gm, vt=vt)
            add_invertibility(gm=gm, vt=vt, md=md, hi=hi, lo=lo,
                              mode=_MODE_FOR_DISTANCE[dist], clamp_span=False)
            terms.extend(duet_terms(gm=gm, vt=vt, md=md, hi=hi, lo=lo))
        _bound_free_leap(gm=gm, v=VOICE_CS2)
        gm.model.maximize(sum(terms))
        solver = max_solver()
        if solver.solve(gm.model) in (cp_model.OPTIMAL, cp_model.FEASIBLE):
            out.append(extract_pair(gm=gm, value=solver.value))
    return out


def _bound_free_leap(*, gm: GridModel, v: int) -> None:
    """The physical-leap law for the FREE voice only. The frozen voices carry their own
    library-legal leaps; re-imposing this frame's ceiling on a re-seated frozen line could
    spuriously refuse a leap that was legal in its origin band (law_geometry runs every
    voice, so it is not reused here)."""
    leap: int = gm.frame.voice_max_leap[v]
    for c in range(1, gm.n_cells):
        gm.model.add(gm.midi[v][c] - gm.midi[v][c - 1] <= leap)
        gm.model.add(gm.midi[v][c - 1] - gm.midi[v][c] <= leap)
