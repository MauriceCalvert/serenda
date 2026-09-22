# Degree convention: 1-based (tonic=1, leading tone=7)
# Duration convention: whole-note units; assembled in GRID CELLS (window.unit each)

"""The subject COMPOSER (product A) -- construct, do not solve (sg_engaging_subjects_solution.md 4.2).

One subject = a head (gesture_head) developed by spin operators (a bounded gesture_spin.sequence of
the head's own cell, then a SHAPE tail keyed to the head's gesture -- leap-fill for a scale/hammer
head, arpeggio for a leap/triadic head, a neighbour oscillation for a neighbour head -- with an
F.hold breath at the seam) into a broadened close that arrives on a chord tone of the frame's FINAL
slot (gesture_close; the caller names the arrival degrees), realised and CHECKED legal (gesture_legal),
never solved. Budget-exact on the window grid; deterministic in its rng (A005/A008).
A line that will not come out legal in `attempts` draws returns None (the caller draws the next
class) -- nothing is patched. Zones are TRUTHFUL: kopfmotiv = head, kadenz = close, fortspinnung between.

The duration window, the seam breath, that breath's REST and the close's arrival value are ONE draw
per subject from a mined rhythm table (`counterpoint.gesture_rhythm`, canon_breathing_solution.md
Stage A1/A2). The `inventions` source draws exactly the constants this module used to hold, so a
caller that does not ask for the canon table composes what it always did.
"""
import random
from fractions import Fraction

from common.domain import Subject, SubjectZones
from counterpoint.gesture_class import schedule
from counterpoint.gesture_close import chord_tone_level, close
from counterpoint.gesture_figure import currency, run_band
from counterpoint.gesture_head import draw_head
from counterpoint.gesture_legal import arrives, is_legal, zones_developable
from counterpoint.gesture_rhythm import RhythmDraw, RhythmSource
from counterpoint.gesture_shape import arpeggio, leap_fill
from counterpoint.gesture_source import (
    ARPEGGIO, HAMMER, NEIGHBOUR, OCTAVE_FRAME, RESOLVED_LEAP, SCALE)
from counterpoint.gesture_spin import Currency, Note, decorate, sequence
from theory.leading_tone import leading_tone_alterations

# head class -> the mined spin figure whose currency the tail draws (F.scale 16ths, F.arpeggio
# 8ths, V.neighbour 16ths) -- so a triadic head spins in 8ths, a scalar one in 16ths.
_CLASS_FIGURE: dict[str, str] = {
    SCALE: "F.scale", RESOLVED_LEAP: "F.scale", NEIGHBOUR: "V.neighbour",
    HAMMER: "V.neighbour", ARPEGGIO: "F.arpeggio", OCTAVE_FRAME: "F.arpeggio",
}
# head class -> the SHAPE verb that develops its gesture into the tail (S4.2 step 2), so the tail is
# NOT a flat wiggle: a STEP/repeated-note head (scale, hammer) LEAP-FILLS -- a leap answered by a run
# ADDS the range it lacks; a LEAP/chord head (resolved-leap, arpeggio, octave-frame) ARPEGGIATES --
# a broken chord DEVELOPS the harmony it opened with, in range (a second leap would overflow the
# compass). A neighbour head keeps the small neighbour oscillation -- a turn is a valid quiet subject,
# and its gesture is already small-motion. Both shape verbs are register-aware (gesture_spin), so
# whatever the head's register the tail arcs back into compass.
_TAIL_LEAP_FILL, _TAIL_ARPEGGIO, _TAIL_NEIGHBOUR = "leap_fill", "arpeggio", "neighbour"
_CLASS_TAIL: dict[str, str] = {
    SCALE: _TAIL_LEAP_FILL, HAMMER: _TAIL_LEAP_FILL,
    RESOLVED_LEAP: _TAIL_ARPEGGIO, ARPEGGIO: _TAIL_ARPEGGIO, OCTAVE_FRAME: _TAIL_ARPEGGIO,
    NEIGHBOUR: _TAIL_NEIGHBOUR,
}
# The kadenz reserve and the seam breath stood here as the constants 4 and 4 (a crotchet each), so a
# composed subject could never hold longer than a crotchet and could never rest. Both are DRAWN per
# subject now (`RhythmDraw`, A003/D018); nothing else about the construction changed.
_SEQ_STEPS: tuple[int, ...] = (1, 2)
_SEQ_REPS: tuple[int, ...] = (2, 3)
_HAMMER_CELLS: tuple[list[int], ...] = ([1, 1], [-1, -1], [2, 2])   # a real cell for a null head


def _spin_tail(*, tail_kind: str, last_pl: int, opening_degree: int, draw: Currency,
               budget_cells: int, rng: random.Random) -> list[Note]:
    """The head's SHAPE tail (S4.2 step 2), by _CLASS_TAIL: a broken-chord `arpeggio` (leap/triadic
    head), a `leap_fill` arch (scale/hammer head), or a small `decorate` neighbour oscillation."""
    if tail_kind == _TAIL_ARPEGGIO:
        return arpeggio(last_pl, opening_degree, currency=draw, budget_cells=budget_cells)
    if tail_kind == _TAIL_LEAP_FILL:
        return leap_fill(last_pl, currency=draw, budget_cells=budget_cells, rng=rng)
    return decorate(chord_tone_level(last_pl, opening_degree), currency=draw, budget_cells=budget_cells)


def _draft(*, cls: str, total: int, curr_dist: dict[int, float], band: tuple[int, int],
           opening_degree: int, drawn: RhythmDraw, arrival_degrees: frozenset[int],
           head_rhythm_policy: str, rng: random.Random) -> tuple | None:
    """One construction draft (head -> sequence -> breath -> decoration -> close), budget-exact; the
    close lands on one of *arrival_degrees*. Returns (pitch_levels, cells, breath_index, kopf_end,
    fort_end, gesture) or None if the head will not fit. `breath_index` is the note that may REST;
    None when no breath fitted the frame."""
    unit: Fraction = drawn.window.unit
    reserve: int = drawn.close_final_cells
    head = draw_head(cls=cls, window=drawn.window, start_degree=opening_degree, rng=rng,
                     rhythm_policy=head_rhythm_policy)
    cells = [int(d / unit) for d in head.durations]
    if sum(cells) > total - reserve:                   # head does not fit the frame
        return None
    pls = list(head.pitch_levels)
    cell = [pls[i + 1] - pls[i] for i in range(len(pls) - 1)]
    if not cell or all(x == 0 for x in cell):          # hammer/degenerate -> a real spin cell
        cell = list(rng.choice(_HAMMER_CELLS))
    draw = Currency(curr_dist, unit, band, rng)
    used = sum(cells)
    for pl, c in sequence(cell, seq_step=rng.choice(_SEQ_STEPS), reps=rng.choice(_SEQ_REPS),
                          currency=draw, budget_cells=total - used - reserve):
        pls.append(pl); cells.append(c); used += c
    breath_index: int | None = None
    if used <= total - reserve - drawn.breath_cells:
        breath_index = len(pls)
        pls.append(chord_tone_level(pls[-1], opening_degree))
        cells.append(drawn.breath_cells); used += drawn.breath_cells
    tail_kind = _CLASS_TAIL[cls]
    for pl, c in _spin_tail(tail_kind=tail_kind, last_pl=pls[-1], opening_degree=opening_degree,
                            draw=draw, budget_cells=total - used - reserve, rng=rng):
        pls.append(pl); cells.append(c); used += c
    fort_end = len(pls)
    for pl, c in close(pls[-1], opening_degree, total - used, reserve,
                       arrival_degrees=arrival_degrees, rng=rng):
        pls.append(pl); cells.append(c); used += c
    assert used == total, f"budget {used} != {total}"
    held: str = "" if breath_index is None else f"+hold({drawn.breath_cells * unit})"
    gesture = (f"{cls}{tuple(head.pitch_levels)}+seq(x{len(cell)})+{tail_kind}"
               f"{held}+close({reserve * unit})")
    return pls, cells, breath_index, len(head.pitch_levels), fort_end, gesture


def _sounding(*, durations: tuple[Fraction, ...], breath_index: int | None,
              drawn: RhythmDraw) -> tuple[Fraction, ...] | None:
    """The per-note SOUNDING lengths when the drawn breath rests (Stage A2), else None (legato).
    Only the breath note rests: the seam is where a canonic voice stops to let the other speak, and
    it is where the corpus puts Bach's own rests (design section 2.1)."""
    if breath_index is None or not drawn.rest_cells:
        return None
    rest: Fraction = drawn.rest_cells * drawn.window.unit
    return tuple(d - rest if i == breath_index else d for i, d in enumerate(durations))


def compose_subject(*, cls: str, metre: tuple[int, int], n_bars: int, home_key: str,
                    opening_degree: int, rng: random.Random, rhythm: RhythmSource,
                    arrival_degrees: frozenset[int], head_rhythm_policy: str,
                    zones_must_spin: bool, attempts: int = 16) -> Subject | None:
    """Compose one product-A subject of head class *cls*, or None if none comes out legal. The close
    arrives on one of *arrival_degrees*: the chord tones of the frame's final slot
    (`gesture_close.triad_degrees`), or the canon family's `TONIC_ARRIVAL`. *head_rhythm_policy* is
    how the head's opening rhythm is drawn (common.constants HEAD_RHYTHM_*; gesture_head).

    *zones_must_spin* says whether this subject's zones will be SPUN by an episode planner, and it
    has no default on purpose -- a caller must state which kind of subject it is asking for.
    True (the DCP library, via `compose_batch`) adds the #0496 zone refusal: a fortspinnung or
    kadenz zone of one note hands every episode repetition the same pitch. False (the canon
    family's on-demand solo subject, `subject_source_dcp.generate_subject`) does NOT: a canon
    imitates its subject whole and spins no zone, and canons are CLOSED -- their subjects must not
    change, which the caller there says in its own comment. Passing True there would silently
    recompose every canon, so the parameter is required rather than defaulted either way."""
    drawn: RhythmDraw = rhythm.draw(rng=rng)
    unit: Fraction = drawn.window.unit
    # frame span in grid cells: (bar_length * n_bars) / grid unit -- a same-unit (time/time)
    # coordinate conversion, the frame.span_end / window.unit idiom.
    total = int(Fraction(metre[0], metre[1]) * n_bars / unit)  # lawcheck: L028 frame span (time) over grid unit (time)
    curr_dist, band = currency(_CLASS_FIGURE[cls]), run_band(_CLASS_FIGURE[cls])
    for _ in range(attempts):
        draft = _draft(cls=cls, total=total, curr_dist=curr_dist, band=band,
                       opening_degree=opening_degree, drawn=drawn,
                       arrival_degrees=arrival_degrees, head_rhythm_policy=head_rhythm_policy,
                       rng=rng)
        if draft is None:
            continue
        pls, cells, breath_index, kopf_end, fort_end, gesture = draft
        degrees = tuple(((opening_degree - 1 + pl) % 7) + 1 for pl in pls)
        durations = tuple(c * unit for c in cells)
        # Three refusals, one loop, all at construction (#0496 axis 2 added the third): the line
        # must be legal, it must ARRIVE on a chord tone of the frame's final slot, and its
        # fortspinnung and kadenz zones must each hold enough notes to be developed. A subject
        # whose zone is one note gives the episode planner the same pitch every repetition --
        # the poverty the 1-bar frames carry (10 of 33 prizes in `4-4_1bar_bar_2v`, 8 of 13 in
        # `4-4_1bar_bar_2v_line`, against 0 of 500 in the 2-bar frames).
        if not (is_legal(degrees, tuple(pls), durations, key=home_key, metre=metre)
                and arrives(degrees, arrival_degrees)
                and (not zones_must_spin
                     or zones_developable(kopfmotiv_end=kopf_end, fortspinnung_end=fort_end,
                                          note_count=len(pls)))):
            continue
        alt = leading_tone_alterations(list(degrees), pls, home_key)
        return Subject(
            degrees=degrees, pitch_levels=tuple(pls), durations=durations,
            alteration=(tuple(alt) if any(alt) else None),
            zones=SubjectZones(kopfmotiv_end=kopf_end, fortspinnung_end=fort_end,
                               kadenz_end=len(pls), codetta_end=None),
            gesture=gesture, home_key=home_key, metre=metre,
            sounding=_sounding(durations=durations, breath_index=breath_index, drawn=drawn))
    return None


def compose_batch(*, n: int, metre: tuple[int, int], n_bars: int, home_key: str,
                  opening_degree: int, archetype: str, seed: int,
                  rhythm: RhythmSource, arrival_degrees: frozenset[int],
                  head_rhythm_policy: str) -> list[Subject]:
    """Compose up to *n* subjects across the class schedule for *archetype* (deterministic in
    *seed*). Skips a class draw that will not come out legal; returns the successful subjects.
    Subject i draws on `Random(seed + i)`, so two batches whose seeds lie closer than *n* share rng
    streams -- a caller running many batches strides its seeds by *n*."""
    out: list[Subject] = []
    for i, cls in enumerate(schedule(n, archetype)):
        # The LIBRARY's rows are the ones an episode planner will spin, so they carry the #0496
        # zone refusal. The canon's on-demand subject does not come through here.
        subject = compose_subject(cls=cls, metre=metre, n_bars=n_bars, home_key=home_key,
                                  opening_degree=opening_degree, rng=random.Random(seed + i),
                                  rhythm=rhythm, arrival_degrees=arrival_degrees,
                                  head_rhythm_policy=head_rhythm_policy, zones_must_spin=True)
        if subject is not None:
            out.append(subject)
    return out
