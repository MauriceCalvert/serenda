# Degree convention: 1-based (tonic=1, leading tone=7)
# Duration convention: whole-note units; assembled in GRID CELLS (window.unit each)

"""The subject COMPOSER (product A) -- construct, do not solve (sg_engaging_subjects_solution.md 4.2).

One subject = a head (gesture_head) developed by spin operators (gesture_spin: a bounded sequence
of the head's own cell, then a neighbour decoration, with an F.hold breath at the seam) into a
broadened close (gesture_close), realised and CHECKED legal (gesture_legal), never solved. Budget-
exact on the window grid; deterministic in its rng (A005/A008). A line that will not come out legal
in `attempts` draws returns None (the caller draws the next class) -- nothing is patched.
Zones are TRUTHFUL: kopfmotiv = the head, kadenz = the close, fortspinnung the spin between.
"""
import random
from fractions import Fraction

from common.domain import Subject, SubjectZones
from counterpoint.duration_window import default_window
from counterpoint.gesture_class import schedule
from counterpoint.gesture_close import chord_tone_level, close
from counterpoint.gesture_figure import currency, run_band
from counterpoint.gesture_head import draw_head
from counterpoint.gesture_legal import is_legal
from counterpoint.gesture_source import (
    ARPEGGIO, HAMMER, NEIGHBOUR, OCTAVE_FRAME, RESOLVED_LEAP, SCALE)
from counterpoint.gesture_spin import Currency, decorate, sequence
from theory.leading_tone import leading_tone_alterations

# head class -> the mined spin figure whose currency the tail draws (F.scale 16ths, F.arpeggio
# 8ths, V.neighbour 16ths) -- so a triadic head spins in 8ths, a scalar one in 16ths.
_CLASS_FIGURE: dict[str, str] = {
    SCALE: "F.scale", RESOLVED_LEAP: "F.scale", NEIGHBOUR: "V.neighbour",
    HAMMER: "V.neighbour", ARPEGGIO: "F.arpeggio", OCTAVE_FRAME: "F.arpeggio",
}
_CLOSE_RESERVE: int = 4       # cells kept for the kadenz
_BREATH_CELLS: int = 4        # an F.hold crotchet breath at the seam
_SEQ_STEPS: tuple[int, ...] = (1, 2)
_SEQ_REPS: tuple[int, ...] = (2, 3)
_HAMMER_CELLS: tuple[list[int], ...] = ([1, 1], [-1, -1], [2, 2])   # a real cell for a null head


def _draft(*, cls: str, unit: Fraction, total: int, curr_dist: dict[int, float],
           band: tuple[int, int], opening_degree: int, rng: random.Random) -> tuple | None:
    """One construction draft (head -> sequence -> breath -> decoration -> close), budget-exact.
    Returns (pitch_levels, cells, kopf_end, fort_end, gesture) or None if the head will not fit."""
    head = draw_head(cls=cls, window=default_window(), start_degree=opening_degree, rng=rng)
    cells = [int(d / unit) for d in head.durations]
    if sum(cells) > total - _CLOSE_RESERVE:            # head does not fit the frame
        return None
    pls = list(head.pitch_levels)
    cell = [pls[i + 1] - pls[i] for i in range(len(pls) - 1)]
    if not cell or all(x == 0 for x in cell):          # hammer/degenerate -> a real spin cell
        cell = list(rng.choice(_HAMMER_CELLS))
    draw = Currency(curr_dist, unit, band, rng)
    used = sum(cells)
    for pl, c in sequence(cell, seq_step=rng.choice(_SEQ_STEPS), reps=rng.choice(_SEQ_REPS),
                          currency=draw, budget_cells=total - used - _CLOSE_RESERVE):
        pls.append(pl); cells.append(c); used += c
    if used <= total - _CLOSE_RESERVE - _BREATH_CELLS:
        pls.append(chord_tone_level(pls[-1], opening_degree))
        cells.append(_BREATH_CELLS); used += _BREATH_CELLS
    for pl, c in decorate(chord_tone_level(pls[-1], opening_degree),
                          currency=draw, budget_cells=total - used - _CLOSE_RESERVE):
        pls.append(pl); cells.append(c); used += c
    fort_end = len(pls)
    for pl, c in close(pls[-1], opening_degree, total - used):
        pls.append(pl); cells.append(c); used += c
    assert used == total, f"budget {used} != {total}"
    gesture = f"{cls}{tuple(head.pitch_levels)}+seq(x{len(cell)})+neighbour+close"
    return pls, cells, len(head.pitch_levels), fort_end, gesture


def compose_subject(*, cls: str, metre: tuple[int, int], n_bars: int, home_key: str,
                    opening_degree: int, rng: random.Random, attempts: int = 16) -> Subject | None:
    """Compose one product-A subject of head class *cls*, or None if none comes out legal."""
    unit = default_window().unit
    # frame span in grid cells: (bar_length * n_bars) / grid unit -- a same-unit (time/time)
    # coordinate conversion, the frame.span_end / window.unit idiom.
    total = int(Fraction(metre[0], metre[1]) * n_bars / unit)  # lawcheck: L028 frame span (time) over grid unit (time)
    curr_dist, band = currency(_CLASS_FIGURE[cls]), run_band(_CLASS_FIGURE[cls])
    for _ in range(attempts):
        draft = _draft(cls=cls, unit=unit, total=total, curr_dist=curr_dist, band=band,
                       opening_degree=opening_degree, rng=rng)
        if draft is None:
            continue
        pls, cells, kopf_end, fort_end, gesture = draft
        degrees = tuple(((opening_degree - 1 + pl) % 7) + 1 for pl in pls)
        durations = tuple(c * unit for c in cells)
        if not is_legal(degrees, tuple(pls), durations, key=home_key, metre=metre):
            continue
        alt = leading_tone_alterations(list(degrees), pls, home_key)
        return Subject(
            degrees=degrees, pitch_levels=tuple(pls), durations=durations,
            alteration=(tuple(alt) if any(alt) else None),
            zones=SubjectZones(kopfmotiv_end=kopf_end, fortspinnung_end=fort_end,
                               kadenz_end=len(pls), codetta_end=None),
            gesture=gesture, home_key=home_key, metre=metre)
    return None


def compose_batch(*, n: int, metre: tuple[int, int], n_bars: int, home_key: str,
                  opening_degree: int, archetype: str, seed: int) -> list[Subject]:
    """Compose up to *n* subjects across the class schedule for *archetype* (deterministic in
    *seed*). Skips a class draw that will not come out legal; returns the successful subjects."""
    out: list[Subject] = []
    for i, cls in enumerate(schedule(n, archetype)):
        subject = compose_subject(cls=cls, metre=metre, n_bars=n_bars, home_key=home_key,
                                  opening_degree=opening_degree, rng=random.Random(seed + i))
        if subject is not None:
            out.append(subject)
    return out
