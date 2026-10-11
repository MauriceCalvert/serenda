"""The gait bass placement: a light, consonant, parallel-clean chord tone below
the melody on every strong beat, laid as ONE line over the span.

Extracted verbatim from ``gait_renderer`` (M008 size split). The bass supports;
it does not chatter: a chord tone on each strong beat, consonant under the melody
sounding there, stepwise from the previous bass and forming no parallel perfect
(D013). The per-beat legality and preference are ``_gait_bass_candidates``; the
span's bass is ``_gait_bass_line``, the preference-first legal line found with a
complete lookahead, so no beat takes a bass that leaves a later beat with no
admissible one (finding 0362). ``gait_renderer`` re-exports the public names.
"""

from dataclasses import dataclass
from fractions import Fraction

from common.constants import (
    PIECE_CONSONANT_SEMITONE_CLASSES,
    PIECE_PERFECT_SEMITONE_CLASSES,
)
from checker.piece_checker_sonority import struck_second
from gait.gait_walk_line import _walk_parallel
from register.skeleton import PosMidi

# The bass takes only the triad members (no octave-doubling search needed).
_BASS_CHORD_OFFSETS: tuple[int, ...] = (0, 2, 4)
# Consonant intervals above the bass (mod 12): octave/unison, minor/major third,
# fifth, minor/major sixth. A fourth (5), a second (1/2), the tritone (6) and a
# seventh (10/11) are dissonant against the bass and refused on strong beats.
# This IS the checker's notion of consonance (#0088, A007/L017): one canonical
# definition in common/constants.py, re-exported here under the renderer-local
# name the gait bass guards read (gait_renderer imports it too; so did ground_renderer,
# excised with the variation Form).
_CONSONANT_ABOVE_BASS: frozenset[int] = PIECE_CONSONANT_SEMITONE_CLASSES


@dataclass(frozen=True)
class GaitBassBeat:
    """One strong-beat bass slot of a gait span: everything its legality reads
    except the previous bass, which is the line's own state.

    *onset*/*duration* place the bass note (held to the next strong beat or the
    bar end). *prev_mel_midi* is the melody sounding just before *onset* (None
    when nothing precedes it), *mel_midi* the melody at *onset*. *bass_base_pos*
    is the bar's chord-root base position in *pos_midi*'s frame (the bar's local
    key); *target_midi* the bass part's SEAT target (concert MIDI), from the
    gait's seat-target file (``gait.gait_parts``, nvoice_parts.md S10.6 item 135):
    the first beat's search target when no previous bass sounds;
    *inst_low*/*inst_high* the bass instrument's sounding compass.
    *seam_mel_midi* names the melody pitch sounding at a span seam against this
    held bass (None off the seam), and *require_root* marks a ROOTED beat: the
    piece's FIRST sonority (finding 0315), or the dominant a moving bass hands to a
    downbeat arrival (`surface.surface_beat_bass`); a rooted beat skips the seam force."""

    onset: Fraction
    duration: Fraction
    prev_mel_midi: int | None
    mel_midi: int
    bass_base_pos: int
    target_midi: int
    inst_low: int
    inst_high: int
    seam_mel_midi: int | None
    pos_midi: PosMidi
    require_root: bool
    # The MOVING bass (the scarlatti keyboard texture's `beat_bass`, scarlatti_genre.md S4 G3): the bar's first pulse
    # prefers the root, every pulse prefers a pitch other than the bass before it, nearest first. False -- the gait's
    # light bass, which ranks the root first on every beat -- leaves every gait span byte-identical.
    prefer_motion: bool = False
    downbeat: bool = True
    # The natural pcs the speller RAISES at this onset (its grid slot's `raised_natural_pcs`; the moving bass sets it):
    # a chord-tone candidate is pos_midi's NATURAL pitch, and pass 1 of `theory.grid_harmony_spelling.spell_line`
    # sounds it a semitone higher (the leading tone under V of a minor key), so the compass is tested on that pitch.
    # Empty -- the gait's light bass -- leaves every gait span byte-identical.
    raised_pcs: frozenset[int] = frozenset()
    # The lead pitches STRUCK while this bass sounds (after its onset, before its end; the moving bass sets it). One
    # player cannot strike a key the other hand holds (Bob's BLOCKER, the phrase plan's screen, Am/5 bar 47: the right
    # hand ran down onto the left hand's held D4), so a bass holding one of them is unplayable -- refused, never priced.
    # Empty -- the gait's light bass -- leaves every gait span byte-identical.
    struck_over: frozenset[int] = frozenset()
    # The melody note struck at this onset LEAPS on (its next attack lies no step from it -- a two-tune zigzag's every
    # note, scarlatti_two_tunes.md S14): a bass a literal 2nd under it is the checker's unresolved_struck_second, an
    # ERROR kind, so refused (generators are hard on ERROR kinds; the bass's own step on is the line's, unknown here, so
    # the refusal is the stricter reading). The moving bass sets it; False -- every other bass -- leaves it untouched.
    mel_leaps_on: bool = False


def _gait_bass_candidates(
    *, beat: GaitBassBeat, prev_pos: int | None, prev_bass_midi: int | None,
) -> list[int]:
    """Every legal bass position for *beat*, in preference order: a chord tone
    (root/3rd/5th, any octave) sounding below the melody, CONSONANT under it (no
    fourth/tritone/second), within the instrument, forming no parallel perfect
    with the melody's move from the previous bass (D013). Preference: the root,
    then the nearest to the previous bass (the bass part's seat target,
    *beat.target_midi*, when none sounds yet; stepwise), then an imperfect
    interval. A MOVING bass (*beat.prefer_motion*) ranks a re-strike of the bass
    before it last, and prefers the root only on the bar's first pulse: a line
    that walks instead of drumming. Off the downbeat its consonance under the
    melody is a COST, ranked first, not a veto: under a running right hand a
    pulse may fall on a passing tone no chord-tone bass is consonant under (F
    over a C triad), and a weak-beat passing dissonance is no checker error (R015
    judges the accent; a struck 2nd is an error only when neither voice steps on).
    Generators are hard only on ERROR kinds (operator ruling 2026-10-07).

    The bass sounds BELOW the melody (``m >= beat.mel_midi`` refused, and its
    seam twin ``m >= beat.seam_mel_midi``), UNCONDITIONALLY: this is the gait's
    INTERVAL FRAME, not only L004's order within one player. Every vertical of
    the search is ``(melody - bass) % 12`` -- the consonance test, the seam's
    imperfect-consonant test, the perfect-class rank -- which is right only when
    the bass is below, and ``>=`` also refuses the unison. A gait on distinct
    bodies would need that frame oriented by ``partner_side``; no stage owns it
    while the dances are shelved (nvoice_parts.md S10.6 item 136, A25).

    At a span seam *beat.seam_mel_midi* names the melody pitch that SOUNDS at the
    seam against this (sustained) bass -- the span's first melody note at its
    open, its last at its close (which may be a weak note under the held last
    bass, not the note on this bass's own onset). The bass is then forced
    imperfect under that seam note (no octave/fifth), so neither span seam can
    complete a parallel perfect into the abutting cadence stamp. It is ALSO forced
    consonant there, which refuses the fourth -- measured stricter than Bach and
    NOT relaxed, because relaxing it alone widens the outer gap (finding 0398).
    A MOVING bass (*beat.prefer_motion*) keeps the imperfect force and drops the
    consonant one: under a running right hand the seam pitch is a weak passing
    note (a 16th stepping into the cadence) sounding over the held last pulse, and
    a step pair over one bass cannot be consonant and imperfect at once under a
    triad (C-B over any C-chord tone) -- the line died there. A weak passing
    dissonance is no checker error; the parallel-perfect guard is the rule's point.

    When *beat.require_root* is set the candidates narrow to the chord ROOT: the
    piece's FIRST sonority is a structural arrival that must plant the root in
    the bass (piece_checker_harmony.check_rooted_arrivals, finding 0315). An empty
    list means no legal bass follows *prev_pos* here; the line search decides
    what that means for the span."""
    target: int = prev_bass_midi if prev_bass_midi is not None else beat.target_midi
    legal: list[tuple[int, int, int]] = []  # (pos, midi, chord offset)
    for o in _BASS_CHORD_OFFSETS:
        if beat.require_root and o != 0:
            continue  # a structural opening plants the ROOT, not an inversion
        for oc in range(-3, 3):
            pos: int = beat.bass_base_pos + o + 7 * oc
            m: int = beat.pos_midi(pos)
            sounds: int = m + 1 if m % 12 in beat.raised_pcs else m  # lawcheck: L028 pitch class of a MIDI pitch
            if sounds < beat.inst_low or sounds > beat.inst_high or m >= beat.mel_midi or m in beat.struck_over:
                continue
            iv: int = (beat.mel_midi - m) % 12
            if (iv not in _CONSONANT_ABOVE_BASS and not (beat.prefer_motion and not beat.downbeat)) or (
                    beat.mel_leaps_on and struck_second(beat.mel_midi, sounds)):
                continue
            if beat.seam_mel_midi is not None and not beat.require_root:
                # (A ROOTED beat -- the piece's first sonority, an authentic close's dominant -- plants its root
                # whatever the seam pitch: the seam force guards a parallel, a cost; the root is the close.)
                # Imperfect AND consonant under the pitch sounding at the seam,
                # so the seam vertical cannot be one end of a parallel perfect.
                if m >= beat.seam_mel_midi:
                    continue
                seam_iv: int = (beat.seam_mel_midi - m) % 12
                if seam_iv in PIECE_PERFECT_SEMITONE_CLASSES or (
                        not beat.prefer_motion and seam_iv not in _CONSONANT_ABOVE_BASS):
                    continue
            if (
                prev_pos is not None and prev_bass_midi is not None
                and beat.prev_mel_midi is not None
                and _walk_parallel(prev_bass=prev_bass_midi, prev_fig=beat.prev_mel_midi,
                                   this_bass=m, this_fig=beat.mel_midi)
            ):
                continue
            legal.append((pos, m, o))
    ranked: list[tuple[int, int, int]] = sorted(
        legal,
        key=lambda t: (
            (beat.mel_midi - t[1]) % 12 not in _CONSONANT_ABOVE_BASS,  # lawcheck: L028 pitch-class wrap of a vertical interval, an identity not a clock
            beat.prefer_motion and t[1] == prev_bass_midi,
            0 if t[2] == 0 or (beat.prefer_motion and not beat.downbeat) else 1,
            abs(t[1] - target),
            0 if (beat.mel_midi - t[1]) % 12 not in PIECE_PERFECT_SEMITONE_CLASSES else 1,  # lawcheck: L028 pitch-class wrap of a vertical interval, an identity not a clock
        ),
    )
    return [t[0] for t in ranked]


def _line_candidates(*, beats: list[GaitBassBeat], k: int, prev_pos: int | None) -> list[int]:
    """The legal positions at beat *k* after bass position *prev_pos* at beat k-1
    (None at the span's first beat). A position is read in ITS OWN beat's frame,
    so the previous bass pitch comes from beat k-1's pos_midi (a bar seam may
    change the local key)."""
    prev_midi: int | None = None if prev_pos is None else beats[k - 1].pos_midi(prev_pos)
    return _gait_bass_candidates(beat=beats[k], prev_pos=prev_pos, prev_bass_midi=prev_midi)


def _dead_line_message(*, beats: list[GaitBassBeat], k: int, prevs: set[int | None]) -> str:
    """The raise text when every legal line of the span dies at beat *k*: where,
    under which melody, after which previous basses -- the cause, not only the
    symptom (finding 0362)."""
    beat: GaitBassBeat = beats[k]
    if beat.require_root:
        return (f"no root-position bass fits below the melody {beat.mel_midi} at onset {beat.onset} in "
                f"[{beat.inst_low}, {beat.inst_high}] -- a ROOTED beat (the piece's first sonority, finding 0315; "
                "an authentic close's dominant, surface.surface_beat_bass) must plant the root; widen the "
                "register or revisit the melody (L021, fallback is a sin)")
    after: list[int] = sorted(beats[k - 1].pos_midi(p) for p in prevs if p is not None)
    seam: str = (f", imperfect under the seam pitch {beat.seam_mel_midi}"
                 if beat.seam_mel_midi is not None else "")
    return (f"no legal gait bass line exists for this span: every parallel-clean consonant "
            f"chord-tone line dies at onset {beat.onset}, below melody {beat.mel_midi} in "
            f"[{beat.inst_low}, {beat.inst_high}]{seam}, after previous bass {after} (every "
            "earlier bass choice was searched) -- revisit the melody or the register; never "
            "degrade to a parallel or dissonant bass (L021, fallback is a sin)")


def _reach_sets(*, beats: list[GaitBassBeat]) -> tuple[list[set[int | None]], list[set[int | None]]]:
    """The bass positions a legal prefix reaches before each beat (forward, `reach[k]`; `reach[0]` = {None}),
    and those from which a legal line still reaches the span's end (backward, `can_finish`): the legality every
    line search of the span reads (`_gait_bass_line`, `gait.gait_bass_priced`). Raises, naming the onset, when
    every legal line dies."""
    reach: list[set[int | None]] = [{None}]
    for k in range(len(beats)):
        nxt: set[int | None] = {
            p for prev in reach[k] for p in _line_candidates(beats=beats, k=k, prev_pos=prev)
        }
        assert nxt, _dead_line_message(beats=beats, k=k, prevs=reach[k])
        reach.append(nxt)
    can_finish: list[set[int | None]] = [set() for _ in reach]
    can_finish[-1] = reach[-1]
    for k in range(len(beats) - 1, -1, -1):
        can_finish[k] = {
            prev for prev in reach[k]
            if any(p in can_finish[k + 1] for p in _line_candidates(beats=beats, k=k, prev_pos=prev))
        }
    return reach, can_finish


def _gait_bass_line(*, beats: list[GaitBassBeat]) -> list[int]:
    """The span's bass: one position per strong-beat slot, the preference-first
    LEGAL LINE. Forward, the bass positions reachable at each beat; backward, the
    ones from which the line can still reach the span's end; then at each beat
    the first candidate in ``_gait_bass_candidates`` order that can still
    complete. A one-beat-at-a-time choice cannot see that its bass leaves the next
    beat -- often the span's tightest vertical, under both seam constraints --
    with no admissible bass (finding 0362); this can.

    Whenever that one-beat choice completes, it IS this line: each of its choices
    has a legal continuation (its own suffix), so the first completable candidate
    is the first candidate, beat by beat. The search only changes a span the
    one-beat choice could not finish. No fallback (L021, D008/D010): every
    constraint stands, nothing widens, and when NO legal line exists this raises,
    naming the onset where every line dies -- the melody/register problem,
    surfaced at source instead of deferred to the checker."""
    _reach, can_finish = _reach_sets(beats=beats)
    line: list[int] = []
    for k in range(len(beats)):
        prev_pos: int | None = line[-1] if line else None
        cands: list[int] = _line_candidates(beats=beats, k=k, prev_pos=prev_pos)
        if beats[k].prefer_motion and len(line) >= 2:
            cands = _swept(beats=beats, k=k, cands=cands, prev=beats[k - 1].pos_midi(line[-1]),
                           two_back=beats[k - 2].pos_midi(line[-2]))
        line.append(next(p for p in cands if p in can_finish[k + 1]))
    return line


def _swept(*, beats: list[GaitBassBeat], k: int, cands: list[int], prev: int, two_back: int) -> list[int]:
    """A MOVING bass's candidates at beat *k*, a return to the pitch two pulses back ranked after every other move of
    the same consonance: nearest-other alone ping-pongs two chord tones (G B G B G B under a held chord), which three
    bars of one harmony make the checker's literal_repeat, an ERROR. The legality is untouched -- the forward pass
    only re-ranks what can still finish -- so the line sweeps the chord instead. A stable sort: every other key of
    ``_gait_bass_candidates`` keeps its order."""
    beat: GaitBassBeat = beats[k]
    return sorted(cands, key=lambda p: (
        (beat.mel_midi - beat.pos_midi(p)) % 12 not in _CONSONANT_ABOVE_BASS,  # lawcheck: L028 pitch-class wrap of a vertical interval, an identity not a clock
        beat.pos_midi(p) == prev,
        beat.pos_midi(p) == two_back))
