"""#0121 Engines 1-2. Technical: the walking bass moves predominantly by
step, never leaps to a non-chord tone, and each chord's last note sits
within a step of the next chord's first (a genuine continuo approach) --
REJECT fixture: the in-place ``broken`` arpeggio, whose chord-ends ignore
their successor; the pulse re-strikes ONE pitch three times (reject: a
single ``held`` sustain); the ornament is a written lower mordent (main,
diatonic step below, main) then a sustain (reject: bare held). All modes are
deterministic (A005). Musical: the shipped map wires ornament / walking /
pulse per leg; the register law caps the walk strictly below the figure's
floor; an engine offered to a dialogue follower throws."""

from fractions import Fraction

import pytest

from figuration.fortspinnung.bass_engines import _seat, render_accompaniment
from figuration.fortspinnung.engine_library import load_register
from figuration.fortspinnung.full_prelude import compose_full_prelude
from figuration.fortspinnung.keys import Key
from figuration.fortspinnung.textures import LegTexture

_REG = load_register("low")
_SPAN = Fraction(7, 16)
_FLOOR = _REG.soprano_anchor - _REG.ladder_half
# the C wheel as (pcs, root): C F B(o) Em Am Dm G C
_WHEEL = [({0, 4, 7}, 0), ({5, 9, 0}, 5), ({11, 2, 5}, 11), ({4, 7, 11}, 4),
          ({9, 0, 4}, 9), ({2, 5, 9}, 2), ({7, 11, 2}, 7), ({0, 4, 7}, 0)]


def _run(intensity: str, lead: list[int] | None = None):
    """Drive one wheel lap; the default lead is STATIC (67 throughout), so
    the walking engine's D013 veto is inert and the walk shape is pure."""
    events, walk = [], None
    t = Fraction(0)
    mids = lead if lead is not None else [67] * 7
    for j, (pcs, root) in enumerate(_WHEEL):
        nxt = _WHEEL[j + 1][1] if j + 1 < len(_WHEEL) else None
        ev, walk = render_accompaniment(
            intensity=intensity, pcs=frozenset(pcs), root_pc=root, reg=_REG,
            onset=t, span=_SPAN, key_pc=0, mode="major", next_bass_pc=nxt,
            prev_walk=walk, lead_mids=mids, lead_durs=[Fraction(1, 16)] * 7)
        events.extend(ev)
        t += _SPAN
    return events


def check_walking_bass_steps_and_arrives() -> None:
    """A directed line: four notes a chord, predominantly stepwise, chord
    boundaries at most a consonant fourth (chord tone to next seat) and
    mostly a step; the broken arpeggio is the reject fixture (its chord-ends
    ignore the successor). All rungs stay under the figure's floor."""
    ev = _run("walking")
    assert ev == _run("walking") and len(ev) == 4 * len(_WHEEL)
    deltas = [b.midi - a.midi for a, b in zip(ev, ev[1:])]
    assert all(abs(d) <= 5 for d in deltas), f"the walk leaps wide: {deltas}"
    # "predominantly by step" (the finding's criterion): a strict majority of
    # moves are seconds; the rest are consonant chord-tone skips -- the mixed
    # step-and-skip gait of 926's ACTIVE bass, not an unbroken scale.
    assert sum(1 for d in deltas if abs(d) <= 2) * 2 > len(deltas), (
        f"not predominantly stepwise: {deltas}"
    )
    assert all(e.midi < _FLOOR for e in ev), "the walk crossed the figure floor"
    bounds = [abs(ev[4 * (j + 1)].midi - ev[4 * j + 3].midi) for j in range(len(_WHEEL) - 1)]
    assert all(g <= 5 for g in bounds) and sum(1 for g in bounds if g <= 2) * 2 >= len(bounds), (
        f"chord departures too wide: {bounds}"
    )
    br = _run("broken")
    misses = sum(1 for j in range(len(_WHEEL) - 1)
                 if abs(br[3 * (j + 1)].midi - br[3 * j + 2].midi) > 2)
    assert misses > 0, "broken unexpectedly approaches its successor -- dead fixture"


def check_pulse_restrikes_one_pitch() -> None:
    """Three re-strikes of one pitch per chord (the drum bass); ``held`` is
    the reject fixture: a single sustained note."""
    ev = _run("pulse")
    for j in range(len(_WHEEL)):
        chunk = ev[3 * j: 3 * j + 3]
        assert len(chunk) == 3 and len({e.midi for e in chunk}) == 1, f"chord {j}: {chunk}"
    assert len(_run("held")) == len(_WHEEL), "held must stay one sustain per chord"


def check_ornament_is_a_lower_mordent_then_sustain() -> None:
    """Main, a diatonic step below, main-sustained -- the 926 living drone;
    bare ``held`` (no ornament) is the reject fixture."""
    ev = _run("ornament")
    held = _run("held")
    for j in range(len(_WHEEL)):
        m, lo, sus = ev[3 * j: 3 * j + 3]
        assert m.midi == sus.midi and 1 <= m.midi - lo.midi <= 2, f"chord {j} mordent wrong"
        assert m.duration == lo.duration == Fraction(1, 16)
        assert sus.duration == _SPAN - Fraction(2, 16)
        assert held[j].duration == _SPAN, "held must not carry the mordent"


def check_walk_vetoes_parallel_perfects() -> None:
    """D013: a lead descending in octaves with the greedy walk forces the
    veto to pick the next-best move -- the static-lead walk (no possible
    parallels) is the falsifying contrast: the two walks must differ."""
    down = [60, 60, 59, 59, 55, 52, 52]   # tracks the greedy walk's descent in octaves
    assert _run("walking", lead=down) != _run("walking"), (
        "the parallel veto never fired against an octave-tracking lead"
    )


def check_engines_are_static_only_and_wired_in_the_map() -> None:
    """A dialogue follower may not take an engine (throws); the shipped map
    selects ornament / walking / pulse on its static legs, and the lock winds
    down across ~4 bars -- nine steps, pulsing then EASING to the sustained
    dyad at its midpoint (settle_to; operator ruling 2026-07-03: two bars
    prepared the cadence too swiftly)."""
    with pytest.raises(AssertionError, match="dialogue follower"):
        LegTexture(intensity="walking", chords_per_lead=4)
    _, plan, _, _ = compose_full_prelude(home=Key(0, "major"), notes=5, repeats=2)
    kinds = {ps.intensity for ps in plan if ps.lead_high is None}
    assert {"ornament", "walking", "pulse"} <= kinds, f"map lost the engines: {kinds}"
    lock = plan[-9:]
    assert [ps.intensity for ps in lock] == ["pulse"] * 4 + ["held"] * 5, (
        f"the lock must pulse then settle to the dyad: {[ps.intensity for ps in lock]}"
    )
    assert lock[-1].solo, "the final doorstep chord stays lead-alone"


# --- #0126: walking bass seats a chord root off the harmonic-minor ladder ----

def check_walking_bass_seats_natural_minor_bvii() -> None:
    """#0126 repro: a walking leg in A minor aimed at the descending-fifths
    engine's bVII (G major, root pc 7 -- a NATURAL-minor subtonic, absent from
    the HARMONIC-minor ladder) used to assert in ``_seat``. The ladder now
    carries the actual chord root, so the line renders and the seat sounds a
    real G (pc 7), never a substituted scale tone (G#, pc 8)."""
    ev, _walk = render_accompaniment(
        intensity="walking", pcs=frozenset({7, 11, 2}), root_pc=7, reg=_REG,
        onset=Fraction(0), span=_SPAN, key_pc=9, mode="minor",
        next_bass_pc=0, prev_walk=None,
        lead_mids=[84] * 7, lead_durs=[Fraction(1, 16)] * 7)
    assert len(ev) == 4, f"walking must emit four notes, got {len(ev)}"
    assert ev[0].midi % 12 == 7, (
        f"the seat must sound the bVII root G (pc 7), not a scale tone: {ev[0].midi}"
    )
    assert all(e.midi < _FLOOR for e in ev), "the minor walk crossed the figure floor"


def check_seat_rejects_pc_absent_from_ladder() -> None:
    """The seat guard is preserved (falsifiable): a pc that is neither a scale
    tone nor a supplied chord tone has no rung and must still throw -- the walk
    can never seat a pitch the ladder does not carry."""
    with pytest.raises(AssertionError, match="no rung on the ladder"):
        _seat([60, 64, 67], 1, 60)   # ladder pcs {0,4,7}; pc 1 (C#) is absent