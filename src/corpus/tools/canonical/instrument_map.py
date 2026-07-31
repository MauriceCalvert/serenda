"""GM program -> instrument, read from gm_instruments.yaml (E9; A003 -- the map is data).

The loader elides a program number into an instrument and drops the number, so this is
the last place the number exists. An instrument is asserted only where the GM value
NAMES one; everywhere else no tActuatorInstrument row is written, and the absence says
"nothing was assigned" -- which must stay distinguishable from "assigned instrument 0".

The map is TOTAL over 0..127 and validated as such on load: a program in neither list
throws rather than passing unnoticed, because a silent default here would put a
harpsichord (or a piano) where the file said nothing.
"""
from __future__ import annotations

import os
from dataclasses import dataclass

import yaml

_GM_PROGRAMS = 128
_REASONS = frozenset({"unset", "patch", "anachronism", "technique"})


@dataclass(frozen=True)
class InstrumentMap:
    named: dict[int, str]      # program -> instrument name
    unnamed: dict[int, str]    # program -> why it names no instrument

    def instrument(self, program: int) -> str | None:
        """The instrument this program names, or None where it names none."""
        assert 0 <= program < _GM_PROGRAMS, (
            f"GM program {program} is outside 0..127 -- a program_change data byte "
            f"cannot hold it, so the parse that produced it is wrong.")
        return self.named.get(program)

    @property
    def names(self) -> tuple[str, ...]:
        """Every instrument the map can assert, sorted -- the tInstrument roster."""
        return tuple(sorted(set(self.named.values())))


def load_instrument_map(path: str) -> InstrumentMap:
    assert os.path.isfile(path), f"instrument map not found: {path!r}"
    with open(path, encoding="utf-8") as handle:
        raw = yaml.safe_load(handle)
    assert isinstance(raw, dict) and {"named", "unnamed"} <= set(raw), (
        f"{path}: expected a mapping with `named` and `unnamed` keys, got "
        f"{sorted(raw) if isinstance(raw, dict) else type(raw).__name__}")
    named = {int(k): str(v).strip() for k, v in (raw["named"] or {}).items()}
    unnamed = {int(k): str(v).strip() for k, v in (raw["unnamed"] or {}).items()}
    blank = sorted(p for p, n in named.items() if not n)
    assert not blank, f"{path}: programs {blank} name an empty instrument"
    bad = sorted((p, r) for p, r in unnamed.items() if r not in _REASONS)
    assert not bad, (
        f"{path}: unnamed programs {bad} give a reason outside {sorted(_REASONS)} -- "
        f"the reason roster is the vocabulary, so a new one is a design decision.")
    both = sorted(set(named) & set(unnamed))
    assert not both, f"{path}: programs {both} are both named and unnamed"
    covered = set(named) | set(unnamed)
    missing = sorted(set(range(_GM_PROGRAMS)) - covered)
    assert not missing, (
        f"{path}: programs {missing} appear in neither list. The map must be TOTAL over "
        f"0..127: a program with no entry would otherwise be silently unnamed, which is "
        f"indistinguishable from a deliberate `unnamed` decision.")
    stray = sorted(covered - set(range(_GM_PROGRAMS)))
    assert not stray, f"{path}: programs {stray} are outside 0..127"
    return InstrumentMap(named=named, unnamed=unnamed)
