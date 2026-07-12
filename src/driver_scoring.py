"""Scoring + tension-curve resolution for the composition driver.

Split out of ``driver`` (M008 size). Holds the genre/affect data-dir constants and
the scoring builders: the keyboard pair, the declarative Forces consort, the
ensemble binding, and the humanise-profile agreement check. ``driver`` re-imports
every public name below so external callers resolve them unchanged. Pure move: the
function bodies are byte-for-byte the historic ``driver`` definitions.
"""
from pathlib import Path

import yaml

from common.constants import (
    _ROOT,
    INSTRUMENTS_DIR,
    MIDI_PROGRAM_HARPSICHORD,
)
from common.domain import (
    Instrument,
    Scoring,
)
from mix.ensemble import EnsembleBinding, EnsembleMix
from driver_capability import _capability_fields

GENRES_DIR: Path = _ROOT / "data" / "genres"
AFFECTS_DIR: Path = _ROOT / "data" / "rhetoric" / "affects"


def _opt_int(value: object) -> int | None:
    """An optional int actuator field (a tessitura hint): the int of a present
    value, else None."""
    return int(value) if value is not None else None


def resolve_tension_curve(brief_dict: dict, affect: str) -> str:
    """Brief field wins; otherwise the affect's default (ruling 4)."""
    if "tension_curve" in brief_dict:
        return str(brief_dict["tension_curve"])
    affect_path: Path = AFFECTS_DIR / f"{affect.lower()}.yaml"
    assert affect_path.exists(), f"Affect file not found: {affect_path}"
    with affect_path.open(encoding="utf-8") as fh:
        data: dict = yaml.safe_load(fh)
    assert "default_tension_curve" in data, (
        f"Affect {affect!r} has no default_tension_curve (ruling 4 requires one)"
    )
    return str(data["default_tension_curve"])


def keyboard_scoring(instrument: str, voice_count: int = 2) -> Scoring:
    """Keyboard scoring for ANY two-hand keyboard (harpsichord, clavichord, organ,
    piano): all voices ride ONE keyboard body, the top voice on the right hand, the
    bottom on the left, any inner voices on the right hand's register too.

    The instrument file models actuators (hands), not abstract voices; mapping hand
    ranges to voices gives each voice a real, playable register. For the historical
    harpsichord duet (voice_count == 2) this is byte-identical to the old
    right-hand/left-hand pair. A chordal keyboard texture (voice_count == 3) seats
    the extra upper voice on the right hand -- every voice still shares the one
    `instrument` body, so the playability veto (#0075) groups them under one
    physical keyboard (the two-hands / hand-span check), not a consort."""
    assert voice_count >= 2, (
        f"keyboard scoring needs at least two voices (a line per hand), "
        f"got {voice_count}"
    )
    path: Path = INSTRUMENTS_DIR / f"{instrument}.yaml"
    assert path.exists(), f"Instrument file not found: {path}"
    with path.open(encoding="utf-8") as fh:
        data: dict = yaml.safe_load(fh)
    actuators: dict[str, dict] = {a["name"]: a for a in data["actuators"]}
    assert {"right_hand", "left_hand"} <= actuators.keys(), (
        f"keyboard scoring needs `right_hand` and `left_hand` actuators, but "
        f"{instrument!r} declares {sorted(actuators)}; a keyboard is two hands"
    )
    rh: dict = actuators["right_hand"]
    lh: dict = actuators["left_hand"]

    gm: object = data.get("gm_program")

    def _inst(name: str, actuator: dict) -> Instrument:
        rng: list[int] = actuator["range"]
        return Instrument(
            name=name,
            sounding_low=int(rng[0]),
            sounding_high=int(rng[1]),
            written_low=int(rng[0]),
            written_high=int(rng[1]),
            transposition=0,
            monophonic=True,
            tessitura_high=_opt_int(actuator.get("tessitura_high")),
            tessitura_low=_opt_int(actuator.get("tessitura_low")),
            gm_program=int(gm) if gm is not None else MIDI_PROGRAM_HARPSICHORD,
            # Both hands ride ONE physical keyboard: same body, so the compass
            # clamp (#0074) unions them -- a line crossing into the other hand's
            # register is keyboard writing (S001), not a fault.
            body=instrument,
            **_capability_fields(actuator),
        )

    # The bottom voice takes the left hand; every voice above it the right hand.
    # The duet keeps voice 0 = rh, voice 1 = lh exactly (byte-identical).
    bass_voice: int = voice_count - 1
    assignments: dict[int, Instrument] = {}
    preferences: dict[int, str] = {}
    for v in range(voice_count):
        if v == bass_voice:
            assignments[v] = _inst(name=f"{instrument}_lh", actuator=lh)
            preferences[v] = "low"
        else:
            assignments[v] = _inst(name=f"{instrument}_rh", actuator=rh)
            preferences[v] = "high" if v == 0 else "mid"
    return Scoring(assignments=assignments, preferences=preferences)


def harpsichord_scoring(voice_count: int = 2) -> Scoring:
    """The default keyboard scoring: a genre that names no ensemble/forces rides the
    harpsichord. A thin alias for `keyboard_scoring('harpsichord', ...)`, kept
    because the driver's default-keyboard path and the keyboard genres call it by
    name."""
    return keyboard_scoring("harpsichord", voice_count=voice_count)


def _monophonic_instrument(name: str) -> Instrument:
    """Build an Instrument from a single-actuator (monophonic) instrument
    file, e.g. a recorder. One voice rides one such instrument, so the
    instrument's whole range is the voice's register frame -- no hand-sharing
    (three_voice_texture.md TV-3, G3 dissolved)."""
    path: Path = INSTRUMENTS_DIR / f"{name}.yaml"
    assert path.exists(), (
        f"Forces names instrument {name!r} but {path} does not exist; "
        f"fix the genre's forces list or add the instrument file"
    )
    with path.open(encoding="utf-8") as fh:
        data: dict = yaml.safe_load(fh)
    actuators: list = data["actuators"]
    assert len(actuators) == 1, (
        f"a forces voice rides ONE monophonic actuator, but {name!r} has "
        f"{len(actuators)} actuators; forces is for single-line instruments "
        f"(recorders, flute), not the harpsichord pair"
    )
    actuator: dict = actuators[0]
    rng: list[int] = actuator["range"]
    assert len(rng) == 2 and rng[0] < rng[1], (
        f"{name!r} actuator range must be [low, high] with low < high, "
        f"got {rng!r}"
    )
    gm: object = data.get("gm_program")
    return Instrument(
        name=name,
        sounding_low=int(rng[0]),
        sounding_high=int(rng[1]),
        written_low=int(rng[0]),
        written_high=int(rng[1]),
        transposition=0,
        monophonic=True,
        tessitura_high=_opt_int(actuator.get("tessitura_high")),
        tessitura_low=_opt_int(actuator.get("tessitura_low")),
        gm_program=int(gm) if gm is not None else MIDI_PROGRAM_HARPSICHORD,
        # One consort voice = its own physical instrument: its own body, so
        # the compass clamp (#0074) gates this voice on THIS instrument's
        # range alone, not the consort-wide union.
        body=name,
        **_capability_fields(actuator),
    )


def scoring_from_forces(forces: tuple[str, ...]) -> Scoring:
    """Score a consort: voice i rides instrument forces[i] (top to bottom).
    The declarative Forces axis (A003) -- the genre's `forces:` list drives
    the scoring instead of the hard-coded harpsichord pair. Highest voice
    prefers "high", lowest "low", any inner voices "mid"."""
    assert len(forces) >= 1, "forces must name at least one instrument"
    n: int = len(forces)

    def _pref(i: int) -> str:
        if i == 0:
            return "high"
        if i == n - 1:
            return "low"
        return "mid"

    return Scoring(
        assignments={i: _monophonic_instrument(name) for i, name in enumerate(forces)},
        preferences={i: _pref(i) for i in range(n)},
    )


def _instrument_actuator_count(name: str) -> int:
    """How many actuators the instrument file declares -- 1 for a monophonic
    consort voice (recorder, viol), 2 for the harpsichord's two hands."""
    path: Path = INSTRUMENTS_DIR / f"{name}.yaml"
    assert path.exists(), (
        f"ensemble names instrument {name!r} but {path} does not exist"
    )
    with path.open(encoding="utf-8") as fh:
        data: dict = yaml.safe_load(fh)
    return len(data["actuators"])


def scoring_from_ensemble(binding: EnsembleBinding) -> Scoring:
    """Score a consort from an ensemble's PLANNER-facing binding (render_mix spec
    section 2.1). The binding carries instrument stems only -- exactly the map
    `forces:` already used -- so a MONOPHONIC consort (recorders, viols) delegates
    to `scoring_from_forces` and the Scoring (and thus the engraved .note) is
    byte-identical to the equivalent `forces:` genre. A KEYBOARD ensemble instead
    names ONE multi-actuator instrument (a keyboard's two hands) for every voice:
    those actuators are hands, not monophonic forces, so it scores through
    `keyboard_scoring` for that keyboard -- the same scoring the keyboard genres get
    with no ensemble at all -- which is what lets a keyboard genre publish through
    that keyboard's fx_source (reaper.yaml). The `isinstance` gate
    is the machine-enforced A005 boundary: a render-bearing `EnsembleMix` can never
    reach the scoring pass (spec row 3)."""
    assert isinstance(binding, EnsembleBinding), (
        f"scoring_from_ensemble takes the planner-facing EnsembleBinding, not "
        f"{type(binding).__name__}; the loader split keeps render fields "
        f"(level_db, pan, mix...) out of scoring so they cannot perturb the "
        f"engraved octave/compass decisions (A005 boundary)"
    )
    instruments: tuple[str, ...] = binding.instruments
    if len(set(instruments)) == 1 and _instrument_actuator_count(instruments[0]) > 1:
        # any two-hand keyboard (harpsichord, clavichord, organ, piano) scores
        # through the keyboard pair; the per-voice forces path is for single-line
        # instruments only (`_monophonic_instrument`).
        return keyboard_scoring(instruments[0], voice_count=len(instruments))
    return scoring_from_forces(instruments)


def _assert_profiles_match(*, ensemble_mix: EnsembleMix, profile: str | None) -> None:
    """The ensemble's per-voice humanise `profile` (render_mix spec section 2) must
    agree with the render's humanise profile. The humanisation pass takes ONE
    'instrument/style' profile today, so every voice's ensemble profile must equal
    that instrument -- a heterogeneous-profile consort is a separate future axis
    (per-voice humanisation), thrown on here rather than silently ignored, so the
    `profile` field is a load-bearing contract, not decoration. A None profile (a
    mechanical render) has nothing to match."""
    if profile is None:
        return
    instrument, _, _style = profile.partition("/")
    mismatched: list[str] = sorted({p for p in ensemble_mix.profiles if p != instrument})
    assert not mismatched, (
        f"ensemble profiles {mismatched} do not match the humanise instrument "
        f"{instrument!r} (from humanise_profile {profile!r}); the humanisation "
        f"pass is single-profile, so every voice's ensemble profile must equal "
        f"the humanise instrument (per-voice humanisation is a separate axis)"
    )
