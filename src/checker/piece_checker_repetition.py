"""Literal-repeat HARD check for the piece checker (operator ruling 2026-07-11).

The same set of notes (>= 2 distinct pitches -- a single held pitch / pedal is exempt)
played IDENTICALLY 3+ times in a row is a hard fault, not merely a repetition-gate
warning. This reuses the loop scanner (checker.repetition in ``hard`` mode) and maps its
per-voice loops onto error-kind PieceFaults. A broken-chord prelude over CHANGING harmony
is spared automatically: its pitches change bar to bar, so it is never a LITERAL loop --
only a literally identical repeat bites (repetition.py study, 250 real Bach pieces).

An UNACCOMPANIED BOWED line alone (`piece_checker_repeat_runs.bowed_solo`) is judged with
P1 (`checker.repetition_pedal`, D019): its bariolage over an open-string pedal -- BWV 1006/1
bars 16-28, 1007/1 bars 31-33 -- is a figure, not a loop. Every other texture is judged
without it.
"""

from collections.abc import Mapping
from fractions import Fraction

from checker.piece_checker_faults import PieceFault
from checker.piece_checker_repeat_runs import bowed_solo
from checker.repetition import find_loops
from checker.repetition_invariant import (
    _MELODY_ONLY,
    BarShape,
    contour_of,
    repetition_faults,
)
from common.domain import Note
from common.domain_ground import PlannedGround
from theory.metre import bar_length


def _check_literal_repeats(
    *,
    by_voice: dict[int, list[Note]],
    metre: tuple[int, int],
    open_strings: dict[int, frozenset[int]] | None,
    ground: PlannedGround | None = None,
) -> list[PieceFault]:
    """One `literal_repeat` error per voice run that repeats an identical (pitch,
    duration) cell >= 3 times (hard mode); empty when the surface never literally
    triples. `open_strings` is `check_piece`'s: P1 reads the bowed solo's alone, and
    None (every keyboard caller) exempts nothing."""
    bl: Fraction = bar_length(metre=metre)
    solo: int | None = bowed_solo(by_voice=by_voice, open_strings=open_strings)
    exempting: dict[int, frozenset[int]] | None = (
        None if solo is None or open_strings is None else {solo: open_strings[solo]})
    groups = (by_voice,) if ground is None else _outside_ground(by_voice=by_voice, ground=ground)
    return [
        PieceFault(
            kind="literal_repeat",
            onset=(warning.start_bar - 1) * bl,
            voices=(warning.voice,),
            detail=warning.detail,
        )
        for group in groups
        for warning in find_loops(by_voice=group, metre=metre, hard=True,
                                  open_strings=exempting)
    ]


def _outside_ground(*, by_voice: dict[int, list[Note]], ground: PlannedGround) -> tuple[dict[int, list[Note]], ...]:
    line = by_voice[ground.voice]
    other_voices = {voice: notes for voice, notes in by_voice.items() if voice != ground.voice}
    before = [note for note in line if note.onset + note.duration <= ground.start]
    after = [note for note in line if note.onset >= ground.end]
    return other_voices, {ground.voice: before}, {ground.voice: after}


def _check_repetition_invariant(
    by_voice: dict[int, list[Note]],
    metre: tuple[int, int],
    runner_by_bar: Mapping[int, int] | None = None,
) -> list[PieceFault]:
    """One `bar_shape_repeat` WARNING per run of the LEAD voice whose interval CONTOUR
    stays identical (under transposition) for more than two bars (operator ruling
    2026-08-14: a shape may repeat once transposed, but the third bar must change). Non-
    gating: it names melodic monotony, it never stops a compose or changes a note.

    Scoped by the Bach-prelude calibration (2026-08-14):
      - LEAD voice only. Accompaniment / inner voices legitimately repeat a fixed arpeggio
        shape (BWV 846's lower voices run 32 bars) -- idiomatic, not a fault. WHICH voice
        leads is the PLAN's where it states one (prelude_voices.md S1.0 C18, RQ5): with
        `runner_by_bar` (bar -> the planned runner, from each span's texture) the lead of a
        bar is its runner, a run never crosses a runner change or an unaudited bar, and
        bars outside every planned span (the close) are not audited. Without it (a genre
        whose plan states no texture -- the imitative chain, the canons, every fixture) the
        lead is the voice of highest mean pitch over the whole piece, as it always was.
      - CONTOUR (melody) axis only. The RHYTHM axis is corpus-refuted for this idiom: a
        uniform rhythm under a moving contour is the DEFINING figuration-prelude technique
        (BWV 846's lead holds one rhythm for 32 bars; 62% of prelude leads break a rhythm
        bound). It is excluded here and left for analysis / a deliberate supra-Bach choice.

    Distinct from `literal_repeat` (whole-texture, byte-identical, hard): this bounds the
    lead's melodic shape under transposition -- the running-figure contour monotony a
    literal check is spared from (a transposed cell is not a literal loop)."""
    if not by_voice:
        return []
    bl: Fraction = bar_length(metre=metre)
    faults: list[PieceFault] = []
    for voice, by_bar in (_lead_segments(by_voice=by_voice, bl=bl) if runner_by_bar is None
                          else _runner_segments(by_voice=by_voice, bl=bl, runner_by_bar=runner_by_bar)):
        faults += _segment_faults(voice=voice, by_bar=by_bar, bl=bl)
    return faults


def _bars_of(notes: list[Note], bl: Fraction) -> dict[int, list[Note]]:
    by_bar: dict[int, list[Note]] = {}
    for n in notes:                             # already onset-sorted by _split_by_voice
        by_bar.setdefault(int(n.onset / bl) + 1, []).append(n)
    return by_bar


def _lead_segments(*, by_voice: dict[int, list[Note]], bl: Fraction) -> list[tuple[int, dict[int, list[Note]]]]:
    """HEAD's one segment: the voice of highest mean pitch, every bar it sounds in."""
    lead: int = max(by_voice, key=lambda v: sum(n.pitch for n in by_voice[v]) / len(by_voice[v]))
    return [(lead, _bars_of(by_voice[lead], bl))]


def _runner_segments(*, by_voice: dict[int, list[Note]], bl: Fraction,
                     runner_by_bar: Mapping[int, int]) -> list[tuple[int, dict[int, list[Note]]]]:
    """One segment per maximal run of consecutive planned bars with one runner (RQ5)."""
    last_bar: int = max(int(n.onset / bl) + 1 for notes in by_voice.values() for n in notes)
    bars_by_voice: dict[int, dict[int, list[Note]]] = {v: _bars_of(notes, bl) for v, notes in by_voice.items()}
    segments: list[tuple[int, dict[int, list[Note]]]] = []
    for bar in sorted(runner_by_bar):
        runner: int = runner_by_bar[bar]
        assert 1 <= bar <= last_bar and bar in bars_by_voice.get(runner, {}), (
            f"runner_by_bar names v{runner} as bar {bar}'s runner, but the piece has bars 1..{last_bar} and that "
            f"voice sounds nothing in it -- the plan's texture and the rendered notes disagree")
        if not segments or segments[-1][0] != runner or max(segments[-1][1]) != bar - 1:
            segments.append((runner, {}))
        segments[-1][1][bar] = bars_by_voice[runner][bar]
    return segments


def _segment_faults(*, voice: int, by_bar: dict[int, list[Note]], bl: Fraction) -> list[PieceFault]:
    shapes: dict[int, list[BarShape]] = {voice: [
        BarShape(
            bar=bar,
            contour=contour_of(tuple(n.pitch for n in bar_notes)),
            rhythm=tuple(n.duration for n in bar_notes),
        )
        for bar, bar_notes in sorted(by_bar.items())
    ]}
    return [
        PieceFault(
            kind="bar_shape_repeat",
            onset=(rf.start_bar - 1) * bl,
            voices=(rf.voice,),
            detail=(
                f"lead voice {rf.voice} contour unchanged for {rf.run} bars from bar "
                f"{rf.start_bar} -- a shape may repeat once transposed, but the third bar "
                f"must change (rhythm may stay uniform -- idiomatic)"
            ),
        )
        for rf in repetition_faults(shapes, axes=_MELODY_ONLY)
    ]
