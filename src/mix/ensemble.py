"""Ensemble: the single named selection for *who plays what* + how the voices
sit together (render_mix spec section 2).

One ``data/ensembles/<name>.yaml`` binds an instrument to each voice and defines
the treatment of the two structural roles -- *lead* (the voice carrying the
material in a span) and *duck* (everyone else). It **supersedes** a genre's
inline ``forces:`` (operator ruling 2026-06-26): a genre names ``ensemble:
<name>`` and this file is the source of truth for the binding.

The pivotal contract is the **loader split** (section 2.1): ``load_ensemble``
returns TWO distinct surfaces, never one blended object --

- ``EnsembleBinding`` (instrument stems only) is the ONLY thing the planner
  receives, so no render field (level_db, pan, send, profile, mix) can perturb
  the engraved octave/compass decisions and break byte-reproducibility;
- ``EnsembleMix`` (profiles, mixes, pans, sends, balance) is the ONLY thing the
  render layer receives -- post-engraving, byte-identical to the engraved .note.

Defensive against faulty external YAML (CLAUDE.md Coding): a bad value throws
with a message that makes the fix obvious. Structural range invariants live on
the dataclasses' ``__post_init__`` (every construction path, L017); the
voice-count match and the per-library file-existence checks need the genre's
voice count and the filesystem, so they live in ``load_ensemble``.

See docs/Tier3_Design/render_mix_model.md section 4 and
docs/Tier4_Specs/render_mix.md section 2.
"""
from dataclasses import dataclass
from pathlib import Path
from typing import Any

import yaml

from common.constants import (
    DUCK_DB_MIN,
    INSTRUMENTS_DIR,
    LEAD_DB_MAX,
    MAX_RAMP_MS,
    MAX_TRIM,
    _ROOT,
)
from mix.instrument_mix import (
    ArticFill,
    InstrumentMix,
    fraction_field,
    load_instrument_mix,
    parse_artic_fills,
)
from fractions import Fraction

_ENSEMBLES_DIR: Path = _ROOT / "data" / "ensembles"
_PROFILES_DIR: Path = _ROOT / "data" / "humanisation" / "instruments"
_MIX_DIR: Path = _ROOT / "data" / "humanisation" / "mix"


# ---------------------------------------------------------------------------
# The parsed descriptor (the full object; split at the loader into the two
# surfaces below)
# ---------------------------------------------------------------------------


@dataclass(frozen=True)
class LeadTreatment:
    """The foreground voice's treatment in a span (spec section 2): it sits at
    ``level_db`` (>= 0; a small lift is allowed) and plays its instrument's
    articulation at face value."""

    level_db: float

    def __post_init__(self) -> None:
        assert isinstance(self.level_db, (int, float)) and not isinstance(
            self.level_db, bool
        ), f"lead.level_db must be a number, got {self.level_db!r}"
        assert 0.0 <= self.level_db <= LEAD_DB_MAX, (
            f"lead.level_db {self.level_db} is outside [0, {LEAD_DB_MAX}]"
        )


@dataclass(frozen=True)
class DuckTreatment:
    """Every non-leading voice's treatment in a span (spec section 2). The three
    attenuators are disentangled (the ownership rule, section 4.4): ``level_db``
    OWNS the balance (the whole loudness relief), ``velocity_trim`` is attack
    bite only, and the dynamic CC1 shape is never touched. ``articulation`` +
    ``default_fill`` REPLACE the instrument's table for a ducked note (the duck
    cushions: more legato, gentler staccato), per the design section 4 example."""

    level_db: float
    velocity_trim: int = 0
    articulation_override: dict[str, ArticFill] | None = None
    default_fill_override: Fraction | None = None

    def __post_init__(self) -> None:
        assert isinstance(self.level_db, (int, float)) and not isinstance(
            self.level_db, bool
        ), f"duck.level_db must be a number, got {self.level_db!r}"
        assert DUCK_DB_MIN <= self.level_db <= 0.0, (
            f"duck.level_db {self.level_db} is outside [{DUCK_DB_MIN}, 0] -- it "
            f"pulls the voice DOWN in the mix (a positive value would push it up, "
            f"which is the lead's job)"
        )
        assert isinstance(self.velocity_trim, int) and not isinstance(
            self.velocity_trim, bool
        ), f"duck.velocity_trim must be an int, got {self.velocity_trim!r}"
        assert 0 <= self.velocity_trim <= MAX_TRIM, (
            f"duck.velocity_trim {self.velocity_trim} is outside [0, {MAX_TRIM}]"
        )
        assert self.default_fill_override is None or (
            isinstance(self.default_fill_override, Fraction)
            and self.default_fill_override > 0
        ), (
            f"duck.default_fill_override {self.default_fill_override} must be a "
            f"Fraction > 0 or None"
        )

    def fill_for(self, label: str | None, instrument: InstrumentMix) -> Fraction:
        """A ducked note's played-length fill: the duck's ``articulation_override``
        entry, else its ``default_fill_override``, else the instrument's own
        default (the duck table REPLACES the instrument's by_label -- the
        cushioning character is the ensemble's, design section 4)."""
        table: dict[str, ArticFill] = self.articulation_override or {}
        entry: ArticFill | None = table.get(label) if label else None
        if entry is not None:
            return entry.fill
        if self.default_fill_override is not None:
            return self.default_fill_override
        return instrument.default_fill


@dataclass(frozen=True)
class Balance:
    """The dynamic part of the ensemble (spec section 2): the lead/duck treatments
    and the ``ramp_ms`` of the lead<->duck level handoff (section 4.3)."""

    ramp_ms: float
    lead: LeadTreatment
    duck: DuckTreatment

    def __post_init__(self) -> None:
        assert isinstance(self.ramp_ms, (int, float)) and not isinstance(
            self.ramp_ms, bool
        ), f"balance.ramp_ms must be a number, got {self.ramp_ms!r}"
        assert 0.0 <= self.ramp_ms <= MAX_RAMP_MS, (
            f"balance.ramp_ms {self.ramp_ms} is outside [0, {MAX_RAMP_MS}]"
        )


@dataclass(frozen=True)
class EnsembleVoice:
    """One voice's binding: the COMPOSE instrument (compass), the RENDER profile /
    mix, and its static seat (``pan`` lateral, ``send`` reverb depth). ``index``
    is the 0-based voice slot, top to bottom (= the old ``forces[index]``)."""

    index: int
    instrument: str
    profile: str
    mix: str
    pan: float = 0.0
    send: float = 0.0

    def __post_init__(self) -> None:
        assert isinstance(self.index, int) and not isinstance(self.index, bool), (
            f"ensemble voice index must be an int, got {self.index!r}"
        )
        assert self.index >= 0, f"ensemble voice index {self.index} must be >= 0"
        for label, name in (
            ("instrument", self.instrument),
            ("profile", self.profile),
            ("mix", self.mix),
        ):
            assert isinstance(name, str) and name, (
                f"ensemble voice {self.index}: {label} must be a non-empty stem, "
                f"got {name!r}"
            )
        assert isinstance(self.pan, (int, float)) and not isinstance(self.pan, bool), (
            f"ensemble voice {self.index}: pan must be a number, got {self.pan!r}"
        )
        assert -1.0 <= self.pan <= 1.0, (
            f"ensemble voice {self.index}: pan {self.pan} is outside [-1, 1]"
        )
        assert isinstance(self.send, (int, float)) and not isinstance(
            self.send, bool
        ), f"ensemble voice {self.index}: send must be a number, got {self.send!r}"
        assert 0.0 <= self.send <= 1.0, (
            f"ensemble voice {self.index}: send {self.send} is outside [0, 1]"
        )


@dataclass(frozen=True)
class Ensemble:
    """The full parsed ensemble (spec section 2). ``voices`` is index-ordered and
    its indices are exactly ``0..len-1`` each once -- a gap or duplicate throws.
    The match to a *genre's* voice count and the per-library file-existence checks
    are external (``load_ensemble``); these are the structural invariants every
    construction path shares (L017)."""

    name: str
    voices: tuple[EnsembleVoice, ...]
    balance: Balance

    def __post_init__(self) -> None:
        assert self.voices, f"ensemble {self.name!r}: must name at least one voice"
        indices: list[int] = [v.index for v in self.voices]
        expected: list[int] = list(range(len(self.voices)))
        assert sorted(indices) == expected, (
            f"ensemble {self.name!r}: voice indices {sorted(indices)} are not "
            f"exactly 0..{len(self.voices) - 1} each once (a gap or duplicate)"
        )
        assert indices == expected, (
            f"ensemble {self.name!r}: voices must be listed in index order "
            f"0..{len(self.voices) - 1}, got {indices}"
        )


# ---------------------------------------------------------------------------
# The two split surfaces (section 2.1) -- the A005-boundary contract
# ---------------------------------------------------------------------------


@dataclass(frozen=True)
class EnsembleBinding:
    """The ONLY thing the planner receives (spec section 2.1): instrument stems
    per voice index, and nothing else. A render field reaching the planner is the
    failure this split prevents -- it would perturb the engraved octave/compass
    decisions and break byte-reproducibility. ``instruments[i]`` is voice ``i``'s
    compass instrument, feeding ``scoring_from_ensemble`` -> ``Scoring`` exactly
    as ``forces:`` does today."""

    instruments: tuple[str, ...]


@dataclass(frozen=True)
class EnsembleMix:
    """The ONLY thing the render layer receives (spec section 2.1): the per-voice
    profiles / instrument mixes / pans / sends and the balance. No
    instrument-compass data -- those are the planner's, on ``EnsembleBinding``.
    All tuples are voice-index-ordered."""

    profiles: tuple[str, ...]
    mixes: tuple[InstrumentMix, ...]
    pans: tuple[float, ...]
    sends: tuple[float, ...]
    balance: Balance


# ---------------------------------------------------------------------------
# Builders + loader
# ---------------------------------------------------------------------------


def _build_balance(raw: Any, name: str) -> Balance:
    assert isinstance(raw, dict), (
        f"ensemble {name!r}: 'balance' must be a mapping, got {type(raw).__name__}"
    )
    lead_raw: Any = raw.get("lead", {})
    duck_raw: Any = raw.get("duck", {})
    assert isinstance(lead_raw, dict) and isinstance(duck_raw, dict), (
        f"ensemble {name!r}: balance.lead and balance.duck must be mappings"
    )
    duck_default: Any = duck_raw.get("default_fill")
    duck_artic: dict[str, ArticFill] = parse_artic_fills(
        duck_raw.get("articulation", {}), f"ensemble {name!r} balance.duck.articulation")
    return Balance(
        ramp_ms=float(raw.get("ramp_ms", 0.0)),
        lead=LeadTreatment(level_db=float(lead_raw.get("level_db", 0.0))),
        duck=DuckTreatment(
            level_db=float(duck_raw.get("level_db", 0.0)),
            velocity_trim=int(duck_raw.get("velocity_trim", 0)),
            articulation_override=duck_artic or None,
            default_fill_override=(
                None if duck_default is None
                else fraction_field(
                    duck_default, f"ensemble {name!r} balance.duck.default_fill")
            ),
        ),
    )


def build_ensemble(data: dict, name: str) -> Ensemble:
    """Parse the descriptor form into a validated ``Ensemble`` (structural
    invariants only; the voice-count match and file existence are
    ``load_ensemble``'s)."""
    assert isinstance(data, dict), (
        f"ensemble {name!r}: the top level must be a mapping, got "
        f"{type(data).__name__}"
    )
    raw_voices: Any = data.get("voices")
    assert isinstance(raw_voices, list) and raw_voices, (
        f"ensemble {name!r}: 'voices' must be a non-empty list, got "
        f"{type(raw_voices).__name__}"
    )
    voices: list[EnsembleVoice] = []
    for i, rv in enumerate(raw_voices):
        assert isinstance(rv, dict), (
            f"ensemble {name!r}: voice entry {i} must be a mapping, got "
            f"{type(rv).__name__}"
        )
        for key in ("index", "instrument", "profile", "mix"):
            assert key in rv, (
                f"ensemble {name!r}: voice entry {i} is missing required key "
                f"{key!r}"
            )
        voices.append(EnsembleVoice(
            index=rv["index"],
            instrument=str(rv["instrument"]),
            profile=str(rv["profile"]),
            mix=str(rv["mix"]),
            pan=float(rv.get("pan", 0.0)),
            send=float(rv.get("send", 0.0)),
        ))
    voices.sort(key=lambda v: v.index)
    return Ensemble(
        name=name,
        voices=tuple(voices),
        balance=_build_balance(data.get("balance", {}), name),
    )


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
