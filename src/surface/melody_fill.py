"""The head-derived line: a head stated, said again, and left (scarlatti_genre.md S2.7, S4 G3).

`fill_line` is the `sequence_head` deployment's line (surface_deploy), rebuilt 2026-10-09 for the scarlatti genre's
right hand. It had no caller since the melody-core arch planner that drew its goals was deleted (D3); its old form
restated the head in EVERY bar but the last, and the corpus refutes that: three bars in four are not a restatement
of the bar before (S2.7). The line now follows the piece's FIGURE PLAN (`planner.figure_plan`), bar by bar:

- STATE: the head's signed intervals walked once from the bar's opening chord tone (the one nearest its goal within
  a sixth of the note before), then a walk on toward the next goal;
- RESTATE: the bar before's figure moved by the drawn diatonic shift (exact at shift 0, a sequence otherwise);
- FREE: the gait's walk (A007) from the bar's goal to the next;
- the span's LAST bar: the walk from its goal to the DEPARTURE, the first lead pitch of the cadence stamp that follows
  -- the line arrives at its cadence instead of leaping into it (Bob, G1: a major seventh into each leading note).

The goals are the gait's arch anchors (`surface_figure`). Pulse notes (where the left hand strikes) are chord tones;
between them the head keeps its intervals. The constructed line is asserted asymmetric (D006).

`_head_positions` below is the arioso's per-bar head walk (`arioso_fill`), unchanged.
"""

from dataclasses import dataclass
from fractions import Fraction

from common.domain import FigurationSpec
from common.domain_figure_plan import FIGURE_FREE, FIGURE_RESTATE
from register.skeleton import key_pos_midi
from gait.gait_renderer import _nearest_chord_tone, _walk_melody_pitches
from register.melody_skeleton import GoalNote, MelodyFrame
from theory.gestures import GestureSeed
from gait.gait_melody_walk import _CHORD_OFFSETS
from theory.metre import is_pulse_onset, is_strong_beat_onset

# How far a bar's opening note may sit from the note before it, in semitones: a major sixth, the gait walk's own leap
# cap (`gait_melody_walk._MELODY_MAX_LEAP`, a sixth) read in pitch, since the two bars may sit in different keys.
_ANCHOR_REACH: int = 9


@dataclass(frozen=True)
class RawNote:
    """One pre-spelling melody note (the figuration family's raw tuple, as data):
    onset + duration in whole-note units, the natural MIDI before chromatic
    spelling, and the 1-based diatonic degree in the bar's local key."""

    onset:    Fraction
    duration: Fraction
    midi:     int
    degree:   int


def _bar_onsets(*, bar_start: Fraction, durs: list[Fraction]) -> list[Fraction]:
    """The absolute onsets of one bar's rhythmic cell."""
    onsets: list[Fraction] = []
    t: Fraction = bar_start
    for d in durs:
        onsets.append(t)
        t += d
    return onsets


def _head_positions(
    *,
    head: GestureSeed,
    anchor_pos: int,
    onsets: list[Fraction],
    metre: tuple[int, int],
    base_pos: int,
    pos_midi,
) -> list[int]:
    """One bar's diatonic positions: open on the bar's anchor chord tone, then
    follow the head's signed intervals. A note is kept LITERAL (a non-chord-tone
    is allowed) only when it is a true passing tone -- step-approached AND
    step-left; every strong onset, and every note reached or left by a skip/leap,
    SNAPS to the nearest chord tone so the inherited bass stays consonant (the
    passing-tone rule: an unprepared dissonance is one a leap lands on or leaves).
    This keeps a scalar/chromatic head's steps audible while a triadic head's
    leaps land on chord tones. A head shorter than the bar holds (snapped). The
    line stays on the instrument by REGISTER (build_frame seats the base under the
    planning ceiling with reserve for the head's reach) -- born in compass, never
    folded after the fact."""
    positions: list[int] = [anchor_pos]
    for k in range(1, len(onsets)):
        in_step: int = head.intervals[k - 1] if k - 1 < len(head.intervals) else 0
        out_step: int = head.intervals[k] if k < len(head.intervals) else 0
        nxt: int = positions[-1] + in_step
        passing: bool = abs(in_step) == 1 and abs(out_step) == 1
        if is_strong_beat_onset(onset=onsets[k], metre=metre) or not passing:
            nxt = _nearest_chord_tone(
                base_pos=base_pos, target_pos=nxt, pos_midi=pos_midi,
            )
        positions.append(nxt)
    return positions


def _stated_head(
    *, head: GestureSeed, anchor_pos: int, onsets: list[Fraction], walk_to: int, base_pos: int, pos_midi,
    frame: MelodyFrame,
) -> list[int]:
    """One bar STATING the head from *anchor_pos*: the head's signed intervals walked literally ONCE, then the rest of
    the bar walks on from the head's last note toward *walk_to* (the next goal's pitch) -- the head stated, then spun
    onward, so the bar travels. (G3 tiled the head and restarted it at the anchor; Bob heard the right hand spin in
    place in both pieces he read: a reciting pitch with a neighbour.) A note on the bar's metrical ACCENT snaps to the
    nearest chord tone; every other head note keeps its interval, and the moving bass finds a chord tone consonant
    under it -- the operator's 2026-07-13 ruling against snapping a fast cell's notes (`realizer/spun_cell.py`),
    measured again here: in 3/8 every 8th is a pulse, and snapping each one pulled a stepwise head onto one pitch."""
    stated: int = min(len(head.intervals) + 1, len(onsets))
    positions: list[int] = [anchor_pos]
    for k in range(1, stated):
        nxt: int = positions[-1] + head.intervals[k - 1]
        if is_strong_beat_onset(onset=onsets[k], metre=frame.metre):
            nxt = _nearest_chord_tone(base_pos=base_pos, target_pos=nxt, pos_midi=pos_midi)
        positions.append(nxt)
    if stated == len(onsets):
        return positions
    rest: list[Fraction] = onsets[stated - 1:]
    walked: list[int] = _walk_melody_pitches(
        onsets=rest, is_strong=[is_pulse_onset(onset=o, metre=frame.metre) for o in rest], anchor_pos=positions[-1],
        next_anchor_midi=walk_to, chord_base_pos=base_pos, inst_low=frame.mel_low, inst_high=frame.mel_high,
        pos_midi=pos_midi)
    return positions + walked[1:]


def _reached_anchor(*, goal_pos: int, base_pos: int, pos_midi, last_midi: int | None) -> int:
    """The bar's opening chord tone: the one nearest its arch goal WITHIN A SIXTH of the note before it (the walk's own
    leap cap), so a high point is climbed to and left by the line rather than leapt at (Bob, G3: a 19-20 semitone
    drop after each peak). The span's first bar (nothing before it in the span) opens on its goal."""
    if last_midi is None:
        return goal_pos
    goal_midi: int = pos_midi(goal_pos)
    tones: list[int] = sorted({base_pos + o + 7 * oc for o in _CHORD_OFFSETS for oc in (-2, -1, 0, 1, 2)},
                              key=lambda p: (abs(pos_midi(p) - goal_midi), p))
    within: list[int] = [p for p in tones if abs(pos_midi(p) - last_midi) <= _ANCHOR_REACH]
    assert within, f"no chord tone within {_ANCHOR_REACH} semitones of {last_midi} -- a triad leaves no gap of a sixth"
    return within[0]


def _moved_figure(
    *, prev: list[int], shift: int, onsets: list[Fraction], metre: tuple[int, int], base_pos: int, pos_midi,
) -> list[int]:
    """The bar before's figure RESTATED: its positions moved by *shift* diatonic steps, its ACCENTED note snapped to this
    bar's nearest chord tone (where the harmony has not moved the snap changes nothing)."""
    return [
        _nearest_chord_tone(base_pos=base_pos, target_pos=p + shift, pos_midi=pos_midi)
        if is_strong_beat_onset(onset=o, metre=metre) else p + shift
        for p, o in zip(prev, onsets)
    ]


def _in_compass(*, positions: list[int], pos_midi, frame: MelodyFrame) -> bool:
    return all(frame.mel_low <= pos_midi(p) <= frame.mel_high for p in positions)


def fill_line(
    *,
    head: GestureSeed,
    goals: list[GoalNote],
    rhythm: list[list[Fraction]],
    span: FigurationSpec,
    frame: MelodyFrame,
    roles: tuple[str, ...],
    shifts: tuple[int, ...],
    departure: int | None,
) -> list[RawNote]:
    """The span's right-hand line, bar by bar from its figure plan (*roles*/*shifts*, one per span bar; module
    docstring): STATE says the head once and walks on toward the next goal; a STATE or FREE bar opens on the chord
    tone nearest its goal within a sixth of the note before (`_reached_anchor`); RESTATE moves the bar before's
    figure by its shift (where
    that figure would leave the compass it restates exactly, and where even that leaves -- the harmony moved its pulse
    notes -- the bar states from its goal); FREE walks from its goal to the next. The LAST bar walks from its goal to
    *departure*, the first lead pitch of the cadence that follows (None: to its own goal), so the line arrives at the
    cadence instead of leaping into it. A restatement across a key seam (the bar before in another local key) states
    instead: a position cannot be read in two keys. Emitted as pre-spelling ``RawNote``s."""
    n: int = span.bars
    assert len(goals) == n and len(rhythm) == n and len(roles) == n and len(shifts) == n, (
        f"fill_line needs one goal, cell, role and shift per span bar ({n}); got {len(goals)}, {len(rhythm)}, "
        f"{len(roles)}, {len(shifts)}")
    assert head.intervals, "fill_line sings a head with no intervals -- a head is a shape (D020)"
    raw: list[RawNote] = []
    prev: list[int] = []
    sounded: list[tuple[tuple[int, Fraction], ...]] = []
    for i in range(n):
        pos_midi = key_pos_midi(frame.local_keys[i])
        bar_start: Fraction = (span.start_bar - 1 + i) * frame.bar_length
        durs: list[Fraction] = rhythm[i]
        onsets: list[Fraction] = _bar_onsets(bar_start=bar_start, durs=durs)
        base: int = frame.mel_base[i]
        anchor: int = _reached_anchor(goal_pos=goals[i].pos, base_pos=base, pos_midi=pos_midi,
                                      last_midi=raw[-1].midi if raw else None)
        onward: int = goals[min(i + 1, n - 1)].midi
        walk_to: int | None = None
        if i == n - 1 and (departure is not None or n > 1):
            walk_to = departure if departure is not None else goals[i].midi
        elif roles[i] == FIGURE_FREE:
            walk_to = onward
        if walk_to is None:
            positions: list[int] = _stated_head(head=head, anchor_pos=anchor, onsets=onsets, walk_to=onward,
                                                base_pos=base, pos_midi=pos_midi, frame=frame)
            restates: bool = (roles[i] == FIGURE_RESTATE and len(prev) == len(onsets)
                              and frame.local_keys[i - 1] == frame.local_keys[i])
            for shift in ((shifts[i], 0) if restates else ()):
                moved: list[int] = _moved_figure(prev=prev, shift=shift, onsets=onsets, metre=frame.metre,
                                                 base_pos=base, pos_midi=pos_midi)
                if _in_compass(positions=moved, pos_midi=pos_midi, frame=frame):
                    positions = moved
                    break
            # A figure said a THIRD time literally is the checker's literal_repeat, an ERROR (operator ruling
            # 2026-07-11): the generator is hard on it. Such a bar walks on to the next goal instead -- the figure
            # was said and said again; the third time it is left (S2.7: runs of restatement are short).
            bar: tuple[tuple[int, Fraction], ...] = tuple((pos_midi(p), d) for p, d in zip(positions, durs))
            if len(sounded) >= 2 and sounded[-1] == sounded[-2] == bar:
                walk_to = onward
        if walk_to is not None:
            positions = _walk_melody_pitches(
                onsets=onsets, is_strong=[is_pulse_onset(onset=o, metre=frame.metre) for o in onsets],
                anchor_pos=anchor, next_anchor_midi=walk_to, chord_base_pos=base,
                inst_low=frame.mel_low, inst_high=frame.mel_high, pos_midi=pos_midi,
            )
        prev = positions
        sounded.append(tuple((pos_midi(p), d) for p, d in zip(positions, durs)))
        for onset, dur, p in zip(onsets, durs, positions):
            raw.append(RawNote(onset=onset, duration=dur, midi=pos_midi(p), degree=(p % 7) + 1))
    assert_asymmetric(raw=raw)
    return raw


def is_palindrome(*, raw: list[RawNote]) -> bool:
    """True if the pitch sequence reads the same forwards and backwards -- the
    directionless mirror symmetry D006 forbids."""
    pitches: list[int] = [r.midi for r in raw]
    return len(pitches) > 1 and pitches == pitches[::-1]


def assert_asymmetric(*, raw: list[RawNote]) -> None:
    """D006: the constructed line must not be a palindrome (a shape with no sense
    of travel). Asserted on every generated line; the negative-musical fixture
    feeds a palindrome and proves this rejects it (E007)."""
    assert not is_palindrome(raw=raw), (
        "melody line is a palindrome -- D006 forbids a directionless, "
        "mirror-symmetric line; the fill produced no sense of travel"
    )
