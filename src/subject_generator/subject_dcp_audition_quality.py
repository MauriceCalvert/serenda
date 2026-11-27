"""Audible traits that differentiate already certified audition takes."""
from collections import Counter
from fractions import Fraction

from common.domain import Note
from common.domain_model_parts import PITCH_CLASSES
from subject_generator.subject_dcp_brief import sweep_key
from subject_generator.subject_dcp_statement_gate import realise_statement_notes

_SHARP_INTERVAL_CLASSES: frozenset[int] = frozenset({1, 6, 11})


def biting_overlap(row: dict, frame: dict) -> Fraction:
    """Duration of exposed semitone-class and tritone intervals in the upright duet."""
    if not row.get("cs_degrees"):
        return Fraction(0)
    pitches = realise_statement_notes(
        subject_degrees=row["subject_degrees"], subject_durations=list(map(Fraction, row["subject_durations"])),
        subject_pitch_levels=row["subject_pitch_levels"], cs_degrees=row["cs_degrees"],
        cs_durations=list(map(Fraction, row["cs_durations"])), cs_pitch_levels=row["cs_pitch_levels"],
        key=sweep_key(row["home_mode"]), metre=tuple(frame["metre"]),
        subject_alteration=row.get("subject_alteration"), cs_alteration=row.get("cs_alteration"))
    upper, lower = ([n for n in pitches if n.voice == voice] for voice in (0, 1))
    return sum((_overlap(a, b) for a in upper for b in lower
                if _sharp(a, b)), Fraction(0))


def _sharp(a: Note, b: Note) -> bool:
    return (a.pitch - b.pitch) % PITCH_CLASSES in _SHARP_INTERVAL_CLASSES  # lawcheck: L028 pitch-class fold


def _overlap(a: Note, b: Note) -> Fraction:
    end = min(a.onset + a.duration, b.onset + b.duration)
    return Fraction(max(Fraction(0), end - max(a.onset, b.onset)))


def shape_cost(row: dict) -> tuple[Fraction, Fraction]:
    """Avoid an unbroken pulse or a static contour in either counterline."""
    return max((_line_shape(row[f"{voice}_durations"], row[f"{voice}_pitch_levels"])
                for voice in ("cs", "cs2") if row.get(f"{voice}_pitch_levels")),
               default=(Fraction(0), Fraction(0)))


def _line_shape(durations: list, levels: list[int]) -> tuple[Fraction, Fraction]:
    body = durations[:-1]
    pulse = Fraction(max(Counter(body).values(), default=0), max(1, len(body)))
    repeated = sum(a == b for a, b in zip(levels, levels[1:]))
    return pulse, Fraction(repeated, max(1, len(levels) - 1))
