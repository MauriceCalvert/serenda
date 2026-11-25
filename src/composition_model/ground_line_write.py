"""The EXECUTOR of a ground line: the planned statements written left to right, onset by onset
(`docs/Tier3_Design/chaconne/_readme.md` S8.1, S8.3-S8.4).

Each statement's onsets come from its rate's cycle; each moving beat draws a fresh contour from its rate's pool (never
the beat before's); each onset takes the pitch its texture gives it (`ground_line_textures`). The bass sits in the
octave above the floor, the line under the statement's ceiling. The reprise sounds its source statement again, moved
to its own place. Nothing is searched and nothing is undone; a fault is a bug in the plan or here.
"""
from __future__ import annotations

from dataclasses import dataclass, replace
from fractions import Fraction

from composition_model.ground_line_moves import window_scale
from composition_model.ground_line_plan import Statement
from composition_model.ground_line_rules import GroundLineRules, rate_cycle
from composition_model.ground_line_textures import (Onset, arpeggiated, arpeggiation_top, bariolage, chordal,
                                                    running)
from rng import RngSource

_MOVING = frozenset({"chordal", "running"})


@dataclass(frozen=True)
class Sounding:
    onset: Fraction
    duration: Fraction
    midi: int
    grip: int | None


def write_line(*, statements: tuple[Statement, ...], rules: GroundLineRules, floor: int,
               ceilings: dict[str | None, int], rng: RngSource) -> tuple[Sounding, ...]:
    """Every note of the piece, the reprise a moved copy of its source statement."""
    reprise = rules.value("form", "reprise")
    written: dict[int, tuple[Sounding, ...]] = {}
    previous = floor + rules.value("form", "bass_octave")
    for statement in statements:
        if statement.number == reprise["statement"]:
            source = statements[reprise["sounds"] - 1]
            written[statement.number] = tuple(replace(n, onset=n.onset + statement.start - source.start)
                                              for n in written[source.number])
            continue
        written[statement.number] = _statement(statement=statement, rules=rules, floor=floor,
                                               ceiling=ceilings[statement.high_point], rng=rng, previous=previous)
        previous = written[statement.number][-1].midi
    return tuple(note for number in sorted(written) for note in written[number])


def _onsets(*, statement: Statement, rules: GroundLineRules) -> list[tuple[Fraction, Fraction]]:
    beats_per_bar, beat_unit = rules.value("form", "metre")
    beat = Fraction(1, beat_unit)
    cycle, offsets = rate_cycle(rate=rules.docs["texture"]["rates"][statement.rate]["value"], beats_per_bar=beats_per_bar)
    span = cycle * beat  # lawcheck: L028 a cycle counted in beats, as whole notes
    times: list[Fraction] = []
    index = statement.start // span
    while index * span < statement.end:  # lawcheck: L028 the cycle's index as whole notes, a coordinate conversion
        times.extend(t for t in (index * span + o * beat for o in offsets)  # lawcheck: L028 the cycle's index as whole notes, a coordinate conversion
                     if statement.start <= t < statement.end)
        index += 1
    return [(t, after - t) for t, after in zip(times, times[1:] + [statement.end])]


def _contour(*, rules: GroundLineRules, rate: str, last: tuple[str, ...] | None, rng: RngSource) -> tuple[str, ...]:
    """A contour of the rate's pool, weighted by its counts, never the one the beat before drew."""
    pool = rules.docs["figure"]["pools"][rate]["value"]
    pool = rules.docs["figure"]["pools"][pool]["value"] if isinstance(pool, str) else pool
    weighted = [tuple(entry["contour"]) for entry in pool for _ in range(entry["weight"])]
    return rng.choice([c for c in weighted if c != last] or weighted)


def _statement(*, statement: Statement, rules: GroundLineRules, floor: int, ceiling: int, rng: RngSource,
               previous: int) -> tuple[Sounding, ...]:
    beat = Fraction(1, rules.value("form", "metre")[1])
    onsets = _onsets(statement=statement, rules=rules)
    beats = [t // beat for t, _ in onsets]
    texture = rules.docs["texture"]
    intervals = tuple(texture["stop_intervals"]["value"])
    notes: list[Sounding] = []
    contour: tuple[str, ...] | None = None
    voice, rising = previous, True
    for index, (onset, duration) in enumerate(onsets):
        window = next(w for w in statement.windows if w.start <= onset < w.end)
        place = beats[:index].count(beats[index])
        if place == 0 and statement.texture in _MOVING and beats.count(beats[index]) > 1:
            contour = _contour(rules=rules, rate=statement.rate, last=contour, rng=rng)
        at = Onset(bass=floor + (window.bass_pc - floor) % rules.value("form", "bass_octave"),  # lawcheck: L028 pitch-class fold into the bass octave
                   chord_pcs=window.chord_pcs, scale=window_scale(key=statement.key, chord_pcs=window.chord_pcs),
                   ceiling=ceiling, spacing=min(intervals), first_in_window=onset == window.start,
                   first_in_beat=place == 0, index_in_beat=place,
                   token=contour[place - 1] if place and contour and statement.texture in _MOVING else None,
                   apex=statement.high_point is not None and statement.windows.index(window) == rules.value(
                       "form", "apex_window") and [o for o, _ in onsets if window.start <= o < window.end].index(onset) == 1)
        if statement.texture == "arpeggiated" and at.first_in_beat:
            voice = arpeggiation_top(at=at, previous_top=voice)
        pitch, grip = _texture(statement=statement, at=at, previous=previous, voice=voice, rising=rising,
                               intervals=intervals, texture=texture)
        rising, voice = (pitch > voice, pitch) if statement.texture == "bariolage" and pitch != at.bass else (rising, voice)
        notes.append(Sounding(onset=onset, duration=duration, midi=pitch, grip=grip))
        previous = pitch
    return tuple(notes)


def _texture(*, statement: Statement, at: Onset, previous: int, voice: int, rising: bool,
             intervals: tuple[int, ...], texture: dict) -> tuple[int, int | None]:
    if statement.texture == "chordal":
        return chordal(at=at, previous=previous, stop_intervals=intervals)
    if statement.texture == "running":
        return running(at=at, previous=previous)
    if statement.texture == "arpeggiated":
        return arpeggiated(at=at, cycle=tuple(texture["arpeggiation"]["value"]["cycle"]), top=voice)
    return bariolage(at=at, previous_voice=voice, rising=rising, pedal_every=texture["bariolage"]["value"]["pedal_every"])
