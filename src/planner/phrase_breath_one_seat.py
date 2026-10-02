"""The comma's ONE SEAT (stage BR.1b): an upper runner's comma walks its approach on V's planned seat into the LEADING
TONE at W's planned seat, so the two seats must AGREE -- the walk's opening anchor, the first of the rotation onto
V's third at its planned seat that is not the held root (`phrase_breath_approach.approach_walk`'s own rule; the
compass may seat it below V's root), IS W's leading tone. Where the plan seats them apart the register change has nowhere to fall but inside one harmony:
inside the approach (BR.1, `prelude_drawn_7` b10: Ab5 -> F4 one quaver before the leading tone; Bach 0 of 2796
interior arrivals) or at P (BR.1b's first cure: Eb5 -> D4, Bob's "the figure trips and falls"; Bach's six genuine
drops there are exact octaves at a chord change). So such a phrase end is NOT comma-capable: it breathes plain on W's
own chord, and the plan's register change stays at its chord change (Chaz's cure (C), `br1b/chaz/chaz.md`).

- `seats_agree`: the comma walk's opening anchor at V's planned seat within the key-spelling slack of W's leading tone (`tonic - 1`)
  at its planned seat -- the one test, read at plan time on the trajectory seats and asserted by fill 1 on the planned
  ones. (The seat's own third is not the test: prelude_drawn_8 b23 seats V on D5, whose rotation onto the third is
  D5 F#4 A4 -- the walk opens on F#4, the leading tone: one seat.)
- `comma_seat_refusal_at`: at plan time (`planner.phrase_breath_suit`), why an upper runner's V -> I may not
  breathe as a comma, or None: on a voice-led texture fill 1 plans each bar's octave AFTER the breath plan
  (LINE's b0, `planner.spun_runner_line.approved_line`), so the one seat cannot be planned; otherwise the two windows' trajectory seats disagree. A lower runner holds the dominant
  root and lands 5 -> 1, so its two seats never join inside a line (None).
"""
from __future__ import annotations

from common.constants_breath import BREATH_MEMBER_ROOT, BREATH_MEMBER_THIRD
from common.constants_figuration import DIATONIC_DEGREE_COUNT
from common.domain import FigurationSpec, Scoring
from planner.phrase_breath_seat import anchor
from planner.spun_runner_geometry import RunnerWindow, rotation, runner_frame, runner_window, seat
from register.chord_window import ChordWindow
from register.span_frame import texture_of
from theory.metre import bar_length

# How far V's natural third may sit from W's natural leading tone: two spans' keys spell one pitch at most a semitone
# apart (identity where they share a key).
_KEY_SPELLING_SLACK_SEMITONES: int = 1
_VOICE_LED: str = ("the voice-led entry plans the runner's octave after the breath plan: the comma's one seat is "
                   "unplanned")
_APART: str = "the plan seats V's third an octave or more from W's leading tone: no comma without a leap in one chord"

# A runner window at plan time: its span, its bar, the bar's chord windows and its index among them.
WindowAt = tuple[FigurationSpec, int, tuple[ChordWindow, ...], int]


def seats_agree(*, approach: RunnerWindow, landing: RunnerWindow, approach_shift: int, landing_shift: int) -> bool:
    """Whether the comma walk's opening at *approach*'s planned seat is W's leading tone at *landing*'s (module
    docstring)."""
    tonic = anchor(landing, landing_shift, BREATH_MEMBER_ROOT)
    base = seat(approach, approach_shift)
    third = next((p for p in rotation(approach, approach_shift, BREATH_MEMBER_THIRD)
                  if (p - base) % DIATONIC_DEGREE_COUNT != BREATH_MEMBER_ROOT), None)
    if tonic is None or third is None:
        return False
    leading = landing.frame.pos_midi(tonic - 1)
    return abs(approach.frame.pos_midi(third) - leading) <= _KEY_SPELLING_SLACK_SEMITONES


def comma_seat_refusal_at(approach: WindowAt, landing: WindowAt, /, *, scoring: Scoring, metre: tuple[int, int],
                          voice_led: bool) -> str | None:
    """Why the runner's V -> I at *landing* (V at *approach*) may not breathe as a comma, or None (module docstring)."""
    land = _runner_window(landing, scoring=scoring, metre=metre)
    if not land.frame.texture.runner_above:
        return None
    if voice_led:
        return _VOICE_LED
    into = _runner_window(approach, scoring=scoring, metre=metre)
    return None if seats_agree(approach=into, landing=land, approach_shift=0, landing_shift=0) else _APART


def _runner_window(at: WindowAt, *, scoring: Scoring, metre: tuple[int, int]) -> RunnerWindow:
    spec, bar, windows, w = at
    return runner_window(frame=runner_frame(spec=spec, scoring=scoring, metre=metre), part=texture_of(spec=spec).runner,
                         bar=bar, w=w, windows=windows, bar_len=bar_length(metre=metre))
