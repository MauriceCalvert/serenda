"""Falsifiable tests: an interior cadence is classified in its LOCAL key's mode (dcml_programme.md S4).

The same arrival -- bass 6 -> 5 held on a strong beat -- is a Phrygian half close in a minor area
and a plain half close in a major one, whatever the movement's home mode. Before S4 the home
mode decided both, so a C-major movement's A-minor Phrygian close read HC and an A-minor
movement's C-major 6 -> 5 read Phrygian.
"""
from __future__ import annotations

from corpus.tools.canonical.decorate_read import DecoNote
from corpus.tools.canonical.interpret_cadences import _cadence_rows

_BASS, _TOP = 2, 1


def _n(actuator: int, midi: int, offset: float, duration: float, bar: int,
       degree: int | None) -> DecoNote:
    return DecoNote(note_id=int(offset * 100) * 10 + actuator, actuator=actuator, midi=midi,
                    offset=offset, duration=duration, duration_doubt=0, bar=bar, beat=1.0,
                    mel_interval=None, leap_or_step=None, contour=None, mel_doubt=0,
                    beat_strength=1.0, on_beat=1, degree=degree, inflection=0,
                    pitch_class=midi % 12)


def _rows() -> tuple[list[DecoNote], dict[int, int | None]]:
    """Running quarters, then bass F -> E with the E held two bars (an arrest), then a close.
    Local degrees are those of whatever area bars 1-4 sit in; the test sets that area."""
    running = [_n(_TOP, 72 + k % 3, 0.25 * k, 0.25, 1 + k // 4, None) for k in range(16)]
    bass = [_n(_BASS, 53, 1.0, 1.0, 2, None),          # F, approach (local 6 in A minor)
            _n(_BASS, 52, 2.0, 2.0, 3, None),          # E, the arrest (local 5): 8x the median
            _n(_BASS, 55, 4.0, 0.25, 5, 5), _n(_BASS, 48, 5.0, 1.0, 6, 1),   # final G -> C
            _n(_TOP, 72, 5.0, 1.0, 6, 1)]
    rows = sorted(running + bass, key=lambda n: (n.offset, n.actuator))
    local = {n.note_id: None for n in rows}
    local[bass[0].note_id], local[bass[1].note_id] = 6, 5
    return rows, local


def _interior(home: str, area_key: str) -> list[tuple[str, str]]:
    rows, local = _rows()
    out, _unknown = _cadence_rows(rows, home.split()[1], home, [(1, 4, area_key)], local,
                                  movement=1, run_date="2026-10-08")
    return [(row[3], row[6]) for row in out if not row[5]]


def check_a_minor_area_reads_its_phrygian_close() -> None:
    assert _interior("C major", "A minor") == [("Phrygian", "A minor")]


def check_a_major_area_reads_a_plain_half_close() -> None:
    assert _interior("A minor", "C major") == [("HC", "C major")]
