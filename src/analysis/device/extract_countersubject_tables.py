"""The per-beat tables of the countersubject-figure mine (pure), and `tabulate`, which builds every
table the YAML carries.

**Every per-beat table is taken over the CROTCHET beat, and that is the whole key** (#0493, measured
2026-09-21). The beat -- not the metre -- is what these tables are distributions of, so the
selection is `CsWindow.beat == a crotchet`: 4/4, 3/4 and 2/4 in, every other beat width out, and
`meta.beats_by_beat_width` states what each width contributed so the unread beats are named rather
than hidden. Until that measurement `beat_patterns` alone was filtered, by METRE, to 4/4, while its
two siblings pooled every beat width in the corpus. Both halves of that were wrong:

  * the 16th-slot placement inside a crotchet beat is metre-INVARIANT -- 3/4 against 4/4 p = 0.20,
    3/4 + 2/4 against 4/4 p = 0.16 (stratified label permutation, 20000 shuffles) -- so the metre
    filter was discarding 61 of Bach's 244 crotchet beats for nothing;
  * beat WIDTH is not invariant, decisively: crotchet against every other width is p < 0.0001 on
    the attack counts and p = 0.0086 on the figures, and no wonder, since a 2-sixteenth quaver beat
    cannot hold more than two attacks on the grid while a 12-sixteenth beat routinely holds four.
    176 of the 420 beats were being pooled into distributions they are not commensurable with.

The metre difference INSIDE the crotchet class is real (attacks p = 0.0073, figures p = 0.0061 over
3/4 + 2/4, and not the answer's doing, p = 0.12) and is NOT keyed, because the corpus cannot pay for
it: 61 beats against 183 leaves `beat_attacks[0]` of the minority table EMPTY and four more blocks
in single digits. That is a measured negative, not an open question -- do not re-propose the split
without more corpus.

Each table reads the crotchet beats lying WHOLLY inside a window (`CsWindow.whole_beats`):
  * `beat_attacks` -- the answer's attacks STARTING in the beat against the countersubject's, each
    bucketed 0/1/2/3/4+.
  * `figures_by_attacks` -- the countersubject figure of the beat, under the bucket of its attack
    count: rest (nothing sounding) and hold (a note sustains) at 0; single at 1; two-step (1-2 st),
    two-leap, two-octave, or repeat (every move 0) at 2; repeat, run (steps one way), turn (steps,
    turning), arpeggio (every move 3-5 st) or mixed at 3 and 4+.
  * `beat_patterns` -- the crotchet beat's struck 16th slots as '1'/'0' characters ('1010'), keyed by
    its attack count k. A beat with an attack off the 16th grid (a triplet, a 32nd) is excluded and
    counted; a beat with no attack is not recorded.
"""
from __future__ import annotations

from fractions import Fraction

from analysis.device.countersubject_types import (
    OCTAVE_SEMITONES, STEP_MAX_SEMITONES, CsNote, CsTables, CsWindow,
)
from analysis.device.extract_countersubject_motion import (
    note_motion, skeleton, strong_attack_verticals,
)

TOP_BUCKET: int = 4
OFF_GRID: str = "beat_patterns: crotchet beat with a CS attack off the 16th grid"
OFF_GRID_COMPOUND: str = "beat_patterns: dotted-crotchet beat with a CS attack off the 16th grid"
# The beat every per-beat table is a distribution of, in whole notes (module docstring). A window
# whose beat is anything else contributes to the census and to no table.
_CROTCHET: Fraction = Fraction(1, 4)
# The COMPOUND beat, a dotted crotchet (6/8, 9/8, 12/8): six 16th slots, mined on its own because beat width is not
# invariant (module docstring) and read by `counterpoint.cs_build_table` for the compound metres. The corpus holds
# few such beats (45 of 420 at the 2026-11-29 mine), so the table is THIN; it is read as it stands, never pooled
# into the crotchet distribution.
_COMPOUND: Fraction = Fraction(3, 8)
_SIXTEENTH: Fraction = Fraction(1, 16)
_PAIR: int = 2
_ARPEGGIO_MAX: int = 5
_LONG: tuple[str, ...] = ("repeat", "run", "turn", "arpeggio", "mixed")
_FIGURES_OF_BUCKET: dict[int, tuple[str, ...]] = {
    0: ("rest", "hold"), 1: ("single",), 2: ("two-step", "two-leap", "two-octave", "repeat"),
    3: _LONG, 4: _LONG}


def _figure(notes: tuple[CsNote, ...], *, held: bool) -> str:
    """The beat's figure (module docstring)."""
    if not notes:
        return "hold" if held else "rest"
    if len(notes) == 1:
        return "single"
    moves: list[int] = [b.midi - a.midi for a, b in zip(notes, notes[1:])]
    if not any(moves):
        return "repeat"
    if len(notes) == _PAIR:
        size: int = abs(moves[0])
        return ("two-step" if size <= STEP_MAX_SEMITONES
                else "two-octave" if size % OCTAVE_SEMITONES == 0 else "two-leap")
    if all(0 < abs(m) <= STEP_MAX_SEMITONES for m in moves):
        return "run" if len({m > 0 for m in moves}) == 1 else "turn"
    return "arpeggio" if all(STEP_MAX_SEMITONES < abs(m) <= _ARPEGGIO_MAX for m in moves) else "mixed"


def _pattern(start: Fraction, notes: tuple[CsNote, ...], width: int) -> str | None:
    """The struck 16th slots of a beat `width` 16ths long, or None when an attack is off the grid."""
    places: list[Fraction] = [(n.onset - start) / _SIXTEENTH for n in notes]
    if any(p.denominator != 1 for p in places):
        return None
    struck: set[int] = {int(p) for p in places}
    return "".join("1" if i in struck else "0" for i in range(width))


def _beat_tables(windows: tuple[CsWindow, ...], beat: Fraction) -> tuple[
        list[list[int]], dict[int, dict[str, int]], dict[int, dict[str, int]], int, int]:
    """beat_attacks, beat_patterns, figures_by_attacks, the number of beats of width *beat*, and how many of them
    held a countersubject attack off the 16th grid (excluded from the patterns)."""
    attacks: list[list[int]] = [[0] * (TOP_BUCKET + 1) for _ in range(TOP_BUCKET + 1)]
    patterns: dict[int, dict[str, int]] = {k: {} for k in range(1, TOP_BUCKET + 1)}
    figures = {k: dict.fromkeys(names, 0) for k, names in _FIGURES_OF_BUCKET.items()}
    beats: int = 0
    off_grid: int = 0
    for w in windows:
        if w.beat != beat:
            continue
        width: int = int(w.beat / _SIXTEENTH)
        for start in w.whole_beats():
            beats += 1
            cs: tuple[CsNote, ...] = w.cs_line.between(start, start + w.beat)
            k: int = min(len(cs), TOP_BUCKET)
            attacks[min(len(w.ans_line.between(start, start + w.beat)), TOP_BUCKET)][k] += 1
            figure: str = _figure(cs, held=w.cs_line.sounding(start) is not None)
            assert figure in figures[k], f"{w.label}: a {figure!r} beat of {len(cs)} attacks"
            figures[k][figure] += 1
            pattern: str | None = _pattern(start, cs, width)
            off_grid += pattern is None
            if pattern is None or not cs:
                continue
            patterns[k][pattern] = patterns[k].get(pattern, 0) + 1
    return attacks, {k: dict(sorted(v.items())) for k, v in patterns.items()}, figures, beats, off_grid


def _width_census(windows: tuple[CsWindow, ...]) -> tuple[int, dict[int, int]]:
    """Every whole beat of every window, and the same by the beat's width in 16th slots."""
    by_width: dict[int, int] = {}
    for w in windows:
        width: int = int(w.beat / _SIXTEENTH)
        by_width[width] = by_width.get(width, 0) + len(w.whole_beats())
    return sum(by_width.values()), dict(sorted(by_width.items()))


def tabulate(windows: tuple[CsWindow, ...]) -> CsTables:
    """Every table the YAML carries, over the used windows."""
    attacks, patterns, figures, beats_crotchet, off_grid = _beat_tables(windows, _CROTCHET)
    c_attacks, c_patterns, c_figures, beats_compound, c_off_grid = _beat_tables(windows, _COMPOUND)
    beats, by_width = _width_census(windows)
    note_moves, note_turns, leap_sizes, leap_excluded = note_motion(windows)
    skeleton_moves, skeleton_turns = skeleton(windows)
    return CsTables(
        beat_attacks=tuple(tuple(row) for row in attacks), beat_patterns=patterns,
        figures_by_attacks=figures, strong_attack_verticals=strong_attack_verticals(windows),
        skeleton_moves=skeleton_moves, skeleton_turns=skeleton_turns, note_moves=note_moves,
        note_turns=note_turns, leap_sizes=leap_sizes, beats=beats,
        beats_crotchet=beats_crotchet, beats_by_beat_width=by_width,
        excluded={OFF_GRID: off_grid, **leap_excluded},
        compound_beat_attacks=tuple(tuple(row) for row in c_attacks), compound_beat_patterns=c_patterns,
        compound_figures_by_attacks=c_figures, beats_compound=beats_compound,
        excluded_compound={OFF_GRID_COMPOUND: c_off_grid})
