"""The PLANNER's per-bar figure register trajectory: which OCTAVE each bar's figure sits in.

The seat (``support_seat.figure_seat`` -> ``voice_base_pos``) chooses the octave whose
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
``REGISTER_LEASH`` of its role's register target, take the one nearest the PREVIOUS bar's.**
The leash is one semitone looser than the argmin's own implicit +-6, so the register's HOME
cannot move (the ear's standing ruling: a running spun bass lives in the bass, #0244). The only
freedom it buys is the binary choice between the two octaves that both sit near the target --
the choice the seat today makes blindly, once per bar, with no memory.

**Except where the bar MARCHES.** That rule was derived against an in-place ``state`` seat, and
it is wrong for a ``develop`` bar for a reason the derivation could not see: a rotating bar's
head and its close sit in the same register, so "the previous bar's register" has one value,
while a marching bar's close is up to ``2 * (down_reach + cushion)`` semitones from its head. A
chain threaded through HEADS is threading a staircase. So in a marching bar the two terms
reverse: ``DEVELOP_HOME_LIFT`` is the register STATEMENT ("this descend span opens high and
marches down") and continuity is its tie-break. ``seated_root`` carries the measurement.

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

CONTINUITY IS KEYED PER VOICE (#0333, 2026-08-26). ``prev`` is threaded per figure VOICE
(``prev_by_voice[runner]`` in ``plan_figure_register``, the span's lead part), so at a carrier swap the
incoming hand continues from ITS OWN previous bar, never from where the OTHER hand left off.
Bach does the same: over 50 two-actuator movements of ``canonical.db`` (15 inventions + 35
preludes, 2,560 barlines, 618 hand changes) the incoming hand's displacement from its own
previous bar is a median 3.50 semitones against 17.00 from the outgoing hand's; paired, per-voice
is smaller in 95.5% of hand changes and larger in 0 of 50 movements. A per-role thread reports
the two hands' median 21-semitone barline gap once per exchange -- the whole of the old
"23-semitone lurch" -- so measuring the figure's register across a swap was measuring the wrong
object. The seam carry (``realizer.seam_carry``) is keyed by voice index for the same reason and says so.

This was DEFERRED for years because keying ``prev`` per voice under the OLD hard home-leash
octaved the bass figure systematically DOWN (measured -12 on every moved bass bar; ``Am/1001``
bass mean 50.9 -> 44.7), the one drift direction the ear had ruled on twice. What unblocked it is
the state bar's joint cost below: ``|m - home| + |m - prev|`` keeps the home co-equal with
continuity, so a hand cannot run off its own register home however low its own last bar sat. With
that in place, per-voice keying moves the swap seams toward the incoming hand WITHOUT the drift --
measured over ``prelude`` seeds 1-24: 6 planned bars move, bass means unchanged (Bb/18 44.4 ->
43.7, the rest within 0.3), no fault or warning added. It fixes the STATE-bar swap seam
(``prelude`` Bb/15 b6->7, a soprano figure that had snapped to C4 now continues its own line at
C5).

THE MARCHING-BAR SWAP, TOO (#0333 Part 1, ear-approved 2026-08-26). A ``descend``/``ascend`` span
that OPENS at a carrier swap no longer states its ``DEVELOP_HOME_LIFT``: it seats at the PLAIN
``fig_target`` for the WHOLE span, and its ENTRY bar takes the state joint cost (a swap is a seam;
seams take the joint cost since #0331), while its continuation bars keep the home-first marching
rule at that plain home. The lift is a WITHIN-HAND register statement ("open high, march down");
where the hand changes it yields to continuity, because the corpus opens the incoming figure in the
incoming voice's OWN neighbourhood, never a register above it (``data/mined`` + ``canonical``:
descend-at-swap median 0/+1, ascend -2/-3, both directions, never at the +-12 lift). Suppressing for
the whole span, not the entry bar alone, is required -- the marching rule ranks home first, so an
entry-only suppression would re-state the +12 at bar 2. Non-swap develop spans keep the lift
untouched (their statement is the one the ear ruled on, 2026-07-15; the C/1003 refutation of
prev-first was derived intra-hand and stays intra-hand). Bb/15 b9->10 81->69 (+19 -> +7); the ascend
suppression opens a bass-led swap at its home instead of an octave below, raising the bass mean 1-3
st on the seeds that carry one (ear-approved). ``seated_root`` and the entry classification carry
the measurement. The peer's seam close approaching the planned entry -- what tightens the population
seam to Bach's compactness -- is #0333 Part 2, a separate ear-gated realize change.
"""

from dataclasses import dataclass, replace
from fractions import Fraction

from common.constants_piece import PIECE_OCTAVE_SEMITONES
from common.domain import FigurationSpec, GaitVariant, HarmonicGrid, HarmonicSlot, Scoring
from common.domain_seat_targets import SeatTargets
from register.skeleton import root_degree_in_frame, octave_seats
from register.span_frame import seat_target
from register.seat_window import cell_reach, fig_seat_window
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
REGISTER_LEASH: int = 7

# Semitones a DEVELOP span's home opens away from its role target so its within-bar march has
# room in the right direction (operator ear 2026-07-15: a descend opening at the mid-register
# chord root "immediately goes far too low"). This was ``spun_seat.
# _DEVELOP_SEAT_LIFT``, added to the target inside the seat; with an EXACT planned target that
# would double-count, and #0229's fix-direction item 3 says an authored trajectory expresses
# "this descend span opens high" directly. It is a plan decision, so it is planned (A005).
# SCOPE: INTRA-HAND develop spans only. A develop span that OPENS at a carrier swap does NOT state
# this lift (it seats at the plain target for the whole span, #0333 Part 1) -- the "open high" is a
# within-hand statement and yields to continuity where the hand changes; see plan_figure_register.
DEVELOP_HOME_LIFT: dict[str, int] = {"descend": 12, "ascend": -12}


def register_carrier(*, targets: tuple[int, ...]) -> GaitVariant:
    """Carry *targets* on a GaitVariant's ``register_targets`` -- the seam
    ``register.span_frame.fig_register_target`` already reads (A007: reuse the field rather
    than grow FigurationSpec). Every other rank is inert; the figure families read only the
    register targets."""
    return GaitVariant(
        motif_rank=0, secondary_rank=0, rhythm_plan_rank=0, cadence_rank=0,
        peak_fraction=Fraction(1, 2), peak_steps=0, register_targets=targets,
    )


def span_seat(
    *, spec: FigurationSpec, scoring: Scoring, seat_targets: SeatTargets, slot: HarmonicSlot | None = None,
) -> tuple[int, int, int, int, int, int]:
    """One spun span's ``(runner, seat target, home target, max_offset, seat floor, seat ceiling)``: the runner is
    the span's lead part (its owner part -- this plan runs before `planner.texture_plan`, so it reads the part the
    texture will seat as its runner; the parts core's K5), its seat target the Form's
    (`register.span_frame.seat_target`, S3.3), the home that target lifted by the span's develop mode.

    The window is ``fig_seat_window``'s -- the renderer's OWN budget, not a re-derivation --
    so the plan can only ever name an octave the seat would actually accept. #0229 measured
    this as the difference between a plan and a suggestion: a band computed anywhere else was
    silently overruled in 35 of 60 pieces without moving a single fault."""
    assert spec.spun_cell is not None, (
        f"span at bar {spec.start_bar} carries no spun cell; the register trajectory is "
        f"planned over spun spans only (the pedal and head-descent families seat their "
        f"figure by their own vocabulary). Filter before calling span_seat."
    )
    runner: int | None = spec.lead_part
    assert runner is not None, (
        f"span at bar {spec.start_bar} names no lead part, so no runner carries its figure: the register "
        f"trajectory is planned over a Form's owned spun spans (its owner schedule names each span's part)")
    up, down = cell_reach(spec.spun_cell.intervals)
    max_offset, seat_low, seat_high = fig_seat_window(
        fig_inst=scoring.assignments[runner], up=up, down=down,
        root_frame=(slot, spec.from_key) if slot is not None else None)
    target: int = seat_target(seats=seat_targets, part=runner, above_runner=False)
    home: int = target + DEVELOP_HOME_LIFT.get(spec.spun_develop, 0)
    return runner, target, home, max_offset, seat_low, seat_high


def seated_root(
    *, seats: tuple[tuple[int, int], ...], home: int, prev: int | None, marching: bool,
) -> int:
    """This bar's chosen root MIDI. A MARCHING bar takes the seat within ``REGISTER_LEASH`` of
    *home* nearest the previous bar's root (ties toward home); a STATE bar takes the seat that
    minimises ``|m - home| + |m - prev|`` -- jointly nearest home and the previous line, the
    joint cost below. The piece's first figure bar (*prev* None) opens at its home; a marching
    bar whose leash admits nothing opens at home too -- there the compass has already made the
    decision and the plan states what it is rather than pretending otherwise (L021).

    *marching* (the span carries a ``spun_develop``) reverses the two ranking terms, for the
    reason the module docstring gives. MEASURED, on ``invention_schedule`` C/1003 bar 22: both
    69 and 81 sit inside the leash of a descend home of 76, and prev-proximity took 69 by two
    semitones (|69-74| = 5 against |81-74| = 7) where home-proximity wanted 81 (5 against 7).
    Bar 22 then marched down its reserved window to 53, and bar 23's root admitted a single seat
    at 79 -- a 26-semitone leap on voice 0 against the harpsichord's physical ceiling of 24. 69
    is the exact octave the +12 descend lift exists to keep the span out of, so the greedy
    tie-break was defeating the register statement made one line earlier. Ranking home first
    takes 81, and the hard fault is gone: the seam becomes +14.

    Comparing against the previous bar's CLOSE instead of its head is the other candidate, and
    it is REFUTED rather than merely unchosen: bar 21 closes at 65, and |69-65| = 4 beats
    |81-65| = 16, so it takes the low octave HARDER. Head-versus-close is a true observation
    about this chain and it does not yield a rule.

    THE STATE BAR'S JOINT COST (#0331). A ``state`` bar does NOT filter to a hard home-leash and
    then break ties by prev; that hard leash is blind to the inter-span seam. When a high
    ``descend`` span (its +12 lift opened it an octave up) is followed by a plain ``state`` span
    whose home is an octave lower, every seat the leash admits sits an octave-plus below where the
    line just closed, so the leash snaps the register home in a single step. MEASURED, ``prelude``
    Bb/15 bar 12 (F:C, ``state``): the leash held only C4=60 while bar 11 closed at F6=89 -- a
    25-semitone leap, past the harpsichord's ceiling of 24. So a state bar instead takes the seat
    that MINIMISES ``|m - home| + |m - prev|`` -- jointly nearest the register home and the
    previous line, one cost with no threshold and no special case. The home term still anchors the
    register: a seat far from home wins only while prev is itself far from home, which is exactly
    the one or two bars a line takes to come down from a descend span's height; as soon as prev
    sits near home again the home term dominates and the register is back. On Bb/15 b12 it seats
    C5=72 (seam +13), and the descent finishes over 12->13 (+15) -- both legal, where the leash
    gave one unplayable 25. It never touches a marching bar, whose register STATEMENT is home-first
    by design. (An earlier attempt ranked state bars by prev FIRST over a widened pool; that let
    the register lock onto prev and re-ranked a rosalia into a literal loop -- ``prelude`` seed 23
    bars 15-18, ``literal_repeat``. The joint cost does not lock, because home is co-equal in it.)

    Scope, measured rather than argued: over ``invention_schedule`` Am+C seeds 1000-1005 the
    marching reversal moves 3 planned bars of 356, all of them ``descend``. The state joint cost
    changes only where home and prev pull apart -- a seam or the bars settling after one; where
    the previous line already sits near home the cost's minimum is the home seat, the same seat
    the old leash-and-tiebreak returned."""
    all_seats: tuple[int, ...] = tuple(m for _o, m in seats)
    if prev is None:
        return min(all_seats, key=lambda m: (abs(m - home), m))
    if marching:
        home_leashed: tuple[int, ...] = tuple(
            m for m in all_seats if abs(m - home) <= REGISTER_LEASH)
        return min(home_leashed or all_seats, key=lambda m: (abs(m - home), abs(m - prev), m))
    # STATE bar: the seat jointly nearest the register HOME and the previous line -- ONE cost,
    # no hard home-leash and no special-cased seam (#0331). The home term anchors the register
    # (it cannot wander: a seat far from home wins only while prev is itself far from home, i.e.
    # for the one or two bars a line takes to descend from a ``descend`` span's +12 height, after
    # which home pulls it back); the prev term spreads what the old hard leash left as a single
    # octave-plus snap across those bars. That snap was the Bb/15 b12 leap -- home held only
    # C4=60 while the line closed at F6, an unplayable 25 st; the joint cost seats bar 12 at
    # C5=72 (seam +13) and the descent finishes over 12->13 (+15), both legal. Ties toward home
    # (the register's anchor), then the lower seat (L021).
    return min(all_seats, key=lambda m: (abs(m - home) + abs(m - prev), abs(m - home), m))


def bar_marches(*, spec: FigurationSpec, swap: bool) -> bool:
    """The entry classification ``seated_root`` reads: a spun bar MARCHES (home first, within
    ``REGISTER_LEASH``) when its span develops (``descend`` / ``ascend``) and the bar is not the one a
    carrier swap hands the figure over on; every other spun bar is a STATE bar and takes the joint
    cost -- a swap is a seam, and seams take it (#0331, #0333 Part 1). *swap*: the figure voice
    differs from the previous spun bar's."""
    return spec.spun_develop is not None and not swap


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


@dataclass(frozen=True)
class BarSeat:
    """One spun bar's register DECISION: the home it was seated against (the lifted home, or the plain target where a
    swap-opening develop span suppresses the lift), every root seat the compass offers (concert MIDI), and the root
    chosen. The runner plan's carry reads which octaves the leash admits off it (`admitted_shifts`)."""
    home: int
    seats: tuple[int, ...]
    chosen: int


def plan_figure_register(
    *,
    figurations: list[FigurationSpec],
    harmonic_grid: HarmonicGrid,
    scoring: Scoring,
    bar_length: Fraction,
    total_bars: int,
    seat_targets: SeatTargets,
) -> tuple[int, ...]:
    """The per-bar figure register targets (concert MIDI), one per bar of the whole piece,
    1-based and ABSOLUTE -- so the line is continuous across span boundaries by construction,
    which is what ``_thread_bar_octave`` was trying to fake from rendered pitches.

    Deterministic (A005): integer arithmetic over the drawn cell, the grid and the scoring.
    No RNG -- the seed's variety is already in the cell, the harmony and the span layout; this
    decides where that material SITS, which is a consequence of them and not a fresh draw."""
    return _targets(seated=plan_bar_seats(
        figurations=figurations, harmonic_grid=harmonic_grid, scoring=scoring, bar_length=bar_length,
        total_bars=total_bars, seat_targets=seat_targets), total_bars=total_bars)


def _targets(*, seated: dict[int, BarSeat], total_bars: int) -> tuple[int, ...]:
    """The trajectory from the per-bar decisions: each spun bar's chosen root, forward-filled (`_filled`)."""
    return _filled([seated[bar].chosen if bar in seated else None for bar in range(1, total_bars + 1)])


def plan_bar_seats(
    *,
    figurations: list[FigurationSpec],
    harmonic_grid: HarmonicGrid,
    scoring: Scoring,
    bar_length: Fraction,
    total_bars: int,
    seat_targets: SeatTargets,
) -> dict[int, BarSeat]:
    """Every spun bar's register decision (`BarSeat`), by absolute bar: the one statement of it the trajectory
    (`plan_figure_register`) and the runner plan read (`stamp_figure_register` hands it to fill 1)."""
    by_bar: dict[int, FigurationSpec] = {
        b: fg for fg in figurations if fg.spun_cell is not None
        for b in range(fg.start_bar, fg.start_bar + fg.bars)
    }
    seated: dict[int, BarSeat] = {}
    prev_by_voice: dict[int, int] = {}
    prev_carrier: int | None = None
    swap_span: FigurationSpec | None = None
    for bar in range(1, total_bars + 1):
        spec: FigurationSpec | None = by_bar.get(bar)
        if spec is None:
            continue
        slot = slot_at(grid=harmonic_grid, onset=(bar - 1) * bar_length)
        runner, target, home, max_offset, seat_low, seat_high = span_seat(
            spec=spec, scoring=scoring, seat_targets=seat_targets, slot=slot)
        seats: tuple[tuple[int, int], ...] = octave_seats(
            root_degree_in_frame(slot=slot, frame_key=spec.from_key),
            spec.from_key, max_offset, seat_low, seat_high,
        )
        assert seats, (
            f"bar {bar}: no octave seats the figure voice {runner} in "
            f"[{seat_low}, {seat_high}] with a reach of {max_offset} diatonic steps. The cell "
            f"is too wide for this voice's compass and the DRAW should have rejected it "
            f"(spun_seat.cell_seats_spans, #0163) -- fix the draw, not this plan."
        )
        # Continuity is keyed by the figure VOICE, not threaded globally (#0333): at a carrier
        # swap the figure changes HANDS, and the corpus keeps each hand near ITS OWN previous
        # bar (median 3.50 st) rather than the outgoing hand's seat (median 17.00). A global
        # prev asks the incoming hand to continue from where the OTHER hand left off -- the two
        # sit a median 21 st apart at every barline, which is the whole of the swap lurch. The
        # home term in the joint cost keeps a hand from drifting off its own register home, so
        # per-voice continuity does not run the bass down (the failure of the pre-joint-cost try).
        #
        # A DEVELOP span that OPENS AT A SWAP suppresses its ``DEVELOP_HOME_LIFT`` for the WHOLE
        # span (#0333). The +-12 lift is a WITHIN-HAND register STATEMENT ("open high, march
        # down"); where a develop span BEGINS on a bar the incoming hand has just taken over, the
        # corpus opens the figure in that hand's OWN neighbourhood, never a register above it
        # (data/mined + canonical: descend-at-swap median 0/+1, ascend -2/-3, both directions,
        # never at +-12). So the swap-opening develop span seats at the PLAIN ``fig_target`` and
        # its ENTRY bar takes the #0331 joint cost (a swap is a seam; seams already take it), while
        # its continuation bars keep the home-first marching rule at that plain home. Suppressing
        # for the whole span, not the entry alone, is required: the marching rule ranks home first,
        # so an entry-only suppression would re-state the +12 at bar 2. Non-swap develop spans are
        # untouched -- their lift is the register statement the ear ruled on (2026-07-15).
        swap: bool = prev_carrier is not None and runner != prev_carrier
        if swap and spec.spun_develop is not None:
            swap_span = spec
        unlifted: bool = spec is swap_span
        seated_home: int = target if unlifted else home
        chosen: int = seated_root(
            seats=seats, home=seated_home,
            prev=prev_by_voice.get(runner),
            marching=bar_marches(spec=spec, swap=swap))
        prev_by_voice[runner] = chosen
        prev_carrier = runner
        seated[bar] = BarSeat(home=seated_home, seats=tuple(m for _o, m in seats), chosen=chosen)
    return seated


# The octave shifts a bar's runner may take, in whole octaves (`admitted_shifts` admits each only within the leash).
_RUNNER_SHIFTS: tuple[int, ...] = (-1, 0, 1)


def admitted_shifts(*, seat: BarSeat) -> tuple[int, ...]:
    """The octave shifts a bar's runner may take on the bar *seat* decided: the trajectory's own root, and each whole
    octave off it that is a compass seat within `REGISTER_LEASH` of the bar's register home -- the leash the
    trajectory itself obeys, so a shifted bar never moves the register's home."""
    return tuple(s for s in _RUNNER_SHIFTS if not s or (
        seat.chosen + PIECE_OCTAVE_SEMITONES * s in seat.seats
        and abs(seat.chosen + PIECE_OCTAVE_SEMITONES * s - seat.home) <= REGISTER_LEASH))


def stamp_figure_register(
    *,
    figurations: list[FigurationSpec],
    harmonic_grid: HarmonicGrid,
    scoring: Scoring,
    metre: tuple[int, int],
    total_bars: int,
    seat_targets: SeatTargets,
) -> tuple[list[FigurationSpec], dict[int, BarSeat]]:
    """Plan the trajectory and carry it on EVERY span -- the one call both spun models make
    (A007), so neither owns a private copy of the stamp. Call it AFTER the final cell is
    chosen and the grid is planned: the seat window is a function of the cell's reach, and a
    trajectory planned against a probe cell would name octaves the real cell cannot use.

    Returns the stamped spans (`plan_figure_register`'s targets) and the per-bar decision they were planned from
    (`plan_bar_seats`), which fill 1 reads to shift each bar on its own decision and never re-runs
    (figure_memory.md S3.5, C5)."""
    seated: dict[int, BarSeat] = plan_bar_seats(
        figurations=figurations, harmonic_grid=harmonic_grid, scoring=scoring,
        bar_length=bar_length(metre=metre), total_bars=total_bars, seat_targets=seat_targets)
    carrier: GaitVariant = register_carrier(targets=_targets(seated=seated, total_bars=total_bars))
    return [replace(fg, gait_variant=carrier) for fg in figurations], seated
