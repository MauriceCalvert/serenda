"""The prelude planner's compiler (prelude_planner_design.md sections 4d-4g).

A planned prelude is ONE flat stream of per-key engine steps -- the wheel,
the bend (4e), the interior-homecoming refusal (4f), the doorstep lock and
the connectors (4d) are all compilations into that vocabulary, and the
executor (prelude.py) is a thin deterministic loop over it.

The bend needs no chromatic machinery: the applied dominant IS degree 5 (with
its seventh) of the NEXT key -- re-key the tail of the circle and the one new
note (F# for C->G) arrives diatonically. An interior leg truncates its last
spin at the wheel step rooted on the next key's dominant; only the final leg
keeps spinning, and even it drops the circle's closing tonic so the lock's
final V7 makes the single arrival (the held-tonic close the executor appends).
"""

import math
from dataclasses import dataclass

from figuration.fortspinnung.dialogue import FOLLOWER_INTENSITIES
from figuration.fortspinnung.engine import Engine, EngineStep
from figuration.fortspinnung.keys import Key
from figuration.fortspinnung.plan_data import Connector
from figuration.fortspinnung.scale import degree_pc

# The applied dominant: degree 5 of the NEXT key, seventh for maximum lean
# (it carries the new key's one new note in BOTH directions: the sharp third
# going up the map, the natural seventh coming down).
_BEND: EngineStep = EngineStep(degree=5, bass=None, follow=False, seventh=True)
# The arch's density ladders (section 4g), least to most active. Dialogue mode
# shapes the follower (never broken -- operator readability ruling); static
# mode shapes the bass (running excluded: both voices running lost the lead).
_STATIC_ARCH: tuple[str, ...] = ("held", "sparse", "broken")
_DIALOGUE_ARCH: tuple[str, ...] = FOLLOWER_INTENSITIES


@dataclass(frozen=True)
class PlanStep:
    """One chord of the planned prelude: the key it is heard in, the engine
    step, the second voice's density (the arch), and the solo-opening flag."""

    key_pc: int
    mode: str
    step: EngineStep
    intensity: str
    solo: bool


def _leg(key: Key, nxt: Key | None, engine: Engine, repeats: int) -> list[tuple[Key, EngineStep]]:
    """One journey leg: ``repeats`` spins of ``key``'s circle. An interior leg
    (``nxt`` given) finds the last spin's step rooted on ``nxt``'s TONIC (the
    arrival the next leg's opening chord supplies) and replaces the step
    BEFORE it with the applied dominant (the bend). Aligning on the arrival --
    not on the dominant root -- is what lets a minor key bend to its relative
    major: the harmonic-minor wheel has no subtonic-rooted chord, but ii of
    E minor (F#-A-C) under the bend becomes D7 (D-F#-A-C), the same chord
    over the subtonic root. The final leg drops the circle's closing tonic so
    the ending lock follows unresolved."""
    spins = list(engine.circle) * repeats
    if nxt is None:
        assert spins[-1].degree == 1, (
            f"engine {engine.name!r}: the final leg drops the circle's closing "
            f"tonic, but the circle ends on degree {spins[-1].degree} -- use an "
            f"engine whose circle closes on 1"
        )
        return [(key, s) for s in spins[:-1]]
    aligned = [j for j, s in enumerate(spins)
               if j >= 1 and degree_pc(key.pc, key.mode, s.degree) == nxt.pc]
    assert aligned, (
        f"the {engine.name!r} wheel in key pc {key.pc} {key.mode} has no chord "
        f"rooted on the tonic of pc {nxt.pc} {nxt.mode} -- this hop cannot "
        f"bend; bridge it with a connector (compile_connector, section 4d)"
    )
    return [(key, s) for s in spins[:aligned[-1] - 1]] + [(nxt, _BEND)]


def _arch(i: int, lock_start: int, total: int, ladder: tuple[str, ...]) -> str:
    """The intensity at step ``i`` (section 4g): a half-sine rise from sparse
    beginnings to the climax AT the lock's first step, then a straight fall
    across the lock -- the thinning that lets the single arrival land."""
    if i <= lock_start:
        shape = math.sin(math.pi * i / (2 * lock_start))
    else:
        shape = (total - 1 - i) / (total - 1 - lock_start)
    return ladder[round(shape * (len(ladder) - 1))]


def compile_prelude(
    *, journey: tuple[Key, ...], engine: Engine, lock: tuple[EngineStep, ...],
    repeats: int = 1, solo_chords: int = 0, dialogue: bool = True,
) -> tuple[PlanStep, ...]:
    """The whole piece as PlanSteps: each journey leg spun and bent, the
    doorstep lock in the final key, the arch's intensities and the solo flags
    assigned. The executor appends the held-tonic close (the one PAC)."""
    assert journey, "a journey needs at least its home key"
    assert all(a != b for a, b in zip(journey, journey[1:])), (
        f"journey repeats a key back-to-back: {journey} -- drop the duplicate"
    )
    assert repeats >= 1, f"repeats must be >= 1, got {repeats}"
    keyed: list[tuple[Key, EngineStep]] = []
    for k, leg_key in enumerate(journey):
        nxt = journey[k + 1] if k + 1 < len(journey) else None
        keyed.extend(_leg(leg_key, nxt, engine, repeats))
    lock_start = len(keyed)
    assert 0 <= solo_chords < lock_start, (
        f"solo_chords must leave spun chords before the lock: "
        f"need 0 <= solo_chords < {lock_start}, got {solo_chords}"
    )
    final = journey[-1]
    keyed.extend((final, s) for s in lock)
    ladder = _DIALOGUE_ARCH if dialogue else _STATIC_ARCH
    return tuple(
        PlanStep(key_pc=key.pc, mode=key.mode, step=s,
                 intensity=_arch(i, lock_start, len(keyed), ladder), solo=i < solo_chords)
        for i, (key, s) in enumerate(keyed)
    )


def compile_connector(*, connector: Connector, to_key: Key) -> tuple[PlanStep, ...]:
    """A bridge (section 4d) as PlanSteps: the connector's leaning cell once
    per mode, keys stepping ``semitones`` per cell, the LAST cell landing on
    ``to_key`` (Monte to G major visits F then G; Fonte to C visits Dm then C).
    Splice between legs when a journey hop is too far for the bend."""
    n = len(connector.modes)
    steps: list[PlanStep] = []
    for r, mode in enumerate(connector.modes):
        pc = (to_key.pc - connector.semitones * (n - 1 - r)) % 12
        steps.extend(PlanStep(key_pc=pc, mode=mode, step=s, intensity="held", solo=False)
                     for s in connector.cell)
    return tuple(steps)
