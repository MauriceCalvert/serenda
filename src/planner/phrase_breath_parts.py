"""One PHRASE BREATH as its asserts read it (stage BR, the BR design's S7.2): `breath_parts` reads the finished
line-plan door after fill 2 for `planner.phrase_breath_assert.assert_breathed` and
`planner.phrase_breath_assert_seat`.

`BreathParts` names the breath's two parts off the span holding its landing (its planned texture: the runner, the
principal and which is above), whether the principal is a HELD family (its landing window's role H, the held support
or the suspension), and each part's notes twice: as they SOUND -- every spun, accompanied span from the bar before P
to the breath's bar spelled jointly by the render's own speller (`planner.spun_line_span.span_spelled`, A.0 R33: what
the checker and a listener read, an applied dominant's leading tone raised) -- and as the door holds them, in natural
pitches (the planned seats are natural). `sounding` and `previous` read either line.
"""
from __future__ import annotations

from collections.abc import Mapping, Sequence
from dataclasses import dataclass
from fractions import Fraction
from typing import TypeVar

from common.constants_figuration import SPUN_FIGURE_FAMILIES
from common.constants_piece import PIECE_OCTAVE_SEMITONES
from common.constants_texture import SEAT_ROLE_HELD
from common.domain import FigurationSpec, HarmonicGrid
from common.domain_breath import PhraseBreath
from common.domain_line_plan import LinePlanDoor, RawNote
from planner.spun_line_span import span_spelled
from register.span_frame import texture_of
from theory.metre import bar_length

# A note as it SOUNDS: (onset, duration, MIDI).
Heard = tuple[Fraction, Fraction, int]
_Note = TypeVar("_Note", Heard, RawNote)


@dataclass(frozen=True)
class BreathParts:
    """One phrase breath's two parts (module docstring); *spec* is the span holding its landing."""
    breath: PhraseBreath
    spec: FigurationSpec
    runner: int
    principal: int
    runner_above: bool
    held: bool
    heard: Mapping[int, tuple[Heard, ...]]
    natural: Mapping[int, tuple[RawNote, ...]]

    @property
    def upper(self) -> int:
        return self.runner if self.runner_above else self.principal

    @property
    def lower(self) -> int:
        return self.principal if self.runner_above else self.runner

    @property
    def into(self) -> Fraction:
        """Where the approach goes: the thinning comma's arrival, else the landing."""
        return self.breath.landing if self.breath.arrival is None else self.breath.arrival


def breath_parts(*, door: LinePlanDoor, breath: PhraseBreath, figurations: list[FigurationSpec], grid: HarmonicGrid,
                 metre: tuple[int, int]) -> BreathParts:
    """*breath*'s two parts on the finished *door* (module docstring)."""
    first = int(breath.approach // bar_length(metre=metre))
    spans = [fg for fg in figurations if fg.figure_family in SPUN_FIGURE_FAMILIES
             and not texture_of(spec=fg).runner_alone and fg.start_bar <= breath.bar and fg.start_bar + fg.bars > first]
    home = [fg for fg in spans if fg.start_bar <= breath.bar < fg.start_bar + fg.bars]
    assert len(home) == 1, (
        f"bar {breath.bar}: {len(home)} accompanied spun spans hold the breath: a phrase end breathes only inside one "
        f"(BR S3.3) -- the placement is wrong")
    texture = texture_of(spec=home[0])
    sounded = {part: {key: w.notes for key, w in windows.items()} for part, windows in door.items()}
    heard: dict[int, list[Heard]] = {}
    for fg in spans:
        for n in span_spelled(spec=fg, sounded=sounded, grid=grid):
            heard.setdefault(n.voice, []).append((n.onset, n.duration, n.pitch))
    land = [w for (bar, _w), w in door.get(texture.principal, {}).items()
            if bar == breath.bar and w.win_start <= breath.landing < w.win_end]
    return BreathParts(breath=breath, spec=home[0], runner=texture.runner, principal=texture.principal,
                       runner_above=texture.runner_above, held=bool(land) and land[0].role == SEAT_ROLE_HELD,
                       heard={part: tuple(sorted(line)) for part, line in heard.items()},
                       natural={part: tuple(sorted(n for w in windows.values() for n in w.notes))
                                for part, windows in door.items()})


def pc(midi: int) -> int:
    """*midi*'s pitch class."""
    return midi % PIECE_OCTAVE_SEMITONES  # lawcheck: L028 midi -> pitch class


def sounding(line: Sequence[_Note], at: Fraction) -> _Note | None:
    """The note of onset-ordered *line* sounding at *at*, None where it is silent."""
    return next((n for n in reversed(line) if n[0] <= at < n[0] + n[1]), None)


def previous(line: Sequence[_Note], onset: Fraction) -> _Note | None:
    """The note of onset-ordered *line* attacked last before *onset*."""
    return next((n for n in reversed(line) if n[0] < onset), None)
