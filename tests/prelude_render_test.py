"""The planned-prelude executor and the planner audition batch
(docs/Tier4_Specs/prelude_planner.md). Technical: the rendered stream crosses
the key seam (the new note sounds only after the bend) and ends on the single
held-tonic PAC. Musical negative: forcing the arch flat changes the bytes --
an inert intensity knob trips it. The batch is deterministic (A005)."""

from dataclasses import replace
from fractions import Fraction

from figuration.fortspinnung.audition import events_to_midi_bytes
from figuration.fortspinnung.engine import load_engine, load_register
from figuration.fortspinnung.head_space import enumerate_heads
from figuration.fortspinnung.journey import project_journey
from figuration.fortspinnung.keys import Key
from figuration.fortspinnung.plan import compile_prelude
from figuration.fortspinnung.plan_data import load_ending_lock
from figuration.fortspinnung.planner_audition import planned_batch_events
from figuration.fortspinnung.prelude import render_prelude

_ENGINE = load_engine("descending_fifths")
_REG = load_register("low")
_LOCK = load_ending_lock()
_C = Key(0, "major")
_FSHARP = 6  # the one new note of C -> G (design section 4e)


def _fifth_head():
    return next(h for h in enumerate_heads(notes=5)
                if h.intervals_raw == (-10, 10, -10, 10))


def _plan_and_span():
    head = _fifth_head()
    journey = project_journey(head=head, home=_C, reg=_REG)
    assert journey == (_C, Key(7, "major"), _C), "fixture head must project C-G-C"
    plan = compile_prelude(journey=journey, engine=_ENGINE, lock=_LOCK, solo_chords=3)
    return head, plan, sum(head.rhythm, Fraction(0))


def check_render_crosses_the_seam_and_arrives_once() -> None:
    """The new key's note (F#) sounds only from the bend onward; the stream's
    final events are the held home tonic in both voices -- the single PAC."""
    head, plan, span = _plan_and_span()
    events, end = render_prelude(plan=plan, head=head, reg=_REG, base=Fraction(0),
                                 chords_per_lead=4)
    seam = min(i for i, ps in enumerate(plan) if ps.key_pc == 7)
    before = [e for e in events if e.onset < seam * span]
    after = [e for e in events if e.onset >= seam * span]
    assert all(e.midi % 12 != _FSHARP for e in before), "F# before the bend"
    assert any(e.midi % 12 == _FSHARP for e in after), "the bend never sounds F#"
    close = sorted(events, key=lambda e: e.onset)[-2:]
    assert {e.voice for e in close} == {0, 1} and {e.midi % 12 for e in close} == {0}, (
        f"the piece must end on the held home tonic in both voices, got {close}"
    )
    assert all(e.onset + e.duration <= end for e in events)


def check_flattened_arch_changes_the_bytes() -> None:
    """Falsifiability of the arch: the same plan with every intensity forced
    to held must render different bytes -- otherwise the knob is inert."""
    head, plan, _ = _plan_and_span()
    arched, _ = render_prelude(plan=plan, head=head, reg=_REG, base=Fraction(0),
                               chords_per_lead=4)
    flat_plan = tuple(replace(ps, intensity="held") for ps in plan)
    flat, _ = render_prelude(plan=flat_plan, head=head, reg=_REG, base=Fraction(0),
                             chords_per_lead=4)
    assert events_to_midi_bytes(arched) != events_to_midi_bytes(flat), (
        "the intensity arch renders identically to flat -- the knob is inert"
    )


def check_planner_batch_is_deterministic_and_opens_solo() -> None:
    """The audition batch: two runs byte-identical (A005); the low voice
    enters strictly after the soprano (the solo opening rides the dialogue)."""
    a = planned_batch_events(notes=5)
    assert a == planned_batch_events(notes=5), "the planner batch is not deterministic"
    hi = min(e.onset for e in a if e.voice == 0)
    lo = min(e.onset for e in a if e.voice == 1)
    assert lo > hi, f"the planned prelude must open with the soprano alone ({hi} vs {lo})"
