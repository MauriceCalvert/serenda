"""Stage 1 from the library composer: one shared, meter-free pool of composed lines.

The meterless search enumerates note counts and lengths and draws a contour for each. This pool instead lets
the LIBRARY composer (Bach's voice-faithful heads, a drawn operation chain, a close drawn from Bach's endings)
write the lines, then hands them on as unmetered subjects, so Stage 2 assigns each to every time signature it fits.

The composer lays its values under a metric grid, so it composes against a representative (metre, bars) for
its established source frames. Output metres are assigned downstream, so changing them does not change
the seeded lines produced when resuming a sweep.
"""
from collections.abc import Iterator
from fractions import Fraction

from common.domain import Subject
from counterpoint.gesture_legal import legality_faults
from counterpoint.subject_search_melody import OPENING_DEGREES, spell_melody
from counterpoint.subject_search_meterless import UnmeteredSubject
from counterpoint.subject_search_rhythm import NOTE_COUNTS, QUARTER, SUBJECT_NOTE_UNIT
from subject_generator.subject_dcp_brief import build_search_brief, sweep_head_rhythm_policy
from subject_generator.subject_dcp_mapping import MAX_SUBJECT_BARS

# How many subjects the composer is asked for per composing frame: a multiple of the sweep's per-unit subject
# count, because Stage 2 keeps only the lines that fit a given time signature.
COMPOSED_PER_FRAME: int = 144
_MIN_HEAD_NOTES: int = 5
_MINOR_KEY_SUFFIX: str = "m"
_COMPOSING_METRES: tuple[tuple[int, int], ...] = ((3, 4), (4, 4), (6, 8))


def composing_frames() -> Iterator[tuple[tuple[int, int], int]]:
    """Each (metre, bars) of at most MAX_SUBJECT_BARS bars that is a whole number of quarters long."""
    for metre in _COMPOSING_METRES:
        for bars in range(1, MAX_SUBJECT_BARS + 1):
            if (Fraction(*metre) * bars / QUARTER).denominator == 1:
                yield metre, bars


def _unmetered(subject: Subject, *, key: str, opening_degree: int) -> UnmeteredSubject | None:
    melody = spell_melody(levels=subject.pitch_levels, opening_degree=opening_degree, key=key)
    if (melody.degrees != tuple(subject.degrees)
            or any(value % SUBJECT_NOTE_UNIT for value in subject.durations)):
        return None
    return UnmeteredSubject(melody, tuple(subject.durations), key,
                            head_notes=subject.zones.kopfmotiv_end, spin_notes=subject.zones.fortspinnung_end)


def _variants(line: UnmeteredSubject, *, metre: tuple[int, int], opening: int,
              min_notes: int) -> Iterator[UnmeteredSubject]:
    head = max(_MIN_HEAD_NOTES, line.head_notes or 0)
    spin = line.spin_notes or 0
    if head > spin:
        return
    size = len(line.durations)
    for prefix, keep_close in dict.fromkeys(((head, False), (spin, False), (head, True), (spin, True))):
        indices = (*range(prefix), *range(spin, size)) if keep_close else tuple(range(prefix))
        if len(indices) < min_notes:
            continue
        levels = tuple(line.melody.levels[i] for i in indices)
        melody = spell_melody(levels=levels, opening_degree=opening, key=line.key)
        values = tuple(line.durations[i] for i in indices)
        durations = (*values[:-1], values[-1] + sum(line.durations) - sum(values))
        if not legality_faults(melody.degrees, levels, durations, key=line.key, metre=metre,
                               min_notes=_MIN_HEAD_NOTES):
            yield UnmeteredSubject(melody, durations, line.key, head, prefix)


def compose_pool(*, key: str, opening_degree: int, seed: int,
                 min_notes: int = NOTE_COUNTS.start) -> tuple[UnmeteredSubject, ...]:
    """The composed, Stage-1-legal lines for one (key, opening degree, seed) unit, in a deterministic order."""
    from counterpoint.gesture_rhythm import RhythmSource
    from counterpoint.subject_library_compose import compose_batch
    assert opening_degree in OPENING_DEGREES, f"subject opening must be tonic or dominant, got {opening_degree}"
    assert min_notes in NOTE_COUNTS, f"minimum notes must be {NOTE_COUNTS.start} through {NOTE_COUNTS[-1]}"
    mode = "minor" if key.endswith(_MINOR_KEY_SUFFIX) else "major"
    pool: list[UnmeteredSubject] = []
    for metre, bars in composing_frames():
        brief = build_search_brief(mode=mode, seed=seed, length_bars=bars, metre=metre, harmonic_rhythm="bar",
                                   opening_degree=opening_degree)
        batch = compose_batch(
            n=COMPOSED_PER_FRAME, metre=metre, n_bars=bars, home_key=brief.home_key, opening_degree=opening_degree,
            archetype=brief.archetype, seed=seed, rhythm=RhythmSource(name=brief.subject_rhythm_source, metre=metre),
            head_rhythm_policy=sweep_head_rhythm_policy(length_bars=bars), natural_minor=True)
        pool.extend(variant for subject in batch
                    if (line := _unmetered(subject, key=key, opening_degree=opening_degree)) is not None
                    for variant in _variants(line, metre=metre, opening=opening_degree, min_notes=min_notes))
    return tuple(dict.fromkeys(pool))
