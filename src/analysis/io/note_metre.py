"""Recover a headerless `.note` file's metre from its own bar/beat columns.

Two `.note` dialects exist. The samples dialect carries `## timenum` / `## timeden`;
the ENGINE dialect (`subject_writer_midi.write_note`, `exordium_buildmid._write_note`)
carries no header at all -- just `offset,midi,duration,track,bar,beat,pitch`. So the
composed output the digest most needs to read is the one that states no metre.

It does not have to. The writer computed those columns as

    bar  = int(onset / bar_length) + 1
    beat = (onset % bar_length) / beat_span + 1

so the metre is present, encoded redundantly across (offset, bar, beat). Recovering it
is DECODING that formula, not guessing at it -- and every row is checked against the
result, so a recovery that does not explain the file throws instead of being believed.

Offsets are parsed as `Fraction` from the decimal strings exactly as written (the
convention `checker/note_stream_reader` documents), so the bar arithmetic carries no
float error. `beat` is the one lossy column -- the writer formats it `%.2f` -- so it is
used only to pick the denominator, via a rounded reciprocal, and never for bar bounds.
"""
from __future__ import annotations

from dataclasses import dataclass
from fractions import Fraction
from statistics import median

# A same-bar pair must span at least this much beat to price the beat span; a smaller
# gap divides two %.2f-rounded values and amplifies their error.
_MIN_BEAT_GAP = 0.5

Mark = tuple[Fraction, int, float]        # (offset, bar, beat) -- one row's position


@dataclass(frozen=True)
class Metre:
    num: int
    den: int

    @property
    def bar_len(self) -> Fraction:
        """Whole notes per bar, as the exact rational the numerals name."""
        return Fraction(self.num, self.den)


def bar_span(marks: list[Mark]) -> Fraction:
    """The tightest bar length consistent with every row's bar number.

    Each row constrains it: `(bar - 1) * L <= offset < bar * L`, so L lies in
    `(max(offset/bar), min(offset/(bar-1))]`. The upper bound is the tightest value the
    data admits, and it is exact whenever some bar carries a note at its own start --
    true of any figuration. A wrong answer here cannot survive `verify`.
    """
    later = [Fraction(o, b - 1) for o, b, _ in marks if b > 1]
    assert later, (
        "note_metre: every row sits in bar 1, so no bar length is derivable. A "
        "single-bar file cannot be read at bar rate; pass the metre explicitly.")
    lo, hi = max(Fraction(o, b) for o, b, _ in marks), min(later)
    assert hi > lo, (
        f"note_metre: the bar column is self-contradictory -- it needs a bar length "
        f"greater than {lo} and at most {hi}. The file was not written by the house "
        f"formula int(offset/bar_length)+1, so its bars cannot be trusted.")
    return hi


def beat_span(marks: list[Mark]) -> float:
    """Whole notes per beat, from same-bar pairs: (offset2 - offset1)/(beat2 - beat1)."""
    by_bar: dict[int, list[tuple[Fraction, float]]] = {}
    for offset, bar, beat in marks:
        by_bar.setdefault(bar, []).append((offset, beat))
    spans: list[float] = []
    for pairs in by_bar.values():
        pairs.sort()
        base_offset, base_beat = pairs[0]
        spans += [float(offset - base_offset) / (beat - base_beat)
                  for offset, beat in pairs[1:] if beat - base_beat >= _MIN_BEAT_GAP]
    assert spans, (
        "note_metre: no bar holds two rows far enough apart in BEAT to price the beat "
        "span, so the denominator is not derivable. Pass the metre explicitly.")
    return median(spans)


def recover(marks: list[Mark]) -> Metre:
    """The metre this file's own columns encode. Verified by `verify`, never trusted."""
    length = bar_span(marks)
    den = round(1.0 / beat_span(marks))
    num = round(length * den)
    assert num > 0 and den > 0, (
        f"note_metre: recovered a degenerate metre {num}/{den} from bar length "
        f"{length}. Pass the metre explicitly.")
    return Metre(num=num, den=den)


def verify(marks: list[Mark], metre: Metre) -> None:
    """Every row's bar must follow from its offset under this metre, or throw."""
    for offset, bar, _ in marks:
        got = int(offset // metre.bar_len) + 1
        assert got == bar, (
            f"note_metre: metre {metre.num}/{metre.den} puts offset {offset} in bar "
            f"{got}, but the file says bar {bar}. The metre is wrong for this file "
            f"(or the file mixes metres, which the .note format cannot express).")
