"""Port-fidelity guard for the Fortspinnung prelude generator.

S2 productionized the S1 "pure Bach" probe (docs/Tier3_Design/
eased_subject_generator.md, appendix) into ``figuration.fortspinnung``. The
operator ear-approved the probe's output ``s1_low.mid``; this guard proves the
productionized module reproduces that exact artifact byte-for-byte in its
``repro`` selection mode (the original 4-6 note range). If a later refactor of
the generator changes a single rendered note, this goes red.

The shipped default is the ``production`` (odd-note) selection -- a strict
superset-quality batch -- so this guard pins the FIDELITY of the port, not the
shipped batch. Regenerating the golden (only after an intentional, reviewed
change to the probe recipe)::

    SERENDA_REGEN_GOLDENS=1 python -m pytest tests/fortspinnung_reproduction_test.py

Falsifiability (CLAUDE.md): ``check_reproduction_rejects_one_byte_mutation``
proves the equality check the guard relies on FAILS on a single-byte change.
"""

import os
from fractions import Fraction
from pathlib import Path

import pytest

from figuration.fortspinnung.audition import (
    REPRO_ALLOWED,
    batch_events,
    batch_midi_bytes,
    production_allowed,
)

_GOLDEN: Path = Path(__file__).resolve().parent / "golden" / "fortspinnung" / "s1_low.mid"


def _repro_bytes() -> bytes:
    return batch_midi_bytes(allowed_notes=REPRO_ALLOWED)


def check_regenerate_golden() -> None:
    if not os.environ.get("SERENDA_REGEN_GOLDENS"):
        pytest.skip("set SERENDA_REGEN_GOLDENS=1 to (re)write the golden")
    _GOLDEN.parent.mkdir(parents=True, exist_ok=True)
    _GOLDEN.write_bytes(_repro_bytes())


def check_fortspinnung_reproduces_s1_low() -> None:
    assert _GOLDEN.exists(), (
        f"golden {_GOLDEN} is missing. Generate it once with "
        f"SERENDA_REGEN_GOLDENS=1 python -m pytest "
        f"tests/fortspinnung_reproduction_test.py"
    )
    expected: bytes = _GOLDEN.read_bytes()
    actual: bytes = _repro_bytes()
    assert actual == expected, (
        "the productionized Fortspinnung generator no longer reproduces the "
        "ear-approved s1_low.mid byte-for-byte -- a refactor changed the "
        "rendered music. Fix the refactor; regenerate the golden ONLY if the "
        "recipe change is intentional and reviewed (same commit)."
    )


def check_reproduction_rejects_one_byte_mutation() -> None:
    """Falsifiability: the guard's byte comparison must REJECT a single-byte
    change. Exercises the REAL render (_repro_bytes) against a one-byte-mutated
    golden through the same equality the guard relies on -- not a tautology on
    two local copies."""
    assert _GOLDEN.exists(), "falsifiability self-test needs the golden present"
    good: bytes = _GOLDEN.read_bytes()
    assert len(good) > 0, f"{_GOLDEN} is empty -- nothing to mutate"
    actual: bytes = _repro_bytes()
    assert actual == good, "precondition: the guard must currently pass before we mutate"
    idx: int = len(good) // 2
    mutated: bytes = good[:idx] + bytes([good[idx] ^ 0x01]) + good[idx + 1:]
    assert actual != mutated, (
        "the live repro render matched a one-byte-mutated golden -- the guard's "
        "byte comparison would not catch a single-byte regression"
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


def _true_parallel_perfects(events: list) -> int:
    """D013 parallel-perfect motions between voice 0 and voice 1 on the 16th grid,
    via the canonical predicate."""
    from checker.piece_checker import is_parallel_perfect_pair

    def sample(voice: int):
        notes = sorted((e.onset, e.onset + e.duration, e.midi) for e in events if e.voice == voice)

        def at(when: Fraction) -> int | None:
            sounding = None
            for on, off, m in notes:
                if on <= when < off:
                    sounding = m
            return sounding
        return at

    hi, lo = sample(0), sample(1)
    end = max(e.onset + e.duration for e in events)
    count = 0
    prev: tuple[int, int] | None = None
    for k in range(int(end / Fraction(1, 16))):
        a, b = hi(Fraction(k, 16)), lo(Fraction(k, 16))
        if a is None or b is None:
            prev = None
            continue
        if prev is not None and is_parallel_perfect_pair(prev[0], prev[1], a, b):
            count += 1
        prev = (a, b)
    return count


def check_answer_avoids_parallel_perfects() -> None:
    """Rung 4: the voice-led answer must produce essentially no D013 parallel
    perfect 5ths/8ves against the lead. A copied/octave-transposed follower (the
    non-negotiable's failure mode) would spike this to dozens; the solved answer
    leaves only ~0-2 residual at the register-swap seams."""
    for follower in ("held", "sparse"):
        events = batch_events(allowed_notes=production_allowed(), chords_per_lead=4, follower=follower)
        parallels = _true_parallel_perfects(events)
        assert parallels <= 3, (
            f"voice-led answer produced {parallels} parallel perfects (follower={follower}) "
            f"-- the veto is not doing its job; the follower may be a shifted copy"
        )


def check_dialogue_refuses_a_broken_follower() -> None:
    """Readability rule (operator 2026-07-02): the follower may not be broken/
    running -- a busy follower loses which voice leads. The renderer refuses it."""
    with pytest.raises(AssertionError):
        batch_midi_bytes(allowed_notes=production_allowed(), chords_per_lead=2, follower="broken")


def check_guard_rejects_a_divergent_render() -> None:
    """A real divergent render (the odd-note production batch is genuinely
    different music) must NOT match the golden -- proving the guard's byte
    comparison rejects an actual change, not just a synthetic bit-flip. If this
    ever matches, the guard is inert (CLAUDE.md: a validator that never fails
    proves nothing)."""
    assert _GOLDEN.exists(), "falsifiability self-test needs the golden present"
    divergent: bytes = batch_midi_bytes(allowed_notes=production_allowed())
    assert divergent != _GOLDEN.read_bytes(), (
        "the odd-note production batch reproduced the 4-6 note golden -- the "
        "selection modes are not actually distinct, so the guard proves nothing"
    )
