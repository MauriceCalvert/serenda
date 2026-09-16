"""The HELD PEDAL of a device-schedule body, read off the tiled blocks: which body bars' bass holds
a degree, and which blocks are pedals (prelude_break_plan.md S5.3 B1b).

Two consumers, one reading (A007). The HARMONY walk keeps a held degree a chord tone over the bars a
spun pedal holds (`planner.phrase_plan`'s `held`), because the spun pedal sounds that degree in the
bass under every chord of its span and refuses a chord without it (`realizer.spun_pedal`) -- the
corpus's tonic-pedal openings set I, IV and vi over the pedal at bar level. The BREAK plan never
crests a drawn swell on a pedal block of either kind: a held foundation is not a diminution panel,
and on the VM gather the swell was a silent no-op whose sustain widened the pedal instead.

Only the SPUN pedal (a state spin over a `pedal` harmony op -- `D.pedal.tonic`) constrains the walk:
the VM gather keeps its own arc harmony (device_schedule_gather_harmony) over a companion that walks,
and every genre without a spun pedal plans byte-identically. Held from the brief's seams off
`device_schedule_model` (at the M008 cap), as `device_schedule_break` is.
"""
from __future__ import annotations

from composition_model.device_schedule_geometry import recipes
from planner.key_planner import key_at_bar

_SPIN_POLICY: str = "spin"
_PEDAL_OP: str = "pedal"


def held_degrees(
    *, blocks: list[tuple[int, int, str]], key_journey: list[tuple[int, str]],
) -> dict[int, int]:
    """Body bar INDEX (0-based from the first block) -> the degree its bass holds, for every bar of
    a spun pedal block; empty when the body holds none. A held run must sound in one key -- a key
    seam inside a pedal would move the bass it holds -- so a run crossing one is refused by name."""
    assert blocks, "held_degrees: the body has no blocks to read a pedal from"
    first: int = blocks[0][0]
    held: dict[int, int] = {}
    for start, bars, dev in blocks:
        recipe = recipes().device(dev)
        if recipe.policy != _SPIN_POLICY or recipe.harmony.op != _PEDAL_OP:
            continue
        assert recipe.harmony.degree is not None, (
            f"pedal device {dev!r} names no held degree; give its harmony a `degree` in "
            f"base_recipes.yaml")
        held.update({bar - first: recipe.harmony.degree for bar in range(start, start + bars)})
    crossed: list[int] = [
        index + first for index in held if index + 1 in held
        and key_at_bar(key_journey=key_journey, bar=index + first)
        != key_at_bar(key_journey=key_journey, bar=index + first + 1)]
    assert not crossed, (
        f"a held pedal crosses a key seam after bar(s) {crossed}: the journey changes key inside a "
        f"pedal the bass holds. The spine's phase boundary must fall outside the pedal block")
    return held


def pedal_blocks(*, blocks: list[tuple[int, int, str]]) -> frozenset[int]:
    """The indices of the blocks whose bass holds a pedal (any policy): never a swell panel."""
    return frozenset(
        i for i, (_start, _bars, dev) in enumerate(blocks)
        if recipes().device(dev).harmony.op == _PEDAL_OP)
