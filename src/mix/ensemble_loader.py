"""Ensemble loader: load ``data/ensembles/<name>.yaml`` and SPLIT it into the
planner-facing ``EnsembleBinding`` and the render-facing ``EnsembleMix`` (spec
section 2.1), plus the per-library file-existence validation (section 2.2).

Split out of ``mix.ensemble`` (M008); ``mix.ensemble`` re-exports the loader
entry points so the public API is unchanged. The split is the machine-enforced
A005-boundary contract: the two return values share no object, so a render field
can never reach the planner.
"""
from pathlib import Path
from typing import Any

import yaml

from common.constants import INSTRUMENTS_DIR, _ROOT
from mix.ensemble_descriptor import (
    Ensemble,
    EnsembleBinding,
    EnsembleMix,
    build_ensemble,
)
from mix.instrument_mix import load_instrument_mix

_ENSEMBLES_DIR: Path = _ROOT / "data" / "ensembles"
_PROFILES_DIR: Path = _ROOT / "data" / "humanisation" / "instruments"
_MIX_DIR: Path = _ROOT / "data" / "humanisation" / "mix"


def _assert_file(stem: str, directory: Path, kind: str, name: str) -> None:
    path: Path = directory / f"{stem}.yaml"
    assert path.exists(), (
        f"ensemble {name!r}: {kind} {stem!r} not found at {path}; fix the "
        f"voice's {kind} or add the file"
    )


def validate_ensemble_libraries(ensemble: Ensemble) -> None:
    """Assert every voice's ``instrument`` / ``profile`` / ``mix`` resolves to its
    library file (section 2.2, the ``forces:`` registry-validation rule extended to
    three libraries). A missing file throws naming the path. Falsifiable on its
    own (a built ensemble naming a bogus stem), so it does not need a real
    ensemble file on disk to exercise the rejection."""
    for v in ensemble.voices:
        _assert_file(v.instrument, INSTRUMENTS_DIR, "instrument", ensemble.name)
        _assert_file(v.profile, _PROFILES_DIR, "profile", ensemble.name)
        _assert_file(v.mix, _MIX_DIR, "mix", ensemble.name)


def load_ensemble(name: str, *, voice_count: int) -> tuple[EnsembleBinding, EnsembleMix]:
    """Load ``data/ensembles/<name>.yaml`` and SPLIT it into the planner-facing
    ``EnsembleBinding`` and the render-facing ``EnsembleMix`` (section 2.1).

    Validates (section 2.2): ``len(voices) == voice_count`` of the selected genre
    (names both counts); every ``instrument`` / ``profile`` / ``mix`` resolves to
    its library file; the structural range invariants (on the dataclasses). The
    split is the machine-enforced A005-boundary contract: the two return values
    share no object, so a render field can never reach the planner."""
    ensemble: Ensemble = _load_ensemble_object(name, voice_count=voice_count)
    mix: EnsembleMix = EnsembleMix(
        profiles=tuple(v.profile for v in ensemble.voices),
        mixes=tuple(load_instrument_mix(v.mix) for v in ensemble.voices),
        pans=tuple(v.pan for v in ensemble.voices),
        sends=tuple(v.send for v in ensemble.voices),
        levels=tuple(v.level_db for v in ensemble.voices),
        balance=ensemble.balance,
    )
    return _binding_of(ensemble), mix


def _load_ensemble_object(name: str, *, voice_count: int) -> Ensemble:
    """Load + validate ``data/ensembles/<name>.yaml`` into an ``Ensemble`` (the
    voice-count match and the per-library file-existence checks). Shared by
    ``load_ensemble`` and ``load_ensemble_binding`` (A007)."""
    path: Path = _ENSEMBLES_DIR / f"{name}.yaml"
    assert path.exists(), (
        f"ensemble {name!r} not found at {path}; add the descriptor YAML or fix "
        f"the ensemble name"
    )
    with path.open(encoding="utf-8") as handle:
        loaded: Any = yaml.safe_load(handle)
    assert isinstance(loaded, dict), (
        f"{path}: expected a YAML mapping at the top level, got "
        f"{type(loaded).__name__}"
    )
    ensemble: Ensemble = build_ensemble(data=loaded, name=name)
    assert len(ensemble.voices) == voice_count, (
        f"ensemble {name!r} has {len(ensemble.voices)} voices but the genre needs "
        f"{voice_count}; a binding must cover exactly the genre's voices"
    )
    validate_ensemble_libraries(ensemble)
    return ensemble


def _binding_of(ensemble: Ensemble) -> EnsembleBinding:
    return EnsembleBinding(
        instruments=tuple(v.instrument for v in ensemble.voices))


def load_ensemble_binding(name: str, *, voice_count: int) -> EnsembleBinding:
    """The PLANNER-facing binding only (section 2.1), without loading the render
    mixes. The brief resolver uses it to populate ``ResolvedBrief.forces`` from an
    ensemble: the binding IS the compose-side instrument map, so the subject
    generator's compass clamp and the scoring pass see the consort exactly as a
    ``forces:`` genre does (the spec section 2.1 'feeds the compass clamp exactly
    as forces does' contract -- byte-identical engraving)."""
    return _binding_of(_load_ensemble_object(name, voice_count=voice_count))
