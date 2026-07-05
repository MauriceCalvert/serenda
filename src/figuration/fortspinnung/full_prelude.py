"""Compose ONE full-length prelude (prelude_planner_design.md, the whole recipe
at piece scale). The journey is the wheel raised to the PIECE level -- a
descending-fifths tour of the home's related keys that leaves and returns
(section 9: the same shape at every zoom level) -- so the piece modulates
through several keys, spins each, and still arrives home exactly once (the
single PAC; no interior cadence anywhere). The head must sing across every key
the tour visits (the section-10 gate), which -- unlike blanket robustness --
is asked only of the keys THIS journey needs (section 10's per-head verdict).
Each leg carries its own texture (finding #0120 Tier 1, the operator-approved
map): conversation -> stillness -> quicker conversation -> drive -> the
liquidated lock, so no two adjacent sections share a voice relationship and
the ending dissolves instead of merely stopping.

The recipe -- engine, register, the major/minor grand tours, and the per-leg
texture map -- is DATA now (A003, ``forms.yaml``, loaded via
``forms_recipe.PreludeForm``); the ``grand`` form reproduces the shipped constants
byte-for-byte. That data file is the seam new genres and within-genre variety
hang off (prelude_refactor_plan.md S6): a different form is a different piece
with no code change.
"""

import random
from fractions import Fraction

from figuration.fortspinnung.engine import EngineStep, load_engine, load_register
from figuration.fortspinnung.events import PeriodEvent
from figuration.fortspinnung.forms_load import load_form
from figuration.fortspinnung.forms_recipe import PreludeForm
from figuration.fortspinnung.head_gate import good_keys, moves, walk_metrics
from figuration.fortspinnung.head_space import enumerate_heads
from figuration.fortspinnung.heads import HeadGesture
from figuration.fortspinnung.keys import Key
from figuration.fortspinnung.plan import PlanStep, compile_prelude
from figuration.fortspinnung.plan_data import load_ending_lock
from figuration.fortspinnung.prelude import climax_span, render_prelude
from figuration.fortspinnung.scale import degree_pc
from figuration.fortspinnung.textures import LegTexture

# The default recipe: the operator-approved #0120 Tier-1 full-length tour,
# byte-identical to the pre-migration Python constants (forms.yaml ``grand``).
_DEFAULT_FORM: str = "grand"
# The soprano's climb (semitones) across a dominant-pedal build: the 846 climax's
# rising upper voices over the held low pedal. It also de-loops the pedal (a
# static long pedal repeats its V/I figure and trips the repetition gate).
_PEDAL_BUILD_RISE: int = 9


def _lengthen_pedal(lock: tuple[EngineStep, ...], oscillations: int) -> tuple[EngineStep, ...]:
    """The doorstep lock stretched to ``oscillations`` V7<->I6/4 swings over the
    dominant pedal -- the BWV 846 climax build (operator 2026-07-04): a longer
    prolonged home dominant tenses the ear before the single PAC. The lock is
    ``[V7, I6/4]`` repeated then a closing V7 (engines.yaml ``ending.lock``, the
    846 device); repeating its body lengthens the pedal without touching its
    harmony. Defensive: the lock must be exactly that alternation."""
    assert oscillations >= 1, f"the dominant pedal needs >= 1 oscillation, got {oscillations}"
    assert len(lock) >= 3 and len(lock) % 2 == 1, (
        f"the dominant-pedal lock must be an odd V7/I6-4 alternation, got {len(lock)} steps"
    )
    assert all(s == lock[0] for s in lock[0::2]) and all(s == lock[1] for s in lock[1::2]), (
        "the lock must alternate one V7 step with one I6/4 step to be lengthenable"
    )
    return lock[:2] * oscillations + (lock[0],)


def grand_journey(home: Key, form: PreludeForm | None = None) -> tuple[Key, ...]:
    """The full-length journey for ``home`` under ``form`` (default ``grand``):
    home, then the descending-fifths tour of its related keys ending on the
    DOMINANT (home does not recur -- the lock supplies its single return; see
    compile_prelude ``lock_key``). The tour's stations are the form's
    major_tour / minor_tour, each a single bend from the last."""
    recipe = load_form(_DEFAULT_FORM) if form is None else form
    stations = tuple(Key(degree_pc(home.pc, home.mode, d), m) for d, m in recipe.tour(home.mode))
    return (home, *stations)


def gated_head(
    *, journey: tuple[Key, ...], notes: int, form: PreludeForm | None = None,
    register: str | None = None, seed: int | None = None,
) -> HeadGesture:
    """The generated head that sings MOST STRONGLY across every key the journey
    visits: it must clear the gate in all of them, and among those the one whose
    weakest key has the highest (distinct + turns) margin -- a head that carries
    the whole tour, not one that just scrapes in. Throws when none does (L021:
    shorten the tour or change ``notes``, never weaken the gate).

    The head is judged the way the FORM RENDERS it (finding #0125): the form's
    ``head_riders`` are every rider its legs use, and a candidate must SING (the
    full gate) under the WIDEST rider -- the expanded legs -- AND at least MOVE
    (turn, never re-strike; narrow is fine) under each narrower rider -- the
    contracted legs. So a mixed form (wide static legs + narrow dialogue legs)
    can only pick a head that reads as a leaping Kopfmotiv on the static legs
    yet still moves on the classic surface, never one that collapses to a
    one-pitch tremolo (operator 2026-07-04). ``grand`` (a single classic rider)
    reduces to the old stepwise gate, byte-identical."""
    recipe = load_form(_DEFAULT_FORM) if form is None else form
    engine = load_engine(recipe.engine)
    reg = load_register(recipe.register if register is None else register)
    riders = recipe.head_riders()
    widest = max(riders, key=lambda r: (r.slots, r.gain))   # slots beats classic; higher gain wins
    narrower = tuple(r for r in riders if (r.slots, r.gain) != (widest.slots, widest.gain))
    keys = tuple(dict.fromkeys(journey))
    passing: list[tuple[int, HeadGesture]] = []
    for head in enumerate_heads(notes=notes, leaps=widest.slots):
        if good_keys(head=head, keys=keys, engine=engine, reg=reg, fig=widest) != keys:
            continue
        if any(not moves(walk_metrics(head=head, key=k, engine=engine, reg=reg, fig=r))
               for r in narrower for k in keys):
            continue
        margin = min(m.distinct + m.direction_changes for m in
                     (walk_metrics(head=head, key=k, engine=engine, reg=reg, fig=widest) for k in keys))
        passing.append((margin, head))
    assert passing, (
        f"no {notes}-note head sings across the whole tour {keys} under the "
        f"{'magnitude' if widest.slots else 'classic'} rider while still moving on "
        f"{len(narrower)} narrower rider(s) -- shorten the tour or change the head "
        f"length; never weaken the gate to admit one"
    )
    if seed is None:
        return max(passing, key=lambda mh: mh[0])[1]
    # Seed-driven variety (operator ruling 2026-07-05): pick among ALL gate-passing
    # heads -- every one SINGS across the whole tour -- ordered deterministically,
    # so a different seed is a genuinely different (still gate-clean) prelude rather
    # than a re-render of the same notes. A005: seeded, deterministic per seed (the
    # planner's variety draw). Also breaks the best-margin Goodhart family (#0125).
    ordered = [h for _m, h in sorted(passing, key=lambda mh: (-mh[0], mh[1].name))]
    return random.Random(seed).choice(ordered)


def compose_full_prelude(
    *, home: Key, journey: tuple[Key, ...] | None = None, notes: int = 5,
    repeats: int = 3, final_repeats: int | None = 2, solo_chords: int = 3,
    textures: tuple[LegTexture, ...] | None = None, voiced: bool = True,
    form: PreludeForm | None = None, head: HeadGesture | None = None,
    bass_climax: bool = False, applied: bool = False, register: str | None = None,
    seed: int | None = None,
) -> tuple[list[PeriodEvent], tuple[PlanStep, ...], HeadGesture, Fraction]:
    """One full-length prelude: (events, plan, head, end-offset). The recipe is
    ``form`` (default the ``grand`` form from forms.yaml -- engine, register,
    tours and texture map). The tour is ``grand_journey(home, form)`` unless a
    ``journey`` is given; the head is the strongest that sings across it AND its
    home (the PAC key); the plan bends every seam, spins each interior leg
    ``repeats`` times and the dominant approach ``final_repeats`` times, locks
    the doorstep in home and lands the single PAC. ``final_repeats`` (default 2)
    sizes the structural dominant -- long enough to build, short enough not to
    dwell before the one arrival. ``textures`` (default the form's map) gives
    each leg its own voice relationship -- a custom ``journey`` needs a map of
    matching length (one LegTexture per leg plus the lock). ``voiced`` (the
    grammar Step-0 spine, default on) deepens the held floors into the 846
    sustained dyad -- the latent inner line; False renders the bare-root floors
    of the pre-spine engine. ``head`` overrides the gate (default None = the
    strongest gated head): a caller may supply its own head -- e.g. a leaping
    head the magnitude rider draws real character from, which the generated
    5^(N-1) space (all-stepwise by construction) cannot provide. ``bass_climax``
    (default False = byte-identical; fix A) widens the span toward the dominant
    by transferring the interior bass down an octave across the climax build
    (prelude_refactor_plan.md S12; see prelude.render_prelude). ``register``
    (default None = the form's register) overrides the register the whole engine
    composes in -- the head is RE-GATED on it and the figure renders in it, so the
    engine genuinely rewrites the prelude at the new register (the operator's
    target tessiture, engines.yaml ``concert``), not a byte-shifted copy."""
    recipe = load_form(_DEFAULT_FORM) if form is None else form
    reg = load_register(recipe.register if register is None else register)
    lock = load_ending_lock()
    if recipe.pedal is not None:
        lock = _lengthen_pedal(lock, recipe.pedal)   # the 846 climax build (form-specific)
    tour = grand_journey(home, recipe) if journey is None else journey
    # home too: the PAC is in home. A caller-supplied head bypasses the gate.
    chosen: HeadGesture = (
        gated_head(journey=(*tour, home), notes=notes, form=recipe,
                   register=register, seed=seed)
        if head is None else head)
    plan = compile_prelude(
        journey=tour, engine=load_engine(recipe.engine), lock=lock, repeats=repeats,
        final_repeats=final_repeats, solo_chords=solo_chords, lock_key=home,
        textures=recipe.textures if textures is None else textures, applied=applied,
        seed=seed)
    ramp = None if recipe.pedal is None else (len(lock), _PEDAL_BUILD_RISE)
    events, end = render_prelude(plan=plan, head=chosen, reg=reg, base=Fraction(0),
                                 voiced=voiced, climax=climax_span(plan, len(lock)),
                                 pedal_ramp=ramp, cadence=recipe.pedal is not None,
                                 bass_climax=bass_climax)
    return events, plan, chosen, end
