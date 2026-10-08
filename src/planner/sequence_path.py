"""The sequence section's PATH and LAYOUTS (docs/Tier3_Design/toccata.md S6q.2): the links' tonics as degrees of the
home key, and which layout each link plays.

- **The path.** Link 1 is HOME: the opening closes on a half close (S6i.4), and the first link's V7 resolves it
  into the tonic (Bach's 910/2 enters its sequence from a tonic close, so its own first link is ii; the critique).
  Link `i` adds the row's step `i-1`, in order, taken whole; the LAST link is the tonic whatever the row's step would
  give (Bach's own last step is the one that lands home); where the link before it would already be home, it takes
  the row's NEXT step instead, so no two links sound the same bar (D/1004's first S6q compose ended `A D D`). A MAJOR
  home has no key on its diminished seventh degree
  (Bach's major-key sequences tonicise ii, iii, IV, V and vi, 912/1 and 916/1, never vii), so a step landing there
  goes one degree further the same way; a minor home's diminished ii sounds as a minor key (910/2 b61). A row with
  fewer steps than the links need refuses, naming the row and the body.
- **The layouts.** The row's groups in order, the middle one stretched or cut so the first and last groups keep their
  own lengths (910/2: plain 6, exchanged, plain 2); where the body has no room for all three, the first layout
  throughout.
"""
from __future__ import annotations

from common.domain_sequence import SequenceRow
from planner.key_planner import degree_key, is_major

_DEGREES: int = 7
_TONIC: int = 1


def _next(degree: int, *, step: int, home: str) -> int:
    """The degree *step* from *degree*, past a major home's diminished degree (module docstring)."""
    out: int = (degree - 1 + step) % _DEGREES + 1
    while is_major(home) and degree_key(key=home, degree=out) is None:
        out = (out - 1 + (1 if step >= 0 else -1)) % _DEGREES + 1
    return out


def link_degrees(row: SequenceRow, *, links: int, home: str) -> tuple[int, ...]:
    """The links' tonics as degrees of *home* (module docstring)."""
    assert links >= 2, f"{row.work}: a sequence needs two links or more, got {links}"
    needed: int = links - 2
    assert len(row.steps) >= needed, (
        f"{row.work}: {len(row.steps)} steps cannot carry {links} links (home, {needed} steps, the tonic last)")
    out: list[int] = [_TONIC]
    steps: list[int] = list(row.steps)
    for i in range(needed):
        out.append(_next(out[-1], step=steps[i], home=home))
        if i + 1 == needed and out[-1] == _TONIC and len(steps) > needed:
            out[-1] = _next(out[-2], step=steps[needed], home=home)
    out.append(_TONIC)
    assert all(a != b for a, b in zip(out, out[1:])), f"{row.work}: two links in a row on one degree: {out}"
    return tuple(out)


def link_layouts(row: SequenceRow, *, links: int) -> tuple[str, ...]:
    """Each link's layout (module docstring)."""
    groups = row.groups
    if len(groups) < 3 or links < groups[0][1] + groups[-1][1] + 1:
        return (groups[0][0],) * links
    first, last = groups[0], groups[-1]
    middle: int = links - first[1] - last[1]
    return (first[0],) * first[1] + (groups[1][0],) * middle + (last[0],) * last[1]


def layout_groups(layouts: tuple[str, ...]) -> tuple[tuple[str, int], ...]:
    """The runs of one layout: (layout, links) in order -- one span each."""
    out: list[list] = []
    for lay in layouts:
        if out and out[-1][0] == lay:
            out[-1][1] += 1
            continue
        out.append([lay, 1])
    return tuple((lay, n) for lay, n in out)
