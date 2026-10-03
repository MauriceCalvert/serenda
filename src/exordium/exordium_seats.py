"""The MIDI build's SEAT ROUTING (two harpsichords, step 2; `mix.duo_trades`): the shaped per-line events routed
onto the players' (player, hand) seats, each seat's level ride its carried line's. Split from
`exordium.exordium_buildmid` (M008), which calls it after `shape_for_render`.
"""
import dataclasses
from fractions import Fraction

from common.note_event import NoteEvent as _Event
from humanisation.performable import assert_no_stolen_note
from humanisation.target import VoiceCurves
from mix.duo_trades import SeatRouting, route_events, route_rides
from mix.instrument_mix import InstrumentMix
from mix.resolve import MixPlan
from theory.metre import bar_length as _bar_length
from exordium.exordium_dialect import VoiceDialect, voice_dialect


def route_seats(*, events: list[_Event], routing: SeatRouting, curves: dict[int, VoiceCurves] | None,
                 mix: MixPlan | None, dialects: tuple[InstrumentMix, ...] | None, programs: dict[int, int],
                 metre: tuple[int, int]) -> tuple[list[_Event], MixPlan | None]:
    """The shaped per-line *events* routed onto their seats (`mix.duo_trades.route_events`), and *mix* with each
    seat's level ride (`route_rides`). Two lines may share a seat only if they speak alike there: one program, one
    dialect, and no per-line performance curve (a dynamic CC or keyswitch stream is the LINE's and cannot be split
    between seats) -- the harpsichord's velocity path. A seat then may never re-attack a key it still sounds."""
    for a, b in routing.route.pairs:
        assert programs.get(a) == programs.get(b) and (dialects is None or dialects[a] == dialects[b]), (
            f"trade pair ({a}, {b}) plays different programs or mixes ({programs.get(a)}, {programs.get(b)}): a "
            f"trade exchanges two lines between one instrument's like hands -- bind both parts to one instrument mix")
        speaks: list[VoiceDialect] = [
            voice_dialect(ch=v, dialects=dialects, curves=curves.get(v) if curves is not None else None) for v in (a, b)]
        assert not any(d.emit_cc or d.emit_ks or d.pin_velocity is not None for d in speaks), (
            f"trade pair ({a}, {b}) carries per-line performance curves (a dynamic CC or keyswitch stream), which a "
            f"seat cannot carry for two lines: trades are for velocity-path keyboards; bind a patch without them")
    routed: list[_Event] = route_events(events, routing)
    assert_no_stolen_note(
        [_Seated(pitch=e.pitch, onset=e.onset, duration=e.duration, voice=e.channel) for e in routed],
        bar_length=_bar_length(metre=metre), metre=metre, stage="render")
    if mix is None or not mix.level_rides:
        return routed, mix
    total: Fraction = max((e.onset + e.duration for e in events), default=Fraction(0))
    return routed, dataclasses.replace(mix, level_rides=route_rides(mix.level_rides, routing.route, total))


@dataclasses.dataclass(frozen=True)
class _Seated:
    """One routed note as `assert_no_stolen_note` reads it: its seat is its voice."""
    pitch: int
    onset: Fraction
    duration: Fraction
    voice: int
