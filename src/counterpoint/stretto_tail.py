"""The LEADER's continuation under a delayed entry: the slice of cs1 that sounds against the
follower's overhanging subject tail (finding #0500).

A stretto follower opens `delay` after its leader and still owes the whole subject, so it is
still playing when the leader's own statement ends. The operator's 2026-09-21 ruling says what
sounds above it: *"the first voice carries on its companion line while the second finishes its
statement past the barline."*

WHICH slice of the companion line is not a choice -- it is forced by what the pair certifies.
The pair `(subject, cs1)` is certified as double counterpoint note-against-note: at a subject
offset `t`, `cs1[t]` is the line proved legal against `subject[t]`. Over the overhang the
follower sounds the subject's LAST `delay` of span, i.e. subject offsets
`[span - delay, span)`. So the leader must sound cs1 over the SAME offsets -- cs1's tail --
and then the vertical heard over the overhang is one the pair already certified, not a new
one. Any other slice (cs1's head, a fresh solve) would be an uncertified vertical, which is
why the ruling names the companion line and why a freshly-solved free line was REFUSED.

The slice is taken in TIME and a note straddling the cut is truncated at its head, so the
continuation covers `[span, span + delay)` exactly with no gap for `output.rest_fill` to turn
into a printed rest and no overlap for its same-voice cover assertion to reject.
"""
from __future__ import annotations

from fractions import Fraction

from common.domain import GeneratedSubjectPair


def cs1_tail(
    pair: GeneratedSubjectPair,
    delay: Fraction,
) -> tuple[list[int], list[Fraction], list[int]]:
    """cs1's last `delay` of sounding time as (degrees, durations, pitch_levels).

    Returned in the same three-list shape the pair states its lines in, so a caller
    concatenates it onto the subject's own three lists and every downstream consumer --
    octave assignment from pitch levels, `_emit_line`, the octave count invariant -- reads
    one longer line and needs no knowledge of the join."""
    assert delay > Fraction(0), f"a continuation was asked for a delay of {delay}"
    span: Fraction = sum(pair.subject_durations, Fraction(0))
    cs_span: Fraction = sum(pair.cs1_durations, Fraction(0))
    assert cs_span == span, (
        f"the pair's cs1 sounds {cs_span} against a subject of {span}: the leader's "
        f"continuation is a slice of cs1 by subject offset, which needs them coextensive"
    )
    assert delay < span, (
        f"a delay of {delay} is not shorter than the subject's own span of {span}, so the "
        f"follower would open at or after its leader has finished"
    )
    cut: Fraction = span - delay
    degrees: list[int] = []
    durations: list[Fraction] = []
    pitch_levels: list[int] = []
    onset: Fraction = Fraction(0)
    for degree, duration, level in zip(
        pair.cs1_degrees, pair.cs1_durations, pair.cs1_pitch_levels,
    ):
        end: Fraction = onset + duration
        onset_before: Fraction = onset
        onset = end
        if end <= cut:
            continue
        # A note straddling the cut enters with its head truncated, so the slice opens
        # exactly at `cut` and the continuation abuts the leader's own last note.
        degrees.append(degree)
        durations.append(end - max(onset_before, cut))
        pitch_levels.append(level)
    assert sum(durations, Fraction(0)) == delay, (
        f"cs1's tail sums to {sum(durations, Fraction(0))} against a delay of {delay}"
    )
    return degrees, durations, pitch_levels


def entry_overhang(
    pair: GeneratedSubjectPair,
    delay: Fraction | None,
    entry_bars: int,
    bar_length: Fraction,
    start_offset: Fraction = Fraction(0),
) -> Fraction:
    """How far past its CLAIMED bars an entry's material sounds (#0500, #0526).

    The follower opens `delay` in and still owes the whole subject, so the entry's material
    runs to `delay + subject_span` while `entry_bars` grants `ceil(subject_span / bar_length)`
    bars. The difference is this, and it is a TIME: in general not a whole bar, which is
    exactly why it cannot be expressed by claiming another one. Widening the claim instead was
    the reverted 2026-09-20 attempt -- an entry that claims a bar it does not fill leaves the
    remainder silent, which the operator refused by name.

    `start_offset` is the time an entry is ENTERED LATE because the entry before it overhangs
    into its bar (#0526). The material SLIDES entire rather than being compressed, so the
    offset adds to what is owed exactly as a delay does -- which is why an undelayed entry
    that is slid still earns an overhang, of precisely the slide.

    It lives HERE rather than beside `_entry_bars` because `planner.entry_planner_spans` and
    `planner.entry_planner_build` import each other: the overhang is needed by the builder, and
    it is the same pair geometry `cs1_tail` above reads.

    Zero for every undelayed, unslid entry, so every entry of every genre off the stretto path
    is unchanged. It is NOT bounded by one bar: a canonic delay of a whole bar is legitimate
    (the octave canon imitates at exactly that), and an early draft of this function asserted it
    away -- `tests/formal_planner_test.py` caught the mistake with a delay of 1 against a
    two-bar subject. Whether the FOLLOWING span can absorb whatever this returns is a separate
    question, answered by `slide_chain_admissible` below before any entry of the chain is
    built, because only bar arithmetic can answer it that early."""
    if delay is None and start_offset == 0:
        return Fraction(0)
    span: Fraction = sum(pair.subject_durations, Fraction(0))
    owed: Fraction = start_offset + (Fraction(0) if delay is None else delay) + span
    granted: Fraction = entry_bars * bar_length
    return max(Fraction(0), owed - granted)


def slide_chain_admissible(
    bar: int,
    entry_bars: int,
    movable_bars: frozenset[int],
    immovable_bars: frozenset[int],
) -> bool:
    """Whether an entry at `bar` may be GRANTED the overhang it owes (#0526).

    The overhang sounds into `bar + entry_bars`. Three things can be there:

    - **nothing** -- the following EPISODE carries it as its own `start_offset` and the question
      ends (#0500, `episode_planner_build._entry_overhang_into`);
    - **another development CAUSE** -- that entry is entered late instead, taking the overhang as
      its own `EntrySpec.start_offset`. It slides entire, so it overhangs in its turn and the
      question repeats one bar further on. This walk follows that chain to its end;
    - **a bar the development does not own** -- a cadence, the recap slot or an exposition entry.
      Those are the spine's, placed before any entry is built and not the development's to move.

    Reaching the third REFUSES the whole chain at its source, and that is the point of walking it
    here rather than discovering it midway: a slid entry cannot give the time back. Granting a
    slide that later meets a cadence would truncate that entry's own material instead -- trading a
    cut stretto follower for a cut plain statement, which is the worse of the two.

    Bar arithmetic only. It needs no delay and no seat, which is what lets it be answered before
    the first entry of the chain is built -- and every bar it reads is known by then, because
    `entry_planner_spans` assembles both sets from the development's causes, the cadence plan and
    the recap slot up front. Terminates: `movable_bars` is finite and `reach` strictly increases.

    The measured population it is written for is 6 of 6 duetto denials, every one of them the
    exhibition's PILE -- `arrival`, `pile`, `trade` in three consecutive bars, with the mirror
    stretto always stamped on the pile bar (#0526)."""
    assert entry_bars > 0, f"an entry claiming {entry_bars} bars cannot chain"
    reach: int = bar + entry_bars
    while reach in movable_bars:
        if reach in immovable_bars:
            return False
        reach += entry_bars
    return reach not in immovable_bars


def lead_line_with_continuation(
    pair: GeneratedSubjectPair,
    delay: Fraction,
) -> tuple[list[int], list[Fraction]]:
    """The LEAD's (degrees, durations) under a delayed treatment: its own subject, then cs1's
    tail carried on over the follower's overhang (#0500).

    The same concatenation `planner.entry_planner_lines._line_for_voice` makes when it assigns
    this voice's octaves, so the three lists stay the same length and `_emit_line`'s own length
    assertion is what proves the two halves agree (A007). It lives beside `cs1_tail` rather
    than in the renderer because the renderer module is at the M008 cap."""
    tail_degrees, tail_durations, _tail_levels = cs1_tail(pair=pair, delay=delay)
    return (pair.subject_degrees + tail_degrees,
            pair.subject_durations + tail_durations)
