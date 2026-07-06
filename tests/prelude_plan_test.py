"""The planner's compiler: bends, homecoming refusal, the doorstep lock, the
arch, the connectors (docs/Tier4_Specs/prelude_planner.md; design sections
4d-4g). Falsifiable: an unbent plan keeps the old key's chord at the seam (no
leading tone), an unrefused plan keeps the wheel's closing tonic, an inert
arch leaves the intensities flat, and an unbendable hop must throw naming the
connector escape."""

import pytest

from figuration.fortspinnung.engine_library import load_engine
from figuration.fortspinnung.keys import Key
from figuration.fortspinnung.plan import compile_connector, compile_prelude
from figuration.fortspinnung.plan_data import load_connector, load_ending_lock
from figuration.fortspinnung.scale import chord_pcs, degree_pc

_ENGINE = load_engine("descending_fifths")
_LOCK = load_ending_lock()
_C, _G = Key(0, "major"), Key(7, "major")
_JOURNEY = (_C, _G, _C)


def check_bend_is_the_applied_dominant_with_the_new_note() -> None:
    """The seam chord is degree 5 + seventh IN THE NEXT KEY and carries the
    new key's leading tone (F# for C -> G) -- design section 4e's one altered
    chord, diatonically expressed by the window slide. Checked on a dominant-
    ending journey (C -> G, lock in C) so the bend is followed by the new key's
    actual spin (degree-1 arrival), not immediately re-bent onward."""
    plan = compile_prelude(journey=(_C, _G), engine=_ENGINE, lock=_LOCK,
                           repeats=2, lock_key=_C)
    seam = min(i for i, ps in enumerate(plan) if ps.key_pc == 7)
    bend = plan[seam]
    assert bend.step.degree == 5 and bend.step.seventh, f"seam step is {bend.step}"
    pcs, root = chord_pcs(bend.key_pc, bend.mode, 5, seventh=True)
    assert root == degree_pc(7, "major", 5) and 6 in pcs, (
        f"the bend must sound the new leading tone F# (pc 6), got {sorted(pcs)}"
    )
    assert plan[seam - 1].key_pc == 0 and plan[seam + 1].step.degree == 1, (
        "the bend must sit between the old key's spin and the new key's arrival"
    )


def check_interior_homecoming_is_refused() -> None:
    """Home-key steps form exactly two stretches -- the opening leg and the
    final leg+lock -- and the final wheel's closing tonic is dropped so the
    lock's V7 makes the single arrival (design section 4f)."""
    plan = compile_prelude(journey=_JOURNEY, engine=_ENGINE, lock=_LOCK)
    at_home = [ps.key_pc == 0 for ps in plan]
    runs = sum(1 for i, h in enumerate(at_home) if h and (i == 0 or not at_home[i - 1]))
    assert runs == 2 and at_home[-1], f"home-key stretches != 2 in {at_home}"
    body = plan[:-len(_LOCK)]
    assert body[-1].step.degree != 1, "the final leg must drop the wheel's closing tonic"
    lock = plan[-len(_LOCK):]
    assert len(lock) == 9, "the ~4-bar wind-down (operator ruling 2026-07-03)"
    assert [ps.step.degree for ps in lock] == [5, 1] * 4 + [5]
    assert all(ps.step.bass == 5 for ps in lock), "the lock rides the dominant pedal"
    assert all(ps.key_pc == 0 for ps in lock), "the lock is in the final key"


def check_arch_rises_to_the_lock_and_thins_to_the_close() -> None:
    """Design section 4g (the uniform-texture path): sparse start, densest at
    the lock's first step, held again by the lock's last step (the thinning
    that lets the PAC land)."""
    plan = compile_prelude(journey=_JOURNEY, engine=_ENGINE, lock=_LOCK, chords_per_lead=4)
    lock_start = len(plan) - len(_LOCK)
    assert plan[0].intensity == "held" and plan[lock_start].intensity == "sparse"
    assert plan[-1].intensity == "held", "the surface must thin into the arrival"
    static = compile_prelude(journey=_JOURNEY, engine=_ENGINE, lock=_LOCK)
    assert static[lock_start].intensity == "broken", (
        "the static arch must climb its full ladder to the lock"
    )


def check_unbendable_hop_throws_naming_the_connector() -> None:
    """A hop to a key whose tonic roots no wheel chord (C -> C# major) cannot
    bend; the compiler must throw at source pointing at the connectors."""
    with pytest.raises(AssertionError, match="connector"):
        compile_prelude(journey=(_C, Key(1, "major"), _C), engine=_ENGINE, lock=_LOCK)


def check_connectors_step_by_whole_steps_with_leaning_cells() -> None:
    """Fonte to C visits Dm then C (falling, minor then major); Monte to G
    visits F then G (climbing). Every cell is V7 -> I in its local key."""
    fonte = compile_connector(connector=load_connector("fonte"), to_key=_C)
    assert [(ps.key_pc, ps.mode) for ps in fonte[::2]] == [(2, "minor"), (0, "major")]
    monte = compile_connector(connector=load_connector("monte"), to_key=_G)
    assert [(ps.key_pc, ps.mode) for ps in monte[::2]] == [(5, "major"), (7, "major")]
    for seg in (fonte, monte):
        assert [ps.step.degree for ps in seg] == [5, 1, 5, 1]
        assert seg[0].step.seventh and seg[2].step.seventh, "the lean is a V7"
