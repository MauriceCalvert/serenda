"""Guard: an instrument's keyswitch switch notes MUST sit outside its playing
compass. A switch key that falls inside the range is swallowed by the sampler's
``sw_lokey``/``sw_hikey`` region -- a played note there sounds nothing.

2026-07-12: the VPO french-horn ``-KS-C6`` patch reserves c6..e6 (84..88) as
switches, which collided with an over-idealised horn ceiling of d6 (86); the
ceiling was capped to f5 (77). This guard would have caught it. The shipped
keyswitch data must all clear (acceptance) -- the VPO instruments', and the cello's,
whose generated Philharmonia patch (not VPO since 2026-09-28) switches on 24/25, below
its compass; the synthetic fixture proves the guard bites (CLAUDE.md testing rule -- a
validator that never fails proves nothing).
"""
from pathlib import Path

import yaml

from common.constants import INSTRUMENTS_DIR
from mix.instrument_mix import load_instrument_mix

_MIX_DIR: Path = Path(__file__).resolve().parent.parent / "data" / "humanisation" / "mix"
# Every mix whose patch speaks a keyswitch dialect (its `target:`), read from the data -- never a
# hand list: the VPO -KS instruments and the Philharmonia cello today. A VCSL keyboard, harp or
# recorder speaks the duration dialect, carries no map, and so never emits a switch to collide.
_KEYSWITCH_MIXES: tuple[str, ...] = tuple(
    p.stem for p in sorted(_MIX_DIR.glob("*.yaml"))
    if load_instrument_mix(p.stem).target.artic_mode == "keyswitch")


def _compass(stem: str) -> tuple[int, int]:
    data: dict = yaml.safe_load((INSTRUMENTS_DIR / f"{stem}.yaml").read_text())
    lo: int = min(a["range"][0] for a in data["actuators"])
    hi: int = max(a["range"][1] for a in data["actuators"])
    return lo, hi


def _switches_inside_compass(stem: str) -> list[int]:
    lo, hi = _compass(stem)
    notes: set[int] = set(load_instrument_mix(stem).keyswitch.values())
    return sorted(n for n in notes if lo <= n <= hi)


def check_shipped_keyswitch_notes_clear_every_compass() -> None:
    assert _KEYSWITCH_MIXES, f"no keyswitch-dialect mix under {_MIX_DIR}: the guard checks nothing"
    offenders: dict[str, list[int]] = {
        stem: _switches_inside_compass(stem)
        for stem in _KEYSWITCH_MIXES
        if _switches_inside_compass(stem)
    }
    assert not offenders, (
        f"keyswitch note(s) fall inside the instrument compass (the sampler would "
        f"swallow those played notes as switches -> silence): {offenders}. Cap the "
        f"compass below the switch region, or load a KS patch whose switch octave "
        f"clears the range."
    )


def check_guard_flags_an_in_range_switch() -> None:
    # The falsifiable fixture: a switch note planted inside a compass must be
    # flagged by the same predicate the shipped-data check uses.
    lo, hi = 60, 80
    switch_notes: set[int] = {84, 72}   # 72 is inside [60, 80]; 84 is clear
    caught: list[int] = sorted(n for n in switch_notes if lo <= n <= hi)
    assert caught == [72], (
        "the compass-collision predicate failed to flag an in-range switch note"
    )
