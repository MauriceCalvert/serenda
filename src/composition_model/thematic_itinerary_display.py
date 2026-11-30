"""Thematic exchanges and full-speed running counterpoint over each display window."""
from fractions import Fraction

from common.domain_thematic_itinerary import ItineraryLine
from composition_model.thematic_itinerary_countermotion import continues, motion_context, motion_cost, symbols
from composition_model.thematic_itinerary_gestures import head, voice
from composition_model.thematic_itinerary_rules import Stop
from composition_model.thematic_itinerary_scalars import contours
from composition_model.thematic_itinerary_seating import attacks
from composition_model.thematic_itinerary_stages import Player
from composition_model.thematic_itinerary_stretto import stretto
from composition_model.thematic_itinerary_windows import DisplayWindow, chord_offsets, chord_root


def _contour_start(player: Player, index: int, left: bool, opposing: ItineraryLine | None) -> tuple[int, int]:
    cell = player.cs2 if left else player.subject
    member = cell[index % len(cell)][2]  # lawcheck: L028 index into a recurring contour
    next_member = cell[(index + 1) % len(cell)][2]  # lawcheck: L028 index into a recurring contour
    if opposing is not None:
        return member, -1 if opposing.tones[-1].interval > opposing.tones[0].interval else 1
    return member, 1 if next_member > member else -1


def _run(*, player: Player, part: str, stop: Stop, window: DisplayWindow,
         at: Fraction, index: int, policy: dict, role: str,
         opposing: ItineraryLine | None = None) -> ItineraryLine:
    root = chord_root(stop.key, window.degree)
    left = role == "left-hand roulade"
    member, direction = _contour_start(player, index, left, opposing)
    broken_first = not left and index % policy["broken_every"] == 0  # lawcheck: L028 cycle index, one unit
    phase = policy["left_pickup"]
    pickup = phase[index % len(phase)] if left and window.subdivisions > max(phase) + 1 else 0  # lawcheck: L028 cycle index and subdivision count
    seat = player.seat
    who = seat.parts[part]
    context = motion_context(seat.within(at, at + 1), who)
    previous = sorted((a for a in seat.within(at - policy["figure_memory_beats"], at)
                       if a.voice == who and a.start < at), key=lambda a: a.start)
    history = symbols(previous)
    options: list[tuple[tuple[int, int], ItineraryLine]] = []
    for melody in contours(key=stop.key, degree=window.degree, subdivisions=window.subdivisions,
                           member=member, direction=direction, policy=policy, broken_first=broken_first, pickup=pickup):
        centre = (min(t.interval for t in melody) + max(t.interval for t in melody)) // 2
        target = (policy["left_target"] if left else player.seat.registers[part]) - centre
        seats = seat.options(role, part, at, root, melody, target=target, floor=policy["left_floor"] if left else None)
        for proposal in seats:
            figure = tuple(attacks(proposal))
            if continues(history, figure):
                options.append((motion_cost(figure, context), proposal))
                break
        if options and options[-1][0] == (0, 0):
            break
    assert options, f"No playable {role} for {part} in {stop.key} at felt beat {at}"
    chosen = min(options, key=lambda option: option[0])[1]
    seat.lines.append(chosen)
    return chosen


def _thematic(
    player: Player, stop: Stop, window: DisplayWindow, lead: str, index: int,
) -> tuple[ItineraryLine, ...]:
    if window.stretto:
        return stretto(player, stop, window, lead, first=(index == 0))
    beats = Fraction(player.rule["head_beats"])
    scale = window.scale
    cell = head(player.subject, min(beats, (window.end - window.start) / scale))
    signal = player.seat.place("exchanged subject head", lead, window.start, chord_root(stop.key, window.degree),
                              voice(cell, chord_offsets(stop.key, window.degree)), scale)
    return (signal,)


def _support(player: Player, stop: Stop, window: DisplayWindow, part: str, index: int) -> None:
    length = min(window.support, window.end - window.start, min(window.right, default=window.support))
    if length <= 0 or window.stretto:
        return
    root = chord_root(stop.key, window.degree)
    intervals = chord_offsets(stop.key, window.degree)
    member = player.cs1[index % len(player.cs1)][2]  # lawcheck: L028 cycle index, one unit
    player.hold("measured counterline", part, window.start, length, root + intervals[member])


def display(player: Player, stop: Stop, windows: tuple[DisplayWindow, ...], policy: dict) -> None:
    lead = player.rule["upper_reply"] if stop.station.kind == "handoff" else stop.station.lead
    partner = player.partner(lead)
    left = policy["bass_runners"][stop.station.bass]
    wave = lead
    for index, window in enumerate(windows):
        signals = _thematic(player, stop, window, wave if window.stretto else lead, index)
        if window.stretto:
            wave = player.partner(wave)
        _support(player, stop, window, partner, index)
        for beat in range(int(window.end - window.start)):
            at = window.start + beat
            run_order = (partner, lead) if beat % 2 == 0 else (lead, partner)  # lawcheck: L028 beat-count parity
            free = next((part for part in run_order if _free(player, part, at, signals)), None)
            response = None
            if beat in window.right and free is not None:
                response = _run(player=player, stop=stop, window=window, part=free, at=at, index=index + beat,
                                role="keyboard cascade", policy=policy)
            if beat in window.left and _free(player, left, at, signals):
                _run(player=player, stop=stop, window=window, part=left, at=at, index=index + beat,
                     role="left-hand roulade", policy=policy, opposing=response)
        lead, partner = partner, lead


def _free(player: Player, part: str, at: Fraction, signals: tuple[ItineraryLine, ...]) -> bool:
    voice_index = player.seat.parts[part]
    return all(a.end <= at or a.start >= at + 1 for line in signals if line.voice == voice_index for a in attacks(line))
