"""Behaviour guard for the Fortspinnung engine library (S2 Step 4).

The engine model grew from a single root-position wheel to a small library, each
engine grounded in a dissected bach.db exemplar (see engines.yaml,
docs/Tier3_Design/bach_prelude_grammar.md). These checks pin the new behaviour:
the pinned-bass / ``follow`` engine steps (descending_step, pedal_point), the
solo opening, the EngineStep YAML parser's falsifiability, and that every engine
renders pairwise-distinct music. The S1 byte-identity guard lives in
``fortspinnung_reproduction_test.py``.
"""

from fractions import Fraction

import pytest

from figuration.fortspinnung.audition import (
    batch_events,
    batch_midi_bytes,
    production_allowed,
)
from figuration.fortspinnung.engine import load_engine, load_register
from figuration.fortspinnung.heads import select_heads
from figuration.fortspinnung.period import render_period
from figuration.fortspinnung.scale import step_below


def _prelude_bases(events: list) -> list[Fraction]:
    """The start offset of each prelude in a batch: a block boundary is a gap of
    >= 1/2 whole note with nothing sounding (the batch inter-prelude rest is 1)."""
    evs = sorted(events, key=lambda e: e.onset)
    bases: list[Fraction] = [evs[0].onset]
    frontier: Fraction = evs[0].onset + evs[0].duration
    for e in evs[1:]:
        if e.onset - frontier >= Fraction(1, 2):
            bases.append(e.onset)
        frontier = max(frontier, e.onset + e.duration)
    return bases


def check_solo_opening_delays_the_second_voice() -> None:
    """The Bach opening (operator 2026-07-02): with ``solo_chords=N`` the second
    voice is tacet through the first N chords of EVERY prelude and -- in dialogue
    mode -- enters by TAKING OVER the running figure (its first note is a 16th).
    Falsifiable: an inert knob leaves voice 1 sounding from onset 0 (as
    solo_chords=0 does)."""
    allowed = production_allowed()
    solo = batch_events(allowed_notes=allowed, chords_per_lead=4, follower="held", solo_chords=4)
    bases = _prelude_bases(solo)
    assert len(bases) >= 2, f"expected a multi-prelude batch, found {len(bases)} block(s)"
    for base, nxt in zip(bases, bases[1:] + [None]):
        blk = [e for e in solo if base <= e.onset and (nxt is None or e.onset < nxt)]
        v1 = sorted((e for e in blk if e.voice == 1), key=lambda e: e.onset)
        assert v1, "the second voice must enter after the solo"
        assert v1[0].onset > base, f"solo_chords=4 but voice 1 sounds at the prelude start {base}"
        assert v1[0].duration == Fraction(1, 16), (
            "the second voice must enter by taking over the running figure (a 16th), "
            f"got duration {v1[0].duration}"
        )
        v0_before = [e for e in blk if e.voice == 0 and e.onset < v1[0].onset]
        assert len(v0_before) >= 4, "the solo flourish must precede the second voice's entry"
    none_solo = batch_events(allowed_notes=allowed, chords_per_lead=4, follower="held", solo_chords=0)
    assert min(e.onset for e in none_solo if e.voice == 1) == Fraction(0), (
        "solo_chords=0 must leave the second voice sounding from the start"
    )
    static = batch_events(allowed_notes=allowed, bass_intensity="broken", solo_chords=4)
    assert min(e.onset for e in static if e.voice == 1) > Fraction(0), (
        "static solo opening: the bass must enter only after the solo chords"
    )


def check_engine_step_parser_rejects_faulty_yaml() -> None:
    """Validator falsifiability: the engine-step parser must reject malformed
    circle entries (external YAML is assumed faulty)."""
    from figuration.fortspinnung.engine import _parse_step
    step = _parse_step("t", {"chord": 5, "bass": 7, "follow": True})
    assert step.degree == 5 and step.bass == 7 and step.follow
    assert _parse_step("t", {"chord": 5}).bass is None
    assert _parse_step("t", 3) == _parse_step("t", {"chord": 3})
    for bad in (0, 8, "V", {"bass": 5}, {"chord": 5, "lift": 1},
                {"chord": 0, "bass": 1}, {"chord": 1, "bass": 9},
                {"chord": 1, "follow": 1}, [1, 4]):
        with pytest.raises(AssertionError):
            _parse_step("t", bad)


def check_descending_step_walks_both_voices_down() -> None:
    """The rosalia engine (BWV 779 bars 17-25): on every ``follow`` chord both
    voices' seats fall EXACTLY one diatonic step -- a second, or the harmonic-
    minor augmented second (3 semitones) -- below the previous chord, so the
    whole cell transposes one true degree down per unit. Checked against
    ``step_below`` in a major (779's F) and a minor key. Falsifiable: without
    the pins/follow the seats re-anchor to the arch, not ``step_below`` of the
    predecessor (a fixed -2 guess would also miss the augmented second)."""
    engine = load_engine("descending_step")
    reg = load_register("low")
    head = select_heads(count=1, allowed_notes=production_allowed())[0]
    span = sum(head.rhythm, Fraction(0))
    steps = len(engine.circle)
    follow_at = [i for i, s in enumerate(engine.circle) if s.follow]
    assert follow_at, "descending_step must have follow chords to exercise the rosalia"
    for key_pc, mode in ((5, "major"), (7, "minor")):  # F major (779) + G minor
        ev, _ = render_period(engine=engine, key_pc=key_pc, mode=mode, head=head,
                              reg=reg, base=Fraction(0), bass_intensity="broken")
        for voice, who in ((0, "soprano"), (1, "bass")):
            seats = [min((e for e in ev if e.voice == voice and int(e.onset / span) == c),
                         key=lambda e: e.onset).midi
                     for c in range(steps)]
            for c in follow_at:
                want = step_below(key_pc, mode, seats[c - 1])
                assert seats[c] == want, (
                    f"descending_step {who} in {key_pc}/{mode}: chord {c} seat {seats[c]} "
                    f"is not one diatonic step below {seats[c - 1]} (want {want}); seats {seats}"
                )


def check_pedal_point_holds_the_pedal() -> None:
    """The 846 engine: through the pedal stretch (chords 1-5) the held bass
    stays on ONE pitch (the dominant) while the tonic frame differs from it.
    Falsifiable: an unpinned engine walks the chord roots instead."""
    ev = batch_events(allowed_notes=production_allowed(), bass_intensity="held",
                      engine_name="pedal_point")
    for base, nxt in zip(_prelude_bases(ev), _prelude_bases(ev)[1:] + [None]):
        blk = [e for e in ev if base <= e.onset and (nxt is None or e.onset < nxt)]
        bass = sorted((e for e in blk if e.voice == 1), key=lambda e: e.onset)
        assert len(bass) == 9, f"held pedal prelude must have 9 bass notes, got {len(bass)}"
        pedal = {e.midi for e in bass[1:6]}
        assert len(pedal) == 1, f"the pedal must hold one pitch over chords 1-5, got {sorted(pedal)}"
        assert bass[0].midi != bass[1].midi, "the tonic frame must differ from the pedal"


def check_all_engines_render_distinct_music() -> None:
    """Every engine in engines.yaml must load, render, and differ pairwise --
    an engine that reproduces another is inert data. Falsifiable: registering
    a duplicate circle trips the set-size check."""
    from figuration.fortspinnung.engine import engine_names
    outs = {name: batch_midi_bytes(allowed_notes=production_allowed(),
                                   bass_intensity="broken", engine_name=name)
            for name in engine_names()}
    assert len(outs) >= 4, f"expected the 4-engine library, found {sorted(outs)}"
    assert len(set(outs.values())) == len(outs), (
        "two engines rendered identical music -- one is inert data"
    )
