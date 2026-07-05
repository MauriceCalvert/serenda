"""A5's cautionary accidentals (notation_output.md S4.3).

Emitted ONLY where a competent player could stumble -- four falsifiable
triggers, never carpet-bombed (both failure directions are REJECT fixtures):

  T1  the same letter recurs in a DIFFERENT octave after an in-bar alteration
      (per-octave state leaves it uncovered);
  T2  the first recurrence of an altered line/space in the NEXT bar;
  T3  a deliberate cross-relation: another voice printed a different alter on
      the same letter earlier in the bar (the clash must read as intended);
  T4  a key-region change: the first note per voice on each cancelled letter.

A courtesy is a PARENTHESISED glyph of the note's own alter, added only
where A5 printed nothing (a required glyph outranks a cautionary one).
"""

from output.accidental_state import GLYPH
from output.courtesy_bar import courtesy_hits_for_bar
from output.courtesy_index import by_bar, region_start_keys
from output.key_notation import key_signature_alters
from output.score_types import NotatedNote, ScoreHeader


def assign_courtesy(
    *,
    notes: tuple[NotatedNote, ...],
    glyphs: list[str | None],
    header: ScoreHeader,
    courtesy_on: bool,
) -> list[str | None]:
    """Parenthesised glyph per note (None = no courtesy), positionally."""
    courtesy: list[str | None] = [None] * len(notes)
    if not courtesy_on:
        return courtesy
    bars: dict[int, list[int]] = by_bar(notes=notes)
    cancels: dict[int, tuple[str, ...]] = region_start_keys(header=header)
    prev_altered: set[tuple[int, str, int]] = set()  # (voice, letter, octave)
    for bar in sorted(bars):
        sig: dict[str, int] = key_signature_alters(header.key_at_bar(bar))
        hits, altered_now = courtesy_hits_for_bar(
            indices=bars[bar], notes=notes, glyphs=glyphs, sig=sig,
            prev_altered=prev_altered, t4=cancels.get(bar, ()),
        )
        for i in hits:
            courtesy[i] = GLYPH[notes[i].alter]
        prev_altered = altered_now
    return courtesy
