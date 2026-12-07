"""The head-derived line: a head stated, said again, and left (scarlatti_genre.md S2.7, S4 G3).

`fill_line` is the `sequence_head` deployment's line (surface_deploy), rebuilt 2026-10-09 for the essercizio genre's
right hand. It had no caller since the melody-core arch planner that drew its goals was deleted (D3); its old form
restated the head in EVERY bar but the last, and the corpus refutes that: three bars in four are not a restatement
of the bar before (S2.7). The line now follows the piece's FIGURE PLAN (`planner.figure_plan`), bar by bar:

- STATE: the head's signed intervals walked once from the bar's opening chord tone (the one nearest its goal within
  a sixth of the note before), then a run on toward the next goal;
- RESTATE: the bar before's figure moved by the drawn diatonic shift (exact at shift 0, a sequence otherwise);
- FREE: a RUN toward the next goal (`_run`: a chord tone on each pulse, a step between, keeping its direction);
- the span's LAST bar: the walk from its goal to the DEPARTURE, the first lead pitch of the cadence stamp that follows
  -- the line arrives at its cadence instead of leaping into it (Bob, G1: a major seventh into each leading note).

The goals are the gait's arch anchors (`surface_figure`). The bar's accent is a chord tone; between accents the head
keeps its intervals, and a run puts a chord tone on each pulse. The constructed line is asserted asymmetric (D006).

`_head_positions` below is the arioso's per-bar head walk (`arioso_fill`), unchanged.
"""

from dataclasses import dataclass
from fractions import Fraction

from common.domain import FigurationSpec
from common.domain_figure_plan import FIGURE_FREE, FIGURE_RESTATE
from register.skeleton import key_pos_midi
from gait.gait_renderer import _nearest_chord_tone
from register.melody_skeleton import GoalNote, MelodyFrame
from theory.gestures import GestureSeed
from gait.gait_melody_walk import _CHORD_OFFSETS
from theory.metre import is_pulse_onset, is_strong_beat_onset
from common.domain_two_tune import TwoTuneBar
from surface.melody_chord_tones import _TRIAD_STEPS, _chord_tones_near
from surface.melody_landing import _TRIAD_OFFSETS, _clausula, _landing
from surface.two_tune_fill import in_line, topic_bars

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
    if stated < len(onsets):
        ran: list[int] = _run(onsets=onsets[stated - 1:], anchor_pos=positions[-1], toward=walk_to,
                              base_pos=base_pos, pos_midi=pos_midi, frame=frame)
        positions += ran[1:]
    return _treated(positions=positions, onsets=onsets, base_pos=base_pos, pos_midi=pos_midi, metre=frame.metre)


def _treated(*, positions: list[int], onsets: list[Fraction], base_pos: int, pos_midi, metre: tuple[int, int],
             ) -> list[int]:
    """A figure's PULSE notes treated: where the left hand strikes or holds, a note is a chord tone or continues by
    step (a passing or neighbour tone); one that does neither -- repeated or left by leap -- is moved to the nearest
    chord tone in its own direction, never back onto the note before (that was G3's stutter). Bob's BLOCKER (G3c,
    Am/2 bars 13 and 15): a stated head [1, 0, 1] played E F F over a held E, the F a minor ninth struck twice and
    left by leap. The accent is a chord tone already; off-pulse notes keep the figure's intervals (the operator's
    2026-07-13 ruling against snapping a fast cell's notes)."""
    out: list[int] = list(positions)
    for k in range(1, len(out)):
        if not is_pulse_onset(onset=onsets[k], metre=metre) or is_strong_beat_onset(onset=onsets[k], metre=metre):
            continue
        p: int = out[k]
        stepped_on: bool = k + 1 < len(out) and abs(out[k + 1] - p) == 1
        if (p - base_pos) % 7 in _TRIAD_STEPS or stepped_on:  # lawcheck: L028 diatonic-degree wrap (position -> chord step), an identity not a clock
            continue
        direction: int = (p > out[k - 1]) - (p < out[k - 1]) or 1
        tones: list[int] = _chord_tones_near(base_pos=base_pos, near=p)
        out[k] = min((c for c in tones if (c - out[k - 1]) * direction > 0),
                     key=lambda c: (abs(pos_midi(c) - pos_midi(p)), c))
    return out


def _run_step(*, prev: int, direction: int, accent: bool, base_pos: int, pos_midi) -> int:
    """One note of a run: on a pulse the next chord tone beyond *prev* in *direction*, else a step."""
    if not accent:
        return prev + direction
    tones: list[int] = _chord_tones_near(base_pos=base_pos, near=prev)
    return min((p for p in tones if (p - prev) * direction > 0), key=lambda p: (abs(pos_midi(p) - pos_midi(prev)), p))


def _run(
    *, onsets: list[Fraction], anchor_pos: int, toward: int, base_pos: int, pos_midi, frame: MelodyFrame,
) -> list[int]:
    """A RUN from *anchor_pos* toward the pitch *toward*: it keeps its direction -- a chord tone on each pulse, a step
    between -- through and past its target, turning only at the compass edge. The gait's walk aims to LAND, so with
    more notes than distance it shuttles a step (x y x y: Bob, G3b, in both pieces, 'a written-out trill'); a bar
    after a run opens within a sixth of where the run ended (`_reached_anchor`), so the run need not land."""
    start: int = pos_midi(anchor_pos)
    middle: float = (frame.mel_low + frame.mel_high) / 2
    direction: int = (toward > start) - (toward < start) or (-1 if start > middle else 1)
    positions: list[int] = [anchor_pos]
    for onset in onsets[1:]:
        accent: bool = is_pulse_onset(onset=onset, metre=frame.metre)
        nxt: int = _run_step(prev=positions[-1], direction=direction, accent=accent, base_pos=base_pos,
                             pos_midi=pos_midi)
        if not frame.mel_low <= pos_midi(nxt) <= frame.mel_high:
            direction = -direction
            nxt = _run_step(prev=positions[-1], direction=direction, accent=accent, base_pos=base_pos,
                            pos_midi=pos_midi)
        positions.append(nxt)
    return positions


def _arpeggio(
    *, onsets: list[Fraction], anchor_pos: int, toward: int, base_pos: int, pos_midi, frame: MelodyFrame,
) -> list[int]:
    """A BROKEN CHORD from *anchor_pos* toward *toward* (P4, `planner.phrase_line`): every note a chord tone, each the
    second chord tone beyond the last -- skipping one, so the line moves by fourths and wider, the leaps Scarlatti's
    chord tones are reached by -- turning at the compass edge as a run does (`_run`)."""
    start: int = pos_midi(anchor_pos)
    middle: float = (frame.mel_low + frame.mel_high) / 2
    direction: int = (toward > start) - (toward < start) or (-1 if start > middle else 1)
    positions: list[int] = [anchor_pos]
    for _onset in onsets[1:]:
        nxt: int | None = None
        for _turn in range(2):
            beyond: list[int] = sorted((p for p in _chord_tones_near(base_pos=base_pos, near=positions[-1])
                                        if (p - positions[-1]) * direction > 0), key=lambda p: abs(p - positions[-1]))
            nxt = beyond[1] if len(beyond) > 1 else None
            if nxt is not None and frame.mel_low <= pos_midi(nxt) <= frame.mel_high:
                break
            direction, nxt = -direction, None
        assert nxt is not None, (
            f"a broken chord from MIDI {pos_midi(positions[-1])} finds no chord tone two away inside "
            f"[{frame.mel_low}, {frame.mel_high}] either way: the melody band is narrower than a triad's fifth")
        positions.append(nxt)
    return positions


def _reached_anchor(*, goal_pos: int, base_pos: int, pos_midi, last_midi: int | None, frame: MelodyFrame) -> int:
    """The bar's opening chord tone: the one nearest its arch goal WITHIN A SIXTH of the note before it (the walk's own
    leap cap), so a high point is climbed to and left by the line rather than leapt at (Bob, G3: a 19-20 semitone
    drop after each peak). The span's first bar (nothing before it in the span) opens on its goal. Either is IN THE
    BAR'S COMPASS: the band binds before the bar is made (#528, L021: G/4's arch goal at the band's ceiling, F6, opened
    its V bar on the chord tone a semitone above it, F#6, and the surface's band assert refused the piece)."""
    if last_midi is None and _in_compass(positions=[goal_pos], pos_midi=pos_midi, frame=frame):
        return goal_pos
    goal_midi: int = pos_midi(goal_pos)
    tones: list[int] = sorted({base_pos + o + 7 * oc for o in _CHORD_OFFSETS for oc in (-2, -1, 0, 1, 2)},
                              key=lambda p: (abs(pos_midi(p) - goal_midi), p))
    within: list[int] = [p for p in tones if (last_midi is None or abs(pos_midi(p) - last_midi) <= _ANCHOR_REACH)
                         and _in_compass(positions=[p], pos_midi=pos_midi, frame=frame)]
    assert within, (f"no chord tone in the compass [{frame.mel_low}, {frame.mel_high}] within {_ANCHOR_REACH} "
                    f"semitones of {last_midi} -- a triad leaves no gap of a sixth")
    return within[0]


def _moved_figure(
    *, prev: list[int], shift: int, onsets: list[Fraction], metre: tuple[int, int], base_pos: int, pos_midi,
) -> list[int]:
    """The bar before's figure RESTATED: its positions moved by *shift* diatonic steps, its ACCENTED note snapped to this
    bar's nearest chord tone, and its pulse notes treated (`_treated`)."""
    moved: list[int] = [
        _nearest_chord_tone(base_pos=base_pos, target_pos=p + shift, pos_midi=pos_midi)
        if is_strong_beat_onset(onset=o, metre=metre) else p + shift
        for p, o in zip(prev, onsets)
    ]
    return _treated(positions=moved, onsets=onsets, base_pos=base_pos, pos_midi=pos_midi, metre=metre)


def _in_compass(*, positions: list[int], pos_midi, frame: MelodyFrame) -> bool:
    return all(frame.mel_low <= pos_midi(p) <= frame.mel_high for p in positions)


# How far from the goal a head may be stated to keep it in the compass: the chord tones within an octave either side.
_HEAD_SEAT_STEPS: int = 7


def _head_in_compass(
    *, head: GestureSeed, anchor_pos: int, onsets: list[Fraction], walk_to: int, base_pos: int, pos_midi,
    frame: MelodyFrame,
) -> list[int]:
    """The bar STATING the head (`_stated_head`) from its goal's chord tone, or -- where the head would climb or fall
    out of the compass from there -- from the chord tone NEAREST that goal from which it is born in compass, as a
    restatement already keeps to the compass (`fill_line`). The band binds before the line is made, never after (#528:
    a tall arch plus a rising head sang MIDI 91-93 over a seat that reserved the head alone). No chord tone within an
    octave keeps the head in, and the bar states from the goal: the surface's single-exit compass assert refuses."""
    stated: list[int] = _stated_head(head=head, anchor_pos=anchor_pos, onsets=onsets, walk_to=walk_to,
                                     base_pos=base_pos, pos_midi=pos_midi, frame=frame)
    if _in_compass(positions=stated, pos_midi=pos_midi, frame=frame):
        return stated
    tones: list[int] = sorted({base_pos + o + 7 * oc for o in _TRIAD_OFFSETS for oc in range(-3, 4)
                               if abs(base_pos + o + 7 * oc - anchor_pos) <= _HEAD_SEAT_STEPS and base_pos + o + 7 * oc != anchor_pos},
                              key=lambda t: (abs(t - anchor_pos), t))
    for tone in tones:
        moved: list[int] = _stated_head(head=head, anchor_pos=tone, onsets=onsets, walk_to=walk_to, base_pos=base_pos,
                                        pos_midi=pos_midi, frame=frame)
        if _in_compass(positions=moved, pos_midi=pos_midi, frame=frame):
            return moved
    return stated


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
    arpeggios: tuple[bool, ...] = (),
    two_tunes: tuple[TwoTuneBar | None, ...] = (),
) -> list[RawNote]:
    """The span's right-hand line, bar by bar from its figure plan (*roles*/*shifts*, one per span bar; module
    docstring): STATE says the head once and runs on toward the next goal; a STATE or FREE bar opens on the chord
    tone nearest its goal within a sixth of the note before (`_reached_anchor`); RESTATE moves the bar before's
    figure by its shift (where
    that figure would leave the compass it restates exactly, and where even that leaves -- the harmony moved its pulse
    notes -- the bar states from its goal); FREE runs toward the next goal. The LAST bar walks from its goal to
    *departure*, the first lead pitch of the cadence that follows (None: to its own goal), so the line arrives at the
    cadence instead of leaping into it. A restatement across a key seam (the bar before in another local key) states
    instead: a position cannot be read in two keys. A bar *two_tunes* plans (one per span bar, or empty) is one hand's
    two interleaved tunes (`surface.two_tune_fill`, scarlatti_two_tunes.md S5.2). Emitted as pre-spelling
    ``RawNote``s."""
    n: int = span.bars
    assert len(goals) == n and len(rhythm) == n and len(roles) == n and len(shifts) == n, (
        f"fill_line needs one goal, cell, role and shift per span bar ({n}); got {len(goals)}, {len(rhythm)}, "
        f"{len(roles)}, {len(shifts)}")
    assert head.intervals, "fill_line sings a head with no intervals -- a head is a shape (D020)"
    raw: list[RawNote] = []
    prev: list[int] = []
    sounded: list[tuple[tuple[int, Fraction], ...]] = []
    tunes = None                                     # where the two tunes of a topic stand after its last bar
    for i in range(n):
        pos_midi = key_pos_midi(frame.local_keys[i])
        # The bar's own band (its ceiling reserves the chromatic raise only where a slot in it raises the top key).
        bar_frame: MelodyFrame = frame.at_bar(i)
        bar_start: Fraction = (span.start_bar - 1 + i) * frame.bar_length
        durs: list[Fraction] = rhythm[i]
        onsets: list[Fraction] = _bar_onsets(bar_start=bar_start, durs=durs)
        base: int = frame.mel_base[i]
        anchor: int = _reached_anchor(goal_pos=goals[i].pos, base_pos=base, pos_midi=pos_midi,
                                      last_midi=raw[-1].midi if raw else None, frame=bar_frame)
        onward: int = goals[min(i + 1, n - 1)].midi
        landing: bool = i == n - 1 and (departure is not None or n > 1)
        topic: TwoTuneBar | None = two_tunes[i] if two_tunes else None
        runs: bool = not landing and topic is None and roles[i] == FIGURE_FREE
        if topic is not None:
            # A topic keeps one band, its bars' lowest ceiling, so the room its seat reserves lasts the topic.
            topic_high: int = min(frame.mel_highs[k] for k in topic_bars(plans=two_tunes, i=i))
            positions, tunes = in_line(plans=two_tunes, i=i, rhythm=rhythm, keys=frame.local_keys, anchor=anchor,
                                       at=tunes, before=prev[-1] if prev else None, base=base, pos_midi=pos_midi,
                                       low=bar_frame.mel_low, high=topic_high, landing=landing, figure=prev)
        elif not landing and not runs:
            positions: list[int] = _head_in_compass(head=head, anchor_pos=anchor, onsets=onsets, walk_to=onward,
                                                    base_pos=base, pos_midi=pos_midi, frame=bar_frame)
            restates: bool = (roles[i] == FIGURE_RESTATE and len(prev) == len(onsets)
                              and frame.local_keys[i - 1] == frame.local_keys[i])
            for shift in ((shifts[i], 0) if restates else ()):
                moved: list[int] = _moved_figure(prev=prev, shift=shift, onsets=onsets, metre=bar_frame.metre,
                                                 base_pos=base, pos_midi=pos_midi)
                if _in_compass(positions=moved, pos_midi=pos_midi, frame=bar_frame):
                    positions = moved
                    break
            # A figure said a THIRD time literally is the checker's literal_repeat, an ERROR (operator ruling
            # 2026-07-11): the generator is hard on it. Such a bar runs on to the next goal instead -- the figure
            # was said and said again; the third time it is left (S2.7: runs of restatement are short).
            bar: tuple[tuple[int, Fraction], ...] = tuple((pos_midi(p), d) for p, d in zip(positions, durs))
            runs = len(sounded) >= 2 and sounded[-1] == sounded[-2] == bar
        if runs:
            positions = _run(onsets=onsets, anchor_pos=anchor, toward=onward, base_pos=base, pos_midi=pos_midi,
                             frame=bar_frame)
            if arpeggios and arpeggios[i] and roles[i] == FIGURE_FREE:
                # P4: the planned broken chord -- unless it would say the same bar a third time (literal_repeat)
                broken: list[int] = _arpeggio(onsets=onsets, anchor_pos=anchor, toward=onward, base_pos=base,
                                              pos_midi=pos_midi, frame=bar_frame)
                said: tuple[tuple[int, Fraction], ...] = tuple((pos_midi(p), d) for p, d in zip(broken, durs))
                if not (len(sounded) >= 2 and sounded[-1] == sounded[-2] == said):
                    positions = broken
        if landing:
            positions = _landing(onsets=onsets, anchor=anchor, toward=departure if departure is not None
                                 else goals[i].midi, base=base, pos_midi=pos_midi, frame=bar_frame,
                                 clausula=_clausula(base_pos=base, departure=departure, near=pos_midi(anchor),
                                                    pos_midi=pos_midi, frame=bar_frame))
        prev = positions
        sounded.append(tuple((pos_midi(p), d) for p, d in zip(positions, durs)))
        for onset, dur, p in zip(onsets, durs, positions):
            raw.append(RawNote(onset=onset, duration=dur, midi=pos_midi(p), degree=(p % 7) + 1))
    # D006 reads a LINE: a span of one bar is one figure (the phrase plan's two-bar phrase, P1: a bar of music before
    # its close), and a figure that walks from its goal to a departure at the same pitch is a neighbour or a turn --
    # mirror-symmetric by construction and the commonest baroque figure, not a line without travel.
    if n > 1:
        assert_asymmetric(raw=raw)
    return raw


# The shortest mirror that is a LINE: three notes (x y x) are a neighbour and four (x y y x) a turn -- the elementary
# figures, mirror-symmetric by construction -- so a line must sound five or more before its symmetry says it has no
# travel (the phrase plan's short spans, P1: a three-bar span of held bars sang C B C).
_PALINDROME_MIN_NOTES: int = 5


def is_palindrome(*, raw: list[RawNote]) -> bool:
    """True if the pitch sequence reads the same forwards and backwards -- the
    directionless mirror symmetry D006 forbids -- over a line long enough to be
    one (`_PALINDROME_MIN_NOTES`)."""
    pitches: list[int] = [r.midi for r in raw]
    return len(pitches) >= _PALINDROME_MIN_NOTES and pitches == pitches[::-1]


def assert_asymmetric(*, raw: list[RawNote]) -> None:
    """D006: the constructed line must not be a palindrome (a shape with no sense
    of travel). Asserted on every generated line; the negative-musical fixture
    feeds a palindrome and proves this rejects it (E007)."""
    assert not is_palindrome(raw=raw), (
        "melody line is a palindrome -- D006 forbids a directionless, "
        "mirror-symmetric line; the fill produced no sense of travel"
    )
