"""Checks for keyswitch-target note phrasing + voicing (perf-render, BFO ear
2026-06-26). The lead voice plays crisp and detached; an accompaniment voice
cushions under it (longer/legato, softer attack); staccato is short and hits
harder. A velocity/duration target is left untouched (the keyboard byte-identity
path). The exact fill/boost numbers are taste (and live in tunable constants);
these pin the structural behaviour, not the values."""
from fractions import Fraction

from exordium.exordium_writer import _Event, _apply_keyswitch_phrasing
from humanisation.target import VoiceCurves, load_target

_BFO = load_target("berlin_free_orchestra")   # cc + keyswitch


def _ev(onset: Fraction, duration: Fraction, velocity: int, channel: int) -> _Event:
    return _Event(onset=onset, duration=duration, pitch=72,
                  channel=channel, velocity=velocity)


def _tick(onset: Fraction) -> int:
    return int(onset * 1920)


def _two(channel: int) -> list[_Event]:
    return [_ev(Fraction(0), Fraction(1, 4), 80, channel),
            _ev(Fraction(1, 4), Fraction(1, 4), 80, channel)]


def check_accompaniment_is_longer_and_softer_than_lead() -> None:
    events: list[_Event] = _two(0) + _two(1)
    labels: dict[int, str] = {_tick(Fraction(0)): "non_legato",
                              _tick(Fraction(1, 4)): "non_legato"}
    curves = {0: VoiceCurves(articulation=dict(labels)),
              1: VoiceCurves(articulation=dict(labels))}
    out = _apply_keyswitch_phrasing(events=events, target=_BFO, curves=curves)
    first: dict[int, _Event] = {e.channel: e for e in out if e.onset == Fraction(0)}
    lead, accomp = first[0], first[1]
    assert accomp.duration > lead.duration, (
        "the accompaniment cushions (more legato) than the detached lead"
    )
    assert accomp.velocity < lead.velocity == 80, (
        "the accompaniment attack is trimmed; the lead keeps its velocity"
    )


def check_staccato_lead_is_short_and_boosted() -> None:
    events: list[_Event] = _two(0)
    curves = {0: VoiceCurves(articulation={_tick(Fraction(0)): "staccato",
                                           _tick(Fraction(1, 4)): "non_legato"})}
    out = _apply_keyswitch_phrasing(events=events, target=_BFO, curves=curves)
    stacc = next(e for e in out if e.onset == Fraction(0))
    assert stacc.velocity > 80, "the staccato lead lifts velocity for a harder attack"
    assert stacc.duration < Fraction(1, 8), "the staccato note is short"


def check_rest_preserves_the_natural_attack() -> None:
    # a short note with a long gap before the next is a real rest -> left alone
    events: list[_Event] = [_ev(Fraction(0), Fraction(1, 8), 80, 0),
                            _ev(Fraction(1), Fraction(1, 4), 80, 0)]
    curves = {0: VoiceCurves(articulation={_tick(Fraction(0)): "non_legato",
                                           _tick(Fraction(1)): "non_legato"})}
    out = _apply_keyswitch_phrasing(events=events, target=_BFO, curves=curves)
    assert out[0].duration == Fraction(1, 8), "a rest-followed note keeps its length"


def check_non_keyswitch_target_is_untouched() -> None:
    events: list[_Event] = _two(0)
    out = _apply_keyswitch_phrasing(
        events=events, target=load_target("pianoteq_harpsichord"),
        curves={0: VoiceCurves(articulation={_tick(Fraction(0)): "non_legato"})})
    assert out == events, "a velocity/duration target gets no phrasing (byte-identity)"
