"""Read the capability-port fields off an instrument's actuator block.

Split out of driver_scoring (M008 size): the one place an actuator dict is read
into the physical `Instrument` fields -- the natural-brass fundamental, the
physical leap ceiling, the simultaneity, and the breath constraint. Shared by the
keyboard and consort builders (A007); driver_scoring re-imports `_capability_fields`
so its callers resolve it unchanged.
"""
from fractions import Fraction


def _capability_fields(actuator: dict) -> dict[str, object]:
    """The capability-port fields read off an instrument's actuator block: the
    natural-brass fundamental, the physical leap ceiling, the simultaneity, and
    the breath constraint (requires_rest / breath_unit). Defensive against a
    faulty YAML (breath_unit present iff the body breathes), exactly as the
    retired instrument_profile parse was."""
    hf: object = actuator.get("harmonics_fundamental")
    ml: object = actuator.get("max_leap")
    ms: object = actuator.get("max_simultaneous")
    rr: object = actuator.get("requires_rest", False)
    bu: object = actuator.get("breath_unit")
    assert isinstance(rr, bool), (
        f"actuator `requires_rest` must be a bool, got {rr!r}; fix the "
        f"instrument YAML"
    )
    if rr:
        assert bu is not None, (
            f"actuator sets requires_rest but no `breath_unit`; a breathing "
            f"instrument needs its breath span (whole-note units) -- fix the "
            f"instrument YAML"
        )
        breath_unit: Fraction | None = Fraction(str(bu))
        assert breath_unit > 0, (
            f"actuator `breath_unit` must be positive, got {bu!r}"
        )
    else:
        assert bu is None, (
            f"actuator sets `breath_unit` {bu!r} but requires_rest is false; "
            f"breath_unit belongs only to a breathing instrument -- fix the "
            f"instrument YAML"
        )
        breath_unit = None
    return {
        "harmonics_fundamental": int(hf) if hf is not None else None,
        "physical_max_leap": int(ml) if ml is not None else None,
        "max_simultaneous": int(ms) if ms is not None else 1,
        "requires_rest": rr,
        "breath_unit": breath_unit,
    }
