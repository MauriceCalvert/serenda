"""The DIATONIC lockstep fault (#0509): the diatonic reading of each check point, and
the run test over it.

Split out of `subject_checker_voices` (M008 size split, which #0509 pushed to 84
statements against the cap of 80). The boundary is the one that module's own docstring
already drew: TWO faults lived there, and they do not share a unit. The perfect-interval
fault reads SEMITONE classes and stays with the interval machinery; this one reads
DIATONIC positions, which a semitone class cannot express at all -- a chain of tenths
alternates 15 and 16 semitones and reads as three different intervals while its diatonic
interval never moves. `subject_checker_voices` keeps the shared primitives (voice events,
common offsets, `sounding_index`); both fault modules read them.

Every def and the constant are byte-identical to their bodies in `subject_checker_voices`
-- the split moves names between modules and changes no behaviour.
"""
from fractions import Fraction

from common.domain import VoiceEvent
from subject_generator.subject_checker_voices import sounding_index

# LOCKSTEP: how many consecutive check points may hold ONE diatonic interval while both
# voices move before the passage is doubling rather than counterpoint. THREE (operator
# ruling 2026-09-21, #0509) -- the exact shape Bob refused, three tenths in a row: "the two
# lines move in lockstep ... it sounds like one melody that has grown thicker". Four was
# refused for missing that very piece; ranking it last instead of refusing was refused too,
# because a lockstep stretto would then still be drawn whenever a piece had nothing better.
LOCKSTEP_RUN_POINTS: int = 3


def checkpoint_positions(
    events: list[VoiceEvent],
    positions: list[int],
    common_offsets: list[Fraction],
) -> list[int]:
    """The DIATONIC position this voice sounds at each check point, attacked or sustained.

    *positions* is the line's per-note diatonic positions
    (`subject_checker_pitch.diatonic_positions`), which is the unit a semitone class cannot
    express: a chain of tenths alternates 15 and 16 semitones and reads as three different
    intervals, while its diatonic interval never moves (#0509)."""
    assert len(events) == len(positions), (
        f"events ({len(events)}) != positions ({len(positions)})"
    )
    return [
        positions[sounding_index(events=events, onset=t)] for t in common_offsets
    ]


def has_diatonic_lockstep(
    points_a: list[int],
    points_b: list[int],
) -> bool:
    """LOCKSTEP_RUN_POINTS consecutive check points holding ONE diatonic interval while
    both voices MOVE -- doubling, not counterpoint (operator ruling 2026-09-21, #0509).

    The interval is measured between two lines seated in different registers, so it carries
    a constant anchor offset; only whether it CHANGES is read, and that offset cancels. Both
    voices moving is implied rather than tested twice: if the interval is unchanged the two
    voices moved by the same signed diatonic amount, so it suffices that one of them moved --
    an oblique pair (one holding) resets the run, which is what makes a suspension or a pedal
    innocent here."""
    assert len(points_a) == len(points_b), (
        f"check-point counts differ: {len(points_a)} vs {len(points_b)}"
    )
    run: int = 1
    for k in range(1, len(points_a)):
        held: bool = points_a[k] - points_b[k] == points_a[k - 1] - points_b[k - 1]
        run = run + 1 if held and points_a[k] != points_a[k - 1] else 1
        if run >= LOCKSTEP_RUN_POINTS:
            return True
    return False
