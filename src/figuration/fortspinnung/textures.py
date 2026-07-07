"""Per-section texture for the planned prelude (finding #0120 Tier 1).

A ``LegTexture`` is one journey leg's voice relationship -- the operator's
approved map vocabulary: DIALOGUE (``chords_per_lead`` set: the carrier-swap
trade on a LEG-LOCAL schedule, ``intensity`` = the follower's density) or
STATIC (None: the lead runs over a bass at ``intensity`` -- ``held`` is the
still floor / pedal, ``broken`` the arpeggiated drive). ``solo_tail`` strips
a leg's last chords to the lead alone (the liquidation's final dissolution).

This module owns ALL per-step texture assignment: the per-leg map, and the
uniform fall-back the short planner batch still uses (one texture everywhere,
its intensity shaped by the section-4g half-sine arch). The compiler
(plan.py) supplies segment lengths; the executor (prelude.py) only dispatches.
"""

import math
import random
from dataclasses import dataclass

from figuration.fortspinnung.bass import INTENSITIES
from figuration.fortspinnung.bass_engines import MODES
from figuration.fortspinnung.dialogue import FOLLOWER_INTENSITIES, lead_is_high
from figuration.fortspinnung.slot_figure import CLASSIC, StepFigure

# The carrier-swap SCHEDULE (operator ear-ruling 2026-07-05: the trade should not
# land "always after N chords"). Each lead runs a stretch whose length shrinks
# from ``base * _SWAP_OPEN`` at the piece opening to ``base * _SWAP_CLIMAX`` at the
# climax (so the trade quickens toward the arrival), jittered +- _SWAP_JITTER
# chords from the seed (a bit of randomness). ``base`` is the leg's own
# chords_per_lead. seed None keeps the fixed leg-local cadence (lead_is_high).
_SWAP_OPEN: float = 1.4      # stretch multiplier at the opening (slower trade)
_SWAP_CLIMAX: float = 0.6    # ... shrinking to this at the climax (faster trade)
_SWAP_JITTER: int = 1        # +- chords of seeded randomness per stretch


def _swap_leads(
    leg_len: int, g0: int, lock_start: int, base: int, rng: random.Random,
) -> list[bool]:
    """Accelerating + jittered carrier-swap leads for a dialogue leg of
    ``leg_len`` chords opening at global position ``g0``: opens on the high
    voice, each lead running a stretch that shrinks from the opening to the
    climax (``lock_start``) and jitters, so the trade never reads as a fixed
    period and speeds up toward the single arrival."""
    leads: list[bool] = []
    high: bool = True
    while len(leads) < leg_len:
        frac: float = min(1.0, (g0 + len(leads)) / max(1, lock_start))
        accel: float = _SWAP_OPEN + (_SWAP_CLIMAX - _SWAP_OPEN) * frac
        stretch: int = max(1, round(base * accel) + rng.randint(-_SWAP_JITTER, _SWAP_JITTER))
        leads.extend([high] * min(stretch, leg_len - len(leads)))
        high = not high
    return leads

# The ordered DENSITY scale the uniform arch climbs (``running`` excluded --
# both voices running was auditioned and rejected, the lockstep ruling).
_ARCH_STATIC: tuple[str, ...] = tuple(i for i in INTENSITIES if i != "running")
# Static-texture low-voice vocabulary: the density scale plus the #0121
# accompaniment engines (walking / pulse / ornament) -- what a LegTexture may
# select; the engines are texture choices, not arch rungs.
STATIC_INTENSITIES: tuple[str, ...] = _ARCH_STATIC + MODES
# Floors that SUSTAIN the voicing spine's inner tone (the dyad) -- the only
# textures a suspension chain can ride (#0121 Engine 3).
_DYAD_FLOORS: tuple[str, ...] = ("held", "ornament", "pulse")
# One per-step texture mark: (intensity, lead_high, solo, figure, suspend).
# ``lead_high`` None renders static; True/False names the dialogue's leading
# voice at that chord; ``figure`` is the chord's StepFigure realisation;
# ``suspend`` is the chain role: "anchor" (take the third) / "hold" (keep the
# previous inner tone -- the prepared seventh) / None.
StepMark = tuple[str, bool | None, bool, StepFigure, str | None]


@dataclass(frozen=True)
class LegTexture:
    """One leg's texture: dialogue when ``chords_per_lead`` is set (the swap
    restarts at the leg -- statement first), static when None. ``intensity``
    is the follower's density (dialogue) or the bass's (static);
    ``solo_tail`` renders the leg's last N chords by the lead alone.
    ``figure`` (#0120 Cause 3) is the leg's figure realisation -- note value /
    head-note count / rider; ``accel_to`` switches to a second figure at the
    leg's midpoint (the acceleration drive). Slot figures are STATIC-texture
    only: the dialogue answer machinery rides the classic 16th surface."""

    intensity: str
    chords_per_lead: int | None = None
    solo_tail: int = 0
    figure: StepFigure = CLASSIC
    accel_to: StepFigure | None = None
    settle_to: str | None = None
    suspend: bool = False
    # A FIXED statement-prefix length: switch figure->accel_to after this many
    # chords instead of at the leg midpoint (so the Vordersatz statement stays
    # short while the spinning grows with the rounds). None = the midpoint default.
    accel_at: int | None = None

    def __post_init__(self) -> None:
        assert self.accel_at is None or self.accel_at >= 1, (
            f"accel_at must be >= 1 statement chord before the switch, got {self.accel_at}"
        )
        assert self.accel_at is None or self.accel_to is not None, (
            "accel_at sets WHEN the figure switches to accel_to -- it needs accel_to set"
        )
        trading = self.chords_per_lead is not None
        allowed = FOLLOWER_INTENSITIES if trading else STATIC_INTENSITIES
        assert self.intensity in allowed, (
            f"{'a dialogue follower' if trading else 'a static bass'} takes "
            f"intensity in {list(allowed)}, got {self.intensity!r}"
        )
        assert self.settle_to is None or self.settle_to in allowed, (
            f"settle_to must come from the same vocabulary as intensity "
            f"({list(allowed)}), got {self.settle_to!r}"
        )
        assert not trading or self.chords_per_lead >= 1, (
            f"chords_per_lead must be >= 1 chord per lead stretch, got {self.chords_per_lead}"
        )
        assert self.solo_tail >= 0, f"solo_tail must be >= 0 chords, got {self.solo_tail}"
        assert not (trading and (self.figure != CLASSIC or self.accel_to is not None)), (
            "slot/augmented figures are static-texture only -- a dialogue leg "
            "rides the classic 16th surface (the answer machinery expects it)"
        )
        assert not self.suspend or self.intensity in _DYAD_FLOORS, (
            f"suspensions ride the sustained inner tone, so suspend=True needs a "
            f"dyad-bearing floor {list(_DYAD_FLOORS)}, got {self.intensity!r}"
        )


def leg_marks(
    tx: LegTexture, leg_len: int, g0: int = 0,
    lock_start: int = 0, rng: random.Random | None = None,
) -> list[StepMark]:
    """The per-step marks for one ``leg_len``-chord leg opening at global
    position ``g0``: the intensity constant -- or easing to ``tx.settle_to`` at
    the leg midpoint (the graceful wind-down) -- the last ``solo_tail`` chords
    the lead alone, the figure ``tx.figure`` switching to ``tx.accel_to`` at the
    midpoint. A dialogue leg's carrier-swap opens on the high voice; with ``rng``
    the stretch lengths accelerate toward the climax and jitter (_swap_leads),
    else they keep the fixed leg-local cadence (lead_is_high)."""
    assert 0 <= tx.solo_tail < leg_len, (
        f"solo_tail must leave at least one accompanied chord: "
        f"need 0 <= solo_tail < {leg_len}, got {tx.solo_tail}"
    )
    if tx.chords_per_lead is None:
        leads: list[bool] | None = None
    elif rng is None:
        leads = [lead_is_high(j, tx.chords_per_lead) for j in range(leg_len)]
    else:
        leads = _swap_leads(leg_len, g0, lock_start, tx.chords_per_lead, rng)
    # The figure switches to accel_to after a FIXED accel_at chords (a short
    # statement prefix) when set, else at the leg midpoint.
    accel_j: int = leg_len // 2 if tx.accel_at is None else min(tx.accel_at, leg_len)
    return [(tx.intensity if tx.settle_to is None or j < leg_len // 2 else tx.settle_to,
             None if leads is None else leads[j],
             j >= leg_len - tx.solo_tail,
             tx.figure if tx.accel_to is None or j < accel_j else tx.accel_to,
             None if not tx.suspend or j == leg_len - 1   # never the bend/last step
             else ("anchor" if j % 2 == 0 else "hold"))
            for j in range(leg_len)]


def _arch(i: int, lock_start: int, total: int, ladder: tuple[str, ...]) -> str:
    """The uniform path's intensity at step ``i`` (section 4g): a half-sine
    rise to the climax AT the lock's first step, then a straight fall across
    the lock -- the thinning that lets the single arrival land."""
    if i <= lock_start:
        shape = math.sin(math.pi * i / (2 * lock_start))
    else:
        shape = (total - 1 - i) / (total - 1 - lock_start)
    return ladder[round(shape * (len(ladder) - 1))]


def step_marks(
    *, lens: list[int], lock_start: int, chords_per_lead: int | None,
    textures: tuple[LegTexture, ...] | None, solo_chords: int,
    seed: int | None = None,
) -> list[StepMark]:
    """Every step's texture mark for segment lengths ``lens`` (one per journey
    leg, plus the lock last). UNIFORM (``textures`` None): one texture
    everywhere -- the arch shapes the intensity, the swap phase runs
    piece-global, solo is the opening prefix. TEXTURED: one LegTexture per
    segment, swap phases leg-local, intensity per leg (the map IS the arch)."""
    total = sum(lens)
    if textures is None:
        ladder = FOLLOWER_INTENSITIES if chords_per_lead is not None else _ARCH_STATIC
        return [(_arch(i, lock_start, total, ladder),
                 None if chords_per_lead is None else lead_is_high(i, chords_per_lead),
                 i < solo_chords, CLASSIC, None) for i in range(total)]
    assert chords_per_lead is None, (
        "with a texture map the swap cadence lives per leg "
        "(LegTexture.chords_per_lead) -- do not also pass a global chords_per_lead"
    )
    assert len(textures) == len(lens), (
        f"the texture map needs one LegTexture per journey leg plus one for "
        f"the lock: {len(lens)} entries, got {len(textures)}"
    )
    assert solo_chords <= lens[0], (
        f"the opening solo must sit inside the first leg ({lens[0]} chords), "
        f"got solo_chords={solo_chords}"
    )
    rng: random.Random | None = None if seed is None else random.Random(seed)
    flat: list[StepMark] = []
    g0: int = 0
    for tx, n in zip(textures, lens):
        flat.extend(leg_marks(tx, n, g0, lock_start, rng))
        g0 += n
    return [(ints, lead, solo or i < solo_chords, fig, susp)
            for i, (ints, lead, solo, fig, susp) in enumerate(flat)]
