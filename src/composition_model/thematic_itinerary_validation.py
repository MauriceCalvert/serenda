"""Validate the generated gesture itinerary before execution."""

from composition_model.thematic_itinerary_rules import Stop
from composition_model.thematic_itinerary_seating import attacks
from composition_model.thematic_itinerary_stages import Player


def verify(player: Player, stops: tuple[Stop, ...], per_bar: int) -> None:
    lines = player.seat.lines
    roles = {line.role: line for line in lines}
    for names in (("subject augmentation", "real answer"),
                  ("subject reference", "CS1", "CS2", "walking bass"),
                  ("diminished stretto lead", "diminished stretto answer", "stretto counterpoint", "walking bass")):
        others = [roles[name] for name in names if name != "walking bass"]
        start = max(line.start for line in others)
        if "walking bass" in names:
            others.extend(line for line in lines if line.role == "walking bass"
                          and any(a.start <= start < a.end for a in attacks(line)))
        assert len(others) == len(names) and len({l.voice for l in others}) == len(names), (
            f"The window at itinerary beat {start} must use distinct sounding parts for {names}")
        assert all(any(a.start <= start < a.end for a in attacks(line)) for line in others), (
            f"The window at itinerary beat {start} must sound all of {names}")
    applied, resolution = roles["applied leading tone"], roles["applied resolution"]
    assert resolution.root == applied.root + 1
    seventh, lower = roles["applied seventh"], roles["seventh resolution"]
    assert lower.root == seventh.root - 2
    climax_stop = next(s for s in stops if s.station.kind == "climax")
    assert roles["diminished stretto lead"].start == _at(climax_stop, per_bar)
