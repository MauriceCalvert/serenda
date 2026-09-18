"""Consort loader: load ``data/consorts/<name>.yaml`` and SPLIT it into the
planner-facing ``ConsortBinding`` and the render-facing ``ConsortMix`` (spec
section 2.1), plus the per-library file-existence validation (section 2.2).

Split out of ``mix.consort`` (M008); ``mix.consort`` re-exports the loader
entry points so the public API is unchanged. The split is the machine-enforced
A005-boundary contract: the two return values share no object, so a render field
can never reach the planner.
"""
from pathlib import Path
from typing import Any

import yaml

from common.constants import INSTRUMENTS_DIR, _ROOT
from mix.consort_accompaniment import DerivedBalance, derive_balance
from mix.consort_actuators import validate_consort_actuators
from mix.consort_descriptor import (
    Consort,
    ConsortBinding,
    ConsortMix,
    build_consort,
)
from mix.consort_stereo import consort_bodies, derive_pans

_CONSORTS_DIR: Path = _ROOT / "data" / "consorts"
_PROFILES_DIR: Path = _ROOT / "data" / "humanisation" / "instruments"
_MIX_DIR: Path = _ROOT / "data" / "humanisation" / "mix"


def _assert_file(stem: str, directory: Path, kind: str, name: str) -> None:
    path: Path = directory / f"{stem}.yaml"
    assert path.exists(), (
        f"consort {name!r}: {kind} {stem!r} not found at {path}; fix the "
        f"voice's {kind} or add the file"
    )


def validate_consort_libraries(consort: Consort) -> None:
    """Assert every voice's ``instrument`` / ``profile`` / ``mix`` resolves to its
    library file (section 2.2, the ``instrumentation:`` registry-validation rule extended to
    three libraries). A missing file throws naming the path. Falsifiable on its
    own (a built consort naming a bogus stem), so it does not need a real
    consort file on disk to exercise the rejection."""
    for v in consort.voices:
        _assert_file(v.instrument, INSTRUMENTS_DIR, "instrument", consort.name)
        _assert_file(v.profile, _PROFILES_DIR, "profile", consort.name)
        _assert_file(v.mix, _MIX_DIR, "mix", consort.name)


def load_consort(name: str, *, voice_count: int) -> tuple[ConsortBinding, ConsortMix]:
    """Load ``data/consorts/<name>.yaml`` and SPLIT it into the planner-facing
    ``ConsortBinding`` and the render-facing ``ConsortMix`` (section 2.1).

    Validates (section 2.2): ``len(voices) == voice_count`` of the selected genre
    (names both counts); every ``instrument`` / ``profile`` / ``mix`` resolves to
    its library file; every ``actuator`` is a hand its instrument can bind
    (``mix.consort_actuators``); the structural range invariants (on the dataclasses). The
    split is the machine-enforced A005-boundary contract: the two return values
    share no object, so a render field can never reach the planner.

    The global rules are applied HERE, once, so the humanisation and the REAPER project read
    the same values: every pan by the stereo rule (``mix.consort_stereo``), a keyboard's level seats by
    the left-hand rule (``mix.consort_keyboard_seat``), and every mix, level and duck by the
    accompaniment rule (``mix.consort_accompaniment``), which stacks on those seats."""
    consort: Consort = _load_consort_object(name, voice_count=voice_count)
    balance: DerivedBalance = derive_balance(consort, consort_bodies(consort))
    mix: ConsortMix = ConsortMix(
        profiles=tuple(v.profile for v in consort.voices),
        mixes=balance.mixes,
        pans=derive_pans(consort),
        sends=tuple(v.send for v in consort.voices),
        levels=balance.levels,
        ducks=balance.ducks,
        duck_depths=balance.duck_depths,
        balance=consort.balance,
        reverb_room=consort.reverb_room,
    )
    return _binding_of(consort), mix


def _load_consort_object(name: str, *, voice_count: int) -> Consort:
    """Load + validate ``data/consorts/<name>.yaml`` into an ``Consort`` (the
    voice-count match and the per-library file-existence checks). Shared by
    ``load_consort`` and ``load_consort_binding`` (A007)."""
    consort: Consort = _parse_consort(name)
    assert len(consort.voices) == voice_count, (
        f"consort {name!r} has {len(consort.voices)} voices but the genre needs "
        f"{voice_count}; a binding must cover exactly the genre's voices"
    )
    validate_consort_libraries(consort)
    validate_consort_actuators(consort)
    return consort


def _parse_consort(name: str) -> Consort:
    """``data/consorts/<name>.yaml`` parsed into a structurally valid ``Consort``."""
    path: Path = _CONSORTS_DIR / f"{name}.yaml"
    assert path.exists(), (
        f"consort {name!r} not found at {path}; add the descriptor YAML or fix "
        f"the consort name"
    )
    with path.open(encoding="utf-8") as handle:
        loaded: Any = yaml.safe_load(handle)
    assert isinstance(loaded, dict), (
        f"{path}: expected a YAML mapping at the top level, got "
        f"{type(loaded).__name__}"
    )
    return build_consort(data=loaded, name=name)


def consort_voice_count(name: str) -> int:
    """How many voices ``data/consorts/<name>.yaml`` binds -- for a caller that plays a consort
    as written rather than for a genre: the temperament probe (#0412)."""
    return len(_parse_consort(name).voices)


def _binding_of(consort: Consort) -> ConsortBinding:
    return ConsortBinding(
        instruments=tuple(v.instrument for v in consort.voices),
        actuators=tuple(v.actuator for v in consort.voices))


def load_consort_binding(name: str, *, voice_count: int) -> ConsortBinding:
    """The PLANNER-facing binding only (section 2.1), without loading the render
    mixes. The brief resolver uses it to populate ``ResolvedBrief.instrumentation`` from an
    consort: the binding IS the compose-side instrument map, so the subject
    generator's compass clamp and the scoring pass see the consort exactly as a
    ``instrumentation:`` genre does (the spec section 2.1 'feeds the compass clamp exactly
    as instrumentation does' contract -- byte-identical engraving)."""
    return _binding_of(_load_consort_object(name, voice_count=voice_count))
