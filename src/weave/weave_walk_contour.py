"""The walking bass's CONTOUR laws, history-reading and pure (docs/Tier3_Design/fortspinnung/design_fortspinnung.md S8.13.3 and
its folds S8.13.8 M1, S8.13.9).

- **N4 / the leap law** (``spelled_ok``, HARD by his ruling of 2026-10-07): every interval is a step or a consonant
  leap within an octave as SPELLED -- never a repeated note, never augmented or diminished.
- **N1** (``step_turns``): where the line turns between two diatonic steps.
- **N2** (``aba_breaches``): no a-b-a-b; an a-b-a by step only as a neighbour left by a LEAP (a fourth or more).
- **The CIRCLE** (``circles``, critique M1, Bob's ``E D C E``): a return to a pitch within five quavers with every note
  between within a third of it.
N1, N2 and the circle are PREFERENCES since S8.13.17; their per-bar limits are counted in ``weave_walk_prefs``.
- ``shape``: a figure's interval family (step, third, leap), the rank's "a family unlike the previous half bar's".
"""
from collections.abc import Sequence

LEAP_STEPS: int = 3             # diatonic: a fourth or more is a LEAP
_CIRCLE_SPAN: int = 4           # semitones: "within a third"
_CIRCLE_REACH: int = 5          # quavers
# diatonic size (steps) -> the lawful semitone sizes of that interval, every one perfect, major or minor
_SPELLED: dict[int, frozenset[int]] = {1: frozenset({1, 2}), 2: frozenset({3, 4}), 3: frozenset({5}),
                                       4: frozenset({7}), 5: frozenset({8, 9}), 7: frozenset({12})}


def spelled_ok(d_steps: int, semis: int) -> bool:
    """N4 and the leap law: a step, or a consonant leap within an octave, as spelled (never augmented/diminished)."""
    return semis in _SPELLED.get(abs(d_steps), frozenset()) if d_steps else False


def circles(pitches: Sequence[int]) -> list[int]:
    """The indices where a CIRCLE closes (module docstring)."""
    out: list[int] = []
    for j in range(len(pitches)):
        for i in range(max(0, j - _CIRCLE_REACH + 1), j - 1):
            if pitches[i] == pitches[j] and all(abs(p - pitches[i]) <= _CIRCLE_SPAN for p in pitches[i + 1:j]):
                out.append(j)
                break
    return out


def step_turns(pos: Sequence[int]) -> list[int]:
    """The indices where the line turns between two diatonic steps (N1)."""
    ivs: list[int] = [b - a for a, b in zip(pos, pos[1:])]
    return [i + 1 for i in range(len(ivs) - 1) if abs(ivs[i]) == 1 and abs(ivs[i + 1]) == 1 and ivs[i] * ivs[i + 1] < 0]


def aba_breaches(pos: Sequence[int]) -> int:
    """N2's breaches (module docstring): each a-b-a-b, and each step neighbour a-b-a not left by a leap."""
    out: int = sum(1 for i in range(len(pos) - 3) if pos[i] == pos[i + 2] and pos[i + 1] == pos[i + 3])
    return out + sum(1 for i in range(len(pos) - 3) if pos[i] == pos[i + 2] and abs(pos[i + 1] - pos[i]) == 1
                     and abs(pos[i + 3] - pos[i + 2]) < LEAP_STEPS)


def shape(pos: Sequence[int]) -> str:
    """The figure's interval family: s(tep), t(hird), l(eap), 0 (a repeat)."""
    ivs: list[int] = [b - a for a, b in zip(pos, pos[1:])]
    return "".join("s" if abs(i) == 1 else "0" if i == 0 else "l" if abs(i) >= LEAP_STEPS else "t" for i in ivs)
