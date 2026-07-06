"""Journey-leg engine legality for prelude forms (prelude_refactor_plan.md 9.1).

The per-leg engine knob is coupled to journey geometry and to plan position:
an interior leg must BEND (its wheel must contain a chord rooted on the next
station's tonic), the final leg's circle must close on degree 1 (the dropped
tonic the lock follows), and a cadential oscillator manufactures interior
closes anywhere but the opening leg. Validated at PARSE time over both tours
-- feasibility is transposition-invariant, so one canonical home per mode
covers every real home -- with each rule falsifiable by a rejecting fixture
(fortspinnung_forms_test). The compiler's own asserts (plan._leg,
compile_prelude) stay the exact runtime gate for direct callers; this module
refuses a bad recipe at the data seam instead of at compose time.
"""

from figuration.fortspinnung.engine_library import Engine, load_engine
from figuration.fortspinnung.forms_recipe import PreludeForm
from figuration.fortspinnung.keys import Key
from figuration.fortspinnung.scale import degree_pc

# One home per mode: bend-feasibility depends only on the interval and modes
# between consecutive stations, never on the absolute home pitch.
_CANONICAL_HOMES: tuple[Key, Key] = (Key(0, "major"), Key(9, "minor"))


def can_bend(*, engine: Engine, key: Key, nxt: Key) -> bool:
    """True when ``engine``'s circle in ``key`` contains a chord rooted on
    ``nxt``'s tonic -- the seat plan._leg replaces with the applied dominant.
    Root EXISTENCE is the parse-time truth (a match only at circle index 0
    still bends once ``repeats >= 2`` spins past it); the exact per-repeats
    alignment stays plan._leg's own assert."""
    return any(degree_pc(key.pc, key.mode, s.degree) == nxt.pc for s in engine.circle)


def validate_leg(*, form: str, k: int, engine: Engine, key: Key, nxt: Key | None) -> None:
    """One journey leg's legality: position (cadential = opening leg only),
    bend (interior legs), close-on-1 (the final leg)."""
    assert k == 0 or engine.spinning, (
        f"form {form!r}: leg {k} rides the cadential oscillator {engine.name!r} -- "
        f"cadential engines are legal only as the opening leg (9.1: anywhere later "
        f"they manufacture interior closes); use a spinning engine"
    )
    if nxt is None:
        assert engine.circle[-1].degree == 1, (
            f"form {form!r}: the final leg's engine {engine.name!r} must close its "
            f"circle on degree 1 (the dropped tonic the lock follows), but it ends "
            f"on degree {engine.circle[-1].degree}"
        )
        return
    assert can_bend(engine=engine, key=key, nxt=nxt), (
        f"form {form!r}: leg {k} ({engine.name!r} in pc {key.pc} {key.mode}) has no "
        f"chord rooted on the next station's tonic (pc {nxt.pc} {nxt.mode}) -- this "
        f"hop cannot bend; give the leg an engine whose circle reaches that root"
    )


def validate_form_engines(form: PreludeForm) -> None:
    """Every leg of BOTH tours is legal under its per-leg engine (9.1) --
    called by parse_form, so an illegal recipe throws at the data seam with
    the form named, never at compose time."""
    for home in _CANONICAL_HOMES:
        keys = form.journey(home)
        engines = tuple(load_engine(n) for n in form.leg_engines[: len(keys)])
        for k, (key, engine) in enumerate(zip(keys, engines)):
            nxt = keys[k + 1] if k + 1 < len(keys) else None
            validate_leg(form=form.name, k=k, engine=engine, key=key, nxt=nxt)
