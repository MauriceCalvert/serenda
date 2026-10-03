"""Checks for the consort loader + the A005-boundary loader split (render_mix
spec section 2 / test matrix rows 2-3). Every rejection ships a fixture it must
throw on; row 3 pins that the planner-facing FormationBinding carries no render
field, so a render value can never reach the engraving and perturb the .note."""
import dataclasses
from fractions import Fraction
from pathlib import Path

import pytest
import yaml

from common.domain_formation_binding import FormationBinding, PartBinding
from mix.consort import (
    ConsortMix,
    ConsortVoice,
    DuckTreatment,
    build_consort,
    consort_voice_count,
    load_consort,
    validate_consort_libraries,
)
from common.constants import INSTRUMENTS_DIR
from mix.balance_house import load_house_balance
from mix.instrument_mix import InstrumentMix
from playability.playability_schema_loader import load_instrument_reach

_CONSORTS_DIR: Path = Path(__file__).resolve().parent.parent / "data" / "consorts"


def _voice(index: int, **over) -> dict:
    base: dict = {"index": index, "part": f"line_{index + 1}", "instrument": "recorder_alto",
                  "profile": "harpsichord", "mix": "flute_concert"}
    base.update(over)
    return base


_GOOD: dict = {
    "formation": "trio_3",
    "voices": [_voice(0), _voice(1, instrument="recorder_tenor"),
               _voice(2, instrument="recorder_bass")],
    "balance": {
        "ramp_ms": 120.0,
        "lead": {"level_db": 0.0},
        "duck": {"depth_db": 5.0, "velocity_trim": 14, "default_fill": 1.0,
                 "articulation": {"staccato": {"fill": 0.55}}},
    },
}


def _build(overrides: dict):
    data: dict = {**_GOOD, **overrides}
    return build_consort(data=data, name="probe")


# --- structural rejections (row 2) -----------------------------------------


def check_good_descriptor_builds() -> None:
    ens = build_consort(data=_GOOD, name="probe")
    assert len(ens.voices) == 3
    assert ens.balance.duck.velocity_trim == 14


def check_rejects_duplicate_index() -> None:
    with pytest.raises(AssertionError):
        _build({"voices": [_voice(0), _voice(0), _voice(2)]})


def check_rejects_index_gap() -> None:
    with pytest.raises(AssertionError):
        _build({"voices": [_voice(0), _voice(1), _voice(3)]})


def check_rejects_an_authored_pan() -> None:
    # pan is derived by the global stereo rule (operator 2026-09-16); an authored one is refused
    # naming the rule, even a value the rule would give.
    with pytest.raises(AssertionError, match="derived by a global rule"):
        _build({"voices": [_voice(0, pan=-0.5), _voice(1), _voice(2)]})


def check_rejects_send_out_of_range() -> None:
    with pytest.raises(AssertionError):
        _build({"voices": [_voice(0, send=-0.1), _voice(1), _voice(2)]})


def check_rejects_level_db_out_of_range() -> None:
    # the static per-voice seat level is bounded to the mix dB envelope
    # [DUCK_DB_MIN, LEAD_DB_MAX] = [-24, 6]; a faulty descriptor throws.
    with pytest.raises(AssertionError):
        _build({"voices": [_voice(0, level_db=-99.0), _voice(1), _voice(2)]})


def check_rejects_bool_level_db() -> None:
    # bool is not a number: the dataclass guard fires on direct construction (the
    # YAML parse floats every field, as send does, so a `level_db: true` there
    # coerces to 1.0 -- the guard protects the programmatic construction path).
    with pytest.raises(AssertionError):
        ConsortVoice(index=0, part="p", instrument="x", profile="y", mix="z", level_db=True)


def check_level_db_defaults_to_unity() -> None:
    ens = build_consort(data=_GOOD, name="probe")
    assert all(v.level_db is None for v in ens.voices), (
        "an unset level_db is recorded as unauthored, so a rule owning the seat can tell"
    )
    _binding, mix = load_consort("violin_cello", voice_count=2)
    assert mix.levels == (0.0, 0.0), "an unauthored seat outside every rule renders at unity (0 dB)"


def check_rejects_positive_duck_level() -> None:
    with pytest.raises(AssertionError):
        _build({"balance": {"lead": {"level_db": 0.0},
                            "duck": {"level_db": 4.0}}})


def check_rejects_lead_level_above_max() -> None:
    with pytest.raises(AssertionError):
        _build({"balance": {"lead": {"level_db": 99.0}, "duck": {"level_db": -5.0}}})


def _with_duck(**duck: object) -> dict:
    return {"balance": {**_GOOD["balance"], "duck": {**_GOOD["balance"]["duck"], **duck}}}


def check_rejects_a_duck_default_fill_above_two() -> None:
    # FALSIFIABLE: above MAX_FILL (2) a duck fill is an authoring slip.
    with pytest.raises(AssertionError, match="authoring slip"):
        _build(_with_duck(default_fill=2.01))


def check_rejects_a_retired_absolute_duck_level() -> None:
    # The must-reject fixture for the 2026-09-18 model change: `level_db` under `duck` meant an
    # absolute level the seat was added to, the opposite reference from today's depth under the
    # leader. A descriptor still carrying it is refused by name rather than silently re-read.
    with pytest.raises(AssertionError, match="retired 2026-09-18"):
        _build({"balance": {"ramp_ms": 120.0, "lead": {"level_db": 0.0},
                            "duck": {"level_db": -5.0}}})


def check_rejects_a_negative_duck_depth() -> None:
    # A depth is how far BELOW the leader a voice sits, so it is positive; a negative value is
    # someone writing the retired level under the new key.
    with pytest.raises(AssertionError, match="it is a DEPTH below the leading voice"):
        _build({"balance": {"ramp_ms": 120.0, "lead": {"level_db": 0.0},
                            "duck": {"depth_db": -3.0}}})


def check_rejects_a_duck_articulation_fill_above_two() -> None:
    with pytest.raises(AssertionError, match="authoring slip"):
        _build(_with_duck(articulation={"legato": {"fill": 2.01}}))


def check_duck_treatment_refuses_above_two_on_every_path() -> None:
    with pytest.raises(AssertionError, match="authoring slip"):
        DuckTreatment(depth_db=5.0, default_fill_override=Fraction(201, 100))


def check_accepts_a_duck_connection_fill_above_one() -> None:
    # The hold (cap lifted 2026-09-17, #0469): the sustained consorts' former 1.02 connects
    # each ducked note into the next.
    ens = _build(_with_duck(default_fill=1.02))
    assert ens.balance.duck.default_fill_override == Fraction(51, 50)


def check_every_shipped_consort_loads() -> None:
    # Every data/consorts descriptor passes the loader, the fill ceiling included.
    # Falsifiable: set data/consorts/wind_trio.yaml duck default_fill back to 1.02.
    paths: list[Path] = sorted(_CONSORTS_DIR.glob("*.yaml"))
    assert paths, f"no consorts found under {_CONSORTS_DIR}"
    for path in paths:
        voices: list = yaml.safe_load(path.read_text(encoding="utf-8"))["voices"]
        load_consort(path.stem, voice_count=len(voices))


def check_consort_voice_count_reads_the_consort_as_written() -> None:
    # The temperament probe plays a consort as written, not for a genre (#0412), so it asks the
    # file how many voices it binds. Falsifiable: a count off by one fails load_consort's match.
    for path in sorted(_CONSORTS_DIR.glob("*.yaml")):
        count: int = consort_voice_count(path.stem)
        assert count == len(yaml.safe_load(path.read_text(encoding="utf-8"))["voices"])
        load_consort(path.stem, voice_count=count)
    with pytest.raises(AssertionError, match="not found"):
        consort_voice_count("no_such_consort")


def check_rejects_missing_library_file() -> None:
    ens = _build({"voices": [_voice(0, mix="no_such_mix"), _voice(1), _voice(2)]})
    with pytest.raises(AssertionError):
        validate_consort_libraries(ens)


# --- the loader split (row 3) ----------------------------------------------


def check_binding_exposes_no_render_attribute() -> None:
    assert {f.name for f in dataclasses.fields(FormationBinding)} == {"formation", "rows"}
    assert {f.name for f in dataclasses.fields(PartBinding)} == {"part", "instrument", "actuators"}, (
        "FormationBinding must carry the compose-side map ONLY (the formation, and each part's instrument "
        "stem and actuator); a render field here would break the A005 boundary"
    )
    binding = load_consort("recorder_duo", voice_count=2)[0]
    for forbidden in ("pan", "pans", "send", "sends", "level_db", "levels",
                      "balance", "mix", "mixes", "profile", "profiles",
                      "reverb_room", "reverb_rooms"):
        assert not hasattr(binding, forbidden) and not hasattr(binding.rows[0], forbidden)


def check_load_splits_into_two_surfaces() -> None:
    binding, mix = load_consort("recorder_duo", voice_count=2)
    assert isinstance(binding, FormationBinding) and isinstance(mix, ConsortMix)
    assert binding.instruments == ("recorder_alto", "recorder_bass")
    assert [r.actuators for r in binding.rows] == [(), ()]
    assert all(isinstance(m, InstrumentMix) for m in mix.mixes)
    assert mix.pans == (-0.5, 0.5)   # two bodies: the stereo rule (consort_stereo_rules_test)
    # voice 0 omits level_db (seats at unity); voice 1 carries level_db: -7.0 -- the
    # bass recorder seated below the treble (commit 6a5bfea1, intentional). This
    # assertion tracks the REAL consort; the default-to-unity rule itself is exercised
    # separately by check_level_db_defaults_to_unity (a fixture that omits level_db),
    # so pointing this at the real -7.0 seat does not lose the default coverage.
    assert mix.levels == (0.0, -7.0)
    # the render surface carries the duck treatment (the house 3 dB depth under the leading
    # voice -- the consort authors none since 2026-09-18 -- plus a 6-velocity bite;
    # default_fill 0.62 is the tighter duck fill of commit 6a5bfea1, so a non-staccato ducked
    # note fills 62% of its IOI -- a gentler accomp, not the old >1 overlap-glide. staccato
    # keeps its own 0.55 from the articulation override). Stale-with-the-same-commit as the
    # -7.0 seat above (finding 0324).
    depth: float = load_house_balance().duck_depth_db
    assert mix.balance.duck.depth_db is None and mix.duck_depths == (depth, depth)
    assert mix.balance.duck.velocity_trim == 6
    assert mix.balance.duck.fill_for("staccato", mix.mixes[1]) == Fraction(55, 100)
    assert mix.balance.duck.fill_for("legato", mix.mixes[1]) == Fraction(62, 100)
    # a consort naming no room renders through the host default (reverb_room None)
    assert mix.reverb_room is None


def check_the_recorder_quartet_seats_four_bodies_over_a_great_bass() -> None:
    """R4 (nvoice_parts.md S2.4 ex. 5): four players on consort_4, the great bass in C the foundation at C3 = 48
    (the bass floor decided under the delegation), the four-body pan alternating sides outside in."""
    binding, mix = load_consort("recorder_quartet", voice_count=4)
    assert binding.formation.name == "consort_4"
    assert binding.instruments == ("recorder_soprano", "recorder_alto", "recorder_tenor", "recorder_great_bass")
    assert binding.formation.parts[-1].function == "foundation"
    assert mix.pans == (-0.6, 0.6, -0.2, 0.2)
    assert mix.levels == (-6.0, 0.0, 0.0, 0.0)  # the soprano at -6 dB, by the operator's ear (2026-10-03)


def check_the_quadro_steps_four_timbres_on_drawn_homes() -> None:
    """The mixed four-part consort on consort_4_drawn: one family per treble, the compass centres stepping, so the
    drawn homes never seat two parts on one band. Falsifiable: a flute or violin on voice 1 (centre 75.5) sits within 3.5
    of the oboe's 72 and fails the step."""
    binding, mix = load_consort("quadro", voice_count=4)
    assert binding.formation.name == "consort_4_drawn"
    assert binding.instruments == ("recorder_soprano", "oboe", "viola", "cello")
    reaches = [load_instrument_reach(INSTRUMENTS_DIR / f"{stem}.yaml").actuators[0] for stem in binding.instruments]
    centres = [(a.lo + a.hi) / 2 for a in reaches]
    assert all(upper - lower >= 7 for upper, lower in zip(centres, centres[1:])), centres
    assert mix.pans == (-0.6, 0.6, -0.2, 0.2)
    assert mix.levels == (-6.0, 0.0, 0.0, 0.0)  # the soprano recorder at -6 dB, by the operator's ear (2026-10-03)
    assert mix.mixes[0].high_shelf is not None and mix.mixes[0].high_shelf.gain_db < 0  # and duller


# --- the per-consort reverb room (finding 0323) -----------------------------


def check_reverb_room_defaults_to_none() -> None:
    # A descriptor omitting reverb_room seats the render on the host's default room
    # (the pre-0323 behaviour). Falsifiable: a parser that invented a room here would
    # return a non-None value.
    ens = build_consort(data=_GOOD, name="probe")
    assert ens.reverb_room is None


def check_reverb_room_is_carried_onto_the_render_surface() -> None:
    # The organ consort names `reverb_room: organ`; it must reach the render-facing
    # ConsortMix (never the planner-facing FormationBinding, checked above). Falsifiable:
    # drop `reverb_room: organ` from data/consorts/organ.yaml and this returns None.
    _binding, mix = load_consort("organ", voice_count=2)
    assert mix.reverb_room == "organ"


def check_reverb_room_rejects_empty_name() -> None:
    with pytest.raises(AssertionError):
        _build({"reverb_room": ""})


def check_harpsichord_seats_both_hands_alike_and_leaves_balance_to_the_duck() -> None:
    # Superseded 2026-09-18 (operator's ear): the left hand was seated -3.0 dB under the right,
    # but that seat and the 3 dB duck depth were measuring the SAME 3 dB, so once the duck began
    # following the carrier the seat double-counted it on a soprano-led bar and pinned the left
    # hand down on a bass-led one. The hands are seated ALIKE now and the ride carries the
    # balance: whichever hand leads sits at unity, the other its depth under.
    _binding, mix = load_consort("harpsichord", voice_count=2)
    assert mix.levels == (0.0, 0.0), "neither hand carries a standing seat any more"
    depth: float = load_house_balance().duck_depth_db
    assert mix.duck_depths == (depth, depth), "the hand balance is the duck's, and it is symmetric"


def check_rejects_voice_count_mismatch() -> None:
    with pytest.raises(AssertionError):
        load_consort("recorder_duo", voice_count=3)


def check_scoring_function_rejects_an_consort_mix() -> None:
    # row 3: the Scoring-building function takes the planner-facing binding ONLY;
    # handing it the render-facing ConsortMix is the A005-boundary breach the
    # isinstance gate prevents. Falsifiable: drop the gate and this stops raising.
    from driver import scoring_from_formation
    _binding, mix = load_consort("recorder_duo", voice_count=2)
    with pytest.raises(AssertionError):
        scoring_from_formation(mix)
