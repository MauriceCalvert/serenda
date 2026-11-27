# Degree convention: 1-based (tonic=1, leading tone=7)
# Duration convention: whole-note units

"""The line countersubject COMPOSER -- construct, do not solve (sg_engaging_subjects_solution.md 4.7).

One countersubject against one frozen composed subject: a rhythm drawn beat by beat in conversation with the
subject and CLOSING with it (cs_build_rhythm; the two last notes two different notes of one of *close_chords*,
law_close, operator rulings 2026-09-30), a span bound drawn from Bach's countersubject spans (span_draw,
counterpoint_solver_legal_set.md sec 20), pitches walked beat by beat from Bach's countersubject figures within that
bound and inside the envelope that keeps the pair gate and the octave inversion clean (cs_build_walk,
cs_build_envelope), the finished line replayed through the envelope with its final minor spelling and through the
KEEP-MOVING obligation that forbids the pair going limp together (cs_build_motion, #0498). A draft that will not
place, will not verify, or stands still through a half bar the subject stands still through (the close
excepted), is refused and
the composer draws again, up to *attempts* times; nothing is patched (D008). Deterministic in its rng (A005); no
CP-SAT. The sweep's gates (`evaluate_pair`) remain the authority over the pair it becomes.

The library sweep caps the line's re-strikes (R1, operator ruling 2026-09-29): *restrike_max* is REQUIRED (L031),
walked into cs_build_state.LineState -- common.constants.LIBRARY_LINE_RESTRIKE_MAX from the sweep, None from an
imported subject's fill and from the compose-time inversion counter-line, which the ruling exempts.
"""
import random
from dataclasses import dataclass
from fractions import Fraction

from common.domain import Subject
from counterpoint.cs_build_envelope import verify_line
from counterpoint.cs_build_line import CELL, degree_of, line_tones, spelled, subject_tones
from counterpoint.cs_build_motion import keeps_moving
from counterpoint.cs_build_rhythm import draw_rhythm
from counterpoint.cs_build_table import CsFigureTable
from counterpoint.law_close import closes
from counterpoint.cs_build_walk import walk
from counterpoint.span_windows import SpanWindow, draw_span_windows


@dataclass(frozen=True)
class ConstructedLine:
    """A constructed countersubject in the pair's conventions (degrees 1-based, pitch levels from 0, whole-note
    durations, alteration None when diatonic), its MIDI in the gate's seat, and its provenance: the beat figures."""

    degrees: tuple[int, ...]
    pitch_levels: tuple[int, ...]
    durations: tuple[Fraction, ...]
    alteration: tuple[int, ...] | None
    midis: tuple[int, ...]
    figures: str


def compose_countersubject(*, subject: Subject, arrival_degrees: frozenset[int], table: CsFigureTable,
                           rng: random.Random, attempts: int, restrike_max: int | None,
                           close_chords: frozenset[frozenset[int]], echo_cells: bool = False) -> ConstructedLine | None:
    """One countersubject for *subject*, landing on one of *arrival_degrees* (the final slot's chord) so that its
    last note and the subject's are two different notes of one of *close_chords* (law_close), with at most
    *restrike_max* re-strikes (None: uncapped), or None when no draft places and verifies in *attempts* draws."""
    bars: Fraction = sum(subject.durations, Fraction(0)) / Fraction(*subject.metre)
    assert bars.denominator == 1 and bars > 0, (
        f"subject {subject.gesture!r} spans {bars} bars; a countersubject is constructed over whole bars")
    tones = subject_tones(subject)
    for _ in range(attempts):
        beats = draw_rhythm(subject_durations=subject.durations, metre=subject.metre, n_bars=int(bars),
                            table=table, rng=rng, echo_cells=echo_cells,
                            avoid=(subject.durations,) if echo_cells else ())
        span_windows: tuple[SpanWindow, ...] = draw_span_windows(
            rng=rng, n_bars=int(bars), bar=Fraction(*subject.metre),
            onsets=[CELL * onset for beat in beats for onset in beat.onsets])
        placed = walk(subject=tones, beats=beats, key=subject.home_key, metre=subject.metre,
                      arrival_degrees=arrival_degrees, table=table, span_windows=span_windows,
                      restrike_max=restrike_max, rng=rng)
        if placed is None:
            continue
        positions, cells = placed
        line = line_tones(positions, cells, subject.home_key)
        if (not verify_line(subject=tones, line=line, metre=subject.metre)
                or not keeps_moving(subject=tones, line=line, metre=subject.metre)
                or degree_of(positions[-1]) not in arrival_degrees
                or not closes((tones[-1].midi % 12, line[-1].midi % 12), close_chords)):  # lawcheck: L028 pitch-class fold
            continue
        alterations: list[int] = spelled(positions, subject.home_key)
        return ConstructedLine(
            degrees=tuple(degree_of(p) for p in positions), pitch_levels=tuple(p - positions[0] for p in positions),
            durations=tuple(c * CELL for c in cells), alteration=tuple(alterations) if any(alterations) else None,
            midis=tuple(t.midi for t in line), figures="+".join(beat.figure for beat in beats))
    return None
