"""Audition batch for PLANNED preludes (prelude_planner_design.md section 6).

One planned prelude per audition key: the head is drawn from the GENERATED
gated pool (section 10: enumerate + gate; mined is a subset), its journey is
its own outline blown up (section 4b), the head must sing in every key that
journey visits (section 10: per-head keys, softened to the journey), and the
compiled plan -- legs, bends, doorstep lock, arch, one PAC -- is executed.
Pure and deterministic (A005): head choice is even index spacing over the
gated pool, exactly the select_heads convention. Serialisation is the one
audition MIDI path (audition.events_to_midi_bytes)."""

from fractions import Fraction

from figuration.fortspinnung.audition import AUDITION_KEYS, BATCH_GAP, events_to_midi_bytes
from figuration.fortspinnung.engine import load_engine, load_register
from figuration.fortspinnung.events import PeriodEvent
from figuration.fortspinnung.head_gate import good_keys
from figuration.fortspinnung.head_space import enumerate_heads
from figuration.fortspinnung.heads import HeadGesture
from figuration.fortspinnung.journey import project_journey
from figuration.fortspinnung.keys import Key
from figuration.fortspinnung.plan import compile_prelude
from figuration.fortspinnung.plan_data import load_ending_lock
from figuration.fortspinnung.prelude import render_prelude

_ENGINE: str = "descending_fifths"   # the wheel -- the planner's default motor
_REGISTER: str = "low"


def journey_pool(*, home: Key, notes: int) -> list[HeadGesture]:
    """The generated heads that sing in ``home`` AND in every key their own
    projected journey visits (name-sorted enumeration order, A005). Throws at
    source when empty (L021): the gate/journey combination is infeasible for
    this key -- widen `notes`, never degrade."""
    engine, reg = load_engine(_ENGINE), load_register(_REGISTER)
    pool: list[HeadGesture] = []
    for head in enumerate_heads(notes=notes):
        journey = project_journey(head=head, home=home, reg=reg)
        keys = tuple(dict.fromkeys((home, *journey)))
        if good_keys(head=head, keys=keys, engine=engine, reg=reg) == keys:
            pool.append(head)
    assert pool, (
        f"no generated {notes}-note head passes the gate across its own journey "
        f"from key pc {home.pc} {home.mode} -- try another note count; never "
        f"weaken the gate here"
    )
    return pool


def planned_batch_events(
    *, notes: int = 5, repeats: int = 1, solo_chords: int = 3,
    chords_per_lead: int | None = 4,
) -> list[PeriodEvent]:
    """One planned prelude per audition key, concatenated. Heads spread across
    each key's gated pool by even index spacing (deterministic)."""
    engine, reg, lock = load_engine(_ENGINE), load_register(_REGISTER), load_ending_lock()
    events: list[PeriodEvent] = []
    t: Fraction = Fraction(0)
    last = len(AUDITION_KEYS) - 1
    for k, (key_pc, mode) in enumerate(AUDITION_KEYS):
        home = Key(key_pc, mode)
        pool = journey_pool(home=home, notes=notes)
        head = pool[round(k * (len(pool) - 1) / last)]
        plan = compile_prelude(
            journey=project_journey(head=head, home=home, reg=reg), engine=engine,
            lock=lock, repeats=repeats, solo_chords=solo_chords,
            dialogue=chords_per_lead is not None,
        )
        prelude, end = render_prelude(
            plan=plan, head=head, reg=reg, base=t, chords_per_lead=chords_per_lead)
        events.extend(prelude)
        t = end + BATCH_GAP
    return events


def planned_batch_bytes(
    *, notes: int = 5, repeats: int = 1, solo_chords: int = 3,
    chords_per_lead: int | None = 4,
) -> bytes:
    """The planned batch as audition MIDI bytes (harpsichord, two channels)."""
    return events_to_midi_bytes(planned_batch_events(
        notes=notes, repeats=repeats, solo_chords=solo_chords,
        chords_per_lead=chords_per_lead))
