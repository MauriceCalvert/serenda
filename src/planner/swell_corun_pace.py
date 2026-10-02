"""The co-run's PACE (stage A3b, `output/nvoice_parts/a3b/design.md` S3.2, critique 2's N1): one bar class per turn bar,
sampled from the swell member's own mined sequence -- B both parts run, F the figure runs and the co-runner walks, C
the co-runner runs and the figure walks ("walk": the part's cell with every duration doubled, the engine's relief).

`pace_of` centre-samples the member's sequence over the turn (turn bar i of n takes the member's class at
floor((i + 1/2) * m / n)), then a C directly after a C becomes F -- Bach's figure never stops running for two bars but
at a window's end (868 b11-12) -- except as the turn's last two bars when the member's own last two are C C. Asserted:
every class the member has appears, at most `CORUN_OVERLAP_BARS` B in a row, and no C after a C but that end.

COMPRESSION (critique 2's N1 and S2.1, stated): the centre sample IS the compression of a member's four classes onto a
shorter turn -- it keeps their ORDER and drops from between the sampled points, the B cap and the C rule applied after
it. A turn too short for that to keep every class the member has (`pace_fits` False: BWV 821's B B F C over two bars
samples B C and loses its only F) is NEVER stretched or re-ordered: the swell realises nothing there, traced
(`swell_corun.panel_outcome`, why `pace_unfit`). `pace_of` asserts the same rules (L030) for a caller that skipped it.

`walk_bars` names the bars each part walks: the figure's are the turn's relief bars (the C bars), stated only where the
relief stamp's own predicate says the bar can be (an L030 naming the bar otherwise); the co-runner's are the F bars.
Deterministic: integer arithmetic, no RNG.
"""
from __future__ import annotations

from collections.abc import Callable

from common.domain_corun import CORUN_BOTH, CORUN_CORUNNER, CORUN_FIGURE, CORUN_OVERLAP_BARS


def pace_of(*, sequence: tuple[str, ...], bars: int) -> tuple[str, ...]:
    """The turn's classes over *bars* bars, from the member's *sequence* (module docstring)."""
    pace: tuple[str, ...] = _sampled(sequence=sequence, bars=bars)
    _assert_pace(pace=pace, sequence=sequence, ends_cc=sequence[-2:] == (CORUN_CORUNNER, CORUN_CORUNNER))
    return pace


def pace_fits(*, sequence: tuple[str, ...], bars: int) -> bool:
    """Whether a turn of *bars* bars holds the member's *sequence* by the compression rule (module docstring)."""
    pace = _sampled(sequence=sequence, bars=bars)
    inner: str = "".join(pace[:-1]) if sequence[-2:] == (CORUN_CORUNNER, CORUN_CORUNNER) else "".join(pace)
    return (set(pace) == set(sequence) and CORUN_BOTH * (CORUN_OVERLAP_BARS + 1) not in "".join(pace)
            and CORUN_CORUNNER * 2 not in inner)


def _sampled(*, sequence: tuple[str, ...], bars: int) -> tuple[str, ...]:
    """The centre sample, then a C directly after a C made F but at the kept C C end."""
    m: int = len(sequence)
    assert m and bars >= 1, f"pace_of: a sequence {sequence} and {bars} bars is no turn"
    out: list[str] = [sequence[((2 * i + 1) * m) // (2 * bars)] for i in range(bars)]
    ends_cc: bool = sequence[-2:] == (CORUN_CORUNNER, CORUN_CORUNNER)
    for i in range(1, bars):
        kept_end: bool = i == bars - 1 and ends_cc
        if out[i] == out[i - 1] == CORUN_CORUNNER and not kept_end:
            out[i] = CORUN_FIGURE
    return tuple(out)


def _assert_pace(*, pace: tuple[str, ...], sequence: tuple[str, ...], ends_cc: bool) -> None:
    tag: str = f"pace {''.join(pace)} of {''.join(sequence)}"
    assert set(pace) == set(sequence), (
        f"{tag}: stretching dropped a class the member has; the turn is too short for this member (L030)")
    assert CORUN_BOTH * (CORUN_OVERLAP_BARS + 1) not in "".join(pace), (
        f"{tag}: more than {CORUN_OVERLAP_BARS} B bars running")
    inner: str = "".join(pace[:-1]) if ends_cc else "".join(pace)
    assert CORUN_CORUNNER * 2 not in inner, f"{tag}: a C after a C before the turn's end"


def walk_bars(*, pace: tuple[str, ...], first_bar: int,
              statable: Callable[[int], bool]) -> tuple[frozenset[int], frozenset[int]]:
    """(the figure's relief bars, the co-runner's walk bars) of a turn opening at *first_bar*; *statable* is the
    relief stamp's own predicate (a relieved bar can still state its quality tones), asserted on every C bar."""
    figure = frozenset(first_bar + i for i, c in enumerate(pace) if c == CORUN_CORUNNER)
    blocked: list[int] = sorted(bar for bar in figure if not statable(bar))
    assert not blocked, (
        f"the co-run's C bars {blocked} cannot be relieved (the runner walking there cannot state the bar's quality "
        f"tones; relief_schedule's predicate): the pace plans a walk the figure cannot take (L030, design S2.3)")
    return figure, frozenset(first_bar + i for i, c in enumerate(pace) if c == CORUN_FIGURE)
