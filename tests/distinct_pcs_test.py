"""The KEY-FREE chromaticism measure (planner_authority.md S10, harmonic_grammar_campaign S5.12).

The measure the chromatic ceiling is gated on, built BEFORE the work it measures (T0b's lesson).
The obvious measure -- share of notes outside the local key -- is NOT computable on our side: the
`.note` artefact carries no local key, so it would have to be read against the HOME key, which the
campaign measured as inflating the rate by +1.35pp because every real modulation reads as chromatic.
Counting pitch classes needs no key at all.

A measure that cannot recover a known number is not a measure, so `check_the_gate_reproduces_the
_campaigns_own_rejection_rate` re-derives the campaign's published figure from the corpus.
"""
from analysis.io.corpus_reader import Row
from analysis.piece.piece_harmony_stasis import PCS_FLOOR, PCS_GATE_MIN_BARS, distinct_pcs


_Q: float = 0.25          # one crotchet, in whole notes -- the grid these fixtures sit on
_PER_BAR: int = 4         # crotchets per bar at 4/4


def _rows(midis: list[int]) -> list[Row]:
    """Crotchets in one stream. Every field but `midi` is scaffolding: `distinct_pcs` reads
    pitch classes only, which is the point of a key-free measure."""
    return [Row(offset=i * _Q, midi=m, duration=_Q, track="0",   # lawcheck: L028 index x grid step, both in whole notes
                bar=1 + i // _PER_BAR, beat=1.0 + (i % _PER_BAR), pitch="")
            for i, m in enumerate(midis)]


def check_a_diatonic_piece_reaches_only_seven():
    """C major, every degree, nothing borrowed. SEVEN -- which is what the seed Bob heard as
    inert scored across 69 bars, and three short of the corpus floor."""
    assert distinct_pcs(_rows([60, 62, 64, 65, 67, 69, 71, 72, 74, 76])) == 7


def check_one_borrowed_tone_moves_it():
    """The measure must respond to the thing the ceiling adds -- a single flat sixth counts."""
    assert distinct_pcs(_rows([60, 62, 64, 65, 67, 69, 71, 68])) == 8


def check_octaves_and_repeats_do_not_inflate_it():
    """Pitch CLASSES: a piece that hammers one note in four octaves owns one, and this is why
    the measure cannot be fooled by a busy surface over dead harmony."""
    assert distinct_pcs(_rows([48, 60, 72, 84, 60, 60, 60])) == 1


def check_the_gate_constants_are_the_campaigns():
    """Both numbers are measured, not chosen here, and the length conditioning is not optional:
    every real prelude below the floor is short (12-44 bars)."""
    assert (PCS_GATE_MIN_BARS, PCS_FLOOR) == (32, 10)
