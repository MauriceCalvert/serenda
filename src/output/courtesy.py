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
from output.key_notation import cancelled_letters, key_signature_alters
from output.score_types import NotatedNote, ScoreHeader


def _by_bar(notes: tuple[NotatedNote, ...]) -> dict[int, list[int]]:
    bars: dict[int, list[int]] = {}
    for i, n in enumerate(notes):
        if not n.is_rest:
            bars.setdefault(n.bar, []).append(i)
    return bars


def _region_start_keys(header: ScoreHeader) -> dict[int, tuple[str, ...]]:
    """bar -> letters cancelled by the key change starting there (T4)."""
    out: dict[int, tuple[str, ...]] = {}
    for prev, region in zip(header.key_regions, header.key_regions[1:]):
        out[region.start_bar] = cancelled_letters(prev.key, region.key)
    return out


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
    bars: dict[int, list[int]] = _by_bar(notes)
    cancels: dict[int, tuple[str, ...]] = _region_start_keys(header)
    prev_altered: set[tuple[int, str, int]] = set()  # (voice, letter, octave)
    for bar in sorted(bars):
        sig: dict[str, int] = key_signature_alters(header.key_at_bar(bar))
        printed: list[tuple[int, int]] = []  # (stream index, position in bar)
        done: set[tuple[int, str, int]] = set()
        cancelled_seen: set[tuple[int, str]] = set()
        altered_now: set[tuple[int, str, int]] = set()
        for pos, i in enumerate(bars[bar]):
            n = notes[i]
            if glyphs[i] is not None and n.alter != sig.get(n.letter, 0):
                altered_now.add((n.voice, n.letter, n.octave))
            if glyphs[i] is not None:
                printed.append((i, pos))
                continue
            if n.tie_stop or (n.voice, n.letter, n.octave) in done:
                continue
            hit: bool = False
            for j, jpos in printed:
                if jpos >= pos or notes[j].letter != n.letter:
                    continue
                same_voice: bool = notes[j].voice == n.voice
                if same_voice and notes[j].octave != n.octave:
                    hit = True  # T1: other octave, same voice
                if not same_voice and notes[j].alter != n.alter:
                    hit = True  # T3: cross-relation against another voice
            if (n.voice, n.letter, n.octave) in prev_altered:
                hit = True      # T2: altered in the previous bar
            t4: tuple[str, ...] = cancels.get(bar, ())
            if n.letter in t4 and (n.voice, n.letter) not in cancelled_seen:
                cancelled_seen.add((n.voice, n.letter))
                hit = True      # T4: key change cancelled this letter
            if hit:
                courtesy[i] = GLYPH[n.alter]
                done.add((n.voice, n.letter, n.octave))
        prev_altered = altered_now
    return courtesy
