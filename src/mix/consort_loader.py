"""Consort loader: load ``data/consorts/<name>.yaml`` and SPLIT it into the
planner-facing ``FormationBinding`` (``common.domain_formation``: the formation the
consort names and each part's instrument and actuator) and the render-facing
``ConsortMix`` (spec section 2.1), plus the per-library file-existence validation
(section 2.2).

Split out of ``mix.consort`` (M008); ``mix.consort`` re-exports the loader
entry points so the public API is unchanged. The split is the machine-enforced
A005-boundary contract: the two return values share no object, so a render field
can never reach the planner.
"""
from pathlib import Path
from typing import Any

import yaml

from common.constants import HUMANISATION_PROFILES_DIR, INSTRUMENTS_DIR, _ROOT
from common.domain_formation import Formation
from common.domain_formation_binding import FormationBinding, PartBinding
from common.formation_load import load_formation
from mix.consort_accompaniment import DerivedBalance, derive_balance
from mix.consort_actuators import validate_consort_actuators
from mix.consort_descriptor import (
    Consort,
    ConsortMix,
    build_consort,
)
from mix.consort_stereo import consort_bodies, derive_pans

_CONSORTS_DIR: Path = _ROOT / "data" / "consorts"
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
        _assert_file(v.profile, HUMANISATION_PROFILES_DIR, "profile", consort.name)
        _assert_file(v.mix, _MIX_DIR, "mix", consort.name)


def load_consort(name: str, *, voice_count: int) -> tuple[FormationBinding, ConsortMix]:
    """Load ``data/consorts/<name>.yaml`` and SPLIT it into the planner-facing
    ``FormationBinding`` and the render-facing ``ConsortMix`` (section 2.1).

    Validates (section 2.2): ``len(voices) == voice_count`` of the selected genre
    (names both counts); the formation it names loads and row i binds its part i;
    every ``instrument`` / ``profile`` / ``mix`` resolves to its library file; every
    ``actuator`` is one its instrument declares, held once when ``band: own``
    (``mix.consort_actuators``); the structural range invariants (on the dataclasses). The
    split is the machine-enforced A005-boundary contract: the two return values
    share no object, so a render field can never reach the planner.

    The global rules are applied HERE, once, so the humanisation and the REAPER project read
    the same values: every pan by the stereo rule (``mix.consort_stereo``), a keyboard's level seats by
    the left-hand rule (``mix.consort_keyboard_seat``), and every mix, level and duck by the
    accompaniment rule (``mix.consort_accompaniment``), which stacks on those seats. Each rule reads
    the BODIES of the formation the consort binds (``PartSpec.body``), never its instruments."""
    consort, formation = _load_consort_object(name, voice_count=voice_count)
    balance: DerivedBalance = derive_balance(consort, consort_bodies(consort, formation))
    mix: ConsortMix = ConsortMix(
        profiles=tuple(v.profile for v in consort.voices),
        mixes=balance.mixes,
        pans=derive_pans(consort, formation),
        sends=tuple(v.send for v in consort.voices),
        levels=balance.levels,
        ducks=balance.ducks,
        duck_depths=balance.duck_depths,
        held_duck_depths=tuple(0.0 if instrument.fixed_registration else voice.held_duck_db
                               for voice, instrument in zip(consort.voices, balance.mixes, strict=True)),
        balance=consort.balance,
        reverb_room=consort.reverb_room,
    )
    return _binding_of(consort, formation), mix


def _load_consort_object(name: str, *, voice_count: int) -> tuple[Consort, Formation]:
    """Load + validate ``data/consorts/<name>.yaml`` into a ``Consort`` and the
    ``Formation`` it names (the voice-count match, the row-to-part binding, and the
    per-library file-existence checks). Shared by ``load_consort`` and
    ``load_consort_binding`` (A007)."""
    consort: Consort = _parse_consort(name)
    assert len(consort.voices) == voice_count, (
        f"consort {name!r} has {len(consort.voices)} voices but the genre needs "
        f"{voice_count}; a binding must cover exactly the genre's voices"
    )
    formation: Formation = load_formation(consort.formation)
    bound: list[str] = [v.part for v in consort.voices]
    assert bound == [p.name for p in formation.parts], (
        f"consort {name!r}: its rows must bind the parts of formation {formation.name!r} in part order, "
        f"row i = part i: expected {[p.name for p in formation.parts]}, got {bound}"
    )
    validate_consort_libraries(consort)
    validate_consort_actuators(consort, formation)
    return consort, formation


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


def consort_placeholders(name: str) -> frozenset[int]:
    """The row indices ``data/consorts/<name>.yaml`` marks ``placeholder: true`` -- a compose-time partner
    the consort is not auditioned with -- for Bob's FORMATION line (``annotation.formation_line``)."""
    return frozenset(v.index for v in _parse_consort(name).voices if v.placeholder)


def _binding_of(consort: Consort, formation: Formation) -> FormationBinding:
    """The planner-facing half: the formation and each row's part, instrument and actuator
    (``FormationBinding`` refuses rows that do not bind the parts in order)."""
    return FormationBinding(formation=formation, rows=tuple(
        PartBinding(part=v.part, instrument=v.instrument, actuators=v.actuators)
        for v in consort.voices))


def load_consort_binding(name: str, *, voice_count: int) -> FormationBinding:
    """The PLANNER-facing binding only (section 2.1), without loading the render
    mixes. The brief resolver reads its single-line stems
    (``FormationBinding.single_line_stems``), and the scoring pass (``scoring_from_formation``) and the
    subject generator's compass clamp read it."""
    return _binding_of(*_load_consort_object(name, voice_count=voice_count))
