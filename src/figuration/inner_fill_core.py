"""The ONE inner-fill skeleton (A007, finding #0156).

Two fills hand-rolled the identical loop: the arpeggio's 846 held inner voice
(figuration_inner_fill) and the fortspinnung Vordersatz fill
(fortspinnung/fill.py). Both walk a stream of harmonic units, try a fill voice's
candidate chord tones best-first, seat each in the tenor, veto it with the
CHECKER'S OWN D013 authority (``find_pair_parallels``, across rests) against the
fixed lines and the sibling fills, never double a sibling's pitch in unison, and
OMIT the unit -- rest, the textbook incomplete chord -- when nothing clears.

Only three things genuinely differed, so they are injected strategies rather than
forked code: which degrees to try (``degrees_for``), how to seat a pitch class
(``seat`` -- a windowed prev-tracking seat for the arpeggio, a fixed anchor for
the Vordersatz), and which streams to veto against (``veto_against``). The voice
INDICES are caller-supplied, so this core is orthogonal to the voice layout.

``find_pair_parallels``'s va/vb are fault LABELS only -- detection is pitch and
onset -- so calling its two-argument form here is exactly what both callers had.
Deterministic (A005): no RNG, first clean candidate wins.
"""

from collections.abc import Callable, Sequence
from dataclasses import dataclass
from fractions import Fraction

from checker.piece_checker import find_pair_parallels
from common.domain import Note


@dataclass(frozen=True)
class FillUnit:
    """One harmonic unit a fill voice may sound through: when it starts, how long
    it lasts, and the scale-degree its chord is rooted on. Units a fill must skip
    (an empty bar, a tenor window too narrow to hold a voice) are pre-filtered by
    the caller, so the core never decides what counts as skippable."""
    onset:   Fraction
    span:    Fraction
    degree:  int


@dataclass(frozen=True)
class FillPlacement:
    """One realised fill note: the caller maps it to its own note type."""
    onset:   Fraction
    span:    Fraction
    midi:    int
    degree:  int
    voice:   int


def _choose_fill_tone(
    *, unit: FillUnit, index: int, voice: int, prev_midi: int | None,
    degrees_for: Callable[..., Sequence[int]],
    seat: Callable[..., int | None],
    others: Sequence[Sequence[Note]], mine: Sequence[Note], placed: set[int],
) -> tuple[int, int] | None:
    """This voice's (midi, degree) for one unit, or None when it rests: each
    candidate degree seated in the tenor, skipped when it has no octave in the
    window or would double a sibling in unison, and vetoed against every stream
    in *others*. The first candidate that clears wins."""
    for degree in degrees_for(unit=unit, index=index, voice=voice):
        midi: int | None = seat(unit=unit, index=index, degree=degree, prev_midi=prev_midi)
        if midi is None or midi in placed:
            continue
        candidate: Note = Note(pitch=midi, onset=unit.onset, duration=unit.span,
                               voice=voice, degree=degree)
        seq: list[Note] = list(mine) + [candidate]
        if any(find_pair_parallels(list(other), seq) for other in others):
            continue
        return (midi, degree)
    return None


def realise_inner_fill(
    *, units: Sequence[FillUnit], fill_voices: Sequence[int],
    degrees_for: Callable[..., Sequence[int]],
    seat: Callable[..., int | None],
    veto_against: Callable[..., Sequence[Sequence[Note]]],
) -> list[FillPlacement]:
    """Realise every fill voice across every unit, in (unit, voice) order. Each
    voice tracks its own previous pitch (the voice-leading anchor) and its own
    emitted line (what the D013 veto compares against); ``placed`` is the
    per-unit unison guard between siblings."""
    emitted: dict[int, list[Note]] = {v: [] for v in fill_voices}
    prev: dict[int, int | None] = {v: None for v in fill_voices}
    out: list[FillPlacement] = []
    for index, unit in enumerate(units):
        placed: set[int] = set()
        for voice in fill_voices:
            chosen: tuple[int, int] | None = _choose_fill_tone(
                unit=unit, index=index, voice=voice, prev_midi=prev[voice],
                degrees_for=degrees_for, seat=seat,
                others=veto_against(voice=voice, emitted=emitted),
                mine=emitted[voice], placed=placed,
            )
            if chosen is None:
                continue
            out.append(FillPlacement(onset=unit.onset, span=unit.span,
                                     midi=chosen[0], degree=chosen[1], voice=voice))
            emitted[voice].append(Note(pitch=chosen[0], onset=unit.onset,
                                       duration=unit.span, voice=voice, degree=chosen[1]))
            prev[voice] = chosen[0]
            placed.add(chosen[0])
    return out
