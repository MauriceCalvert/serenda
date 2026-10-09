"""The FAST section's plan (docs/Tier3_Design/toccata.md S6s.2, S6s.3's folds, S6s.7's root causes): the short fast
section that is not a fugue, Bach's 911/1 b5-11, 913/1 b7-14 and 914/1 b6-13 -- 7-8 bars in the home key, one figure
developed among the parts, no bar restating one of the three before it (S6s.1 rules 2-3) -- played before the arioso by
the `fast_arioso` idiom, ON the arioso's carrier rules (`planner.arioso_plan`, `composition_model.sectional_arioso`).

- **Its length.** `FAST_BARS`, Bach's three short fast sections' bars, drawn on its own salt.
- **One subject, four forms.** A COUNTER cell (`planner.idea_kinds`: the fast sections' counterpoint at the 16th, S6n)
  whose figure RUNS in an outer line (`_RUNNING`, S6s.5) and whose ANSWER exchanges the outer lines
  (`CellRow.exchanges`: a leaping bass keeps its part, so it never carries the figure). Its forms: S, the subject; I,
  S inverted in place; and their answers AS and AI, the figure in the bass.
- **Two turns and a liquidation** (`fast_roles`), one form a half bar, the figure passing top and bass every half bar:
  - turn 1, `idea_plan`'s cycle (the approved COUNTER texture): S|AS, I|AI, AI|S;
  - turn 2: S|AI, AS|S, AI|I -- each bar another pairing than the three before it, even with the hands exchanged (the
    S6q ruler pairs parts across: AS|S is S|AS exchanged, four bars back);
  - the LIQUIDATION, the remaining 1-2 bars: AI|S, AS|I, the figure handed up from the bass WHOLE (911/1 b8-10 climbs
    through the parts in 16ths) -- the two pairings none of the three bars before uses.
- **Devices keep the figure** (S6s.7 cause 1): each turn's device is one of the arioso's keepers (`arioso_plan.keeps`:
  every attack of both outer lines kept) in every form, never BROADENED; the section's LAST half bar alone broadens onto
  the half close where BROADENED applies (911/1 b11's eighths), as the arioso's stretch does.
- **The draw order** (`draw_order`): the subjects in a weighted order by Bach's counts on the section's own salt;
  `composition_model.sectional_fast` takes the first whose every half bar plays in its carrier.

A pure function of the draw (A005).
"""
from __future__ import annotations

import random

from planner.arioso_plan import keeps
from planner.cell_rows import CellRow
from planner.idea_kinds import COUNTER, kind_cells
from planner.idea_plan import Idea, Role
from planner.rhythm_devices import BROADENED, DEVICES, PLAIN, apply

FAST_BARS: tuple[int, ...] = (7, 8, 8)  # 911/1 b5-11, 913/1 b7-14, 914/1 b6-13 (toccata.md S6s.1)
TURN_BARS: int = 3                      # a turn of the cycle: three bars
BASS_FORMS: frozenset[str] = frozenset({"AS", "AI"})   # the forms whose figure sounds in the bass
# A running figure: Bach's short fast sections run 16ths through the half bar in an outer part (911/1 b7 a1, 913/1 b13:
# 8 attacks); six admits one held or dotted note. S6s.5: subjects whose figure sat in the INNER line, the outer lines
# 3-4 attacks and a held bass, ran the section at 1.8-2.5 onsets a beat against Bach's 4.1-5.3.
_RUNNING: int = 6
_TURNS: int = 2
_BARS_SALT: int = 0xFA57                # the section's length stream (separate from every other plan draw)
_ORDER_SALT: int = 0xF16E               # its subject draw order
_DEVICE_SALT: int = 0xFDE7              # its turns' devices
# The two turns and the liquidation, a bar a pair of forms (module docstring): S, I, AS, AI.
_TURN_FORMS: tuple[tuple[tuple[str, str], ...], ...] = (
    (("S", "AS"), ("I", "AI"), ("AI", "S")),
    (("S", "AI"), ("AS", "S"), ("AI", "I")))
_LIQUIDATION: tuple[tuple[str, str], ...] = (("AI", "S"), ("AS", "I"))
_KIND: dict[str, str] = {"S": "cell", "I": "variant", "AS": "answer", "AI": "answer"}


def fast_bars(*, seed: int) -> int:
    """The fast section's bars (module docstring)."""
    return random.Random(seed + _BARS_SALT).choice(FAST_BARS)


def subjects(cells: tuple[CellRow, ...], *, fast: tuple[CellRow, ...]) -> tuple[CellRow, ...]:
    """The COUNTER cells whose FIGURE runs in an outer line (`_RUNNING` attacks a half bar or more) and whose answer
    exchanges the outer lines, so the running figure itself passes to the bass (module docstring)."""
    return tuple(c for c in kind_cells(cells, COUNTER, fast=fast)
                 if c.exchanges and max(len(c.top.onsets), len(c.bass.onsets)) >= _RUNNING)


def draw_order(pool: tuple[CellRow, ...], *, seed: int) -> tuple[CellRow, ...]:
    """*pool* in a weighted order by Bach's counts (each cell keyed `u ** (1 / count)`, the highest first)."""
    assert pool and all(c.count >= 1 for c in pool), f"the fast section draws from {len(pool)} counted cells"
    rng = random.Random(seed + _ORDER_SALT)
    keys: list[float] = [rng.random() ** (1.0 / c.count) for c in pool]  # lawcheck: L028 a count is a draw weight
    return tuple(c for _k, c in sorted(zip(keys, pool), key=lambda kc: -kc[0]))


def forms(subject: CellRow) -> dict[str, CellRow]:
    """The subject's four forms (module docstring)."""
    assert subject.exchanges, "a fast subject's answer must exchange its outer lines (module docstring)"
    inverted: CellRow = subject.mirrored()
    return {"S": subject, "I": inverted, "AS": subject.answered(inverted=False),
            "AI": inverted.answered(inverted=False)}


def devices(subject: CellRow, *, seed: int) -> tuple[str, str]:
    """The two turns' devices: keepers in every form (module docstring), the second another where one exists."""
    every: tuple[CellRow, ...] = tuple(forms(subject).values())
    pool: list[str] = [d for d in DEVICES if d != BROADENED and all(keeps(d, f) for f in every)] or [PLAIN]
    rng = random.Random(seed + _DEVICE_SALT)
    first: str = rng.choice(pool)
    return first, rng.choice([d for d in pool if d != first] or [first])


def fast_roles(subject: CellRow, *, bars: int, turn_devices: tuple[str, str]) -> tuple[Role, ...]:
    """One role a half bar over the section (module docstring); every role's alternates are the four forms plain, the
    top forms first (a bass half bar that cannot play yields to the top, `sectional_arioso.plays`)."""
    liquid: int = bars - _TURNS * TURN_BARS
    assert 1 <= liquid <= len(_LIQUIDATION), (
        f"a fast section of {bars} bars: two turns of {TURN_BARS} and a liquidation of 1-{len(_LIQUIDATION)}")
    f: dict[str, CellRow] = forms(subject)
    plain: tuple[CellRow, ...] = (f["S"], f["I"], f["AS"], f["AI"])
    named: list[tuple[str, str]] = [(name, device) for turn, device in zip(_TURN_FORMS, turn_devices)
                                    for pair in turn for name in pair]
    named += [(name, PLAIN) for pair in _LIQUIDATION[:liquid] for name in pair]
    out: list[Role] = [Role(apply(device, f[name]) or f[name], _KIND[name], alternates=plain) for name, device in named]
    last_name: str = named[-1][0]
    broad: CellRow | None = apply(BROADENED, f[last_name])
    if broad is not None:
        out[-1] = Role(broad, "broadened", alternates=plain)
    return tuple(out)


def carriers(*, bars: int) -> tuple[bool, ...]:
    """Whether each half bar's figure sounds in the bass (its form AS or AI), in `fast_roles`' order."""
    liquid: int = bars - _TURNS * TURN_BARS
    names = [name for turn in _TURN_FORMS for pair in turn for name in pair]
    names += [name for pair in _LIQUIDATION[:liquid] for name in pair]
    return tuple(name in BASS_FORMS for name in names)


def fast_section_ideas(subject: CellRow, *, start: int, bars: int,
                       turn_devices: tuple[str, str]) -> tuple[Idea, ...]:
    """The section as ideas, for the plan's trace: the two turns and the liquidation, one subject throughout."""
    inverted: CellRow = subject.mirrored()
    liquid: int = bars - _TURNS * TURN_BARS
    return (Idea(start_bar=start, bars=TURN_BARS, kind=COUNTER, device=turn_devices[0], cell=subject, variant=inverted),
            Idea(start_bar=start + TURN_BARS, bars=TURN_BARS, kind=COUNTER, device=turn_devices[1], cell=subject,
                 variant=inverted),
            Idea(start_bar=start + _TURNS * TURN_BARS, bars=liquid, kind=COUNTER, device=PLAIN, cell=subject,
                 variant=inverted))
