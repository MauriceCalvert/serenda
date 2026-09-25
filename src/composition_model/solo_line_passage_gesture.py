# Degree convention: 1-based (tonic=1, leading tone=7)

"""The GESTURES between the passages (`docs/Tier3_Design/violin_prelude.md` S11.3, S11.5): the opening, which the
return sounds again; the summit; the last bar. Each is a function of the placed frame -- the summit also of its
bar's chord -- so nothing is drawn. The opening's figure and the summit's run are the ones the slice states for
the draw's metre (`cello_prelude_passage.md` S5.4 G1). A pitch is written on the home key's natural scale or as
a member of the bar's chord; the speller raises what the slot declares (in minor, the summit run's 6th and 7th
as it climbs into the leading tone, `theory.grid_harmony_spelling.spell_line`), so no raise is decided here.

THE OPENING (Q4). The tonic triad's pitches from T+span down to T are members 0, 1, ...; a note of the figure is
its member raised by its steps of the home natural scale. Every head is the Q4 CLASS, `head_faults`'s six
conditions -- the first onset T+span with nothing above it; nothing below T, and T opening the next bar; every
beat head a tonic-triad member; the beat heads never rising; one or two bars; no beat head on T. The last needs
the next bar, so the line asserts the class once it is laid (`solo_line_passage.passage_line`).

THE SUMMIT (`DOMINANT`). The dominant pedal's pitch D on slot 1, a run of the metre's `summit_run` steps up the
home natural scale to the apex, then the bar filled at the grain by its own chord's members below the apex,
falling -- the cadential 6/4 resolved to V inside the bar. The first of them is the scale step below the apex (6 -> 5).

THE LAST BAR (`RISE`). T and each tonic-triad member above it to T+span, one pitch at a time; the line holds the
last to the bar line (`solo_line_passage_figure.timed`).
"""
from __future__ import annotations

from collections.abc import Sequence
from fractions import Fraction
from functools import lru_cache

from common.domain_frame import FramePlan
from common.domain_frame_rules import FrameRules
from common.domain_passage_rules import GESTURES
from common.domain_model_parts import PITCH_CLASSES
from composition_model.solo_line_frame_pins import scale_pitches
from composition_model.solo_line_frame_walk import realised_triad
from composition_model.solo_line_walk_anchors import natural_scale
from theory.harmony_scale import parse_key
from theory.metre import bar_length, beat_length

DOMINANT = "dominant"             # `passages.yaml` summit.resolution: the one rule `_summit` implements
RISE = "rise"                     # `passages.yaml` final: the one rule `_final` implements


def gesture(*, name: str, plan: FramePlan, rules: FrameRules, index: int, members: frozenset[int]) -> tuple[int, ...]:
    """Bar `index` (0-based, in its section) of the gesture `name`, under a chord of `members`."""
    return _GESTURES[name](plan=plan, rules=rules, index=index, members=members)


def tonic_members(*, key: str, tonic: int, span: int) -> tuple[int, ...]:
    """The tonic triad's pitches from T up to T+span, rising."""
    triad = realised_triad(key=key, root=natural_scale(parse_key(key))[0])
    return tuple(p for p in range(tonic, tonic + span + 1) if p % PITCH_CLASSES in triad)  # lawcheck: L028 pc fold


@lru_cache(maxsize=None)
def head_bars(*, key: str, tonic: int, span: int, figure: tuple[tuple[int, int], ...], grain: Fraction,
              bar: Fraction) -> tuple[tuple[int, ...], ...]:
    """The opening's notes, bar by bar: each (member, steps) of `figure` on the members T+span .. T."""
    members, scale = tonic_members(key=key, tonic=tonic, span=span)[::-1], scale_pitches(key=key)
    assert all(member < len(members) for member, _steps in figure), (
        f"a head names member {max(m for m, _s in figure)}, but T..T+{span} holds {len(members)} tonic members")
    notes = [scale[scale.index(members[member]) + steps] for member, steps in figure]
    out: list[tuple[int, ...]] = []
    laid, line, current = Fraction(0), bar, []
    for pitch in notes:
        current.append(pitch)
        laid += grain
        if laid == line:
            out.append(tuple(current))
            line, current = line + bar, []
    assert not current, f"the head's {len(notes)} notes of {grain} do not end on a bar line"
    return tuple(out)


def head_faults(*, notes: Sequence[tuple[Fraction, Fraction, int]], tonic: int, triad: frozenset[int], span: int,
                metre: tuple[int, int], lengths: tuple[int, ...], following: int) -> list[int]:
    """The Q4 conditions (1-6) an opening of (onset, duration, pitch) notes from onset 0 fails; `following` is
    the next bar's first pitch."""
    pitches, beat = [pitch for _onset, _length, pitch in notes], beat_length(metre=metre)
    heads = [next(p for o, _d, p in notes if o // beat == b) for b in sorted({o // beat for o, _d, _p in notes})]
    end = notes[-1][0] + notes[-1][1]
    bars = {sum(bar_length(metre=metre) for _bar in range(length)) for length in lengths}
    held = (notes[0][2] == tonic + span == max(pitches), min(pitches) >= tonic and following == tonic,
            all(p % PITCH_CLASSES in triad for p in heads),  # lawcheck: L028 pitch-class fold
            all(b <= a for a, b in zip(heads, heads[1:])), end in bars, tonic not in heads)
    return [condition for condition, ok in enumerate(held, start=1) if not ok]


def _head(*, plan: FramePlan, rules: FrameRules, index: int, members: frozenset[int]) -> tuple[int, ...]:
    figure = rules.surface.heads[plan.draw.metre][plan.draw.head]
    return head_bars(key=plan.home_key, tonic=plan.tonic, span=rules.span, figure=figure, grain=rules.surface.grain,
                     bar=bar_length(metre=plan.draw.metre))[index]


def _summit(*, plan: FramePlan, rules: FrameRules, index: int, members: frozenset[int]) -> tuple[int, ...]:
    scale = scale_pitches(key=plan.home_key)
    top = scale.index(plan.apex)
    run = rules.surface.summit_run[plan.draw.metre]
    written = [plan.dominant] + list(scale[top - run:top + 1])
    below = [p for p in range(plan.apex - 1, plan.dominant, -1) if p % PITCH_CLASSES in members]  # lawcheck: L028
    assert below and below[0] == scale[top - 1], (
        f"the summit's chord {sorted(members)} does not resolve the apex by step: its member below the apex is "
        f"{below[:1]}, the scale step {scale[top - 1]} -- the summit bar must be V under a tonic-triad apex")
    laid, bar = sum(rules.surface.grain for _note in written), bar_length(metre=plan.draw.metre)
    for pitch in below:
        if laid == bar:
            break
        written.append(pitch)
        laid += rules.surface.grain
    assert laid == bar and len(written) > run + 2, (
        f"the summit's run of {run} steps over D leaves no room to resolve inside the bar")
    return tuple(written)


def _final(*, plan: FramePlan, rules: FrameRules, index: int, members: frozenset[int]) -> tuple[int, ...]:
    return tonic_members(key=plan.home_key, tonic=plan.tonic, span=rules.span)


# Registry dispatch (A001) on the frame section's `gesture:`, in the order `GESTURES` names them.
_GESTURES = dict(zip(GESTURES, (_head, _summit, _final), strict=True))
