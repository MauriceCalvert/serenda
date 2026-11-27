# Degree convention: 1-based (tonic=1, leading tone=7)
# Duration convention: whole-note units (Fraction(1,4) = crotchet)

"""The COMPLEX (product B) solve: a countersubject grown against a FROZEN composed subject
(sg_engaging_subjects_solution.md 4.3). The 2-voice sibling of solve_layered's frozen CS2 fill.

The product-A subject (checked legal at composition; the library sweep's by counterpoint.subject_library_compose)
is FROZEN to voice 0 (law_freeze) and only CS1 (voice 1) is solved: its rhythm drawn from the
slower BASS mix and pinned, its span bound drawn from Bach's countersubject spans (span_draw, law_span),
then ONE maximised solve grows its pitch clean and -- per the frame's invertibility MODE -- invertible
against the frozen subject: the subject seated at the top of the register-neutral domain, CS1 given the two
whole-octave placements under it its drawn span needs (solve_register). The subject is NEVER bent for its countersubject (the retired joint S+CS solve did that, the rut's
second cause; sg_engaging_subjects 2.2).

CS1 CLOSES with its subject (operator ruling 2026-09-30; countersubject_close.md): its
drawn rhythm ends on the subject's own last value, struck with it (rhythm_draw.draw_closing_durations),
and the two final notes are two different notes of the home chord or IV (V or I only where the subject's
last note lies in neither; law_close).

The (0,1) pair carries the FULL 2-voice subject-legal set (build_legal_model -- the standard the
conformance suites certify, so its invertibility profile is comparable across frames), EXCEPT the
minor leading-tone raise is restricted to the free CS voice: the frozen subject already carries its
own composed spelling, and re-raising a pinned midi could conflict where the melodic-direction raise
(gesture_compose) and the slot-context raise (add_leading_tone) disagree.

The library sweep caps CS1's re-strikes (R1, operator ruling 2026-09-29; law_restrike): *restrike_max* is
REQUIRED, the sweep passing common.constants.LIBRARY_LINE_RESTRIKE_MAX and an imported subject's fill None.

The library sweep also PRICES the metric class (M3c.2, operator ruling 2026-10-02): *price_class* is REQUIRED, the
sweep passing True and an imported subject's fill False; priced, each draw is solved lexicographically -- the class
minimised first, the preference objective under it -- and a draw whose plain solve carries no member is today's,
byte for byte (counterpoint.solve_class).

An infeasible draw yields nothing (reject-on-infeasible, #0076): a subject admitting no clean CS at
this mode is simply not a row at this rung -- the design's intent (yield per subject falls, the sweep
compensates with more subjects). Per-seed determinism is NOT required (an offline library fill)."""

import random
from dataclasses import replace
from fractions import Fraction

from counterpoint.duration_window import CS_NOTE_VALUE_SHARE, DurationWindow
from counterpoint.extract import SolvedPair
from counterpoint.frame import SolveFrame, VOICE_COUNTERSUBJECT
from counterpoint.law_audition_counterpoint import add_audition_counterpoint, varied_rhythm
from counterpoint.law_audition_exchange import add_audition_exchanges
from counterpoint.law_close import add_final_chord
from counterpoint.law_freeze import Seat, add_frozen_voice, seat_top
from counterpoint.law_restrike import add_restrike_cap
from counterpoint.law_rhythm import add_attack_pattern
from counterpoint.law_span import add_span_windows
from counterpoint.laws import build_legal_model
from counterpoint.melodic_types import Melodic
from counterpoint.model_grid import GridModel
from counterpoint.rhythm_answer import countersubject_durations
from counterpoint.objective_cs_motif import motif_terms
from counterpoint.rhythm_draw import close_cap_cells
from counterpoint.solve_class import solve_priced
from counterpoint.solve_layered import FrozenVoice
from counterpoint.solve_register import shared_domain, stack_ranges
from counterpoint.vertical import Verticals
from theory.harmony_scale import parse_key
from counterpoint.span_windows import SpanWindow, draw_span_windows, line_onsets


def solve_frozen_subject(
    *, frame: SolveFrame, subject: FrozenVoice, rng: random.Random, limit: int, restrike_max: int | None,
    price_class: bool,
) -> list[SolvedPair]:
    """*limit* draws of the CS1 fill against the FROZEN subject. Returns the feasible SolvedPairs
    (voices 0=S frozen, 1=CS1 solved); an infeasible draw is skipped. The frame's invertibility
    mode governs the (0,1) double counterpoint (plain adds none). CS1 re-strikes at most *restrike_max*
    notes (law_restrike); None caps nothing. *price_class* solves each draw lexicographically (module docstring)."""
    assert frame.n_voices == 2, "the frozen-subject complex solve needs a 2-voice frame"
    cs_longest: Fraction = max(CS_NOTE_VALUE_SHARE)
    cs_window = DurationWindow(longest=cs_longest, ratiospan=frame.window.unit / cs_longest)
    # CS1 can hold notes longer than the subject window's cap (the bass idiom), so voice 1's sustain
    # cap is lifted to the bass window; the frozen subject (voice 0) keeps the default cap.
    cs_frame: SolveFrame = replace(frame, voice_max_cells={
        **(frame.voice_max_cells or {}),
        VOICE_COUNTERSUBJECT: close_cap_cells(window=cs_window, close=subject.durations[-1])})
    seat: Seat = seat_top(degrees=subject.degrees, durations=subject.durations, pitch_levels=subject.pitch_levels,
                          alteration=subject.alteration, key=frame.key, domain=shared_domain(frame),
                          unit=frame.window.unit)
    out: list[SolvedPair] = []
    # A MINOR library draw also keeps the class-only countersubject (solve_class.solve_priced): the shadow price must not
    # cost the minor grail rung its rows (lane C 2026-10-03).
    minor: bool = parse_key(frame.key)[1] == "minor"
    for _ in range(limit):
        # The countersubject's rhythm ANSWERS its subject beat by beat from Bach's mined figures (rhythm_answer).
        durations: list[Fraction] = countersubject_durations(
            subject_durations=subject.durations, metre=frame.metre, n_bars=frame.n_bars, budget=frame.span_end,
            window=cs_window, rng=rng, echo_cells=frame.develop_countersubject)
        if frame.clean_counterpoint and not varied_rhythm(durations):
            continue
        windows: tuple[SpanWindow, ...] = draw_span_windows(
            rng=rng, n_bars=frame.n_bars, bar=Fraction(*frame.metre), onsets=line_onsets(durations))

        def build(durations: list[Fraction] = durations, windows: tuple[SpanWindow, ...] = windows
                  ) -> tuple[GridModel, Verticals, Melodic]:
            """This draw's model (its drawn rhythm and span windows), every law on it, no objective."""
            gm, vt, md = build_legal_model(replace(cs_frame, voice_ranges=stack_ranges(
                frozen=[seat], bound=max(w.bound for w in windows), domain=shared_domain(frame))),
                leading_tone_voices=(VOICE_COUNTERSUBJECT,))
            add_final_chord(gm)
            add_frozen_voice(gm, 0, durations=subject.durations, seat=seat)
            add_attack_pattern(gm=gm, v=VOICE_COUNTERSUBJECT, durations=durations)
            add_span_windows(gm=gm, v=VOICE_COUNTERSUBJECT, windows=windows)
            add_restrike_cap(gm=gm, md=md, v=VOICE_COUNTERSUBJECT, cap=restrike_max)
            if frame.clean_counterpoint:
                add_audition_counterpoint(gm, vt, md, durations)
                add_audition_exchanges(gm, subject=seat)
            return gm, vt, md

        out.extend(solve_priced(build=build, price_class=price_class, keep_class_only=minor,
                                extra_terms=lambda gm: motif_terms(gm=gm, voice=VOICE_COUNTERSUBJECT,
                                                                   durations=durations)))
    return out
