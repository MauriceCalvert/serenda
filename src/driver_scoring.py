"""Scoring + tension-curve resolution for the composition driver.

Split out of ``driver`` (M008 size). Holds the genre/affect data-dir constants and
the scoring builders: the keyboard pair, the declarative Instrumentation consort, the
consort binding, and the humanise-profile agreement check. ``driver`` re-imports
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
from common import voice_layout
from common.voice_layout import VoiceLayout
from mix.consort import ConsortBinding, ConsortMix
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
    # The duet keeps voice 0 = rh, voice 1 = lh exactly (byte-identical). This seat
    # IS the canonical register layout (#0156): the bass is `layout.bass`, and the
    # register preferences come from the layout rather than being spelled again.
    layout: VoiceLayout = voice_layout.dense(voice_count=voice_count)
    assignments: dict[int, Instrument] = {}
    for v in layout.present:
        actuator, hand = (lh, "lh") if v == layout.bass else (rh, "rh")
        assignments[v] = _inst(name=f"{instrument}_{hand}", actuator=actuator)
    return Scoring(assignments=assignments, preferences=layout.preferences())


def _monophonic_instrument(name: str) -> Instrument:
    """Build an Instrument from a single-actuator (monophonic) instrument
    file, e.g. a recorder. One voice rides one such instrument, so the
    instrument's whole range is the voice's register frame -- no hand-sharing
    (three_voice_texture.md TV-3, G3 dissolved)."""
    path: Path = INSTRUMENTS_DIR / f"{name}.yaml"
    assert path.exists(), (
        f"Instrumentation names instrument {name!r} but {path} does not exist; "
        f"fix the genre's instrumentation list or add the instrument file"
    )
    with path.open(encoding="utf-8") as fh:
        data: dict = yaml.safe_load(fh)
    actuators: list = data["actuators"]
    assert len(actuators) == 1, (
        f"a instrumentation voice rides ONE monophonic actuator, but {name!r} has "
        f"{len(actuators)} actuators; instrumentation is for single-line instruments "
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


def scoring_from_instrumentation(instrumentation: tuple[str, ...]) -> Scoring:
    """Score a consort: voice i rides instrument instrumentation[i] (top to bottom).
    The declarative Instrumentation axis (A003) -- the genre's `instrumentation:` list drives
    the scoring instead of the hard-coded harpsichord pair. Highest voice
    prefers "high", lowest "low", any inner voices "mid" -- the SAME register layout
    the keyboard pair seats, read from the one canonical source (#0156)."""
    assert len(instrumentation) >= 1, "instrumentation must name at least one instrument"
    layout: VoiceLayout = voice_layout.dense(voice_count=len(instrumentation))
    return Scoring(
        assignments={i: _monophonic_instrument(name) for i, name in enumerate(instrumentation)},
        preferences=layout.preferences(),
    )


def _instrument_actuator_count(name: str) -> int:
    """How many actuators the instrument file declares -- 1 for a monophonic
    consort voice (recorder, viol), 2 for the harpsichord's two hands."""
    path: Path = INSTRUMENTS_DIR / f"{name}.yaml"
    assert path.exists(), (
        f"consort names instrument {name!r} but {path} does not exist"
    )
    with path.open(encoding="utf-8") as fh:
        data: dict = yaml.safe_load(fh)
    return len(data["actuators"])


def scoring_from_consort(binding: ConsortBinding) -> Scoring:
    """Score a consort from an consort's PLANNER-facing binding (render_mix spec
    section 2.1). The binding carries instrument stems only -- exactly the map
    `instrumentation:` already used -- so a MONOPHONIC consort (recorders, viols) delegates
    to `scoring_from_instrumentation` and the Scoring (and thus the engraved .note) is
    byte-identical to the equivalent `instrumentation:` genre. A KEYBOARD consort instead
    names ONE multi-actuator instrument (a keyboard's two hands) for every voice:
    those actuators are hands, not monophonic instrumentation, so it scores through
    `keyboard_scoring` for that keyboard -- the same scoring the keyboard genres get
    with no consort at all -- which is what lets a keyboard genre publish through
    that keyboard's fx_source (reaper.yaml). The `isinstance` gate
    is the machine-enforced A005 boundary: a render-bearing `ConsortMix` can never
    reach the scoring pass (spec row 3)."""
    assert isinstance(binding, ConsortBinding), (
        f"scoring_from_consort takes the planner-facing ConsortBinding, not "
        f"{type(binding).__name__}; the loader split keeps render fields "
        f"(level_db, pan, mix...) out of scoring so they cannot perturb the "
        f"engraved octave/compass decisions (A005 boundary)"
    )
    instruments: tuple[str, ...] = binding.instruments
    if len(set(instruments)) == 1 and _instrument_actuator_count(instruments[0]) > 1:
        # any two-hand keyboard (harpsichord, clavichord, organ, piano) scores
        # through the keyboard pair; the per-voice instrumentation path is for single-line
        # instruments only (`_monophonic_instrument`).
        return keyboard_scoring(instruments[0], voice_count=len(instruments))
    return scoring_from_instrumentation(instruments)


def _effective_humanise_profile(
    *, consort_mix: ConsortMix, profile: str | None
) -> str | None:
    """The humanise profile the consort actually renders through (operator ruling
    2026-08-24). The consort's per-voice `profile` (render_mix spec section 2) IS the
    humanise INSTRUMENT -- who plays determines how it is humanised -- so the instrument
    is DERIVED from the consort and only the STYLE ('baroque', 'cantabile', ...) is kept
    from the caller's `profile`. So `--consort organ` humanises as organ automatically,
    with no matching `--humanise`: the consort is the single source of who plays, and the
    two can no longer disagree (this REPLACES the former mismatch assertion).

    A None `profile` is a mechanical render -- nothing to humanise, nothing to derive. The
    consort must be SINGLE-profile (every voice the same instrument); a heterogeneous
    consort is the per-voice-humanisation axis, not built, so it throws here rather than
    silently picking one voice's instrument for all -- the `profile` field stays a
    load-bearing contract, not decoration."""
    if profile is None:
        return None
    instruments: list[str] = sorted(set(consort_mix.profiles))
    assert len(instruments) == 1, (
        f"consort has heterogeneous humanise profiles {instruments}; the humanisation "
        f"pass is single-profile, so every voice must share one instrument (per-voice "
        f"humanisation is a separate axis, not yet built)"
    )
    _, _, style = profile.partition("/")
    return f"{consort_mix.profiles[0]}/{style}"
