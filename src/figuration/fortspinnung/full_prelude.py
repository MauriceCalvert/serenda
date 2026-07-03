"""Compose ONE full-length prelude (prelude_planner_design.md, the whole recipe
at piece scale). The journey is the wheel raised to the PIECE level -- a
descending-fifths tour of the home's related keys that leaves and returns
(section 9: the same shape at every zoom level) -- so the piece modulates
through several keys, spins each, and still arrives home exactly once (the
single PAC; no interior cadence anywhere). The head must sing across every key
the tour visits (the section-10 gate), which -- unlike blanket robustness --
is asked only of the keys THIS journey needs (section 10's per-head verdict).
Each leg carries its own texture (finding #0120 Tier 1, the operator-approved
map ``_TOUR_TEXTURES``): conversation -> stillness -> quicker conversation ->
drive -> the liquidated lock, so no two adjacent sections share a voice
relationship and the ending dissolves instead of merely stopping.
"""

from fractions import Fraction

from figuration.fortspinnung.engine import load_engine, load_register
from figuration.fortspinnung.events import PeriodEvent
from figuration.fortspinnung.head_gate import good_keys, walk_metrics
from figuration.fortspinnung.head_space import enumerate_heads
from figuration.fortspinnung.heads import HeadGesture
from figuration.fortspinnung.keys import Key
from figuration.fortspinnung.plan import PlanStep, compile_prelude
from figuration.fortspinnung.plan_data import load_ending_lock
from figuration.fortspinnung.prelude import render_prelude
from figuration.fortspinnung.scale import degree_pc
from figuration.fortspinnung.slot_figure import CLASSIC, StepFigure
from figuration.fortspinnung.textures import LegTexture

_ENGINE: str = "descending_fifths"   # the wheel -- the tour's motor at both scales
_REGISTER: str = "low"
# The grand tour's stations as (scale degree, mode), ENDING ON THE DOMINANT:
# a major home tours vi -> ii -> V (A -> D -> G in C: itself a descending-
# fifths chain of keys), a minor home III -> iv -> v (C -> Dm -> Em in Am),
# each a single bend from the last. The journey stops on the dominant; home is
# never re-tonicised on the way -- it returns only at the PAC (the lock, in
# home, turns that final dominant into V7 of home). This is what makes the
# whole piece a single arrival ("no cadence but the PAC").
_MAJOR_TOUR: tuple[tuple[int, str], ...] = ((6, "minor"), (2, "minor"), (5, "major"))
_MINOR_TOUR: tuple[tuple[int, str], ...] = ((3, "major"), (4, "minor"), (5, "minor"))
# The slow-section figure (#0120 Cause 3, Tier 2): the 846 STRAIGHT-UP
# ARPEGGIO -- the figuration grammar's first contour family, three rising
# thirds -- in EIGHTHS on the metric-slot rider. Every cell's pitches follow
# its own chord, so adjacent cells differ with the harmony (the head's own
# 4-note arc here re-seated identically each chord and read as a stuck turn
# -- operator ear-verdict 2026-07-03: "nonsense at bars 9-15"). The harmony
# broadens with the figure: the chord lasts the figure's span.
_ARP_8THS: StepFigure = StepFigure(grain=Fraction(1, 8), notes=4, slots=True,
                                   moves=(20, 20, 20))
# The tour's per-section texture map (operator-approved 2026-07-03, finding
# #0120 Tier 1; figure column added by the Tier-2 slot rider): conversation ->
# stillness -> quicker conversation -> drive -> dissolution. One LegTexture
# per tour leg, the lock's last: the home leg keeps the invention
# solo-and-answer dialogue; the first station drops to the lead over a still
# floor, its line slowed to rising eighth-note arpeggios (846 in
# augmentation); the second trades again, quicker and with busier answers
# (each dialogue leg's swap phase is LEG-LOCAL -- it opens with a statement);
# the dominant leg drives over an arpeggiated bass and ACCELERATES -- the
# rising stride snapping to full running 16ths at the leg's midpoint; the
# lock liquidates -- the low voice settles onto the
# dominant pedal (octave-rocked, the harpsichord rule) and the final V7
# strips to the running line utterly alone before the PAC.
_TOUR_TEXTURES: tuple[LegTexture, ...] = (
    LegTexture(intensity="held", chords_per_lead=4),
    LegTexture(intensity="held", figure=_ARP_8THS),
    LegTexture(intensity="sparse", chords_per_lead=3),
    LegTexture(intensity="broken", figure=_ARP_8THS, accel_to=CLASSIC),
    LegTexture(intensity="held", solo_tail=1),
)


def grand_journey(home: Key) -> tuple[Key, ...]:
    """The full-length journey for ``home``: home, then the descending-fifths
    tour of its related keys ending on the DOMINANT (home does not recur -- the
    lock supplies its single return; see compile_prelude ``lock_key``)."""
    tour = _MAJOR_TOUR if home.mode == "major" else _MINOR_TOUR
    stations = tuple(Key(degree_pc(home.pc, home.mode, d), m) for d, m in tour)
    return (home, *stations)


def gated_head(*, journey: tuple[Key, ...], notes: int) -> HeadGesture:
    """The generated head that sings MOST STRONGLY across every key the journey
    visits: it must clear the gate in all of them, and among those the one whose
    weakest key has the highest (distinct + turns) margin -- a head that carries
    the whole tour, not one that just scrapes in. Throws when none does (L021:
    shorten the tour or change ``notes``, never weaken the gate)."""
    engine, reg = load_engine(_ENGINE), load_register(_REGISTER)
    keys = tuple(dict.fromkeys(journey))
    best: HeadGesture | None = None
    best_margin: int = -1
    for head in enumerate_heads(notes=notes):
        if good_keys(head=head, keys=keys, engine=engine, reg=reg) != keys:
            continue
        margin = min(m.distinct + m.direction_changes for m in
                     (walk_metrics(head=head, key=k, engine=engine, reg=reg) for k in keys))
        if margin > best_margin:
            best, best_margin = head, margin
    assert best is not None, (
        f"no {notes}-note head sings across the whole tour {keys} -- shorten the "
        f"tour or change the head length; never weaken the gate to admit one"
    )
    return best


def compose_full_prelude(
    *, home: Key, journey: tuple[Key, ...] | None = None, notes: int = 5,
    repeats: int = 3, final_repeats: int | None = 2, solo_chords: int = 3,
    textures: tuple[LegTexture, ...] | None = None, voiced: bool = True,
) -> tuple[list[PeriodEvent], tuple[PlanStep, ...], HeadGesture, Fraction]:
    """One full-length prelude: (events, plan, head, end-offset). The tour is
    ``grand_journey(home)`` unless a ``journey`` is given; the head is the
    strongest that sings across it AND its home (the PAC key); the plan bends
    every seam, spins each interior leg ``repeats`` times and the dominant
    approach ``final_repeats`` times, locks the doorstep in home and lands the
    single PAC. ``final_repeats`` (default 2) sizes the structural dominant --
    long enough to build, short enough not to dwell before the one arrival.
    ``textures`` (default the operator-approved ``_TOUR_TEXTURES`` map) gives
    each leg its own voice relationship -- a custom ``journey`` needs a map of
    matching length (one LegTexture per leg plus the lock). ``voiced`` (the
    grammar Step-0 spine, default on) deepens the held floors into the 846
    sustained dyad -- the latent inner line; False renders the bare-root
    floors of the pre-spine engine."""
    reg, lock = load_register(_REGISTER), load_ending_lock()
    tour = grand_journey(home) if journey is None else journey
    head = gated_head(journey=(*tour, home), notes=notes)  # home too: the PAC is in home
    plan = compile_prelude(
        journey=tour, engine=load_engine(_ENGINE), lock=lock, repeats=repeats,
        final_repeats=final_repeats, solo_chords=solo_chords, lock_key=home,
        textures=_TOUR_TEXTURES if textures is None else textures)
    events, end = render_prelude(plan=plan, head=head, reg=reg, base=Fraction(0),
                                 voiced=voiced)
    return events, plan, head, end
