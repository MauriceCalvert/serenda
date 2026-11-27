"""Audition gates on the actual score placement and counterline material."""
from dataclasses import dataclass
from itertools import combinations

from common.constants import PIECE_CONSONANT_SEMITONE_CLASSES
from common.domain import GeneratedSubjectPair, ResolvedBrief
from common.domain_model_parts import PITCH_CLASSES
from common.note_event import NoteEvent
from counterpoint.law_audition_counterpoint import changes_direction, recovers_leaps, varied_rhythm
from midi.subject_demo import build_demo
from midi.subject_demo_timeline import DemoTimeline
from output.subject_demo_mx_layout import PlacedSection, place_sections
from subject_generator.subject_dcp_render import pair_from_survivor

_UPPER_FOURTH: int = 5
_PREFIXES: dict[str, str] = {
    "stretto": "Direct stretto @ ", "mirror-stretto": "Mirror stretto @ ",
    "octave": "Invertible @ 8 ", "tenth": "Invertible @ 10 ", "twelfth": "Invertible @ 12 ",
}
_DEVICES: tuple[str, ...] = (*_PREFIXES.values(), "Combination: ")


@dataclass(frozen=True)
class CleanAudition:
    timeline: DemoTimeline
    sections: tuple[int, ...]


def has_varied_counterlines(row: dict) -> bool:
    """Before the shared closing hold, each CS uses more than a constant pulse."""
    return all(_interesting(row[f"{name}_durations"], row[f"{name}_pitch_levels"])
               for name in ("cs", "cs2") if row.get(f"{name}_degrees"))


def _interesting(durations: list, levels: list[int]) -> bool:
    return varied_rhythm(durations) and changes_direction(levels) and recovers_leaps(levels)


def _interval_is_clean(lower: int, upper: int, *, above_bass: bool) -> bool:
    interval = (upper - lower) % PITCH_CLASSES  # lawcheck: L028 pitch-class fold
    return interval in PIECE_CONSONANT_SEMITONE_CLASSES or (above_bass and interval == _UPPER_FOURTH)


def clean_at_every_attack(events: list[NoteEvent]) -> bool:
    """Every change of sonority, including bass releases, must be consonant."""
    times = sorted({t for e in events for t in (e.onset, e.onset + e.duration)})
    for t in times:
        pitches = sorted(e.pitch for e in events if e.onset <= t < e.onset + e.duration)
        if any(not _interval_is_clean(low, high, above_bass=i > 0)
               for (i, low), (_, high) in combinations(enumerate(pitches), 2)):
            return False
    return True


def _section_clean(section: PlacedSection) -> bool:
    return clean_at_every_attack([ev for line in section.lines.values() for ev in line])


def prepare_clean_audition(row: dict, *, frame: dict, device: str | None) -> CleanAudition | None:
    pair, brief = pair_from_survivor(row=row, frame=frame)
    return prepare_clean_pair(pair=pair, brief=brief, device=device)


def prepare_clean_pair(*, pair: GeneratedSubjectPair, brief: ResolvedBrief,
                       device: str | None) -> CleanAudition | None:
    timeline = build_demo(pair, brief)
    labels = [label.partition(". ")[2] for _, label in timeline.markers]
    home = "Upright " if pair.cs2_degrees is None else "Triple ("
    required = _DEVICES if device is None else (_PREFIXES[device],)
    keep = tuple(i for i, section in enumerate(place_sections(timeline)) if _section_clean(section))
    if not any(labels[i].startswith(home) for i in keep):
        return None
    if not any(labels[i].startswith(required) for i in keep):
        return None
    return CleanAudition(timeline, keep)
