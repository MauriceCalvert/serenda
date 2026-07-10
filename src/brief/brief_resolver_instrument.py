"""Parse the instrument profile and resolve the forces / ensemble bindings.

Extracted verbatim from brief_resolver.resolve (M008 size split): the
instrument_profile parse, the forces validation, and the ensemble binding that
supersedes forces. brief_resolver re-imports resolve_instrument.
"""

from dataclasses import dataclass
from fractions import Fraction

import yaml

from common.domain import InstrumentProfile
from common.constants import ENSEMBLES_DIR, INSTRUMENTS_DIR


def _instrument_is_keyboard(instrument: str) -> bool:
    """True if *instrument* is a polyphonic KEYBOARD -- more than one actuator (the
    harpsichord's two hands) -- not a single-line consort voice. A keyboard ensemble
    is a render-only binding: it must NOT populate forces, because driver_scoring
    rejects a multi-actuator instrument as a (single-line) forces voice."""
    path = INSTRUMENTS_DIR / f"{instrument}.yaml"
    data = yaml.safe_load(path.read_text(encoding="utf-8"))
    return len(data.get("actuators", [])) > 1


@dataclass(frozen=True)
class InstrumentResolution:
    """The instrument-derived values resolve threads into the ResolvedBrief."""

    instrument_profile: InstrumentProfile
    forces: tuple[str, ...] | None
    ensemble: str | None


def _parse_profile(*, merged: dict) -> InstrumentProfile:
    """Parse and validate the instrument_profile block."""
    # Parse instrument_profile.
    profile_dict = merged.get("instrument_profile", {})
    name = profile_dict["name"]
    max_leap = int(profile_dict["max_leap"])
    requires_rest = bool(profile_dict["requires_rest"])
    if requires_rest:
        if "breath_unit" not in profile_dict:
            raise ValueError(
                "instrument_profile.breath_unit required when requires_rest is true"
            )
        breath_unit = Fraction(profile_dict["breath_unit"])
    else:
        breath_unit = None
    return InstrumentProfile(
        name=name,
        max_leap=max_leap,
        requires_rest=requires_rest,
        breath_unit=breath_unit,
    )


def _resolve_forces(*, merged: dict, voice_count: int) -> tuple[str, ...] | None:
    """Validate the optional per-voice consort against the instrument registry."""
    # Forces axis (three_voice_texture.md TV-3): an optional per-voice
    # consort. Absent -> the keyboard default (None). When present it is one
    # monophonic instrument name per voice, so its length pins to
    # voice_count; the driver loads each named instrument file when scoring.
    forces_raw = merged.get("forces")
    forces: tuple[str, ...] | None = None
    if forces_raw is not None:
        if not isinstance(forces_raw, list) or not all(
            isinstance(f, str) for f in forces_raw
        ):
            raise ValueError(
                f"forces must be a list of instrument-file names (strings), "
                f"got {forces_raw!r}; fix the genre file or brief"
            )
        if len(forces_raw) != voice_count:
            raise ValueError(
                f"forces lists one instrument per voice, so its length must "
                f"equal voice_count ({voice_count}), got {len(forces_raw)}: "
                f"{forces_raw!r}; fix the genre file or brief"
            )
        # Validate the declarative binding against the instrument registry
        # (A003, voice_instrument_model.md section 3): a `forces:` name with no
        # data/instruments/<name>.yaml is an authoring error, caught here at
        # the declarative surface rather than deep in the scoring pass.
        for f in forces_raw:
            if not (INSTRUMENTS_DIR / f"{f}.yaml").exists():
                raise ValueError(
                    f"forces names instrument {f!r} but "
                    f"{INSTRUMENTS_DIR / f'{f}.yaml'} does not exist; "
                    f"fix the genre's forces list or add the instrument file"
                )
        forces = tuple(forces_raw)
    return forces


def _resolve_ensemble(
    *, merged: dict, voice_count: int, forces: tuple[str, ...] | None,
) -> tuple[str | None, tuple[str, ...] | None]:
    """Resolve the ensemble binding, which supersedes forces when present."""
    # Ensemble (render_mix spec section 2): a named bundle that SUPERSEDES forces
    # (operator ruling 2026-06-26). Validated thinly here (the file exists); the
    # driver's `load_ensemble` does the deep validation (voice-count match, per-
    # library files) because it owns the voice count and the scoring pass.
    ensemble_raw = merged.get("ensemble")
    ensemble: str | None = None
    if ensemble_raw is not None:
        if not isinstance(ensemble_raw, str) or not ensemble_raw:
            raise ValueError(
                f"ensemble must be a non-empty data/ensembles/<name> stem, got "
                f"{ensemble_raw!r}; fix the genre file or brief"
            )
        if forces is not None:
            raise ValueError(
                f"a genre/brief names BOTH ensemble {ensemble_raw!r} and forces "
                f"{list(forces)}; the ensemble supersedes forces -- drop one "
                f"(operator ruling 2026-06-26)"
            )
        if not (ENSEMBLES_DIR / f"{ensemble_raw}.yaml").exists():
            raise ValueError(
                f"ensemble names {ensemble_raw!r} but "
                f"{ENSEMBLES_DIR / f'{ensemble_raw}.yaml'} does not exist; "
                f"fix the genre's ensemble or add the file"
            )
        ensemble = ensemble_raw
        # The ensemble's binding IS the compose-side instrument map: populate
        # forces from it so the subject generator's compass clamp and the scoring
        # pass see the consort EXACTLY as a forces: genre does (render_mix spec
        # section 2.1, 'feeds the compass clamp exactly as forces does'). Without
        # this the consort would engrave as a keyboard (no compass clamp) and the
        # .note would change for any seed whose subject needs the consort re-span.
        # The render-mix half is loaded separately by the driver (the loader split).
        from mix.ensemble import load_ensemble_binding
        instruments = load_ensemble_binding(
            ensemble_raw, voice_count=voice_count).instruments
        # ...EXCEPT a KEYBOARD ensemble (one polyphonic instrument, both hands): it
        # is a render-only binding, so the piece keeps the DEFAULT keyboard scoring
        # and forces stays unpopulated (driver_scoring rejects a multi-actuator
        # instrument as a forces voice). A multi-INSTRUMENT consort populates forces.
        if not all(_instrument_is_keyboard(i) for i in instruments):
            forces = instruments
    return ensemble, forces


def resolve_instrument(*, merged: dict, voice_count: int) -> InstrumentResolution:
    """Parse the profile, then resolve forces and the ensemble that supersedes it."""
    instrument_profile = _parse_profile(merged=merged)
    forces = _resolve_forces(merged=merged, voice_count=voice_count)
    ensemble, forces = _resolve_ensemble(
        merged=merged, voice_count=voice_count, forces=forces,
    )
    return InstrumentResolution(
        instrument_profile=instrument_profile,
        forces=forces,
        ensemble=ensemble,
    )
