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

from figuration.fortspinnung.engine_library import EngineStep, load_engine, load_register
from figuration.fortspinnung.events import PeriodEvent
from figuration.fortspinnung.forms_load import load_form
from figuration.fortspinnung.forms_recipe import PreludeForm
from figuration.fortspinnung.head_gate import (
    DISTINCT_FLOOR,
    moves,
    passes_gate,
    walk_metrics,
)
from figuration.fortspinnung.head_space import enumerate_heads
from figuration.fortspinnung.heads import HeadGesture, leaping_head
from figuration.fortspinnung.keys import Key
from figuration.fortspinnung.period_cadence import close_end
from figuration.fortspinnung.plan import PlanStep, compile_prelude, compile_vordersatz
from figuration.fortspinnung.plan_data import load_ending_lock
from figuration.fortspinnung.prelude import climax_span, step_spans
from figuration.fortspinnung.textures import LegTexture
from figuration.fortspinnung.tower import TowerPlan, render_full_prelude

# The default recipe: the operator-approved #0120 Tier-1 full-length tour,
# byte-identical to the pre-migration Python constants (forms.yaml ``grand``).
_DEFAULT_FORM: str = "grand"
# The Vordersatz bass density: the fore-statement's low voice ARPEGGIATES the
# root chord (root seat first -- the foundation on the downbeat -- then the
# descending broken chord), so the bass is both planted and living. Not ``held``:
# the operator's fortspinnung bass is arpeggiated, not a sustained pedal (the
# arpeggio/bass-lead identity survives the fore-statement, 2026-07-08). A VERTICAL
# fill (a struck triad) is impossible here: a voice is strictly monophonic (D008),
# so a 3-note chord is 3 voices by definition -- out of scope for the 2-voice model.
_VORDERSATZ_BASS_INTENSITY: str = "broken"
# The soprano states the subject ALONE for this many opening chords before the
# bass enters on the tonic (operator 2026-07-08: "the soprano should state the
# subject solo"). One chord = one full statement of the Kopfmotiv (the head rides
# one chord). 0 would open with both voices (the bass on the downbeat).
_VORDERSATZ_SOLO_CHORDS: int = 1
# The soprano's climb (semitones) across a dominant-pedal build: the 846 climax's
# rising upper voices over the held low pedal. It also de-loops the pedal (a
# static long pedal repeats its V/I figure and trips the repetition gate).
# Lowered 9 -> 6 (operator harshness ruling 2026-07-05 late, with the concert
# register recalibration): anchor + rise + the head's reach must stay at or
# under C6 (84) -- rise 9 pushed the build's peak to G6, over the instrument's
# compass (finding 0130) and into the glassy top octave.
_PEDAL_BUILD_RISE: int = 6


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
    return recipe.journey(home)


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
    reduces to the old stepwise gate, byte-identical.

    With PER-LEG engines (root (i)) the gate judges each key under the engine
    its leg actually rides -- score = render, the same principle as the riders:
    tour position i pairs with ``leg_engines[i]``; the appended PAC home (the
    last journey entry, past the tour) is judged under the form's default
    engine. A uniform form (every leg the default) reduces to the old
    key-only gate, byte-identical."""
    recipe = load_form(_DEFAULT_FORM) if form is None else form
    reg = load_register(recipe.register if register is None else register)
    riders = recipe.head_riders()
    widest = max(riders, key=lambda r: (r.slots, r.gain))   # slots beats classic; higher gain wins
    narrower = tuple(r for r in riders if (r.slots, r.gain) != (widest.slots, widest.gain))
    assert len(journey) == len(recipe.leg_engines), (
        f"gated_head expects the tour plus the appended PAC home "
        f"({len(recipe.leg_engines)} positions for form {recipe.name!r}), "
        f"got a {len(journey)}-key journey"
    )
    engines = tuple(load_engine(n) for n in recipe.leg_engines[:-1]) + (
        load_engine(recipe.engine),)
    pairs = tuple(dict.fromkeys(zip(journey, engines)))
    band = recipe.head_top_band
    dband = recipe.head_distinct_band
    # A density band REPLACES the global distinct floor (the banded form owns
    # its calibration -- the 2026-07-06 calm verdict); its hi bounds the
    # busiest key, so no seed composes twice the reference's busy-ness.
    dfloor = DISTINCT_FLOOR if dband is None else dband[0]
    passing: list[tuple[int, HeadGesture]] = []
    for head in enumerate_heads(notes=notes, leaps=widest.slots):
        ms = [walk_metrics(head=head, key=k, engine=e, reg=reg, fig=widest)
              for k, e in pairs]
        if not all(passes_gate(m, distinct_floor=dfloor) for m in ms):
            continue
        if dband is not None and max(m.distinct for m in ms) > dband[1]:
            continue
        # The tessitura band (head_top_band; operator ruling: targets the
        # engine composes toward): the head's HIGHEST bar-1 reach across the
        # tour's keys -- the number that sets the piece's ceiling and the
        # climax peak (anchor + pedal rise + top offset) -- must land inside
        # the band. A SELECTION among heads, never a clamp on notes.
        if band is not None and not (
                band[0] <= max(m.top for m in ms) - reg.soprano_anchor <= band[1]):
            continue
        if any(not moves(walk_metrics(head=head, key=k, engine=e, reg=reg, fig=r))
               for r in narrower for k, e in pairs):
            continue
        margin = min(m.distinct + m.direction_changes for m in ms)
        passing.append((margin, head))
    assert passing, (
        f"no {notes}-note head sings across the whole tour "
        f"{[(k, e.name) for k, e in pairs]} under the "
        f"{'magnitude' if widest.slots else 'classic'} rider"
        + (f" inside the top band {band}" if band is not None else "")
        + (f" and the density band {dband}" if dband is not None else "")
        + f" while still moving on {len(narrower)} narrower rider(s) -- shorten "
        f"the tour, change the head length or a leg's engine, or widen a "
        f"band; never weaken the gate to admit one"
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


def plan_full_prelude(
    *, home: Key, journey: tuple[Key, ...] | None = None, notes: int | None = None,
    repeats: int = 3, final_repeats: int | None = 2, solo_chords: int = 3,
    textures: tuple[LegTexture, ...] | None = None, voiced: bool = True,
    form: PreludeForm | None = None, head: HeadGesture | None = None,
    bass_climax: bool = False, applied: bool = False, register: str | None = None,
    seed: int | None = None, bass_idiom: str = "none",
) -> TowerPlan:
    """The tower's PLAN half: the whole prelude as a ``TowerPlan`` -- the PlanStep
    stream (form/lock/tour/gated-head/compile, the Vordersatz prepended so every
    arch/climax/lock index spans the full piece), the render knobs the plan phase
    decides, and the timing on the shared ``step_spans`` clock -- built WITHOUT
    rendering a note. ``end`` comes from ``close_end`` (the plan-derived close span),
    so the registry can size and grid the piece from this cheap object and only
    render_body renders. Same knobs as ``compose_full_prelude``; see it for the
    per-argument contract."""
    recipe = load_form(_DEFAULT_FORM) if form is None else form
    reg = load_register(recipe.register if register is None else register)
    lock = load_ending_lock()
    if recipe.pedal is not None:
        lock = _lengthen_pedal(lock, recipe.pedal)   # the 846 climax build (form-specific)
    tour = grand_journey(home, recipe) if journey is None else journey
    # The Kopfmotiv length is the form's (``kopfmotiv_notes``) unless the caller
    # overrides it -- ALSO the base harmonic rhythm (each chord spans one figure).
    n_notes: int = recipe.kopfmotiv_notes if notes is None else notes
    # home too: the PAC is in home. A caller-supplied head bypasses the gate.
    chosen: HeadGesture = (
        gated_head(journey=(*tour, home), notes=n_notes, form=recipe,
                   register=register, seed=seed)
        if head is None else head)
    plan = compile_prelude(
        journey=tour, engine=load_engine(recipe.engine), lock=lock, repeats=repeats,
        final_repeats=final_repeats,
        # A Vordersatz plants the bass from beat 1, so it REPLACES the bassless
        # opening solo flourish -- the wheel then opens accompanied (solo 0).
        solo_chords=0 if recipe.vordersatz is not None else solo_chords, lock_key=home,
        textures=recipe.textures if textures is None else textures, applied=applied,
        seed=seed,
        # root (i): each journey leg rides its own motor (the form's per-leg
        # engine: overrides; the lock's trailing entry is not a journey leg).
        leg_engines=tuple(load_engine(n) for n in recipe.leg_engines[:len(tour)]))
    vlen: int = 0
    if recipe.vordersatz is not None:
        vsteps = compile_vordersatz(
            home=home, engine=load_engine(recipe.vordersatz),
            intensity=_VORDERSATZ_BASS_INTENSITY, solo=_VORDERSATZ_SOLO_CHORDS)
        vlen = len(vsteps)
        plan = vsteps + plan
    # The one clock (step_spans) and its running-sum onsets, over the FULL plan
    # (Vordersatz + spin + lock); the executor and the grid share them.
    spans: tuple[Fraction, ...] = step_spans(plan, chosen)
    onsets: list[Fraction] = []
    t: Fraction = Fraction(0)
    for s in spans:
        onsets.append(t)
        t += s
    cadence: bool = recipe.pedal is not None
    # The Rameau pedal_leap low carrier's wide-leap head (heads.leaping_head), or
    # None when the idiom is off (default) -- then the tower is byte-identical. The
    # leap head shares ``chosen``'s notes/rhythm, so it changes no timing (spans).
    assert bass_idiom in ("none", "pedal_leap"), (
        f"bass_idiom must be 'none' or 'pedal_leap', got {bass_idiom!r}"
    )
    leap_head: HeadGesture | None = (
        leaping_head(chosen, reg) if bass_idiom == "pedal_leap" else None)
    return TowerPlan(
        plan=plan, head=chosen, reg=reg, voiced=voiced,
        climax=climax_span(plan, len(lock)),
        pedal_ramp=None if recipe.pedal is None else (len(lock), _PEDAL_BUILD_RISE),
        cadence=cadence, bass_climax=bass_climax, vlen=vlen,
        fill_level=recipe.vordersatz_fill, spans=spans, onsets=tuple(onsets),
        end=close_end(t=t, cadence=cadence), leap_head=leap_head)


def compose_full_prelude(
    *, home: Key, journey: tuple[Key, ...] | None = None, notes: int | None = None,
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
    tp: TowerPlan = plan_full_prelude(
        home=home, journey=journey, notes=notes, repeats=repeats,
        final_repeats=final_repeats, solo_chords=solo_chords, textures=textures,
        voiced=voiced, form=form, head=head, bass_climax=bass_climax,
        applied=applied, register=register, seed=seed)
    return render_full_prelude(tp), tp.plan, tp.head, tp.end
