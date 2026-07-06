"""Character guard for the Fortspinnung prelude generator (the S1 "pure Bach"
probe, docs/Tier3_Design/eased_subject_generator.md).

Formerly a byte-for-byte pin against a golden ``s1_low.mid``; SOFTENED to musical
invariants (operator ruling 2026-07-06: no byte-identity tests -- the engine
re-composes toward soft targets, so a rigid byte-pin blocks intended musical
improvements instead of catching real regressions). The guard now asserts the
CHARACTER that made the probe ear-approved -- two voices, a perpetual-motion 16th
lead, no voice crossing, clean counterpoint -- properties stable under a benign
refactor but broken by a real regression. Falsifiable (CLAUDE.md): a shifted-copy
follower or a register regression spikes the parallels or crosses the voices, and
a non-16th lead trips the perpetual-motion floor -- see each check's docstring.
"""

from fractions import Fraction

import pytest

from checker.piece_checker import is_parallel_perfect_pair
from figuration.fortspinnung.audition import (
    REPRO_ALLOWED,
    batch_events,
    batch_midi_bytes,
    production_allowed,
)


def check_repro_batch_keeps_the_s1_character() -> None:
    """The productionized repro batch preserves the S1 character without pinning
    exact bytes: two voices, a perpetual-motion 16th lead, no voice crossing, and
    clean counterpoint (the ear-approved reference carries only a handful of hidden
    parallels, <= 3 -- the same bound the dialogue-answer guard uses). Falsifiable:
    a shifted-copy follower or a register regression spikes the parallels well past
    3 or crosses the voices; a non-16th lead trips the perpetual-motion floor."""
    ev = batch_events(allowed_notes=REPRO_ALLOWED)
    v0 = [e for e in ev if e.voice == 0]
    v1 = [e for e in ev if e.voice == 1]
    assert v0 and v1, "the repro batch must render two voices"
    sixteenths = sum(1 for e in v0 if e.duration == Fraction(1, 16))
    assert sixteenths >= 0.8 * len(v0), (
        f"the lead must run perpetual 16ths, got {sixteenths}/{len(v0)}"
    )
    hi, lo = _sampler(ev, 0), _sampler(ev, 1)
    end = max(e.onset + e.duration for e in ev)
    parallels = 0
    prev: tuple[int, int] | None = None
    for k in range(int(end / Fraction(1, 16))):
        a, b = hi(Fraction(k, 16)), lo(Fraction(k, 16))
        if a is None or b is None:
            prev = None
            continue
        assert a >= b, f"voice crossing: high {a} < low {b}"
        if prev is not None and is_parallel_perfect_pair(prev[0], prev[1], a, b):
            parallels += 1
        prev = (a, b)
    assert parallels <= 3, (
        f"the repro batch has {parallels} parallel perfects vs the bass -- a "
        f"counterpoint regression past the ear-approved reference (<= 3)"
    )


def check_bass_intensities_are_ordered_and_distinct() -> None:
    """Wiring guard: each arpeggiated intensity must actually change the output
    (an inert knob proves nothing) AND be strictly denser than the one below it
    (bass-note counts held < sparse < broken < running). Falsifiable: an inert or
    mis-ordered knob trips this."""
    allowed = production_allowed()
    outputs = {i: batch_midi_bytes(allowed_notes=allowed, bass_intensity=i)
               for i in ("held", "sparse", "broken", "running")}
    assert len({v for v in outputs.values()}) == 4, "the four bass intensities must all differ"

    def bass_notes(intensity: str) -> int:
        return len([e for e in batch_events(allowed_notes=allowed, bass_intensity=intensity)
                    if e.voice == 1])
    counts = [bass_notes(i) for i in ("held", "sparse", "broken", "running")]
    assert counts[0] < counts[1] < counts[2] < counts[3], (
        f"bass intensity must be strictly increasing in note count, got {counts}"
    )


def check_dialogue_migrates_the_figure_to_both_voices() -> None:
    """The carrier-swap must run the 16th figure in BOTH voices (the lead
    migrates) and differ from the static texture. Falsifiable: an inert swap
    leaves voice 1 with no 16ths, or reproduces the static render."""
    allowed = production_allowed()
    ev = batch_events(allowed_notes=allowed, chords_per_lead=2, follower="held")
    v0 = sum(1 for e in ev if e.voice == 0 and e.duration == Fraction(1, 16))
    v1 = sum(1 for e in ev if e.voice == 1 and e.duration == Fraction(1, 16))
    assert v0 > 0 and v1 > 0, f"the dialogue must run 16ths in both voices, got v0={v0} v1={v1}"
    static = batch_midi_bytes(allowed_notes=allowed, bass_intensity="held")
    dialogue = batch_midi_bytes(allowed_notes=allowed, chords_per_lead=2, follower="held")
    assert dialogue != static, "the dialogue produced the static output -- the swap is inert"


def _sampler(events: list, voice: int):
    """The MIDI sounding in ``voice`` at any time (None when silent)."""
    notes = sorted((e.onset, e.onset + e.duration, e.midi) for e in events if e.voice == voice)

    def at(when: Fraction) -> int | None:
        sounding = None
        for on, off, m in notes:
            if on <= when < off:
                sounding = m
        return sounding
    return at


def check_dialogue_answer_is_clean_counterpoint() -> None:
    """The rung-4 voice-led answer must (a) never cross the lead (voice 0 high
    stays >= voice 1 low) and (b) leave essentially no D013 parallel perfects vs
    the lead (~0-2 at swap seams; a copied/transposed follower -- the
    non-negotiable's failure mode -- would spike both to dozens)."""
    from checker.piece_checker import is_parallel_perfect_pair
    for follower in ("held", "sparse"):
        events = batch_events(allowed_notes=production_allowed(), chords_per_lead=4, follower=follower)
        hi, lo = _sampler(events, 0), _sampler(events, 1)
        end = max(e.onset + e.duration for e in events)
        parallels = 0
        prev: tuple[int, int] | None = None
        for k in range(int(end / Fraction(1, 16))):
            a, b = hi(Fraction(k, 16)), lo(Fraction(k, 16))
            if a is None or b is None:
                prev = None
                continue
            assert a >= b, f"voice crossing (follower={follower}): high={a} < low={b}"
            if prev is not None and is_parallel_perfect_pair(prev[0], prev[1], a, b):
                parallels += 1
            prev = (a, b)
        assert parallels <= 3, (
            f"voice-led answer produced {parallels} parallel perfects (follower={follower}) "
            f"-- the veto is not doing its job; the follower may be a shifted copy"
        )


def check_dialogue_refuses_a_broken_follower() -> None:
    """Readability rule (operator 2026-07-02): the follower may not be broken/
    running -- a busy follower loses which voice leads. The renderer refuses it."""
    with pytest.raises(AssertionError):
        batch_midi_bytes(allowed_notes=production_allowed(), chords_per_lead=2, follower="broken")


