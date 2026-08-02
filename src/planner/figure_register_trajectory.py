"""The PLANNER's per-bar figure register trajectory: which OCTAVE each bar's figure sits in.

The seat (``figuration_spun_seat._bar_bases`` -> ``voice_base_pos``) chooses the octave whose
chord root lands nearest a register target. With a CONSTANT target that is a per-bar argmin to
a constant: every bar quantises to the octave grid independently, so the DIFFERENCE between two
bars can be twice the quantisation error, and every step is undone by the next. Measured over
the 49 WTC preludes in canonical.db against 35 of our own prelude/fortspinnung pieces (every
running hand, every bar seam where the part runs on both sides):

                                   Bach     ours
    median |delta register|/bar    2.46     4.04 st
    P(octave event)                0.148    0.273
    octave-event balance          -1:.071  -1:.172     (ours drifts DOWN)
                                  +1:.077  +1:.104
    sd of the per-bar centre       3.85     3.62 st
    reach of the per-bar centre   12.93    13.01 st

The BAND is already right -- sd and reach match Bach to a fraction of a semitone. That is why
every height-based cure (the planning floor, the span-centred target, raising the constant) was
measured clean and refused by the ear: height was never the defect. What is wrong is the ORDER.
We take nearly twice Bach's octave events, biased downward -- which is exactly the drift #0244
traced down the falling-fifths circle -- and 75% of our steps reverse the previous one against
Bach's 53%.

So the trajectory says: **among the octaves that seat the figure in compass AND keep it within
``_REGISTER_LEASH`` of its role's register target, take the one nearest the PREVIOUS bar's.**
The leash is one semitone looser than the argmin's own implicit +-6, so the register's HOME
cannot move (the ear's standing ruling: a running spun bass lives in the bass, #0244). The only
freedom it buys is the binary choice between the two octaves that both sit near the target --
the choice the seat today makes blindly, once per bar, with no memory.

One rule gives both behaviours the four findings want. Within a phase the home is constant, so
the figure holds its octave and the harmony moves inside it. At a carrier swap the ROLE changes,
so the home jumps (soprano 64 <-> bass 52) and the leash forces a deliberate octave EVENT
exactly there -- which is what ``_thread_bar_octave`` was faking from rendered pitches, now
stated by the planner before a note exists (A005, L025).

WHAT THIS CANNOT DO, AND WHY -- measured on the mechanism itself, 874 spun bars over 36 pieces,
using this module's own seat enumeration rather than a proxy. THE SEAT'S OWN PER-BAR MOVE:

    rule                        median|d|  mean|d|  P(octave event)  home spread
    argmin (what this replaces)      5.00     5.14            0.329         4.85
    leashed, +-7 (this module)       5.00     5.02            0.314         4.95
    leashed, +-12                    5.00     4.68            0.286         5.75
    OPTIMAL, global, NO leash        5.00     5.27            0.176         7.93
    Bach WTC preludes                2.46     3.26            0.148            -

**The median is 5.00 at every band and under the global optimum, because 5 semitones IS the
falling-fifths root motion and the figure is anchored at the chord root.** Re-octaving can turn
a 5-semitone step into a 7-semitone one; it cannot turn it into a 2-semitone one. Bach's 2.46
comes from re-voicing a held chord by step, which is a different mechanism entirely -- note that
in every row ``P(|d| >= 7)`` equals ``P(octave event)`` exactly: this seat either steps within
its octave or jumps a whole one, and has no vocabulary in between.

And the one thing the octave lever CAN buy -- halving the octave-event rate to near Bach's --
costs a home spread of 7.93 semitones against the argmin's 4.85. Letting the register wander
two thirds of an octave from its home is the span-centred seat the blind ear refused twice
("the section has no foundation", #0244), reached from a different direction.

So this module is NOT justified by a metric win, and must not be defended as one. It is here
because the octave is now EXPLICIT and PLANNED where L025 requires (it replaced a proximity
repair that inferred it from rendered pitches), because the line is continuous across span
boundaries by construction, and because #0207 phase 2's registral carrier needs a seam to drive.
The register's real jaggedness is the figure's ANCHOR, not its octave, and that is a different
finding.
"""

from dataclasses import replace
from fractions import Fraction

from common.domain import FigurationSpec, GaitVariant, HarmonicGrid, Scoring
from common import voice_layout
from figuration._skeleton import _root_degree_in_frame, octave_seats
from figuration.figuration_span_frame import SpanRoles, span_roles
from figuration.figuration_spun_seat import _cell_reach, _fig_seat_window
from theory.grid_harmony import slot_at
from theory.metre import bar_length

# Semitones the figure's seat may sit from its role's register target. Chosen as the widest band
# that leaves the register's HOME where the argmin puts it -- home spread 4.95 semitones against
# the argmin's 4.85, a tenth of a semitone -- because the home is the one thing the ear has
# ruled on twice and the smoothing is worth little at any band (see the table above). 6 is the
# argmin's own window and gives the plan no choice at all (two seats fall inside it on 1.6% of
# bars, against 15.2% at 7); every band above 8 trades home spread for an octave-event reduction
# the ear has already refused in another form. It bounds the plan's freedom and is not a tuning
# knob: widening it does not make the register smoother, it makes it wander.
_REGISTER_LEASH: int = 7

# Semitones a DEVELOP span's home opens away from its role target so its within-bar march has
# room in the right direction (operator ear 2026-07-15: a descend opening at the mid-register
# chord root "immediately goes far too low"). This was ``figuration_spun_seat.
# _DEVELOP_SEAT_LIFT``, added to the target inside the seat; with an EXACT planned target that
# would double-count, and #0229's fix-direction item 3 says an authored trajectory expresses
# "this descend span opens high" directly. It is a plan decision, so it is planned (A005).
_DEVELOP_HOME_LIFT: dict[str, int] = {"descend": 12, "ascend": -12}


def register_carrier(*, targets: tuple[int, ...]) -> GaitVariant:
    """Carry *targets* on a GaitVariant's ``register_targets`` -- the seam
    ``figuration_span_frame.fig_register_target`` already reads (A007: reuse the field rather
    than grow FigurationSpec). Every other rank is inert; the figure families read only the
    register targets."""
    return GaitVariant(
        motif_rank=0, secondary_rank=0, rhythm_plan_rank=0, cadence_rank=0,
        peak_fraction=Fraction(1, 2), peak_steps=0, register_targets=targets,
    )


def _span_seat(
    *, spec: FigurationSpec, scoring: Scoring,
) -> tuple[SpanRoles, int, int, int, int]:
    """One spun span's ``(roles, home target, max_offset, seat floor, seat ceiling)``.

    The window is ``_fig_seat_window``'s -- the renderer's OWN budget, not a re-derivation --
    so the plan can only ever name an octave the seat would actually accept. #0229 measured
    this as the difference between a plan and a suggestion: a band computed anywhere else was
    silently overruled in 35 of 60 pieces without moving a single fault."""
    assert spec.spun_cell is not None, (
        f"span at bar {spec.start_bar} carries no spun cell; the register trajectory is "
        f"planned over spun spans only (the pedal and head-descent families seat their "
        f"figure by their own vocabulary). Filter before calling _span_seat."
    )
    roles: SpanRoles = span_roles(
        spec=spec, layout=voice_layout.from_scoring(scoring=scoring))
    up, down = _cell_reach(spec.spun_cell.intervals)
    max_offset, seat_low, seat_high = _fig_seat_window(
        fig_inst=scoring.assignments[roles.fig_voice], up=up, down=down)
    home: int = roles.fig_target + _DEVELOP_HOME_LIFT.get(spec.spun_develop, 0)
    return roles, home, max_offset, seat_low, seat_high


def _seated_root(*, seats: tuple[tuple[int, int], ...], home: int, prev: int | None) -> int:
    """This bar's chosen root MIDI: the seat within ``_REGISTER_LEASH`` of *home* that is
    nearest the PREVIOUS bar's root, ties toward home. The piece's first figure bar (*prev*
    None) opens at its home, and so does a bar whose leash admits nothing -- there the compass
    has already made the decision and the plan states what it is rather than pretending
    otherwise (L021)."""
    leashed: tuple[int, ...] = tuple(
        m for _o, m in seats if abs(m - home) <= _REGISTER_LEASH)
    if prev is None or not leashed:
        return min((m for _o, m in seats), key=lambda m: (abs(m - home), m))
    return min(leashed, key=lambda m: (abs(m - prev), abs(m - home), m))


def _filled(rough: list[int | None]) -> tuple[int, ...]:
    """Absolute-bar targets over the WHOLE piece, from the spun bars' own choices. A bar where
    no figure spins -- the head-descent opening, a pedal phase, the terminal cadence -- has no
    register of its own, so it carries its neighbour's: forward-fill, seeded from the first
    spun bar so the opening back-fills in the same pass. ``fig_register_target`` asserts the
    tuple spans the piece, and a hole there is a planner bug, not a render fallback."""
    seed: int | None = next((v for v in rough if v is not None), None)
    assert seed is not None, (
        "no spun span in this plan, so there is no figure register to trace. Stamp the "
        "trajectory from a model whose spans carry a spun cell (device_schedule, prelude_arch)."
    )
    out: list[int] = []
    last: int = seed
    for v in rough:
        last = v if v is not None else last
        out.append(last)
    return tuple(out)


def plan_figure_register(
    *,
    figurations: list[FigurationSpec],
    harmonic_grid: HarmonicGrid,
    scoring: Scoring,
    bar_length: Fraction,
    total_bars: int,
) -> tuple[int, ...]:
    """The per-bar figure register targets (concert MIDI), one per bar of the whole piece,
    1-based and ABSOLUTE -- so the line is continuous across span boundaries by construction,
    which is what ``_thread_bar_octave`` was trying to fake from rendered pitches.

    Deterministic (A005): integer arithmetic over the drawn cell, the grid and the scoring.
    No RNG -- the seed's variety is already in the cell, the harmony and the span layout; this
    decides where that material SITS, which is a consequence of them and not a fresh draw."""
    by_bar: dict[int, FigurationSpec] = {
        b: fg for fg in figurations if fg.spun_cell is not None
        for b in range(fg.start_bar, fg.start_bar + fg.bars)
    }
    rough: list[int | None] = []
    prev: int | None = None
    for bar in range(1, total_bars + 1):
        spec: FigurationSpec | None = by_bar.get(bar)
        if spec is None:
            rough.append(None)
            continue
        roles, home, max_offset, seat_low, seat_high = _span_seat(spec=spec, scoring=scoring)
        seats: tuple[tuple[int, int], ...] = octave_seats(
            _root_degree_in_frame(
                slot=slot_at(grid=harmonic_grid, onset=(bar - 1) * bar_length),
                frame_key=spec.from_key),
            spec.from_key, max_offset, seat_low, seat_high,
        )
        assert seats, (
            f"bar {bar}: no octave seats the figure voice {roles.fig_voice} in "
            f"[{seat_low}, {seat_high}] with a reach of {max_offset} diatonic steps. The cell "
            f"is too wide for this voice's compass and the DRAW should have rejected it "
            f"(figuration_spun_seat.cell_seats_spans, #0163) -- fix the draw, not this plan."
        )
        prev = _seated_root(seats=seats, home=home, prev=prev)
        rough.append(prev)
    return _filled(rough)


def stamp_figure_register(
    *,
    figurations: list[FigurationSpec],
    harmonic_grid: HarmonicGrid,
    scoring: Scoring,
    metre: tuple[int, int],
    total_bars: int,
) -> list[FigurationSpec]:
    """Plan the trajectory and carry it on EVERY span -- the one call both spun models make
    (A007), so neither owns a private copy of the stamp. Call it AFTER the final cell is
    chosen and the grid is planned: the seat window is a function of the cell's reach, and a
    trajectory planned against a probe cell would name octaves the real cell cannot use."""
    carrier: GaitVariant = register_carrier(targets=plan_figure_register(
        figurations=figurations, harmonic_grid=harmonic_grid, scoring=scoring,
        bar_length=bar_length(metre=metre), total_bars=total_bars,
    ))
    return [replace(fg, gait_variant=carrier) for fg in figurations]
