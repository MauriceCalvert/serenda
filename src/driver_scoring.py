"""Scoring + tension-curve resolution for the composition driver.

Split out of ``driver`` (M008 size). Holds the genre/affect data-dir constants and
the scoring builders: the keyboard pair, the declarative Instrumentation consort, the
consort binding (including a voice bound to one keyboard hand), and the derivation of
the humanise profile from the consort. ``driver`` re-imports every public name below so
external callers resolve them unchanged.
"""
from pathlib import Path

from brief.brief_resolver_affect import load_affect_data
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
from driver_capability import (
    LEFT_HAND,
    RIGHT_HAND,
    _capability_fields,
    _opt_int,
    hand_instrument,
)
from playability.playability_schema_loader import load_instrument_data

GENRES_DIR: Path = _ROOT / "data" / "genres"
AFFECTS_DIR: Path = _ROOT / "data" / "rhetoric" / "affects"

# The effective humanisation (render_mix spec section 2): one "instrument/style" for every
# voice, or -- when a consort's voices are different instruments -- one per voice, index-ordered.
HumaniseSpec = str | tuple[str, ...]


def resolve_tension_curve(brief_dict: dict, affect: str) -> str:
    """Brief field wins; otherwise the affect's default (ruling 4), read through the one validated affect
    read (#0397), so this reader refuses an undeclared affect key exactly as the brief resolver does."""
    if "tension_curve" in brief_dict:
        return str(brief_dict["tension_curve"])
    data: dict = load_affect_data(affects_dir=AFFECTS_DIR, affect_name=affect)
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
    data: dict = load_instrument_data(INSTRUMENTS_DIR / f"{instrument}.yaml")
    actuators: dict[str, dict] = {a["name"]: a for a in data["actuators"]}
    assert {RIGHT_HAND, LEFT_HAND} <= actuators.keys(), (
        f"keyboard scoring needs `{RIGHT_HAND}` and `{LEFT_HAND}` actuators, but "
        f"{instrument!r} declares {sorted(actuators)}; a keyboard is two hands"
    )

    # The bottom voice takes the left hand; every voice above it the right hand.
    # The duet keeps voice 0 = rh, voice 1 = lh exactly (byte-identical). This seat
    # IS the canonical register layout (#0156): the bass is `layout.bass`, and the
    # register preferences come from the layout rather than being spelled again. Each
    # hand is `hand_instrument`: both hands ride ONE physical keyboard (one body), the
    # same Instrument a consort voice bound to that hand rides.
    layout: VoiceLayout = voice_layout.dense(voice_count=voice_count)
    assignments: dict[int, Instrument] = {}
    for v in layout.present:
        hand: str = LEFT_HAND if v == layout.bass else RIGHT_HAND
        assignments[v] = hand_instrument(instrument=instrument, actuator=hand)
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
    data: dict = load_instrument_data(path)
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
    return len(load_instrument_data(path)["actuators"])


def scoring_from_consort(binding: ConsortBinding) -> Scoring:
    """Score a consort from an consort's PLANNER-facing binding (render_mix spec
    section 2.1). A binding that binds no hand carries instrument stems only -- exactly
    the map `instrumentation:` already used -- so a MONOPHONIC consort (recorders, viols)
    delegates to `scoring_from_instrumentation` and the Scoring (and thus the engraved
    .note) is byte-identical to the equivalent `instrumentation:` genre. A KEYBOARD consort
    instead names ONE multi-actuator instrument (a keyboard's two hands) for every voice:
    those actuators are hands, not monophonic instrumentation, so it scores through
    `keyboard_scoring` for that keyboard -- the same scoring the keyboard genres get
    with no consort at all -- which is what lets a keyboard genre publish through
    that keyboard's fx_source (reaper.yaml). A MIXED consort binds one hand per keyboard
    voice (flute + harpsichord right hand + left hand) and scores voice by voice
    (`_hand_bound_scoring`). The `isinstance` gate is the machine-enforced A005 boundary:
    a render-bearing `ConsortMix` can never reach the scoring pass (spec row 3)."""
    assert isinstance(binding, ConsortBinding), (
        f"scoring_from_consort takes the planner-facing ConsortBinding, not "
        f"{type(binding).__name__}; the loader split keeps render fields "
        f"(level_db, pan, mix...) out of scoring so they cannot perturb the "
        f"engraved octave/compass decisions (A005 boundary)"
    )
    instruments: tuple[str, ...] = binding.instruments
    if any(actuator is not None for actuator in binding.actuators):
        return _hand_bound_scoring(binding)
    if len(set(instruments)) == 1 and _instrument_actuator_count(instruments[0]) > 1:
        # any two-hand keyboard (harpsichord, clavichord, organ, piano) scores
        # through the keyboard pair; the per-voice instrumentation path is for single-line
        # instruments only (`_monophonic_instrument`).
        return keyboard_scoring(instruments[0], voice_count=len(instruments))
    return scoring_from_instrumentation(instruments)


def _hand_bound_scoring(binding: ConsortBinding) -> Scoring:
    """Score a consort that binds keyboard HANDS alongside other instruments
    (docs/Tier3_Design/consort_hand_binding.md): voice i rides its single-line instrument, or
    the one hand of its keyboard it binds -- the same Instrument `keyboard_scoring` gives that
    hand, so two voices on two hands of one keyboard share its body and keep every
    one-keyboard check (compass union, crossing scope, vertical veto). The binding was
    validated at load (`mix.consort_actuators`); the preferences are the same register layout
    both other builders read (#0156)."""
    layout: VoiceLayout = voice_layout.dense(voice_count=len(binding.instruments))
    return Scoring(
        assignments={
            i: _bound_voice_instrument(stem=stem, actuator=actuator)
            for i, (stem, actuator) in enumerate(zip(binding.instruments, binding.actuators))
        },
        preferences=layout.preferences(),
    )


def _bound_voice_instrument(*, stem: str, actuator: str | None) -> Instrument:
    """One voice of a hand-bound consort: its single-line instrument, or its keyboard hand.
    A bound hand PLANS alone (#0400): the voice holds that hand for the whole piece, so its
    register frame is the hand's own band, not the keyboard's union."""
    if actuator is None:
        return _monophonic_instrument(stem)
    return hand_instrument(instrument=stem, actuator=actuator, plans_alone=True)


def _effective_humanise_profile(
    *, consort_mix: ConsortMix, profile: str | None
) -> HumaniseSpec | None:
    """The humanisation the consort actually renders through (operator ruling
    2026-08-24). The consort's per-voice `profile` (render_mix spec section 2) IS the
    humanise INSTRUMENT -- who plays determines how it is humanised -- so the instrument
    is DERIVED from the consort and only the STYLE ('baroque', 'cantabile', ...) is kept
    from the caller's `profile`. So `--consort organ` humanises as organ automatically,
    with no matching `--humanise`: the consort is the single source of who plays, and the
    two can no longer disagree (this REPLACES the former mismatch assertion).

    A None `profile` is a mechanical render -- nothing to humanise, nothing to derive. When
    every voice shares one profile the result is that one "instrument/style", exactly as
    before. When the voices are different instruments each voice is humanised by its own
    (operator ruling 2026-09-15, per-voice humanisation): the result is one spec per voice,
    index-ordered, under the ONE style of the piece. A tuple therefore always names two or
    more different specs -- the single-profile case only ever travels as the string."""
    if profile is None:
        return None
    _, _, style = profile.partition("/")
    specs: tuple[str, ...] = tuple(f"{instrument}/{style}" for instrument in consort_mix.profiles)
    if len(set(specs)) == 1:
        return specs[0]
    return specs
