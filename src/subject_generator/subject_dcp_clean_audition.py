"""Audition gates on the actual score placement and counterline material."""
from dataclasses import dataclass
from fractions import Fraction
from itertools import combinations

from common.constants import PIECE_CONSONANT_SEMITONE_CLASSES
from common.domain import GeneratedSubjectPair, ResolvedBrief
from common.domain_model_parts import PITCH_CLASSES
from common.note_event import NoteEvent
from counterpoint.law_audition_counterpoint import changes_direction, recovers_leaps, varied_rhythm
from counterpoint.subject_bar_density import no_single_note_bars, no_single_note_inner_bars
from midi.subject_demo import build_demo
from midi.subject_demo_devices import DEVICE_PREFIX
from midi.subject_demo_timeline import DemoTimeline
from output.subject_demo_mx_layout import PlacedSection, place_sections
from subject_generator.subject_dcp_melodic_audition import answer_melody_legal, section_melody_legal
from subject_generator.subject_dcp_render import pair_from_survivor
from theory.harmony_scale import MAJOR_SCALE_ST, MINOR_SCALE_ST, parse_key

MINOR_RAISED_ST: tuple[int, ...] = (9, 11)    # the melodic minor's raised sixth and seventh above the tonic
from theory.metre import bar_length, strong_beat_onsets_in_range

_UPPER_FOURTH: int = 5
_PREFIXES: dict[str, str] = {
    "stretto": "Direct stretto @ ", "mirror-stretto": "Mirror stretto @ ",
    "octave": "Invertible @ 8 ", "tenth": "Invertible @ 10 ", "twelfth": "Invertible @ 12 ",
}
_DEVICES: tuple[str, ...] = (*_PREFIXES.values(), "Combination: ", DEVICE_PREFIX)
_STRETTO: tuple[str, str] = (_PREFIXES["stretto"], _PREFIXES["mirror-stretto"])


@dataclass(frozen=True)
class CleanAudition:
    timeline: DemoTimeline
    sections: tuple[int, ...]

    @property
    def devices(self) -> frozenset[str]:
        """The distinct devices this pair certifies: its clean device sections, one per device."""
        labels = [label.partition(". ")[2] for _, label in self.timeline.markers]
        return device_classes(labels, self.sections)


def has_varied_counterlines(row: dict) -> bool:
    """Before the shared closing hold, each CS uses more than a constant pulse."""
    return all(_interesting(row[f"{name}_durations"], row[f"{name}_pitch_levels"])
               for name in ("cs", "cs2") if row.get(f"{name}_degrees"))


def _interesting(durations: list, levels: list[int]) -> bool:
    return varied_rhythm(durations) and changes_direction(levels) and recovers_leaps(levels)


def _interval_is_clean(lower: int, upper: int, *, above_bass: bool) -> bool:
    interval = (upper - lower) % PITCH_CLASSES  # lawcheck: L028 pitch-class fold
    return interval in PIECE_CONSONANT_SEMITONE_CLASSES or (above_bass and interval == _UPPER_FOURTH)


def resolves_dissonance(events: list[NoteEvent], *, metre: tuple[int, int]) -> bool:
    """A dissonance may sound only on a weak position, and only when the next strong beat resolves it.

    So every strong beat's sonority is consonant, and so is the closing sonority (the last attack), which resolves
    whatever weak dissonance precedes it; a note passing or neighbouring between strong beats is free."""
    start = min(e.onset for e in events)
    strong = set(strong_beat_onsets_in_range(start, max(e.onset + e.duration for e in events), metre))
    for t in sorted(strong | {max(e.onset for e in events)}):
        pitches = sorted(e.pitch for e in events if e.onset <= t < e.onset + e.duration)
        if any(not _interval_is_clean(low, high, above_bass=i > 0)
               for (i, low), (_, high) in combinations(enumerate(pitches), 2)):
            return False
    return True


def is_diatonic(events: list[NoteEvent], *, key: str) -> bool:
    """Every sounding pitch belongs to the key's scale: the major scale, or in minor the natural scale with its
    melodic raises (the raised sixth and seventh, 2026-11-28: a minor line is plaintive because it leads to the
    tonic by the raised seventh, so the raise is the key's own, not an accidental)."""
    root, mode = parse_key(key)
    scale = MAJOR_SCALE_ST if mode == "major" else (*MINOR_SCALE_ST, *MINOR_RAISED_ST)
    allowed = {(root + step) % PITCH_CLASSES for step in scale}  # lawcheck: L028 pitch-class fold
    return all(event.pitch % PITCH_CLASSES in allowed for event in events)


def _section_clean(section: PlacedSection, *, label: str, bar: Fraction, key: str, metre: tuple[int, int]) -> bool:
    events = [ev for line in section.lines.values() for ev in line]
    dense = no_single_note_inner_bars if label.startswith(_STRETTO) else no_single_note_bars
    return (all(dense(((ev.onset, ev.onset + ev.duration) for ev in line), bar=bar)
                for line in section.lines.values())
            and section_melody_legal(section.lines, key=key) and is_diatonic(events, key=key)
            and resolves_dissonance(events, metre=metre))


def _device_class(label: str) -> str:
    head = label.partition(" (")[0]
    return head.partition(" @ ")[0] if head.startswith(_STRETTO) else head


def device_classes(labels: list[str], keep: tuple[int, ...]) -> frozenset[str]:
    """The distinct devices among the clean sections: each invertible distance, each combination and each
    transform device is its own, and every delay of a stretto is one device."""
    return frozenset(_device_class(labels[i]) for i in keep if labels[i].startswith(_DEVICES))


def prepare_clean_audition(row: dict, *, frame: dict, device: str | None) -> CleanAudition | None:
    pair, brief = pair_from_survivor(row=row, frame=frame)
    return prepare_clean_pair(pair=pair, brief=brief, device=device)


def prepare_clean_pair(*, pair: GeneratedSubjectPair, brief: ResolvedBrief,
                       device: str | None) -> CleanAudition | None:
    if not answer_melody_legal(pair):
        return None
    timeline = build_demo(pair, brief)
    labels = [label.partition(". ")[2] for _, label in timeline.markers]
    home = "Upright " if pair.cs2_degrees is None else "Triple ("
    required = _DEVICES if device is None else (_PREFIXES[device],)
    bar = bar_length(metre=timeline.metre)
    keep = tuple(i for i, section in enumerate(place_sections(timeline))
                 if _section_clean(section, label=labels[i], bar=bar, key=timeline.home_key, metre=timeline.metre))
    if not any(labels[i].startswith(home) for i in keep):
        return None
    if not any(labels[i].startswith(required) for i in keep):
        return None
    return CleanAudition(timeline, keep)
