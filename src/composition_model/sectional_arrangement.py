"""Seat the sectional work's existing material in an alternate formation."""

from dataclasses import replace
from functools import lru_cache
from itertools import groupby
from operator import attrgetter

from common.constants_formation import HOME_KINDS_DRAWN
from common.domain import Note, Scoring
from common.section_parts import section_parts
from common.yaml_cache import read_yaml
from driver_scoring import GENRES_DIR, scoring_from_formation
from mix.consort_loader import load_consort_binding
from playability.playability_hand_reach import reach_bodies

_OCTAVE = 12


def native_sectional_scoring(scoring: Scoring) -> bool:
    """The original four-part realisation on one hand-spanned keyboard."""
    if len(scoring.assignments) != 4 or scoring.formation is None:
        return False
    roles = section_parts(scoring=scoring)
    homes = all(scoring.formation.parts[part].home.kind in HOME_KINDS_DRAWN
                for part in (roles.lead, *roles.inner))
    return homes and any(
        set(body.voices) == set(scoring.assignments) for body in reach_bodies(scoring)
    )


@lru_cache(maxsize=1)
def sectional_reference_scoring() -> Scoring:
    """The original four-part sectional instrument and layout."""
    preset = read_yaml(GENRES_DIR / "capriccio.yaml")
    return scoring_from_formation(load_consort_binding(
        preset["consort"], voice_count=max(preset["voice_counts"]), layout=preset["consort_layout"]))


def _seat_line(*, notes: list[Note], voice: int, scoring: Scoring) -> list[Note]:
    """Keep the pitch classes and rhythms, using octave transport for compass. The compass is the part's OWN
    actuator range, never its body's union (`Scoring.voice_compass`): an organ's pedalboard shares one body with
    the manuals, and seating its line in the manuals' union put it above the pedalboard (born-in-compass, L003)."""
    if not notes:
        return []
    inst = scoring.assignments[voice]
    lo, hi = inst.sounding_low, inst.sounding_high
    low = max((lo - note.pitch + _OCTAVE - 1) // _OCTAVE for note in notes)
    high = min((hi - note.pitch) // _OCTAVE for note in notes)
    if low <= high:
        shift = min(max(0, low), high) * _OCTAVE
        return [replace(note, voice=voice, pitch=note.pitch + shift) for note in notes]
    out: list[Note] = []
    previous = (lo + hi) // 2
    for note in notes:
        candidates = range(lo + (note.pitch - lo) % _OCTAVE, hi + 1, _OCTAVE)
        assert candidates, (
            f"Fantasia part {voice + 1} cannot sound pitch class {note.pitch % _OCTAVE} "
            f"in its compass {lo}-{hi} at offset {note.onset}."
        )
        pitch = min(candidates, key=lambda midi: (abs(midi - previous), abs(midi - note.pitch)))
        out.append(replace(note, voice=voice, pitch=pitch))
        previous = pitch
    return out


def _source_line(notes: list[Note], part: int, *, wind: bool, foundation: bool) -> list[Note]:
    line = [note for note in notes if note.voice == part]
    if not wind:
        return line
    onset, pitch = attrgetter("onset"), attrgetter("pitch")
    edge = min if foundation else max
    return [edge(chord, key=pitch) for _, chord in groupby(sorted(line, key=onset), key=onset)]


def arrange_section(
    *, notes: list[Note], scoring: Scoring, reference: Scoring,
) -> tuple[Note, ...]:
    """Keep both outer lines, retaining the first inner line in a trio."""
    source = section_parts(scoring=reference)
    target = section_parts(scoring=scoring)
    roles = {source.lead: target.lead, source.foundation: target.foundation}
    roles.update(zip(source.inner, target.inner))
    return tuple(
        note
        for part, voice in roles.items()
        for note in _seat_line(
            notes=_source_line(notes, part, wind=scoring.assignments[voice].requires_rest,
                               foundation=part == source.foundation), voice=voice, scoring=scoring)
    )
