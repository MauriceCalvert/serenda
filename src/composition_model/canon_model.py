"""The canon composition_model -- ONE line is composed, the other is DERIVED.

Its sibling Forms all compose every voice. This one composes the DUX and mints
the comes from it by the lock (canon_lock): a fixed temporal distance and a fixed
interval, for the whole piece. That is why it cannot be a knob on the imitative
Form -- free subject/answer development composes the answer, and a canon must not
(finding #0136).

Three consequences shape the seams below:
  * plan_spine returns ZERO cadences and ONE key. A stamped cadence or a
    modulation is music neither voice derived, so either would break the lock.
  * the length SELF-SIZES to a whole number of ground cycles (like fortspinnung's
    spun tour), because the ground's period IS the canon distance.
  * generate_pair draws a subject that ADMITS a canon (canon_draw), refusing
    loudly when none does -- feasibility settled at the draw, never by relaxing
    the canon (L021).

The subject knobs, brief warnings and the subject engine itself come from the
imitative model, which this subclasses: a canon's material is an imitative
subject, only its treatment is mechanical.
"""

import random
from common.domain_register import RegisterFrame
from fractions import Fraction
from pathlib import Path

from common.constants import SEED_FORM_BARS_SALT
from common.domain import (
    CadenceSpec,
    DramaturgicArc,
    FigurationSpec,
    FormalPlan,
    GeneratedSubjectPair,
    Note,
    ResolvedBrief,
    Scoring,
)
from common.domain_canon import CanonLock
from composition_model.base import PlanSpans
from composition_model.imitative import ImitativeModel
from rng import RngSource
from subject_source import DEFAULT_SUBJECT_SOURCE, SubjectSource
from tracer import NULL_TRACER, Tracer

from canon.canon_band import dux_band
from canon.canon_cells import bar_cells
from canon.canon_draw import draw_canon_pair
from canon.canon_invariant import CanonBreach, canon_breaches
from canon.canon_line import build_canon
from canon.canon_spans import (
    CODA_BARS,
    canon_cycles,
    canon_grid,
    validate_canon_invariants,
)

# How many statements of the ground a canon runs. The first cycle is the dux
# alone and the last is the comes trailing (now under a re-entering dux coda that
# cadences it home, canon_line._build_coda), so five is the shortest length that
# lets the two voices sound together for more of the piece than not.
_CYCLE_CHOICES: tuple[int, ...] = (5, 6, 7)


def _lock(brief: ResolvedBrief) -> CanonLock:
    """The genre's dux/comes lock; a canon without one is not a canon."""
    assert brief.canon is not None, (
        f"genre {brief.genre!r} runs the canon Form but declares no `canon:` block. "
        f"Add `canon: {{distance_bars: N, interval_semitones: -12}}` to its YAML "
        f"(and a ground of N bars) -- the lock IS the genre."
    )
    return brief.canon


def canon_length(*, brief: ResolvedBrief) -> int:
    """The piece length: a seed-drawn whole number of ground cycles (A005), plus the
    fixed cadential coda (CODA_BARS) that lands the canon home."""
    cycles: int = random.Random(brief.seed + SEED_FORM_BARS_SALT).choice(_CYCLE_CHOICES)
    return _lock(brief).distance_bars * cycles + CODA_BARS  # lawcheck: L028 all plain bar counts


class CanonModel(ImitativeModel):
    name = "canon"

    # The two voices are a fixed interval apart by construction, so they never
    # interweave and need no shared band; canon_band asserts the register they DO
    # need, with a message about the canon rather than about counterpoint.
    min_voice_overlap_semitones = 0

    def prepare_exordium(self, *, exordium_name: str, exordia_dir: Path) -> None:
        return None                      # a canon has no exposition to realise

    def journey_labels(
        self, *, merged: dict, mode_key: str, tonic: str, dominant_label: str,
        answer_interval: int, seed: int, scope: str,
    ) -> list[str]:
        return [tonic]                   # the ground does not modulate

    def align_journey(
        self, *, key_journey: list[tuple[int, str]],
        pair: GeneratedSubjectPair | None, voice_count: int,
        cadences: list[CadenceSpec],
    ) -> list[tuple[int, str]]:
        return key_journey               # one key, nothing to snap

    def final_running_subdivision(
        self, *, rhythmic_archetype: str, continuous_flow: bool, base_subdivision: int,
    ) -> Fraction | None:
        """No final to keep a surface for: a canon appends no close, so its metre draw is never
        narrowed by one (`brief_resolver_metre`). The same answer `final_cadence_request` gives."""
        return None

    def final_frame_authentic(self) -> bool:
        """False: a canon draws no final (below) -- stated, not inherited from the imitative Form."""
        return False

    def final_cadence_request(self, *, brief: ResolvedBrief, scoring: Scoring) -> None:
        """No final: a canon stamps no cadence (`plan_spine` returns none), so it appends no close
        and a length request has nothing to narrow by (#0346)."""
        return None

    def body_bars(self, *, brief: ResolvedBrief) -> int:
        """Self-sizing: a canon is a whole number of ground cycles, because the
        ground's period is the canon distance. An arbitrary length would leave a
        part-cycle whose harmony no longer matches its own echo, so the cycle
        count derived from the seed IS the length (S4.2 case (a): a move)."""
        return canon_length(brief=brief)

    def generate_pair(
        self, *, brief: ResolvedBrief, tracer: Tracer,
        subject_source: SubjectSource = DEFAULT_SUBJECT_SOURCE,
    ) -> GeneratedSubjectPair | None:
        return draw_canon_pair(
            brief=brief, subject_source=subject_source, lock=_lock(brief),
            total_bars=canon_length(brief=brief), tracer=tracer,
        )

    def plan_spine(
        self, *, brief: ResolvedBrief, pair: GeneratedSubjectPair | None, body_bars: int,
        jitter_rng: "RngSource | None", arc: DramaturgicArc, scoring: Scoring,
        metre: tuple[int, int], templates_path: Path, inversion_interval: int,
        cadence_rng: "RngSource", tracer: Tracer = NULL_TRACER,
    ) -> tuple[list[tuple[int, str]], list[CadenceSpec]]:
        return [(1, brief.home_key)], []

    def build_spans(
        self, *, brief: ResolvedBrief, pair: GeneratedSubjectPair | None,
        scoring: Scoring, arc: DramaturgicArc, cadences: list[CadenceSpec],
        key_journey: list[tuple[int, str]], total_bars: int,
        content_rng: "RngSource", tracer: Tracer = NULL_TRACER,
        register_frame: "RegisterFrame | None",
    ) -> PlanSpans:
        cycles: list[FigurationSpec] = canon_cycles(
            home_key=brief.home_key, total_bars=total_bars,
            ground=brief.ground_degrees,
        )
        validate_canon_invariants(
            cycles=cycles, cadences=cadences, total_bars=total_bars,
            ground_len=len(brief.ground_degrees),
        )
        return PlanSpans(
            entries=[], episodes=[], figurations=cycles,
            harmonic_grid=canon_grid(
                key_journey=key_journey, cycles=cycles, total_bars=total_bars,
                metre=brief.metre, tracer=tracer,
            ),
        )

    def render_model_body(
        self, *, brief: ResolvedBrief, plan: FormalPlan,
        pair: GeneratedSubjectPair | None, scoring: Scoring,
        bar_length: Fraction, tracer: Tracer,
    ) -> list[Note]:
        assert pair is not None, "the canon model needs a subject to derive from"
        lock: CanonLock = _lock(brief)
        notes: list[Note] | None = build_canon(
            cells=bar_cells(
                degrees=pair.subject_degrees, durations=pair.subject_durations,
                bar_length=bar_length,
            ),
            grid=plan.harmonic_grid, lock=lock, metre=brief.metre,
            band=dux_band(scoring=scoring, lock=lock, home_key=brief.home_key),
            bar_length=bar_length, total_bars=plan.total_bars, seed=brief.seed,
            tracer=tracer,
        )
        assert notes is not None, (
            f"the subject that ADMITTED a canon at the draw no longer does at "
            f"render: the rehearsal and the render disagree, which can only mean "
            f"the ground grid or the band changed between them. Fix the seam, do "
            f"not relax the canon."
        )
        # lawcheck: L028 (plan.total_bars - CODA_BARS) is a bar count before the bar_length scale
        body_end: Fraction = (plan.total_bars - CODA_BARS) * bar_length
        breaches: list[CanonBreach] = canon_breaches(
            notes=notes, lock=lock, bar_length=bar_length, body_end=body_end,
        )
        assert not breaches, (
            f"the derived voice is not the dux shifted by the lock: "
            f"{breaches[0].detail} (and {len(breaches) - 1} more). "
            f"canon_line minted the comes from the dux, so a breach here means "
            f"the lock or the shift was applied inconsistently. (The cadential coda "
            f"in the final {CODA_BARS} bars is exempt by body_end.)"
        )
        for cycle in sorted(plan.figurations, key=lambda f: f.start_bar):
            tracer.trace_render_span(spec=cycle, notes=[
                n for n in notes
                if (cycle.start_bar - 1) * bar_length <= n.onset
                < (cycle.start_bar - 1 + cycle.bars) * bar_length
            ], plan=plan)
        return notes
