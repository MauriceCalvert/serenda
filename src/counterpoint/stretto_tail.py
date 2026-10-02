"""The LEADER's continuation under a delayed entry: the slice of cs1 that sounds against the
follower's overhanging subject tail (finding #0500).

A stretto follower opens `delay` after its leader and still owes the whole subject, so it is
still playing when the leader's own statement ends. The operator's 2026-09-21 ruling says what
sounds above it: *"the first voice carries on its companion line while the second finishes its
statement past the barline."*

WHICH slice of the companion line is not a choice. Over the overhang the follower sounds the
subject's LAST `delay` of span, i.e. subject offsets `[span - delay, span)`, and the leader
sounds cs1 over the SAME offsets -- cs1's tail -- because at a subject offset `t` the pair
certified `cs1[t]` against `subject[t]`. Any other slice (cs1's head, a fresh solve) was REFUSED
by the ruling.

**That the overhang is therefore already certified is FALSE, and the stretto certifier judges it
(2026-09-22).** Three things differ from the pair's certification: under a MIRROR stretto the
follower's tail is the subject's INVERSION, which cs1 was never certified against; under every
delayed entry the tail's verticals sound `delay` later in the bar than where the pair certified
them, so a weak-beat fifth can land on a downbeat; and the JOIN -- the leader's last subject note
into the tail's first note, against the follower's own move -- is a motion no certification ever
saw. Duetto G/1007 bar 23 is the measured case: a mirror stretto at 3/8 whose join sounds B3/B3
then D4/D4. So `subject_dcp_stretto_offsets` judges the WHOLE time the follower sounds, with the
leader playing exactly the line `lead_line` builds here -- the line the entry renderer emits.

The slice is taken in TIME and a note straddling the cut is truncated at its head, so the
continuation covers `[span, span + delay)` exactly with no gap for `output.rest_fill` to turn
into a printed rest and no overlap for its same-voice cover assertion to reject.
"""
from __future__ import annotations

from dataclasses import dataclass
from fractions import Fraction

from common.domain import GeneratedSubjectPair
from theory.metre import beat_length

# The widest join the leader makes into its companion line: a fourth, in diatonic steps. Seven
# diatonic residues fold onto -3..+3 exactly once, so the join between two degrees is unique.
_JOIN_MAX_STEPS: int = 3


@dataclass(frozen=True)
class StatedLine:
    """One line as a pair states it: 1-based degrees, whole-note durations, the cumulative
    diatonic contour from the line's own head, and per-note chromatic alteration (None when the
    line is wholly diatonic)."""
    degrees: tuple[int, ...]
    durations: tuple[Fraction, ...]
    pitch_levels: tuple[int, ...]
    alteration: tuple[int, ...] | None


def subject_line(pair: GeneratedSubjectPair) -> StatedLine:
    """The pair's subject as a StatedLine."""
    return StatedLine(
        degrees=tuple(pair.subject_degrees), durations=tuple(pair.subject_durations),
        pitch_levels=tuple(pair.subject_pitch_levels),
        alteration=None if pair.subject_alteration is None else tuple(pair.subject_alteration),
    )


def companion_line(pair: GeneratedSubjectPair) -> StatedLine:
    """The pair's countersubject (cs1) as a StatedLine -- the leader's companion line."""
    return StatedLine(
        degrees=tuple(pair.cs1_degrees), durations=tuple(pair.cs1_durations),
        pitch_levels=tuple(pair.cs1_pitch_levels),
        alteration=None if pair.cs1_alteration is None else tuple(pair.cs1_alteration),
    )


def join_steps(from_degree: int, to_degree: int) -> int:
    """The diatonic interval, in steps, by which a line moves from `from_degree` into
    `to_degree` when it continues rather than re-seats: the one representative in -3..+3.

    This is a CONTOUR decision fixed by the two degrees -- the leader carries on into its
    companion line by step or by a leap of at most a fourth, as one line does -- not an octave
    inferred from a pitch (L025): no register, compass or prior MIDI value enters it."""
    residue: int = (to_degree - from_degree) % 7  # lawcheck: L028 diatonic-degree wrap (an identity, not a clock)
    return residue if residue <= _JOIN_MAX_STEPS else residue - 7


def _tail_of(line: StatedLine, delay: Fraction) -> StatedLine:
    """`line`'s last `delay` of sounding time, in the line's OWN contour frame."""
    degrees, durations, levels = _slice_tail(
        degrees=list(line.degrees), durations=list(line.durations),
        pitch_levels=list(line.pitch_levels), delay=delay)
    alteration: tuple[int, ...] | None = None
    if line.alteration is not None:
        alteration = tuple(line.alteration[len(line.degrees) - len(degrees):])
    return StatedLine(degrees=tuple(degrees), durations=tuple(durations),
                      pitch_levels=tuple(levels), alteration=alteration)


def lead_line(subject: StatedLine, companion: StatedLine, delay: Fraction) -> StatedLine:
    """The LEAD's whole line under a delayed entry: its subject, then the companion's tail over
    the follower's overhang -- ONE line, on ONE contour, in the SUBJECT's frame.

    Each line's pitch levels count from its OWN head (a pair's cs1 has `pl[0] == 0`), so the
    tail's levels cannot simply be appended to the subject's: read in the subject's frame they
    put the tail's notes in the wrong octaves, which is what rendered duetto G/1007's
    continuation D4 B2 C4 instead of D4 B3 C4. The tail keeps its own contour and is moved into
    the subject's frame by `join_steps`. The entry renderer emits this line and the stretto
    certifier judges this line, so what is certified is what sounds."""
    assert len(subject.degrees) > 0 and len(companion.degrees) > 0, "a lead line needs both lines"
    tail: StatedLine = _tail_of(line=companion, delay=delay)
    base: int = subject.pitch_levels[-1] + join_steps(
        from_degree=subject.degrees[-1], to_degree=tail.degrees[0])
    levels: tuple[int, ...] = tuple(base + (pl - tail.pitch_levels[0]) for pl in tail.pitch_levels)
    alteration: tuple[int, ...] | None = None
    if subject.alteration is not None or tail.alteration is not None:
        alteration = ((subject.alteration or (0,) * len(subject.degrees))
                      + (tail.alteration or (0,) * len(tail.degrees)))
    return StatedLine(
        degrees=subject.degrees + tail.degrees, durations=subject.durations + tail.durations,
        pitch_levels=subject.pitch_levels + levels, alteration=alteration,
    )


def cs1_tail(
    pair: GeneratedSubjectPair,
    delay: Fraction,
) -> tuple[list[int], list[Fraction], list[int]]:
    """cs1's last `delay` of sounding time as (degrees, durations, pitch_levels), the levels in
    cs1's OWN contour frame -- never append them to the subject's; `lead_line` joins them."""
    span: Fraction = sum(pair.subject_durations, Fraction(0))
    cs_span: Fraction = sum(pair.cs1_durations, Fraction(0))
    assert cs_span == span, (
        f"the pair's cs1 sounds {cs_span} against a subject of {span}: the leader's "
        f"continuation is a slice of cs1 by subject offset, which needs them coextensive"
    )
    return _slice_tail(degrees=list(pair.cs1_degrees), durations=list(pair.cs1_durations),
                       pitch_levels=list(pair.cs1_pitch_levels), delay=delay)


def _slice_tail(
    degrees: list[int], durations: list[Fraction], pitch_levels: list[int], delay: Fraction,
) -> tuple[list[int], list[Fraction], list[int]]:
    """A line's last `delay` of sounding time, the note straddling the cut truncated at its head."""
    assert delay > Fraction(0), f"a continuation was asked for a delay of {delay}"
    span: Fraction = sum(durations, Fraction(0))
    assert delay < span, (
        f"a delay of {delay} is not shorter than the line's own span of {span}, so the "
        f"follower would open at or after its leader has finished"
    )
    cut: Fraction = span - delay
    out_degrees: list[int] = []
    out_durations: list[Fraction] = []
    out_levels: list[int] = []
    onset: Fraction = Fraction(0)
    for degree, duration, level in zip(degrees, durations, pitch_levels):
        end: Fraction = onset + duration
        onset_before: Fraction = onset
        onset = end
        if end <= cut:
            continue
        # A note straddling the cut enters with its head truncated, so the slice opens
        # exactly at `cut` and the continuation abuts the leader's own last note.
        out_degrees.append(degree)
        out_durations.append(end - max(onset_before, cut))
        out_levels.append(level)
    assert sum(out_durations, Fraction(0)) == delay, (
        f"the tail sums to {sum(out_durations, Fraction(0))} against a delay of {delay}"
    )
    return out_degrees, out_durations, out_levels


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
      ends (#0500, `episode_planner_build._entry_overhang_into`) -- PROVIDED the chain's
      accumulated residue is shorter than that episode. This walk, being bar arithmetic, cannot see
      the time every delay in the chain adds: a contiguous pile once handed its terminal episode
      more than the episode was long (duetto D/37 --subject prize_C_42_09: 5/2 against a 2-bar
      gap). The pile is now laid out in WAVES that keep every overhang inside one claim
      (`planner.pile_waves`, operator ruling 2026-09-28), `entry_planner_spans` asserts that bound
      on every entry it builds, and `episode_planner_build._plan_one_episode` refuses an episode
      left no room;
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
    carry: Fraction = Fraction(0),
) -> tuple[list[int], list[Fraction]]:
    """The LEAD's (degrees, durations) under a delayed treatment: its own subject, then cs1's
    tail carried on over the follower's overhang (#0500) -- its LAST note held *carry* longer where
    the next entry waits for the beat (`EntrySpec.carry`, operator ruling 2026-09-28).

    Read off `lead_line`, the one line `planner.entry_planner_lines._line_for_voice` seats and
    the stretto certifier judges, so `_emit_line`'s own length assertion is what proves the
    renderer and the planner agree (A007). The carry adds no note and sounds against the
    follower's silence, so it is outside the two-voice window the certifier judges. It lives here
    rather than in the renderer because the renderer module is at the M008 cap."""
    assert Fraction(0) <= carry < beat_length(metre=pair.metre), (
        f"a carry of {carry}: the leader holds its last note only up to the next beat")
    line: StatedLine = lead_line(
        subject=subject_line(pair), companion=companion_line(pair), delay=delay)
    durations: list[Fraction] = list(line.durations)
    durations[-1] += carry
    return list(line.degrees), durations


def lead_line_alteration(pair: GeneratedSubjectPair, delay: Fraction) -> tuple[int, ...] | None:
    """The stored per-note alteration of the LEAD's line under a delayed treatment (`lead_line`: the subject's, then
    cs1's tail's), aligned with `lead_line_with_continuation`'s notes; None where both lines are diatonic. The entry
    renderer sounds it in the row's own mode (M3c.3, `entry.entry_alteration`)."""
    return lead_line(subject=subject_line(pair), companion=companion_line(pair), delay=delay).alteration
