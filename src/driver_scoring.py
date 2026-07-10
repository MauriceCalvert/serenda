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

GENRES_DIR: Path = _ROOT / "data" / "genres"
AFFECTS_DIR: Path = _ROOT / "data" / "rhetoric" / "affects"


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


def _capability_fields(actuator: dict) -> dict[str, int | None]:
    """The capability-port fields read off an instrument's actuator block
    (#0111 Stage 0): the natural-brass fundamental, the physical leap ceiling,
    and the simultaneity. Shared by the keyboard and consort builders (A007) so
    one actuator reading feeds `Instrument.harmonics_fundamental` /
    `physical_max_leap` / `max_simultaneous`. Unconsumed in Phase 1."""
    hf: object = actuator.get("harmonics_fundamental")
    ml: object = actuator.get("max_leap")
    ms: object = actuator.get("max_simultaneous")
    return {
        "harmonics_fundamental": int(hf) if hf is not None else None,
        "physical_max_leap": int(ml) if ml is not None else None,
        "max_simultaneous": int(ms) if ms is not None else 1,
    }


def harpsichord_scoring(voice_count: int = 2) -> Scoring:
    """Keyboard scoring: all voices ride ONE harpsichord (one body), the top
    voice on the right hand, the bottom on the left, any inner voices on the
    right hand's register too.

    The instrument file models actuators (hands), not abstract voices; mapping
    hand ranges to voices gives each voice a real, playable register. For the
    historical duet (voice_count == 2) this is byte-identical to the old
    right-hand/left-hand pair. A chordal keyboard texture (voice_count == 3)
    seats the extra upper voice on the right hand -- every voice still shares the
    `harpsichord` body, so the playability veto (#0075) groups them under one
    physical instrument (the two-hands / hand-span check), not a consort."""
    assert voice_count >= 2, (
        f"keyboard scoring needs at least two voices (a line per hand), "
        f"got {voice_count}"
    )
    path: Path = INSTRUMENTS_DIR / "harpsichord.yaml"
    assert path.exists(), f"Instrument file not found: {path}"
    with path.open(encoding="utf-8") as fh:
        data: dict = yaml.safe_load(fh)
    actuators: dict[str, dict] = {a["name"]: a for a in data["actuators"]}
    rh: dict = actuators["right_hand"]
    lh: dict = actuators["left_hand"]

    gm: object = data.get("gm_program")

    def _inst(name: str, actuator: dict) -> Instrument:
        rng: list[int] = actuator["range"]
        tess_high: object = actuator.get("tessitura_high")
        tess_low: object = actuator.get("tessitura_low")
        return Instrument(
            name=name,
            sounding_low=int(rng[0]),
            sounding_high=int(rng[1]),
            written_low=int(rng[0]),
            written_high=int(rng[1]),
            transposition=0,
            monophonic=True,
            tessitura_high=int(tess_high) if tess_high is not None else None,
            tessitura_low=int(tess_low) if tess_low is not None else None,
            gm_program=int(gm) if gm is not None else MIDI_PROGRAM_HARPSICHORD,
            # Both hands ride ONE physical harpsichord: same body, so the
            # compass clamp (#0074) unions them -- a line crossing into the
            # other hand's register is keyboard writing (S001), not a fault.
            body="harpsichord",
            **_capability_fields(actuator),
        )

    # The bottom voice takes the left hand; every voice above it the right hand.
    # The duet keeps voice 0 = rh, voice 1 = lh exactly (byte-identical).
    bass_voice: int = voice_count - 1
    assignments: dict[int, Instrument] = {}
    preferences: dict[int, str] = {}
    for v in range(voice_count):
        if v == bass_voice:
            assignments[v] = _inst(name="harpsichord_lh", actuator=lh)
            preferences[v] = "low"
        else:
            assignments[v] = _inst(name="harpsichord_rh", actuator=rh)
            preferences[v] = "high" if v == 0 else "mid"
    return Scoring(assignments=assignments, preferences=preferences)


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
    tess_high: object = actuator.get("tessitura_high")
    tess_low: object = actuator.get("tessitura_low")
    gm: object = data.get("gm_program")
    return Instrument(
        name=name,
        sounding_low=int(rng[0]),
        sounding_high=int(rng[1]),
        written_low=int(rng[0]),
        written_high=int(rng[1]),
        transposition=0,
        monophonic=True,
        tessitura_high=int(tess_high) if tess_high is not None else None,
        tessitura_low=int(tess_low) if tess_low is not None else None,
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
    names ONE multi-actuator instrument (the harpsichord's two hands) for every
    voice: those actuators are hands, not monophonic forces, so it scores through
    the keyboard pair (`harpsichord_scoring`) -- the same scoring the keyboard
    genres get with no ensemble at all -- which is what lets a keyboard genre
    publish through the harpsichord fx_source (reaper.yaml). The `isinstance` gate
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
        assert instruments[0] == "harpsichord", (
            f"the only multi-actuator keyboard is 'harpsichord'; ensemble binds "
            f"every voice to {instruments[0]!r} -- add a keyboard scorer for it "
            f"before publishing through it"
        )
        return harpsichord_scoring(voice_count=len(instruments))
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
