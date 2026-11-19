"""Read an instrument's actuator block into the physical `Instrument` a PART rides.

The one builder of a part's Instrument (`part_instrument`, A007): the scoring
(`driver_scoring.scoring_from_formation`) calls it once per part of a formation binding,
with the part's instrument stem, the actuator its consort row seats it on, and the body and
planning key the formation gives it (docs/Tier3_Design/nvoice_parts.md S2.3). No actuator is
named in code (M011): a hand, a breath, a bow are the instrument file's, reached through the
row. It is also the one place an actuator dict is read into the physical `Instrument`
fields -- the natural-brass fundamental, the simultaneity, the breath constraint and the
open strings. The instrument file itself is read through
``playability_schema_loader.load_instrument_data`` -- the one validated reader (#0380) --
so a part can never be built off a misspelt or out-of-range field.
"""
from collections.abc import Iterable
from fractions import Fraction
from functools import lru_cache

from common.constants import INSTRUMENTS_DIR
from common.domain import Instrument, Note
from common.formation_binding import load_default_binding, load_default_formation
from playability.playability_schema_loader import load_instrument_data


@lru_cache(maxsize=1)
def _default_body_compass() -> tuple[int, int]:
    """The DEFAULT binding's body compass (data/formations/_defaults.yaml): the union `Scoring.voice_compass` gives its
    one body, each row's instrument built by `part_instrument` on its part's body, as
    `driver_scoring.scoring_from_formation` builds it. Read from data, never a pitch literal (M011; nvoice_parts.md
    S10.6 item 159). Loaded on first use, never at import."""
    formation = load_default_formation()
    binding = load_default_binding(voice_count=len(formation.parts))
    rows: list[Instrument] = [
        part_instrument(stem=row.instrument, actuators=row.actuators, body=part.body, planning_body="")
        for part, row in zip(binding.formation.parts, binding.rows, strict=True)]
    return min(i.sounding_low for i in rows), max(i.sounding_high for i in rows)


def default_voice_ranges(notes: Iterable[Note]) -> dict[int, tuple[int, int]]:
    """Every voice sounding in *notes* bounded by the default binding's body compass (the harpsichord's, from data):
    the range a SCORING-FREE check of notes no scoring seats judges register against -- a tool, the corpus proof, a
    test. The checker holds no instrument (nvoice_parts.md S10.6 item 159, restated: the subject sweep may not reach
    one, counterpoint_solver_legal_set.md sec 20), so a caller that wants register judged states it here."""
    return dict.fromkeys(sorted({n.voice for n in notes}), _default_body_compass())


def _opt_int(value: object) -> int | None:
    """An optional int actuator field (a tessitura hint): the int of a present
    value, else None."""
    return int(value) if value is not None else None


def _actuator_tag(actuator: str) -> str:
    """The actuator's short tag in its part's Instrument name: the initial of each word
    (`right_hand` -> `rh`, `manual_1` -> `m1`), so `harpsichord_rh` names the hand."""
    return "".join(word[:1] for word in actuator.split("_"))


# The actuator-block keys a hand-free part's UNION recomputes; every other key (the capability port) must agree.
_UNION_KEYS: frozenset[str] = frozenset({"name", "range", "tessitura_low", "tessitura_high"})


def _union_block(chosen: list[dict]) -> dict:
    """One actuator's block, or the UNION of a hand-free part's (KB3.1): the widest range, and each tessitura bound
    the widest EFFECTIVE bound of any hand (a hand declaring none plans to its range edge, `Instrument.planning_low`
    / `planning_high`). Every capability field must be the same on every hand, or the union refuses naming it: a
    hand-free part cannot take one hand's simultaneity or breath and silently drop the other's."""
    if len(chosen) == 1:
        return chosen[0]
    first: dict = chosen[0]
    for block in chosen[1:]:
        differ = sorted(k for k in (set(first) | set(block)) - _UNION_KEYS if first.get(k) != block.get(k))
        assert not differ, (
            f"a hand-free part rides {[b['name'] for b in chosen]}, whose capability fields {differ} differ; a part "
            f"on both hands needs one capability -- make the hands agree in the instrument file, or bind one hand")
    lows = [b.get("tessitura_low", b["range"][0]) for b in chosen]
    highs = [b.get("tessitura_high", b["range"][1]) for b in chosen]
    return {**first, "range": [min(b["range"][0] for b in chosen), max(b["range"][1] for b in chosen)],
            "tessitura_low": min(lows), "tessitura_high": max(highs)}


def part_instrument(
    *, stem: str, actuators: tuple[str, ...], body: str, planning_body: str,
) -> Instrument:
    """The Instrument a part rides: the actuator of `data/instruments/<stem>.yaml` its row
    seats it on (its range, tessitura and capability), the instrument's GM program, the
    formation's `body` (the performer: parts on one body share its compass union, #0074,
    and a line crossing into another hand's register is keyboard writing, S001) and the
    `planning_body` key (#0400: `<body>/<actuator>` for a `band: own` part held on a
    multi-part body, else empty, so the band is the body's union).

    A row naming no actuator rides the instrument's ONE actuator (a recorder, a violin):
    its name is the stem. A row naming one rides that actuator: its name is the stem and
    the actuator's tag (`harpsichord_rh`). A multi-actuator instrument's part must name its
    actuator. A HAND-FREE part names two or more (KB3): it rides their UNION (`_union_block`), named by
    every tag (`harpsichord_rh_lh`); which hand plays a given chord window is `hand_of`'s, never this
    Instrument's."""
    data: dict = load_instrument_data(INSTRUMENTS_DIR / f"{stem}.yaml")
    blocks: dict[str, dict] = {a["name"]: a for a in data["actuators"]}
    assert actuators or len(blocks) == 1, (
        f"{stem!r} declares {len(blocks)} actuators {sorted(blocks)}; a part on it names the one it "
        f"rides in its consort row (`actuator: <one of {sorted(blocks)}>`)")
    assert all(a in blocks for a in actuators), (
        f"{stem!r} actuator {list(actuators)}: the instrument declares {sorted(blocks)}; bind a declared one")
    block: dict = _union_block([blocks[a] for a in actuators]) if actuators else next(iter(blocks.values()))
    rng: list[int] = block["range"]
    fields: dict[str, object] = _capability_fields(block)
    return Instrument(
        name="_".join((stem, *(_actuator_tag(a) for a in actuators))),
        sounding_low=int(rng[0]),
        sounding_high=int(rng[1]),
        written_low=int(rng[0]),
        written_high=int(rng[1]),
        transposition=0,
        # Derived (G3d, design S5.4): an actuator sounding one key at a time is monophonic; a keyboard hand holds 3.
        monophonic=fields["max_simultaneous"] == 1,
        tessitura_high=_opt_int(block.get("tessitura_high")),
        tessitura_low=_opt_int(block.get("tessitura_low")),
        gm_program=int(data["gm_program"]),
        stem=stem,
        body=body,
        planning_body=planning_body,
        **fields,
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
            "actuator sets requires_rest but no `breath_unit`; a breathing "
            "instrument needs its breath span (whole-note units) -- fix the "
            "instrument YAML"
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
        "appoggiatura_min_attack_ms": actuator.get("appoggiatura_min_attack_ms"),
        "turn_min_attack_ms": actuator.get("turn_min_attack_ms"),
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
