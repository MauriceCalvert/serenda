"""A consort voice exempt from the duck -- operator ruling 2026-09-15, "flute can't duck here"
(docs/Tier3_Design/consort_hand_binding.md section 8, render_mix.md section 4.1), DERIVED since 2026-09-16 by
the accompaniment balance rule (render_mix.md section 5.3): a solo instrument beside a keyboard never ducks.

The must-reject fixture refuses an authored `duck`; the hold fixture keeps the exempt flute's level ride
at the lead level through a span a harpsichord hand leads; and every shipped consort obeys the CONTRAST
invariant of render_mix.md section 4.3 -- a following voice sits exactly its duck depth under the
leading voice, unless its own seat already puts it further back than that (operator ruling 2026-09-18).
The invariant is computed from the consort's own seats and depths, never from stored output (E008).
"""
import dataclasses
from fractions import Fraction
from pathlib import Path

import pytest
import yaml

from common.constants import _ROOT
from common.domain import EntrySpec
from common.domain_formation_binding import FormationBinding
from mix.balance_house import load_house_balance
from mix.consort import ConsortMix, ConsortVoice, build_consort, load_consort
from mix.instrument_mix import load_instrument_mix
from mix.resolve import MixPlan, resolve_mix_plan, static_mix_plan

_CONSORTS_DIR: Path = _ROOT / "data" / "consorts"
# The ear-tuned house depth (data/humanisation/balance.yaml). Read, never pinned: restating an
# ear-tuned dB value in a test only breaks when the ear changes, which is not a defect.
_DEPTH: float = load_house_balance().duck_depth_db
_BAR: Fraction = Fraction(1)
_TEMPO: int = 81


def _entry(bar: int, lead_voice: int) -> EntrySpec:
    return EntrySpec(bar=bar, local_key="C", lead_voice=lead_voice, treatment="exposition",
                     register={}, delay=None, entry_bars=1, octaves={})


def _grid(n: int) -> list[tuple[Fraction, Fraction, bool]]:
    return [(Fraction(i), Fraction(i + 1), False) for i in range(n)]


# --- must reject ------------------------------------------------------------------------------------


def check_refuses_an_authored_duck() -> None:
    voice: dict = {"index": 0, "part": "solo", "instrument": "flute_concert", "profile": "flute_concert",
                   "mix": "flute_concert", "duck": False}
    with pytest.raises(AssertionError, match="derived by a global rule"):
        build_consort(data={"formation": "solo_1", "voices": [voice]}, name="probe")


def check_the_voice_carries_no_duck_field() -> None:
    assert "duck" not in {f.name for f in dataclasses.fields(ConsortVoice)}


# --- hold: the flute never ducks, the hands still do -----------------------------------------------


def _flute_harpsichord() -> tuple[FormationBinding, ConsortMix]:
    """The flute+harpsichord consort's binding (its formation names the first part) and its mix."""
    return load_consort("flute_harpsichord", voice_count=3)


def check_flute_harpsichord_exempts_only_the_flute() -> None:
    _binding, mix = _flute_harpsichord()
    assert mix.ducks == (False, True, True)
    # The flute keeps the house depth and the lute-stop hands use their own depth.
    lute_depth = load_instrument_mix("harpsichord_lute").duck_depth_db
    assert mix.balance.duck.depth_db is None and mix.duck_depths == (_DEPTH, lute_depth, lute_depth)


def _plan(mix: ConsortMix, *, first_part: int) -> MixPlan:
    # voice 0 enters at bar 1, the right hand (voice 1) at bar 2, the left hand (voice 2) at bar 3.
    return resolve_mix_plan(mix, phrase_grid=_grid(4),
                            entries=[_entry(1, 0), _entry(2, 1), _entry(3, 2)], figurations=[], owners=None,
                            bar_length=_BAR, tempo_bpm=_TEMPO, total=Fraction(4), first_part=first_part)


def check_the_exempt_flute_stays_at_lead_level_through_a_hand_led_span() -> None:
    binding, mix = _flute_harpsichord()
    plan: MixPlan = _plan(mix, first_part=binding.formation.first_in_order())
    lead_db: float = mix.balance.lead.level_db
    assert all(db == lead_db for _onset, db in plan.level_rides[0].points), plan.level_rides[0]
    assert plan.is_lead(0, Fraction(3, 2)), "bar 2 is the right hand's entry; the flute still leads"
    # The right hand is seated -6.0 dB under the flute by the accompaniment rule -- already twice the
    # 3 dB house depth behind the leader -- so the duck has nothing left to take and its ride is flat.
    # Before 2026-09-18 the depth was subtracted from the seat instead, landing the hand at -9.0.
    assert all(db == 0.0 for _onset, db in plan.level_rides[1].points), plan.level_rides[1]


def check_without_the_exemption_the_flute_would_duck() -> None:
    # The falsifier of the hold above: the same consort with every voice ducking pulls the flute down
    # to the duck level once the right hand takes the subject.
    binding, exempt = _flute_harpsichord()
    mix: ConsortMix = dataclasses.replace(exempt, ducks=(True, True, True))
    plan: MixPlan = _plan(mix, first_part=binding.formation.first_in_order())
    # The flute is seated at unity, so it must ride down its depth under whichever hand leads.
    # Both hands derive the same accompaniment seat (the global keyboard seat went to unity on
    # 2026-09-18), so the deepest point of the flute's ride is that seat minus the depth.
    seat: float = min(mix.levels)
    assert min(db for _onset, db in plan.level_rides[0].points) == seat - _DEPTH
    assert not plan.is_lead(0, Fraction(5, 2))


def check_the_static_plan_keeps_an_exempt_voice_leading() -> None:
    _binding, mix = _flute_harpsichord()
    plan: MixPlan = static_mix_plan(mix, lead_voice=1, total=Fraction(4))
    assert plan.voices[0].lead_spans == ((Fraction(0), Fraction(4)),)
    assert plan.voices[2].lead_spans == ()


# --- the contrast invariant: every consort ducks to a fixed depth under the leader ----------------


def _consorts() -> list[tuple[str, int]]:
    out: list[tuple[str, int]] = []
    for path in sorted(_CONSORTS_DIR.glob("*.yaml")):
        count: int = len(yaml.safe_load(path.read_text(encoding="utf-8"))["voices"])
        out.append((path.stem, count))
    return out


def _effective(mix: ConsortMix, plan: MixPlan, voice: int, at: Fraction) -> float:
    """What the voice actually sounds at: its static seat and its ride compose multiplicatively
    (render_mix.md section 5.3), so the audible level is their sum in dB."""
    return mix.levels[voice] + plan.level_rides[voice].sample_db(at)


@pytest.mark.parametrize(("stem", "voice_count"), _consorts())
def check_a_following_voice_sits_its_depth_under_the_leader(stem: str, voice_count: int) -> None:
    binding, mix = load_consort(stem, voice_count=voice_count)
    entries: list[EntrySpec] = [_entry(bar, (bar - 1) % voice_count) for bar in (1, 2, 3)]
    total: Fraction = Fraction(4)
    plan: MixPlan = resolve_mix_plan(mix, phrase_grid=_grid(4), entries=entries, figurations=[], owners=None,
                                     bar_length=_BAR, tempo_bpm=_TEMPO, total=total,
                                     first_part=binding.formation.first_in_order())
    for at in (Fraction(1, 2), Fraction(3, 2), Fraction(5, 2), Fraction(7, 2)):
        leading: list[int] = [v for v in range(voice_count) if plan.is_lead(v, at)]
        assert leading, f"{stem}: no voice leads at {at}"
        reference: float = max(_effective(mix, plan, v, at) for v in leading)
        for voice in range(voice_count):
            if voice in leading:
                continue
            expected: float = min(mix.levels[voice], reference - mix.duck_depths[voice])
            assert _effective(mix, plan, voice, at) == pytest.approx(expected), (
                f"{stem} voice {voice} at {at}: a following voice sits {mix.duck_depths[voice]} dB "
                f"under the leading {reference} dB, or at its own seat {mix.levels[voice]} when that "
                f"is already further back")


def check_a_zero_depth_consort_never_rides(stem: str = "", voice_count: int = 0) -> None:
    """The falsifier: a consort authoring `depth_db: 0.0` keeps a dead flat ride, so the invariant
    above is not vacuously true of every consort."""
    flat: list[str] = [name for name, count in _consorts()
                       if all(d == 0.0 for d in load_consort(name, voice_count=count)[1].duck_depths)]
    assert flat, "no consort authors depth_db 0.0; the invariant test has no zero-depth control"
    for name in flat:
        count: int = dict(_consorts())[name]
        binding, mix = load_consort(name, voice_count=count)
        plan: MixPlan = resolve_mix_plan(
            mix, phrase_grid=_grid(4), entries=[_entry(bar, (bar - 1) % count) for bar in (1, 2, 3)], figurations=[],
            owners=None,
            bar_length=_BAR, tempo_bpm=_TEMPO, total=Fraction(4),
            first_part=binding.formation.first_in_order())
        for voice in range(count):
            assert {db for _onset, db in plan.level_rides[voice].points} == {0.0}, (name, voice)

@pytest.mark.parametrize(("stem", "voices"), [("organ", 2), ("organ_trio", 3), ("organ4_woven", 4)])
def check_fixed_registration_never_changes_foreground_gain(stem: str, voices: int) -> None:
    binding, mix = load_consort(stem, voice_count=voices)
    plan = _plan(mix, first_part=binding.formation.first_in_order())
    assert all(instrument.fixed_registration for instrument in mix.mixes)
    assert mix.ducks == (False,) * voices
    assert mix.held_duck_depths == (0.0,) * voices
    for ride in plan.level_rides.values():
        assert {db for _onset, db in ride.points} == {0.0}
