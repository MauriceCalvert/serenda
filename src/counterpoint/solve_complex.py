# Degree convention: 1-based (tonic=1, leading tone=7)
# Duration convention: whole-note units (Fraction(1,4) = crotchet)

"""The COMPLEX (product B) solve: a countersubject grown against a FROZEN composed subject
(sg_engaging_subjects_solution.md 4.3). The 2-voice sibling of solve_layered's frozen CS2 fill.

The product-A subject (gesture-first, checked legal at composition, counterpoint.gesture_compose)
is FROZEN to voice 0 (law_freeze) and only CS1 (voice 1) is solved: its rhythm drawn from the
slower BASS mix and pinned, then ONE maximised solve grows its pitch clean and -- per the frame's
invertibility MODE -- invertible against the frozen subject. The subject is NEVER bent for its
countersubject (the joint solve_drawn does that, the rut's second cause; sg_engaging_subjects 2.2).

The (0,1) pair carries the FULL 2-voice subject-legal set (build_legal_model -- so a frozen-subject
pair is judged by exactly the standard the joint-solve library is, and its invertibility profile is
comparable), EXCEPT the minor leading-tone raise is restricted to the free CS voice: the frozen
subject already carries its own composed spelling, and re-raising a pinned midi could conflict where
the melodic-direction raise (gesture_compose) and the slot-context raise (add_leading_tone) disagree.

An infeasible draw yields nothing (reject-on-infeasible, #0076): a subject admitting no clean CS at
this mode is simply not a row at this rung -- the design's intent (yield per subject falls, the sweep
compensates with more subjects). Per-seed determinism is NOT required (an offline library fill)."""

import random
from dataclasses import replace
from fractions import Fraction

from ortools.sat.python import cp_model

from counterpoint.duration_window import CS_NOTE_VALUE_SHARE, DurationWindow
from counterpoint.extract import SolvedPair, extract_pair
from counterpoint.frame import SolveFrame, VOICE_COUNTERSUBJECT
from counterpoint.law_freeze import add_frozen_voice
from counterpoint.law_rhythm import add_attack_pattern
from counterpoint.laws import build_legal_model
from counterpoint.objective import add_objective
from counterpoint.rhythm_draw import draw_durations
from counterpoint.solve_layered import FrozenVoice
from counterpoint.solve_pref import max_solver


def solve_frozen_subject(
    *, frame: SolveFrame, subject: FrozenVoice, rng: random.Random, limit: int,
) -> list[SolvedPair]:
    """*limit* draws of the CS1 fill against the FROZEN subject. Returns the feasible SolvedPairs
    (voices 0=S frozen, 1=CS1 solved); an infeasible draw is skipped. The frame's invertibility
    mode governs the (0,1) double counterpoint (plain adds none)."""
    assert frame.n_voices == 2, "the frozen-subject complex solve needs a 2-voice frame"
    assert frame.head is None and frame.opening_degree is None, (
        "the whole subject is frozen (its opening and head are composed, not solved); the complex "
        "frame carries neither a head pin nor an opening_degree -- build it head-free/opening-free")
    cs_longest: Fraction = max(CS_NOTE_VALUE_SHARE)
    cs_window = DurationWindow(longest=cs_longest, ratiospan=frame.window.unit / cs_longest)
    # CS1 can hold notes longer than the subject window's cap (the bass idiom); the frozen subject
    # (voice 0) keeps the default cap -- the same cs_frame widening solve_drawn applies to voice 1.
    cs_frame: SolveFrame = replace(frame, voice_max_cells={
        **(frame.voice_max_cells or {}), VOICE_COUNTERSUBJECT: cs_window.max_cells})
    out: list[SolvedPair] = []
    for _ in range(limit):
        gm, vt, md = build_legal_model(cs_frame, leading_tone_voices=(VOICE_COUNTERSUBJECT,))
        add_frozen_voice(gm, 0, degrees=subject.degrees, durations=subject.durations,
                         pitch_levels=subject.pitch_levels, alteration=subject.alteration)
        add_attack_pattern(gm=gm, v=VOICE_COUNTERSUBJECT, start_cell=0, durations=draw_durations(
            rng=rng, budget=frame.span_end, window=cs_window, note_value_share=CS_NOTE_VALUE_SHARE))
        add_objective(gm=gm, vt=vt, md=md)
        solver = max_solver()
        if solver.solve(gm.model) in (cp_model.OPTIMAL, cp_model.FEASIBLE):
            out.append(extract_pair(gm=gm, value=solver.value))
    return out
