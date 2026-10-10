"""The evaluation scorer reads each voice as its LINE (review R of G3d, `docs/Tier3_Design/scarlatti_grips/design.md`
S13.2 risk 1): a member struck with a line note -- a grip tone, or a legacy producer's unmarked chord member -- is never
a melodic step (smoothness, mean interval), never the voice's pitch in a two-voice interval (harmonic quality), and
never moves the register carrier of the tension curve; it still counts as a sounding note for density and dissonance.

MUST REJECT: the pre-R readings, shown on the same notes -- the raw voice walk read a grip tone as the next melodic
note (C5-D5-E5 with a grip under D5 scored 0.5, not 1.0), and the harmonic reading took whichever co-onset member the
list held first.
"""
from __future__ import annotations

from fractions import Fraction

from common.domain import Note
from scorer.evaluation_scorer_harmonic import _harmonic_quality
from scorer.evaluation_scorer_smoothness import _mean_interval, _smoothness, _smoothness_by_voice
from scorer.tension_measure import carriers

_E: Fraction = Fraction(1, 8)


def _n(pitch: int, k: int, voice: int = 0, grip: bool = False, dur: int = 1) -> Note:
    return Note(pitch=pitch, onset=k * _E, duration=dur * _E, voice=voice, degree=1, grip=grip)


def _raw_smoothness(notes: list[Note]) -> float:
    """The pre-R reading: each voice's notes walked raw, in onset order (a stable sort)."""
    walk = sorted(notes, key=lambda n: n.onset)
    moves = [abs(b.pitch - a.pitch) for a, b in zip(walk, walk[1:]) if a.onset + a.duration == b.onset]
    return sum(1 for m in moves if m <= 2) / len(moves)


def check_a_grip_tone_is_not_a_melodic_step() -> None:
    line = [_n(72, 0), _n(74, 1), _n(76, 2)]
    gripped = [_n(72, 0), _n(74, 1), _n(69, 1, grip=True), _n(76, 2)]
    assert _smoothness(line) == _smoothness(gripped) == 1.0
    assert _smoothness_by_voice(gripped) == (1.0,)
    assert _mean_interval(gripped) == _mean_interval(line) == 2.0
    assert _raw_smoothness(gripped) == 0.5, "the pre-R walk read the grip tone A4 as a step of the line"


def check_an_unmarked_group_reads_its_lowest_member() -> None:
    """A legacy chord (no marker) reads its LOWEST member as the line (the line rule), so its line is C5-A4-E5."""
    unmarked = [_n(72, 0), _n(74, 1), _n(69, 1), _n(76, 2)]
    assert _smoothness(unmarked) == 0.0 and _mean_interval(unmarked) == 5.0


def check_harmonic_quality_reads_the_line_note() -> None:
    """The interval between two voices is between their LINE notes: a grip tone A4 listed before its line note C5
    changes nothing against the bass C4 (the pre-R reading took the A4: a sixth, not an octave)."""
    bass = [_n(60, 0, voice=1, dur=3)]
    plain = [_n(72, 0, dur=3)] + bass
    gripped = [_n(69, 0, grip=True, dur=3), _n(72, 0, dur=3)] + bass
    assert _harmonic_quality(gripped, (3, 8)) == _harmonic_quality(plain, (3, 8))


def check_the_register_carrier_reads_the_top_line_and_density_every_note() -> None:
    """Grips under the top voice's line leave the register carrier as the line alone sets it; density counts them."""
    line = [_n(72, 0), _n(74, 1), _n(76, 2), _n(79, 3), _n(77, 4), _n(76, 5)] + [_n(48, 0, voice=1, dur=6)]
    gripped = line + [_n(64, 0, grip=True), _n(65, 1, grip=True), _n(67, 2, grip=True)]
    bar = 3 * _E
    plain_c = carriers(notes=line, bar_length=bar, total_bars=2)
    grip_c = carriers(notes=gripped, bar_length=bar, total_bars=2)
    assert grip_c.register == plain_c.register
    assert grip_c.density != plain_c.density
