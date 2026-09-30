"""Hand-built isolation fixtures for the surface algebra (surface_algebra.md S6).

A standalone (grid, frame, spec, scoring) fed straight to a surface primitive or to render_surface,
runnable in milliseconds without the full CP-SAT pipeline -- the discipline S6 mandates and the arioso
build lacked. NOT a `_test.py` module, so pytest does not collect it (pytest.ini python_files); the
surface tests import these builders.
"""
from __future__ import annotations

from fractions import Fraction

from common.domain import (
    FigurationSpec, GaitVariant, HarmonicGrid, HarmonicSlot, Instrument, Scoring,
)
from common.domain_arioso import AriosoPlan
from register.melody_skeleton import MelodyFrame
from surface.surface_types import SurfaceFrame, SurfaceRecipe
from tests.formed_scoring import formed

_HARP_LOW: int = 29         # F1 -- a wide keyboard compass covering the melody + the low bass
_HARP_HIGH: int = 89        # F6
SICILIANO_BL: Fraction = Fraction(3, 4)     # a 6/8 bar in whole-note units
SICILIANO_METRE: tuple[int, int] = (6, 8)

SICILIANO_RECIPE: SurfaceRecipe = SurfaceRecipe(
    register="keyboard_4voice", rhythm="dotted_compound", deployment="voice_led_cantabile",
    accompaniment="pulsing_triad", voicing="voice_led_veto",
)
ARIOSO_RECIPE: SurfaceRecipe = SurfaceRecipe(
    register="keyboard_4voice", rhythm="cantabile", deployment="voice_led_cantabile",
    accompaniment="pulsing_triad", voicing="voice_led_veto",
)


def harpsichord4_scoring() -> Scoring:
    """Four voices on one harpsichord body (the arioso/siciliano consort), formed on `keyboard_4_rh`, the
    formation the `harpsichord4` consort binds, the foundation last: the register frame seats the formation's
    first part as the melody and its foundation as the bass (nvoice_parts.md S10.6 item 154)."""
    def inst(name: str) -> Instrument:
        return Instrument(
            name=name, sounding_low=_HARP_LOW, sounding_high=_HARP_HIGH, written_low=_HARP_LOW,
            written_high=_HARP_HIGH, transposition=0, monophonic=False, body="harpsichord",
            stem="harpsichord", gm_program=6,
        )
    return formed(Scoring(
        assignments={v: inst(f"hpsd{v}") for v in range(4)},
        preferences={0: "high", 1: "mid", 2: "mid", 3: "low"},
    ), formation="keyboard_4_rh")


def am_grid(*, bars: int, bl: Fraction) -> HarmonicGrid:
    """An A-minor grid alternating i (Am) and iv (Dm), the last bar tonic -- diatonic triads only, so
    the fixture exercises voice-leading without the raised-leading-tone spelling path."""
    slots: list[HarmonicSlot] = []
    for b in range(bars):
        tonic: bool = (b % 2 == 0) or (b == bars - 1)
        root_pc, pcs, func, num = (
            (9, frozenset({9, 0, 4}), "T", "i") if tonic else (2, frozenset({2, 5, 9}), "PD", "iv")
        )
        slots.append(HarmonicSlot(
            start=b * bl, end=(b + 1) * bl, local_key="Am", function=func, numeral=num,
            root_pc=root_pc, chord_pcs=pcs, raised_natural_pcs=frozenset(), is_dominant_prep=False,
        ))
    return HarmonicGrid(slots=tuple(slots))


def melody_led_variant(*, bars: int) -> GaitVariant:
    """A subject-generator head + high melody / low bass register targets (a singing tessitura)."""
    return GaitVariant(
        motif_rank=0, secondary_rank=0, rhythm_plan_rank=0, cadence_rank=0,
        peak_fraction=Fraction(1, 2), peak_steps=2, head_name="sic",
        head_intervals=(1, 1, -1), head_durations=(Fraction(1, 4),) * 4,
        register_targets=(74,) * bars, bass_targets=(45,) * bars,
    )


def melody_led_spec(*, bars: int, plan: AriosoPlan) -> FigurationSpec:
    """A one-span melody-led body over the whole piece (the arioso/siciliano shape)."""
    return FigurationSpec(
        start_bar=1, bars=bars, from_key="Am", lead_voice=0, progression=(1,) * bars,
        gait_variant=melody_led_variant(bars=bars), arioso_plan=plan,
    )


def melisma_plan(*, bars: int) -> AriosoPlan:
    """All-melisma classes: the deployment matches its pitch count to the (siciliano) rhythm's onsets."""
    return AriosoPlan(bar_class=("melisma",) * bars, voicing_rank=0)


def arioso_plan(*, bars: int) -> AriosoPlan:
    """A repeating sustain/melisma/sigh schedule for the cantabile (4/4) arioso reproduction."""
    cycle: tuple[str, ...] = ("sustain", "melisma", "sigh")
    return AriosoPlan(bar_class=tuple(cycle[i % 3] for i in range(bars)), voicing_rank=0)


def minimal_frame(*, mel_low: int, mel_high: int) -> SurfaceFrame:
    """A bare SurfaceFrame carrying only the singing-band bounds -- for the contract fixtures."""
    mf = MelodyFrame(
        start_bar=1, bar_length=Fraction(1, 4), metre=(4, 4), local_keys=("C",),
        mel_base=(0,), bass_base=(0,), mel_low=mel_low, mel_high=mel_high,
    )
    return SurfaceFrame(melody_frame=mf, ranges={}, lead_voice=0, acc_voices=())
