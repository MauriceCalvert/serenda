"""What the spun figure and its second voice make VERTICALLY: which figure note is
sounding, how consonant the interval is, and the D013 veto both second voices consult.

Split out of spun_cell (M008). The held support (spun_support),
the moving peer (spun_peer) and the suspension support
(spun_suspension) each choose their next pitch differently -- that is the
one axis the textures differ on -- but they all judge a candidate the SAME way: find the
figure's bar extreme, keep to their own side of it and a ruled gap clear of it, read the
figure note sounding under it, rank the interval, then refuse anything that adds a
parallel perfect. That shared judgement is this module, so the three textures cannot
drift into three readings of one law (L017: ONE parallel authority, the checker's own
find_pair_parallels, never a hand-rolled attack-sampled copy -- the leak of #0163).

They HAD drifted, on exactly that axis (#0264). The bar-extreme and the own-side test were
written out in each texture -- three and four copies -- and the ruled clearance beyond them
existed in ONE texture and in ONE direction, so a bass-led dialogue's peer could sit three
semitones over the figure and sustain there. Bob found it blind, in both readings of an A/B,
and named the cause: "whatever chooses the octave is not looking at what the other hand is
doing that bar." ``figure_clear_midi`` / ``on_own_side`` / ``clears_the_figure`` are that one
question, asked once.

The per-onset context every family reads (``spun_onset``, figure_memory.md S6) is built here too: it is these same
readings of the figure taken at one second-voice onset. G, the greedy walk over a family's per-onset functions (the
first candidate in the family's order that this veto lets through), is the line kernel's (`planner.line_kernel`);
the suspension's own window step walks with ``_first_parallel_free``.

Determinism (A005): pure functions of the notes handed in; no RNG.
"""

from collections.abc import Callable, Sequence
from fractions import Fraction

from checker.piece_checker import find_pair_parallels
from common.constants import (
    CHROMATIC_RAISE_SEMITONES,
    FIGURATION_SUPPORT_CLEARANCE,
    PIECE_CONSONANT_SEMITONE_CLASSES,
    PIECE_PERFECT_SEMITONE_CLASSES,
    PIECE_RUB_SEMITONE_CLASSES,
)
from common.domain import Note
from register.skeleton import PosMidi
from common.domain_line_plan import RawNote
from realizer.spun_request import SpunOnset, SpunWindow, owes_root
from theory.metre import is_strong_beat_onset

# The two-voice pair the peer's parallel veto checks: the figure and the peer. Any distinct pair of
# indices works (find_pair_parallels reads pitches from the two lists, not the Note.voice field);
# these name the pair for the shared D013 authority.
_FIG_V: int = 0
_PEER_V: int = 1

# The imperfect CONSONANCES (a third or sixth, any octave): the consonant intervals that
# are not perfect. The support forms one of these against the figure -- a true third/sixth,
# never merely "not a fifth" (which would admit the dissonant tritone/second/seventh and
# leave a strong-beat clash the grid speller then mis-raises).
_IMPERFECT_CONSONANCES: frozenset[int] = (
    PIECE_CONSONANT_SEMITONE_CLASSES - PIECE_PERFECT_SEMITONE_CLASSES
)


def _fig_sounding(*, fig_notes: Sequence[RawNote], onset: Fraction) -> int:
    """The figure MIDI sounding at *onset* -- the last figure note attacking no later
    (the bar opens on its first note, so a strong beat always has one)."""
    cur: int = fig_notes[0][2]
    for o, _d, m, _g in fig_notes:
        if o > onset:
            break
        cur = m
    return cur


def fig_dir_at(*, fig_notes: Sequence[RawNote], onset: Fraction, prev_onset: "Fraction | None") -> int:
    """The figure's melodic DIRECTION across [prev_onset, onset]: +1 rising, -1 falling,
    0 level/unknown -- the sign the peer is asked to move OPPOSITE to (contrary motion)."""
    if prev_onset is None:
        return 0
    then: int = _fig_sounding(fig_notes=fig_notes, onset=prev_onset)
    now: int = _fig_sounding(fig_notes=fig_notes, onset=onset)
    return (now > then) - (now < then)


def semitone_rub_pcs(*, fig_notes: Sequence[RawNote], onset: Fraction, end: Fraction) -> frozenset[int]:
    """The pitch classes a SEMITONE off every figure note sounding in [onset, end): a note held over
    that span on one of them rubs a minor 2nd, major 7th or minor 9th against the figure -- struck with
    it, or struck UNDER it while it is held. `_fig_sounding` reads only the figure note at the attack,
    so the second kind was never read (prelude_voices.md S1.0 C30)."""
    assert onset < end, f"semitone_rub_pcs: an empty span [{onset}, {end}) holds no note"
    return frozenset((m + ic) % 12  # lawcheck: L028 midi -> pitch class
                     for o, d, m, _g in fig_notes if o < end and o + d > onset
                     for ic in PIECE_RUB_SEMITONE_CLASSES)


def figure_clear_midi(*, fig_notes: Sequence[RawNote], fig_is_upper: bool) -> int:
    """The figure's whole-bar EXTREME -- its lowest note when it leads high, its highest when
    it leads low. The second voice must stay on its own side of this, not merely of the figure
    note sounding with it, or a held note is crossed the moment the figure's rotation sweeps
    past it (L004). Three textures each computed this line for themselves; it is one fact
    about the bar, so it is computed once (A007).

    A chord window the figure never attacks has no extreme, and is refused: the planner prevents it,
    holding every cell a bar plays to attack each chord window's start (`theory.cell_attack`) -- the
    drawn head (`spun_seat.cell_seats_spans`), a panel's transform (`device_schedule_seat._rederive_cell`)
    and a relief breath (`relief_schedule.relieved_bar_statable`)."""
    pitches: list[int] = [m for _o, _d, m, _g in fig_notes]
    assert pitches, (
        "a chord window reached a second voice with NO figure note in it: the figure holds a note "
        "across the harmony change, so it states nothing of this chord. The planner must not plan that "
        "window -- theory.cell_attack is the rule; the head draw, the panel transforms and the relief "
        "gate each apply it, so one of them was bypassed -- fix the plan, not the voice")
    return min(pitches) if fig_is_upper else max(pitches)


def on_own_side(*, midi: int, clear_midi: int, fig_is_upper: bool) -> bool:
    """Whether a second-voice pitch is on its OWN side of the figure's bar extreme -- strictly
    below when the figure leads high, strictly above when it leads low. This is L004 and
    nothing more: it admits a semitone. The four spun textures each carried their own copy of
    this expression, which is how they came to disagree about what sits above it
    (``clears_the_figure``)."""
    return (midi < clear_midi) if fig_is_upper else (midi > clear_midi)


def clears_the_figure(*, midi: int, clear_midi: int, fig_is_upper: bool) -> bool:
    """Whether a second-voice pitch opens the full RULED gap on its own side of the figure's
    bar extreme -- not merely clearing it (``on_own_side``) but clearing it audibly.

    ONE authority since #0264, and the finding's real mechanism. A held note a tone away from
    thirty-two re-articulations a bar is not heard as a voice, it is heard as part of the churn:
    on a plucked keyboard it has largely decayed before the next attack, so a line inside the
    figure's own octave "is a shape you can see and cannot hear" (Bob, blind A/B, 2026-08-01).
    Only the HELD support asked this question, and only under a bass-led figure. The moving peer
    and the suspension support never asked it at all -- which is why the collision Bob then found
    blind, twice, was in a bass-led ``spun_dialogue`` bar whose peer sat three semitones over the
    figure's own bar maximum and held there. Measured after the fact on that exact bar
    (``prelude_fortspinnung`` Dm/1000 bar 13): peer 65 against a figure reaching 62.

    The locked parallel shadow (``spun_parallel``) is deliberately NOT a caller: it
    partners the figure at a fixed diatonic SIXTH, which already meets this gap by construction,
    and widening it would destroy the idiom rather than protect it.

    A PREFERENCE everywhere it is consulted -- ranked, never a filter -- so a bar whose compass
    leaves no clear candidate still sounds rather than asserting."""
    gap: int = clear_midi - midi if fig_is_upper else midi - clear_midi
    return gap >= FIGURATION_SUPPORT_CLEARANCE


def _consonance_rank(interval: int) -> int:
    """0 for an imperfect consonance (a third/sixth), 1 for a perfect one (octave/fifth),
    2 for a dissonance (tritone/second/seventh) -- the support's preference order."""
    ic: int = abs(interval) % 12
    if ic in _IMPERFECT_CONSONANCES:
        return 0
    return 1 if ic in PIECE_PERFECT_SEMITONE_CLASSES else 2


def sounding_figure(window: SpunWindow) -> tuple[RawNote, ...]:
    """*window*'s figure as it SOUNDS: each natural pitch class the window's slot raises (`WindowChord.raised_pcs`,
    an applied dominant's raised third and the like) a semitone up -- the render's joint spelling within one slot,
    which the line plan already hears its metric class by (`planner.spun_line_runner`, A.0 R33). The window keeps
    its notes as written: the lines are planned in natural positions."""
    raised: frozenset[int] = window.chord.raised_pcs
    return tuple((o, d, m + CHROMATIC_RAISE_SEMITONES if m % 12 in raised else m, g)  # lawcheck: L028 midi -> pitch class
                 for o, d, m, g in window.runner_notes)


def spun_onset(*, window: SpunWindow, j: int, onsets: Sequence[Fraction], end: Fraction) -> SpunOnset:
    """Onset *j* of *window*'s second voice, sounding to *end* (the family's own: the next onset, a strike's share
    of its beat, the shadowed figure note's), with every per-onset value a family reads (figure_memory.md S6). Each
    is a reading of the figure and the plan, never of the second voice's own pitch. The figure note it is consonant
    or dissonant with, and the semitones it rubs, are the figure AS IT SOUNDS (`sounding_figure`): under an applied
    dominant a natural reading misjudged every interval against its raised notes by a semitone (harmonic_journey_spine.md
    S9, Bob's BLOCKER on arch Dm/1003 b4: the bass C3 read against Bb4, sounding under B4)."""
    onset: Fraction = onsets[j]
    notes = window.runner_notes
    heard = sounding_figure(window)
    opens_inside: bool = j == 0 and window.bounds[0] != window.bar_span[0]
    return SpunOnset(
        window=window, j=j, onset=onset, end=end, strong=is_strong_beat_onset(onset, window.metre),
        fig_midi=_fig_sounding(fig_notes=heard, onset=onset),
        fig_dir=fig_dir_at(fig_notes=notes, onset=onset, prev_onset=onsets[j - 1] if j > 0 else None),
        rub_pcs=semitone_rub_pcs(fig_notes=heard, onset=onset, end=end),
        states_root=owes_root(pin=window.chord.root_pin, onset_index=j),
        change_pcs=window.chord.chord_pcs if opens_inside else frozenset(),
        approach=window.peer.approach if window.peer is not None and j == len(onsets) - 1 else None)


def sustained_onset(window: SpunWindow, j: int, onsets: Sequence[Fraction]) -> SpunOnset:
    """Onset *j* of a second voice whose every note SUSTAINS to its next onset, the last to the window's end: the
    moving peer's, the held support's and the suspension's."""
    end: Fraction = onsets[j + 1] if j + 1 < len(onsets) else window.bounds[1]
    return spun_onset(window=window, j=j, onsets=onsets, end=end)


def veto_lines(*, window: SpunWindow, seeded: bool) -> tuple[list[Note], tuple[Note, ...]]:
    """The two lines the D013 veto reads at *window*'s first onset: the window's figure, and the second voice's own
    notes before it. *seeded*, each line starts with its part's tail across the seam (``prev_runner``,
    ``prev_second``: finding 0177), so the pair STRADDLING the boundary is vetoed too; unseeded (the moving peer
    today), both start at the window."""
    figure: list[Note] = [
        Note(pitch=m, onset=o, duration=d, voice=_FIG_V, degree=0) for o, d, m, _g in window.runner_notes]
    if not seeded:
        return figure, ()
    return list(window.prev_runner) + figure, window.prev_second


def parallel_veto(*, runner: list[Note], second: list[Note]) -> Callable[[Note], bool]:
    """THE D013 veto at one onset, as ONE per-candidate predicate: True where a candidate note, appended to
    *second*, adds a parallel perfect against *runner* -- the checker's OWN authority (find_pair_parallels, L017),
    which walks EVERY common offset, the 16ths a sustained note holds over the moving figure included, so no
    parallel the checker would flag slips through (the leak the hand-rolled attack-sampled veto could not see).
    What already parallels before the candidate is counted once and never charged to it."""
    base: int = len(find_pair_parallels(runner, second, _FIG_V, _PEER_V))
    return lambda cand: len(find_pair_parallels(runner, second + [cand], _FIG_V, _PEER_V)) > base


def _first_parallel_free(
    *, ranked: list[int], onset: Fraction, dur: Fraction, prev_notes: list[RawNote],
    fig_objs: list[Note], pos_midi: PosMidi, seed_objs: tuple[Note, ...] = (),
) -> int:
    """The first ranked position whose realised (SUSTAINED) note the D013 veto (``parallel_veto``) lets through.

    There is no fallback (#0278). Returning the best-ranked position when every candidate parallels
    was an illegal degrade (L021 "fallback is a sin", D008/D010): it emitted a note this function had
    just PROVED makes a parallel perfect and deferred the fault to the checker. The candidate
    generators (``spun_peer_rank.peer_candidates``, the whole register band, and
    ``spun_support.support_candidates``, every chord-tone octave) now offer a set the
    D013 veto cannot exhaust in any real bar, so the first parallel-free choice is always a real one.
    If none exists the bar is genuinely infeasible and this HARD-STOPS (assert) with an actionable
    message rather than emitting a known parallel.

    ``seed_objs`` is the PREVIOUS bar's (or span's) closing second-voice notes, and *fig_objs* is
    seeded with the matching figure tail by the caller (``veto_lines``), so the detector is shown the vertical pair
    that STRADDLES the boundary (finding 0177). Empty (the default) is the old within-bar reading."""
    vetoes: Callable[[Note], bool] = parallel_veto(runner=fig_objs, second=list(seed_objs) + [
        Note(pitch=m, onset=o, duration=d, voice=_PEER_V, degree=0) for o, d, m, _g in prev_notes])
    for pos in ranked:
        if not vetoes(Note(pitch=pos_midi(pos), onset=onset, duration=dur, voice=_PEER_V, degree=0)):
            return pos
    assert False, (
        f"every one of the {len(ranked)} ranked second-voice candidates adds a D013 parallel "
        f"perfect against the figure at onset {onset}: the bar has no parallel-free choice on the "
        f"voice's own side, so it is genuinely infeasible. Widen the candidate generator "
        f"(spun_peer_rank.peer_candidates band / spun_support.support_candidates octaves) "
        f"or re-seat the bar -- never emit a note already proved to parallel (L021, #0278).")
