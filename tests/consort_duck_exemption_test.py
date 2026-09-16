"""A consort voice exempt from the duck (`duck: false`) -- operator ruling 2026-09-15, "flute can't duck
here" (docs/Tier3_Design/consort_hand_binding.md section 8, render_mix.md section 4.1).

The must-reject fixtures refuse a non-bool `duck`; the hold fixture keeps the exempt flute's level ride
at the lead level through a span a harpsichord hand leads, while the hands still duck; and every
shipped consort that exempts no voice resolves exactly as the PRE-CHANGE resolver did (the oracle below
reproduces it from its own public parts, never stored output -- E008).
"""
import dataclasses
from fractions import Fraction
from pathlib import Path

import pytest
import yaml

from common.constants import _ROOT
from common.domain import EntrySpec
from mix.consort import ConsortMix, ConsortVoice, build_consort, load_consort
from mix.resolve import (
    MixPlan,
    VoicePhrasing,
    _build_ride,
    _merge_intervals,
    _ramp_whole,
    _role_runs,
    _voice_lead_spans,
    entry_lead_intervals,
    lead_timeline,
    resolve_mix_plan,
    static_mix_plan,
)

_CONSORTS_DIR: Path = _ROOT / "data" / "consorts"
_BAR: Fraction = Fraction(1)
_TEMPO: int = 81


def _entry(bar: int, lead_voice: int) -> EntrySpec:
    return EntrySpec(bar=bar, local_key="C", lead_voice=lead_voice, treatment="exposition",
                     register={}, delay=None, entry_bars=1, octaves={})


def _grid(n: int) -> list[tuple[Fraction, Fraction, bool]]:
    return [(Fraction(i), Fraction(i + 1), False) for i in range(n)]


# --- must reject ------------------------------------------------------------------------------------


def check_refuses_a_string_duck() -> None:
    with pytest.raises(AssertionError, match="duck must be true or false"):
        ConsortVoice(index=0, instrument="flute_concert", profile="flute_concert",
                     mix="flute_concert", duck="false")


def check_refuses_an_integer_duck_from_the_descriptor() -> None:
    voice: dict = {"index": 0, "instrument": "flute_concert", "profile": "flute_concert",
                   "mix": "flute_concert", "duck": 1}
    with pytest.raises(AssertionError, match="duck must be true or false"):
        build_consort(data={"voices": [voice]}, name="probe")


# --- hold: the flute never ducks, the hands still do -----------------------------------------------


def _flute_harpsichord() -> ConsortMix:
    _binding, mix = load_consort("flute_harpsichord", voice_count=3)
    return mix


def check_flute_harpsichord_exempts_only_the_flute() -> None:
    mix: ConsortMix = _flute_harpsichord()
    assert mix.ducks == (False, True, True)
    assert mix.balance.duck.level_db == -3.0


def _plan(mix: ConsortMix) -> MixPlan:
    # voice 0 enters at bar 1, the right hand (voice 1) at bar 2, the left hand (voice 2) at bar 3.
    return resolve_mix_plan(mix, phrase_grid=_grid(4),
                            entries=[_entry(1, 0), _entry(2, 1), _entry(3, 2)],
                            bar_length=_BAR, tempo_bpm=_TEMPO, total=Fraction(4))


def check_the_exempt_flute_stays_at_lead_level_through_a_hand_led_span() -> None:
    mix: ConsortMix = _flute_harpsichord()
    plan: MixPlan = _plan(mix)
    lead_db: float = mix.balance.lead.level_db
    assert all(db == lead_db for _onset, db in plan.level_rides[0].points), plan.level_rides[0]
    assert plan.is_lead(0, Fraction(3, 2)), "bar 2 is the right hand's entry; the flute still leads"
    assert min(db for _onset, db in plan.level_rides[1].points) == mix.balance.duck.level_db


def check_without_the_exemption_the_flute_would_duck() -> None:
    # The falsifier of the hold above: the same consort with every voice ducking pulls the flute down
    # to the duck level once the right hand takes the subject.
    mix: ConsortMix = dataclasses.replace(_flute_harpsichord(), ducks=(True, True, True))
    plan: MixPlan = _plan(mix)
    assert min(db for _onset, db in plan.level_rides[0].points) == mix.balance.duck.level_db
    assert not plan.is_lead(0, Fraction(5, 2))


def check_the_static_plan_keeps_an_exempt_voice_leading() -> None:
    plan: MixPlan = static_mix_plan(_flute_harpsichord(), lead_voice=1, total=Fraction(4))
    assert plan.voices[0].lead_spans == ((Fraction(0), Fraction(4)),)
    assert plan.voices[2].lead_spans == ()


# --- byte identity: every consort that exempts no voice resolves as before -------------------------


def _pre_change_plan(mix: ConsortMix, entries: list[EntrySpec], total: Fraction) -> MixPlan:
    """The pre-change `resolve_mix_plan` body, reproduced from its public parts as the oracle."""
    timeline = lead_timeline(entries, _grid(int(total)), _BAR)
    exempt = entry_lead_intervals(entries, _BAR)
    all_exempt = _merge_intervals([span for spans in exempt.values() for span in spans])
    ramp: Fraction = _ramp_whole(mix.balance.ramp_ms, _TEMPO)
    voices: dict[int, VoicePhrasing] = {}
    rides: dict = {}
    for i, instrument in enumerate(mix.mixes):
        spans = _voice_lead_spans(voice=i, timeline=timeline, exempt=exempt.get(i, ()),
                                  all_exempt=all_exempt, total=total)
        voices[i] = VoicePhrasing(instrument=instrument, lead_spans=spans)
        rides[i] = _build_ride(_role_runs(spans, total), lead_db=mix.balance.lead.level_db,
                               duck_db=mix.balance.duck.level_db, ramp_whole=ramp)
    return MixPlan(voices=voices, duck=mix.balance.duck, level_rides=rides)


def _consorts_exempting_no_voice() -> list[tuple[str, int]]:
    out: list[tuple[str, int]] = []
    for path in sorted(_CONSORTS_DIR.glob("*.yaml")):
        voices: list[dict] = yaml.safe_load(path.read_text(encoding="utf-8"))["voices"]
        if all("duck" not in v for v in voices):
            out.append((path.stem, len(voices)))
    return out


def check_only_flute_harpsichord_exempts_a_voice() -> None:
    stems: set[str] = {stem for stem, _count in _consorts_exempting_no_voice()}
    shipped: set[str] = {p.stem for p in _CONSORTS_DIR.glob("*.yaml")}
    assert shipped - stems == {"flute_harpsichord"}, shipped - stems


@pytest.mark.parametrize(("stem", "voice_count"), _consorts_exempting_no_voice())
def check_every_other_consort_resolves_as_before(stem: str, voice_count: int) -> None:
    _binding, mix = load_consort(stem, voice_count=voice_count)
    assert mix.ducks == (True,) * voice_count
    entries: list[EntrySpec] = [_entry(bar, (bar - 1) % voice_count) for bar in (1, 2, 3)]
    total: Fraction = Fraction(4)
    got: MixPlan = resolve_mix_plan(mix, phrase_grid=_grid(4), entries=entries,
                                    bar_length=_BAR, tempo_bpm=_TEMPO, total=total)
    assert got == _pre_change_plan(mix, entries, total), stem
