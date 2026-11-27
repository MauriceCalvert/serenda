"""Audition gates on the actual score placement and counterline material."""
from dataclasses import dataclass
from fractions import Fraction
from itertools import combinations

from common.constants import PIECE_CONSONANT_SEMITONE_CLASSES
from common.domain import GeneratedSubjectPair, ResolvedBrief
from common.domain_model_parts import PITCH_CLASSES
from common.note_event import NoteEvent
from counterpoint.law_audition_counterpoint import changes_direction, recovers_leaps, varied_rhythm
from counterpoint.subject_bar_density import no_single_note_bars
from midi.subject_demo import build_demo
from midi.subject_demo_timeline import DemoTimeline
from output.subject_demo_mx_layout import PlacedSection, place_sections
from subject_generator.subject_dcp_melodic_audition import answer_melody_legal, section_melody_legal
from subject_generator.subject_dcp_render import pair_from_survivor
from theory.harmony_scale import MAJOR_SCALE_ST, MINOR_SCALE_ST, parse_key
from theory.metre import bar_length, strong_beat_onsets_in_range

_UPPER_FOURTH: int = 5
_PREFIXES: dict[str, str] = {
    "stretto": "Direct stretto @ ", "mirror-stretto": "Mirror stretto @ ",
    "octave": "Invertible @ 8 ", "tenth": "Invertible @ 10 ", "twelfth": "Invertible @ 12 ",
}
_DEVICES: tuple[str, ...] = (*_PREFIXES.values(), "Combination: ")
_STRETTO: tuple[str, str] = (_PREFIXES["stretto"], _PREFIXES["mirror-stretto"])
_MIN_TAIL_ATTACK_TIMES: int = 2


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


def resolves_dissonance(events: list[NoteEvent], *, metre: tuple[int, int]) -> bool:
    """A dissonance may sound only on a weak position, and only when the next strong beat resolves it.

    So every strong beat's sonority is consonant, and so is every change of sonority after the last strong beat,
    where nothing follows to resolve it; a note passing or neighbouring between strong beats is free."""
    start = min(e.onset for e in events)
    strong = set(strong_beat_onsets_in_range(start, max(e.onset + e.duration for e in events), metre))
    last = max(strong, default=start)
    changes = {t for e in events for t in (e.onset, e.onset + e.duration)}
    for t in sorted(strong | changes):
        if t not in strong and t <= last:
            continue
        pitches = sorted(e.pitch for e in events if e.onset <= t < e.onset + e.duration)
        if any(not _interval_is_clean(low, high, above_bass=i > 0)
               for (i, low), (_, high) in combinations(enumerate(pitches), 2)):
            return False
    return True


def is_diatonic(events: list[NoteEvent], *, key: str) -> bool:
    """No accidental: every sounding pitch belongs to the key's natural scale (the white keys in C and A minor).

    The realiser raises the leading tone in minor wherever a line rises 7 to 1; a section that did so is not
    diatonic, however diatonic the subject and countersubject are."""
    root, mode = parse_key(key)
    scale = MAJOR_SCALE_ST if mode == "major" else MINOR_SCALE_ST
    allowed = {(root + step) % PITCH_CLASSES for step in scale}  # lawcheck: L028 pitch-class fold
    return all(event.pitch % PITCH_CLASSES in allowed for event in events)


def has_shaped_ending(events: list[NoteEvent], *, last_bar: Fraction, bar: Fraction) -> bool:
    """Close together, with real movement in any partial final bar."""
    releases = {ev.channel: ev.onset + ev.duration for ev in
                sorted(events, key=lambda note: note.onset + note.duration)}
    final_releases = set(releases.values())
    if len(final_releases) != 1:
        return False
    if last_bar + bar in final_releases:
        return True
    return len({ev.onset for ev in events if ev.onset >= last_bar}) >= _MIN_TAIL_ATTACK_TIMES


def _section_clean(section: PlacedSection, *, label: str, bar: Fraction, key: str, metre: tuple[int, int]) -> bool:
    events = [ev for line in section.lines.values() for ev in line]
    last_bar = (section.first_bar + section.bars - 2) * bar
    return (all(no_single_note_bars(((ev.onset, ev.onset + ev.duration) for ev in line), bar=bar)
                for line in section.lines.values())
            and section_melody_legal(section.lines, key=key) and is_diatonic(events, key=key)
            and resolves_dissonance(events, metre=metre)
            and (not label.startswith(_STRETTO) or has_shaped_ending(events, last_bar=last_bar, bar=bar)))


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
