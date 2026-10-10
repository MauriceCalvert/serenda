"""The CONTEXT of every onset, as discrete features the context miner (`analysis.pattern.pattern_mine`) searches
(docs/Tier3_Design/scarlatti_grips/studies/W4-01_placement_design.md, Part B). Every feature is something one can point
at in the score, read from the experts' layer (`tScoreChord`, `tScoreMark`) or the notes:

- metre: `metric` (down / pulse / half / finer -- half a beat unit, or finer: 32nds in 3/8, 16ths in 4/4), `value` (the onset's span to its staff's next onset, in beat units),
  `rhythm` (that span against the previous one), `bar_onsets` (this staff's onsets in the bar);
- harmony: `harm_change` (a label starts here), `since_change` / `to_change` (beats), `degree` (the root above the
  local tonic, semitones named), `chord_type`, `inverted`, `applied` (`/x`), `figured` (changes `(...)`), `line_role`
  (the line pitch's role in the chord);
- form: `cad_next` (bars to the next cadence mark) and `cad_type`, `cad_prev`, `phrase_in` / `phrase_out` (bars since a
  phrase opens, to where it closes), `key_rel` (the local key against the home key);
- the line: `motion_in` / `motion_out` (repeat, step, third, leap; up or down), `register` (quartile band per staff);
- the other staff: `other_now` (strikes a single, a chord, holds, or is silent at this tick), `other_run` (its onsets
  inside this onset's span), `other_prev` (its last onset before this tick was a chord);
- this staff: `prev` (its previous onset a chord), `prev_bar` (a chord in its previous bar), `this_bar` (a chord
  earlier in its bar), `partner` (W4-01 Part A:
  the most similar earlier aligned onset chorded / single, near / far, or none).

Pure: the tool assembles the annotations from the database.
"""
from __future__ import annotations

from bisect import bisect_left, bisect_right
from dataclasses import dataclass
from fractions import Fraction

from analysis.keyboard_grips_shape import Label, line_role
from analysis.pattern.pattern_context_hands import other_staff
from analysis.pattern.pattern_points import UPPER, Onset

WHOLE: int = 5760                                    # ticks per whole note (ppq 1440)
_DEGREES: tuple[str, ...] = ("I", "bII", "II", "bIII", "III", "IV", "#IV", "V", "bVI", "VI", "bVII", "VII")
_REGISTER: dict[int, tuple[int, ...]] = {UPPER: (67, 74, 81), 1: (43, 50, 57)}


@dataclass(frozen=True)
class Chord:
    """One expert label: tick, local key, root, bass, chord type and its text."""
    tick: int
    key_pc: int
    minor: bool
    root_pc: int
    bass_pc: int
    chord_type: str
    text: str


@dataclass(frozen=True)
class Annotations:
    """A movement's expert layer: labels in order, cadence and phrase marks `(tick, value)`, the metre changes
    `(tick, num, den)` (the header first), and the home key."""
    chords: tuple[Chord, ...]
    cadences: tuple[tuple[int, str], ...]
    phrases: tuple[tuple[int, str], ...]
    metres: tuple[tuple[int, int, int], ...]
    home: tuple[int, bool]


def _band(x: float, edges: tuple[float, ...], names: tuple[str, ...]) -> str:
    return names[bisect_right(edges, x)]


def _metre(a: Annotations, tick: int) -> tuple[int, int]:
    return next((num, den) for at, num, den in reversed(a.metres) if at <= tick)


def _metric(beat: Fraction, num: int, den: int) -> str:
    compound: bool = den == 8 and num % 3 == 0 and num > 3
    if beat == 1:
        return "down"
    if beat.denominator == 1 and (not compound or (beat - 1) % 3 == 0):  # lawcheck: L028 a compound bar's dotted beats, one unit (beats)
        return "pulse"
    return "half" if (beat * 2).denominator == 1 else "finer"


def _motion(a: int | None, b: int | None) -> str:
    if a is None or b is None:
        return "none"
    d: int = b - a
    size: str = _band(abs(d), (0.5, 2.5, 4.5), ("repeat", "step", "third", "leap"))
    return size if d == 0 else f"{size}_{'up' if d > 0 else 'down'}"


def _harmony(a: Annotations, tick: int, on: Onset, den: int) -> dict[str, str]:
    ticks: list[int] = [c.tick for c in a.chords]
    i: int = bisect_right(ticks, tick) - 1
    c: Chord = a.chords[i]
    nxt: int | None = next((t for t in ticks[i + 1:] if t > tick), None)
    beat: int = WHOLE // den
    rel: int = (c.root_pc - c.key_pc) % 12  # lawcheck: L028 pitch-class fold
    label = Label(at_tick=c.tick, root_pc=c.root_pc, bass_pc=c.bass_pc, chord_type=c.chord_type)
    return {"harm_change": str(c.tick == tick), "chord_type": c.chord_type, "degree": _DEGREES[rel],
            "since_change": _band((tick - c.tick) / beat,  # lawcheck: L028 ticks over ticks per beat, one unit
                                  (0.5, 1.5, 2.5, 5.5), ("0", "1", "2", "3-5", "6+")),
            "to_change": "end" if nxt is None else _band(
                (nxt - tick) / beat, (1.5, 2.5, 5.5), ("1", "2", "3-5", "6+")),  # lawcheck: L028 ticks over ticks per beat, one unit
            "inverted": str(c.bass_pc != c.root_pc), "applied": str("/" in c.text), "figured": str("(" in c.text),
            "line_role": line_role(pc=on.line % 12, label=label)}  # lawcheck: L028 pitch-class fold


def _form(a: Annotations, tick: int, bar_ticks: int) -> dict[str, str]:
    cad = [t for t, _v in a.cadences]
    j: int = bisect_left(cad, tick)
    opens = [t for t, v in a.phrases if "{" in v and t <= tick]
    closes = [t for t, v in a.phrases if "}" in v and t >= tick]
    bars = ("0", "1", "2-3", "4+")
    key: Chord = a.chords[bisect_right([c.tick for c in a.chords], tick) - 1]
    rel: int = (key.key_pc - a.home[0]) % 12  # lawcheck: L028 pitch-class fold
    return {"cad_next": "none" if j == len(cad) else _band((cad[j] - tick) / bar_ticks, (0.01, 1, 2, 4),
                                                            ("at", "<1", "1-2", "2-4", "4+")),
            "cad_type": "none" if j == len(cad) else a.cadences[j][1],
            "cad_prev": "none" if j == 0 else _band((tick - cad[j - 1]) / bar_ticks, (1, 2), ("<1", "1-2", "2+")),
            "phrase_in": "none" if not opens else _band((tick - opens[-1]) / bar_ticks, (1, 2, 4), bars),
            "phrase_out": "none" if not closes else _band((closes[0] - tick) / bar_ticks, (1, 2, 4), bars),
            "key_rel": "home" if rel == 0 and key.minor == a.home[1] else f"{_DEGREES[rel]}{'m' if key.minor else ''}"}


def features(*, found: tuple[Onset, ...], annotations: Annotations, partner: dict[int, tuple[bool, bool]],
             ) -> list[dict[str, str]]:
    """One feature dict per onset, aligned with *found* (module docstring); *partner*: onset index -> (its most
    similar earlier aligned onset is a chord, it lies more than two bars back)."""
    by_staff: dict[int, list[int]] = {}
    for i, o in enumerate(found):
        by_staff.setdefault(o.staff, []).append(i)
    out: list[dict[str, str]] = []
    for i, on in enumerate(found):
        num, den = _metre(annotations, on.tick)
        bar_ticks: int = WHOLE * num // den
        mine = by_staff[on.staff]
        k: int = mine.index(i)
        prev, nxt = (found[mine[k - 1]] if k else None), (found[mine[k + 1]] if k + 1 < len(mine) else None)
        span: int = (nxt.tick if nxt else max(on.releases)) - on.tick
        prev_span: int | None = on.tick - prev.tick if prev else None
        others = by_staff.get(1 - on.staff, [])
        row: dict[str, str] = {"metric": _metric(on.beat, num, den),
                               "value": _band(span * den / WHOLE, (0.75, 1.5, 2.5), ("<1", "1", "2", ">2")),
                               "rhythm": "none" if prev_span is None else ("same" if span == prev_span else
                                                                          "longer" if span > prev_span else "shorter"),
                               "bar_onsets": _band(sum(found[x].bar == on.bar for x in mine), (1.5, 3.5, 6.5),
                                                   ("1", "2-3", "4-6", "7+")),
                               "motion_in": _motion(prev.line if prev else None, on.line),
                               "motion_out": _motion(on.line, nxt.line if nxt else None),
                               "register": _band(on.line, _REGISTER[on.staff], ("low", "mid", "high", "top")),
                               "prev": str(bool(prev and prev.chord)),
                               "prev_bar": str(any(found[x].chord and found[x].bar == on.bar - 1 for x in mine)),
                               "this_bar": str(any(found[x].chord and found[x].bar == on.bar for x in mine[:k])),
                               **other_staff(found, others, on, span),
                               **_harmony(annotations, on.tick, on, den), **_form(annotations, on.tick, bar_ticks)}
        p = partner.get(i)
        row["partner"] = "none" if p is None else f"{'chord' if p[0] else 'single'}_{'far' if p[1] else 'near'}"
        out.append(row)
    return out

