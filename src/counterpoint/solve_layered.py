# Degree convention: 1-based (tonic=1, leading tone=7)
# Duration convention: whole-note units (Fraction(1,4) = crotchet)

"""The layered CS2 solve (design S8 sec 3, nvoice_cs2_source.md): the third invertible line.

Additive on the committed 2-voice library (approach B / TV-2): S and CS1 are FROZEN to a
certified survivor's realised material (law_freeze) and only CS2 (voice 2) is solved -- the
"fixed voices" of the retired _cand_cs2, expressed as pinned grid variables. CS2's rhythm is
drawn from the slower BASS mix (rhythm_draw) and pinned, its span bound drawn from Bach's
countersubject spans (span_draw, law_span), then one maximised solve grows its pitch clean and
octave-invertible against BOTH frozen neighbours, inside the register-neutral domain
(solve_register). CS2 CLOSES with its subject (operator ruling 2026-09-30;
countersubject_close.md): its rhythm ends on the subject's last value, struck with it
(rhythm_draw.draw_closing_durations), over a CS1 that already closes (the 2-voice sweep's own law; its last
value and its final pair are both asserted),
and the three final notes are the home chord or IV, complete (V or I only where the subject's last note
lies in neither; law_close). The two new sounding pairs (0,2) and (1,2) each carry the subject-hard laws
(beat octaves among them, W4) and per-pair invertibility; the frozen home pair (0,1) is already
library-certified, so it is only ORDERED (CS1 at its highest octave never above S, law_freeze) --
and a library pair swept before law_beat_octaves keeps any beat octaves it has until its frame is
re-swept. Each draw's grid gives every voice
only the range its part of the stack needs (solve_register.stack_ranges): a draw over the whole shared
domain timed out on nearly every 2-bar survivor. An infeasible draw yields nothing -- reject-on-infeasible
keeps a 3-voice library to admitted triples only (#0076). The library sweep caps CS2's re-strikes (R1, operator
ruling 2026-09-29; law_restrike): *restrike_max* is REQUIRED, the sweep passing
common.constants.LIBRARY_LINE_RESTRIKE_MAX and an imported pair's layering None.
"""

import random
from dataclasses import dataclass, replace
from functools import partial
from fractions import Fraction

from ortools.sat.python import cp_model

from counterpoint.duration_window import CS_NOTE_VALUE_SHARE, DurationWindow
from counterpoint.extract import SolvedPair
from counterpoint.frame import (
    MODE_OCTAVE, MODE_TENTH, MODE_TWELFTH, SolveFrame, VOICE_CS2,
)
from counterpoint.invertibility import add_invertibility
from counterpoint.law_close import add_final_chord, closes, closing_chords
from counterpoint.law_beat_octaves import add_beat_octaves
from counterpoint.law_crossing import add_voice_crossing
from counterpoint.law_dissonance import add_unprepared_dissonance
from counterpoint.law_exposed import add_exposed_second
from counterpoint.law_freeze import Seat, add_frozen_voice, seat_top, seat_under
from counterpoint.law_leading_tone import add_leading_tone
from counterpoint.law_parallels import add_parallel_perfect
from counterpoint.law_restrike import add_restrike_cap
from counterpoint.law_rhythm import add_attack_pattern
from counterpoint.law_span import add_span_windows
from counterpoint.melodic import build_melodic
from counterpoint.melodic_types import Melodic
from counterpoint.model_grid import GridModel, build_grid
from counterpoint.objective_attack import attack_melodic_terms
from counterpoint.objective_attack_duet import duet_attack_terms
from counterpoint.rhythm_answer import countersubject_durations
from counterpoint.objective_cs_motif import motif_terms
from counterpoint.rhythm_draw import close_cap_cells
from counterpoint.solve_class import off_chord_family, shadow_family, solve_with_alternatives
from counterpoint.solve_register import shared_domain, stack_ranges
from counterpoint.span_windows import SpanWindow, draw_span_windows, line_onsets
from counterpoint.vertical import Verticals, build_verticals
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


def _draw_cs2(*, frame: SolveFrame, rng: random.Random, window: DurationWindow, subject: FrozenVoice,
              cs1: FrozenVoice) -> tuple[list[Fraction], tuple[SpanWindow, ...]]:
    """CS2's rhythm -- answering the subject and keeping clear of CS1's beat patterns too
    (`rhythm_answer.countersubject_durations`), closing with the subject -- and the span windows drawn for a line of
    its note count (`span_windows`: one, the whole line, unless the subject outruns Bach's longest class)."""
    durations: list[Fraction] = countersubject_durations(
        subject_durations=subject.durations, metre=frame.metre, n_bars=frame.n_bars, budget=frame.span_end,
        window=window, rng=rng, avoid=tuple(cs1.durations), echo_cells=frame.develop_countersubject)
    return durations, draw_span_windows(rng=rng, n_bars=frame.n_bars, bar=Fraction(*frame.metre),
                                        onsets=line_onsets(durations))


def _seat_pair(*, frame: SolveFrame, subject: FrozenVoice, cs1: FrozenVoice) -> list[Seat]:
    """S at its highest placement in the shared domain, CS1 at its highest placement never above S."""
    domain: tuple[int, int] = shared_domain(frame)
    s: Seat = seat_top(degrees=subject.degrees, durations=subject.durations, pitch_levels=subject.pitch_levels,
                       alteration=subject.alteration, key=frame.key, domain=domain, unit=frame.window.unit)
    return [s, seat_under(degrees=cs1.degrees, durations=cs1.durations, pitch_levels=cs1.pitch_levels,
                          alteration=cs1.alteration, key=frame.key, domain=domain, unit=frame.window.unit,
                          above=s)]


def _new_pair_terms(*, gm: GridModel, md: Melodic,
                    distances: tuple[int, int]) -> tuple[list[cp_model.LinearExpr], Verticals]:
    """The subject-hard laws and per-pair invertibility on the two new sounding pairs (0,2) and (1,2), their duet
    objective terms, and the (S, CS2) verticals (the shadowing price reads them)."""
    terms: list[cp_model.LinearExpr] = []
    subject_pair: Verticals | None = None
    for (hi, lo), dist in zip(_NEW_PAIRS, distances):
        vt = build_verticals(gm=gm, hi=hi, lo=lo, tag=f"h{hi}{lo}")
        subject_pair = vt if hi == 0 else subject_pair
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
    assert subject_pair is not None, "the layered solve's new pairs always include (S, CS2)"
    return terms, subject_pair


def _draw_model(*, frame: SolveFrame, seats: list[Seat], subject: FrozenVoice, cs1: FrozenVoice,
                durations: list[Fraction], windows: tuple[SpanWindow, ...], restrike_max: int | None,
                distances: tuple[int, int]) -> tuple[GridModel, Verticals, Melodic]:
    """One CS2 draw's fresh model on *frame* (its preference objective posted) and its (S, CS2) verticals."""
    gm: GridModel = build_grid(frame=frame)
    md = build_melodic(gm=gm)
    add_final_chord(gm)
    add_frozen_voice(gm, 0, durations=subject.durations, seat=seats[0])
    add_frozen_voice(gm, 1, durations=cs1.durations, seat=seats[1])
    add_attack_pattern(gm=gm, v=VOICE_CS2, durations=durations)
    add_span_windows(gm=gm, v=VOICE_CS2, windows=windows)
    add_restrike_cap(gm=gm, md=md, v=VOICE_CS2, cap=restrike_max)
    # CS2 is the one freely-spelled voice; S and CS1 keep their library-certified spelling
    # (law_leading_tone clause C spans only the pairs with CS2). A minor frame only.
    if parse_key(frame.key)[1] == "minor":
        add_leading_tone(gm=gm, solved_voices=(VOICE_CS2,))
    pair_terms, subject_pair = _new_pair_terms(gm=gm, md=md, distances=distances)
    gm.model.maximize(sum(attack_melodic_terms(gm=gm, md=md) + pair_terms
                          + motif_terms(gm=gm, voice=VOICE_CS2, durations=durations)))
    return gm, subject_pair, md


def solve_layered(
    *, frame: SolveFrame, subject: FrozenVoice, cs1: FrozenVoice,
    distances: tuple[int, int], rng: random.Random, limit: int, restrike_max: int | None, price_shadow: bool,
) -> list[SolvedPair]:
    """*limit* draws of the layered CS2 fill. Returns the feasible SolvedPairs (voices
    0=S, 1=CS1, 2=CS2); an infeasible draw is simply skipped. CS2 re-strikes at most
    *restrike_max* notes (law_restrike); None caps nothing. *price_shadow* (the library sweep) solves each draw
    lexicographically, CS2 landing on the subject's note priced (law_shadow), then CS2's notes struck on a beat
    outside the frame's chord (law_off_chord); False for an imported pair."""
    assert frame.n_voices == 3, "the layered CS2 solve needs a 3-voice frame"
    assert cs1.durations[-1] == subject.durations[-1], (
        f"CS1 does not close with its subject (last values {cs1.durations[-1]} and {subject.durations[-1]}): "
        f"its 2-voice frame predates the countersubject close (2026-09-30) -- re-sweep and promote the "
        f"2-voice frame before layering CS2 on it")
    cs_longest: Fraction = max(CS_NOTE_VALUE_SHARE)
    cs_window = DurationWindow(longest=cs_longest, ratiospan=frame.window.unit / cs_longest)
    # CS1 (frozen, drawn from the bass mix) and CS2 (drawn here from the bass mix) can hold
    # notes longer than the subject window's cap, so both voices' sustain caps are lifted to
    # the bass window -- exactly the cs_frame widening solve_complex applies to its CS1. The
    # subject (voice 0) keeps the default cap. Without this a held bass minim is illegal.
    cs_frame: SolveFrame = replace(frame, voice_max_cells={
        **(frame.voice_max_cells or {}),
        1: close_cap_cells(window=cs_window, close=subject.durations[-1]),
        VOICE_CS2: close_cap_cells(window=cs_window, close=subject.durations[-1])})
    seats: list[Seat] = _seat_pair(frame=frame, subject=subject, cs1=cs1)
    final = frame.slots[-1]
    s_pc, cs1_pc = seats[0].midis[-1] % 12, seats[1].midis[-1] % 12  # lawcheck: L028 pitch-class fold
    assert closes((s_pc, cs1_pc), closing_chords(key=final.local_key, home=final.chord_pcs, subject_pc=s_pc)), (
        f"CS1 does not close with its subject (final pitch classes {s_pc} and {cs1_pc} are not two different notes "
        f"of the home chord or IV): its 2-voice frame predates the countersubject close (2026-09-30) -- re-sweep "
        f"and promote the 2-voice frame before layering CS2 on it")
    out: list[SolvedPair] = []
    minor: bool = parse_key(frame.key)[1] == "minor"
    for _ in range(limit):
        durations, windows = _draw_cs2(frame=frame, rng=rng, window=cs_window, subject=subject, cs1=cs1)
        draw_frame: SolveFrame = replace(cs_frame, voice_ranges=stack_ranges(
            frozen=seats, bound=max(w.bound for w in windows), domain=shared_domain(frame)))
        build = partial(_draw_model, frame=draw_frame, seats=seats, subject=subject, cs1=cs1, durations=durations,
                        windows=windows, restrike_max=restrike_max, distances=distances)
        # A MINOR library draw also keeps master's unpriced CS2 when it differs (solve_class.solve_priced, the same
        # reason): the frame's capability-first choice keeps the minor grail rung. The plain solve is the priced
        # solve's own first stage, so it is worked once.
        solved, plains = solve_with_alternatives(
            build=build,
            families=(shadow_family(hi=0, lo=VOICE_CS2), off_chord_family(v=VOICE_CS2)) if price_shadow else (),
            alternatives=(0,) if price_shadow and minor else ())
        if solved is not None:
            out.append(solved)
        if plains and [v.midis for v in plains[0].voices] != [v.midis for v in solved.voices]:
            out.append(plains[0])
    return out


