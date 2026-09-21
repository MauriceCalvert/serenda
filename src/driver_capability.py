"""Read an instrument's actuator block into the physical `Instrument` a voice rides.

Split out of driver_scoring (M008 size): the one place an actuator dict is read
into the physical `Instrument` fields -- the natural-brass fundamental, the
simultaneity, and the breath constraint -- and the one builder of a keyboard HAND
as a voice's Instrument (`hand_instrument`), shared by the keyboard pair
(`keyboard_scoring`) and a consort voice bound to one hand (A007,
docs/Tier3_Design/consort_hand_binding.md). driver_scoring re-imports these names so
its callers resolve them unchanged. The instrument file itself is read through
``playability_schema_loader.load_instrument_data`` -- the one validated reader (#0380) --
so a hand can never be built off a misspelt or out-of-range field.
"""
from fractions import Fraction
from pathlib import Path

from common.constants import INSTRUMENTS_DIR, MIDI_PROGRAM_HARPSICHORD
from common.domain import Instrument
from playability.playability_schema_loader import load_instrument_data

# The two hands a keyboard instrument file declares, and each one's short label in its
# voice's Instrument name (`harpsichord_rh`).
RIGHT_HAND: str = "right_hand"
LEFT_HAND: str = "left_hand"
HAND_LABELS: dict[str, str] = {RIGHT_HAND: "rh", LEFT_HAND: "lh"}


def _opt_int(value: object) -> int | None:
    """An optional int actuator field (a tessitura hint): the int of a present
    value, else None."""
    return int(value) if value is not None else None


def hand_instrument(
    *, instrument: str, actuator: str, plans_alone: bool = False,
) -> Instrument:
    """One HAND of the keyboard *instrument* as the Instrument a voice rides: that hand's
    range and tessitura, the keyboard's GM program, and the keyboard as its `body` -- both
    hands ride ONE physical keyboard, so the compass clamp (#0074) unions them and a line
    crossing into the other hand's register is keyboard writing (S001), not a fault.

    `plans_alone` (#0400) marks a hand a voice is bound to for the WHOLE piece -- a mixed
    consort's keyboard voice: it then PLANS in this hand's own band (`planning_body`)
    instead of the keyboard's union, its compass unchanged. The keyboard pair
    (`keyboard_scoring`), whose hands are not fixed to voices, leaves it False and keeps
    the union band byte-identically."""
    path: Path = INSTRUMENTS_DIR / f"{instrument}.yaml"
    data: dict = load_instrument_data(path)
    hands: dict[str, dict] = {a["name"]: a for a in data["actuators"]}
    assert actuator in hands and actuator in HAND_LABELS, (
        f"{instrument!r} hand {actuator!r}: a keyboard hand is one of {sorted(HAND_LABELS)} "
        f"and the instrument declares {sorted(hands)}; bind a declared hand")
    block: dict = hands[actuator]
    rng: list[int] = block["range"]
    gm: object = data.get("gm_program")
    name: str = f"{instrument}_{HAND_LABELS[actuator]}"
    return Instrument(
        name=name,
        sounding_low=int(rng[0]),
        sounding_high=int(rng[1]),
        written_low=int(rng[0]),
        written_high=int(rng[1]),
        transposition=0,
        monophonic=True,
        tessitura_high=_opt_int(block.get("tessitura_high")),
        tessitura_low=_opt_int(block.get("tessitura_low")),
        gm_program=int(gm) if gm is not None else MIDI_PROGRAM_HARPSICHORD,
        body=instrument,
        planning_body=name if plans_alone else "",
        **_capability_fields(block),
    )


def _capability_fields(actuator: dict) -> dict[str, object]:
    """The capability-port fields read off an instrument's actuator block: the
    natural-brass fundamental, the simultaneity, the breath constraint
    (requires_rest / breath_unit) and the OPEN STRINGS of a bowed body.
    Defensive against a faulty YAML (breath_unit present iff the body breathes),
    exactly as the retired instrument_profile parse was."""
    hf: object = actuator.get("harmonics_fundamental")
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
        "max_simultaneous": int(ms) if ms is not None else 1,
        "requires_rest": rr,
        "breath_unit": breath_unit,
        "open_strings": _open_strings(actuator=actuator),
    }


def _open_strings(*, actuator: dict) -> tuple[int, ...]:
    """The concert MIDI of a bowed/plucked body's OPEN strings, low to high (#0491).

    Read off the actuator's own `reach.strings` map -- the same open-string map
    `StringGeometry` stops against -- so the checker's repeat-run law and the
    playability veto read ONE declaration of the instrument. Empty for every body
    that declares no strings (the keyboards, the winds): a body with no open string
    is not exempt from that law, it is outside it."""
    reach: object = actuator.get("reach")
    if not isinstance(reach, dict):
        return ()
    strings: object = reach.get("strings")
    if strings is None:
        return ()
    assert isinstance(strings, dict) and strings, (
        f"actuator `reach.strings` must be a non-empty open-string map, got "
        f"{strings!r}; fix the instrument YAML"
    )
    return tuple(sorted(int(midi) for midi in strings.values()))
