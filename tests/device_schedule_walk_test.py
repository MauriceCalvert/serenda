"""Device-schedule loader + walk (operator 2026-07-14).

The loader ships fixtures it MUST reject (a validator that never fails proves nothing). The
walk asserts: lambda=0 reproduces a member's exact form, the R length knob is monotone, R=1 is
refused, and every plan cadences.
"""
import copy
import random

import pytest

from device_schedule.device_schedule_grammar_load import parse_schedule_grammar
from device_schedule.device_schedule_walk import walk_schedule

_MEMBER_PATH = ["D.trade", "D.sequence.down", "D.pedal", "D.close"]


def _raw() -> dict:
    return {
        "meta": {"type": "toy"},
        "schedule": {
            "R": 0.9,
            "start": {"D.trade": 3, "D.sequence.down": 1},
            "transitions": {
                "D.trade": {"D.sequence.down": 5, "D.close": 2},
                "D.sequence.down": {"D.close": 4, "D.pedal": 2, "END": 1},
                "D.pedal": {"D.close": 3},
            },
        },
        "members": [{"piece_id": 1, "mode": "major", "bars": 20, "path": list(_MEMBER_PATH)}],
    }


def _grammar():
    return parse_schedule_grammar(_raw(), source="toy")


# --- loader: the valid case parses --------------------------------------------------------

def check_parses_valid_grammar():
    g = _grammar()
    assert g.type_name == "toy"
    assert g.r_default == 0.9
    assert g.start["D.trade"] == 3
    assert g.member(1).path == tuple(_MEMBER_PATH)


def check_figures_span_is_accepted_and_optional():
    """A slice may carry its own mined figure overlay in its grammar. This loader does not read
    it (the realizer does) but must ACCEPT it, and must keep accepting a grammar without one."""
    assert "figures" not in _raw(), "the toy grammar states no figure overlay"
    parse_schedule_grammar(_raw(), source="toy")
    raw = _raw()
    raw["figures"] = {"F.scale": {"realize": "scale", "currency": {16: 100}}}
    parse_schedule_grammar(raw, source="toy")


def check_span_bars_is_optional_and_falls_back_per_device():
    """A grammar with no `span_bars` block leaves every device on the shared authored base
    recipe, so a slice that has not been span-mined composes exactly as before; a grammar that
    states some devices overrides ONLY those. Falsifiable both ways below."""
    assert _grammar().span_bars == {}, "an un-mined slice states no spans"
    assert _grammar().bars_of("D.trade", base=4) == 4, "with no mine the base recipe stands"
    raw = _raw()
    raw["schedule"]["span_bars"] = {"D.trade": 19}
    mined = parse_schedule_grammar(raw, source="toy")
    assert mined.bars_of("D.trade", base=4) == 19, "a mined span must win over the base recipe"
    assert mined.bars_of("D.pedal", base=3) == 3, (
        "a device the slice did not mine must still read the base recipe -- the override is per "
        "DEVICE, not per file")


# --- loader: MUST-REJECT fixtures (falsifiable) -------------------------------------------

@pytest.mark.parametrize("mutate, needle", [
    (lambda d: d["schedule"].__setitem__("R", 1.0), "R must be"),           # R=1 never terminates
    (lambda d: d["schedule"].__setitem__("R", -0.1), "R must be"),
    (lambda d: d["schedule"]["start"].__setitem__("D.bogus", 2), "unknown device"),
    (lambda d: d["schedule"]["transitions"]["D.trade"].__setitem__("D.bogus", 1), "unknown successor"),
    (lambda d: d["schedule"].__setitem__("start", {}), "empty"),
    (lambda d: d["schedule"]["start"].__setitem__("D.trade", 0), "positive integer"),
    (lambda d: d["schedule"]["start"].__setitem__("D.trade", 1.5), "positive integer"),
    (lambda d: d.pop("schedule"), "missing top keys"),
    (lambda d: d["schedule"].pop("transitions"), "needs R+start+transitions"),
    (lambda d: d["members"][0]["path"].append("D.bogus"), "unknown device"),
    # A span_bars block is only an override if it names a device the walk knows: a typo would
    # silently fall back to the base recipe, leaving a grammar that looks mined and is not.
    (lambda d: d["schedule"].__setitem__("span_bars", {"D.bogus": 4}), "unknown device"),
    (lambda d: d["schedule"].__setitem__("span_bars", {"D.trade": 0}), "positive integer"),
    (lambda d: d["schedule"].__setitem__("span_bars", {"D.trade": 2.5}), "positive integer"),
    # A misspelled top-level span is the same hazard one level up: `figure:`/`figurez:` would be
    # silently absorbed, the realizer would read the shared other-slice overlay, and the grammar
    # would look figure-mined when it is not.
    (lambda d: d.__setitem__("figure", {"F.scale": {}}), "unknown top-level key"),
    (lambda d: d.__setitem__("schedules", {}), "unknown top-level key"),
])
def check_rejects_malformed(mutate, needle):
    data = copy.deepcopy(_raw())
    mutate(data)
    with pytest.raises(AssertionError) as excinfo:
        parse_schedule_grammar(data, source="bad")
    assert needle in str(excinfo.value)


# --- walk: behaviour ----------------------------------------------------------------------

def check_lambda0_reproduces_member_form():
    g = _grammar()
    for s in range(30):
        assert walk_schedule(g, rng=random.Random(s), lam=0.0, mold_piece=1) == _MEMBER_PATH


def check_every_plan_cadences():
    g = _grammar()
    for s in range(60):
        assert walk_schedule(g, rng=random.Random(s))[-1] == "D.close"


def check_length_targeted_walk_fills_the_target_with_body_devices():
    """The target is the BODY -- the terminal D.close is appended past it by the close engine
    (close_append), so its span no longer counts. The walk stops at the FIRST device whose span
    completes the target and never runs a device further; when the grammar runs out of develop
    transitions first it stops short, and that is the only way it may."""
    g = _grammar()

    def bars_of(_dev: str) -> int:
        return 4

    for s in range(30):
        plan = walk_schedule(g, rng=random.Random(s), target_bars=10, bars_of=bars_of)
        assert plan[-1] == "D.close"
        spans = [bars_of(d) for d in plan[:-1]]
        assert sum(spans[:-1]) < 10, f"walked on after the body had filled the target: {plan}"
        if sum(spans) < 10:
            develop = {k for k in g.transitions.get(plan[-2], {}) if k not in ("D.close", "END")}
            assert not develop, f"stopped short of the target with {develop} still available: {plan}"


def check_R_is_monotone_in_length():
    g = _grammar()

    def mean_len(r: float) -> float:
        return sum(len(walk_schedule(g, rng=random.Random(s), r=r)) for s in range(400)) / 400

    lo, mid, hi = mean_len(0.0), mean_len(0.6), mean_len(0.95)
    assert lo < mid < hi, f"length must rise with R, got {lo} {mid} {hi}"


def check_deterministic_per_seed():
    g = _grammar()
    assert walk_schedule(g, rng=random.Random(7)) == walk_schedule(g, rng=random.Random(7))


def check_R1_is_refused():
    with pytest.raises(AssertionError):
        walk_schedule(_grammar(), rng=random.Random(0), r=1.0)


def check_lambda_below_1_needs_a_mold():
    with pytest.raises(AssertionError):
        walk_schedule(_grammar(), rng=random.Random(0), lam=0.5, mold_piece=None)
