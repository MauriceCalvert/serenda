"""The gait bass placement: a light, consonant, parallel-clean chord tone below
the melody on every strong beat, laid as ONE line over the span, and the
seam-imperfect bass position for the development span.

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
    FIGURATION_LOWER_TARGET_MIDI,
    PIECE_CONSONANT_SEMITONE_CLASSES,
    PIECE_PERFECT_SEMITONE_CLASSES,
)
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
    key); *inst_low*/*inst_high* the bass instrument's sounding compass.
    *seam_mel_midi* names the melody pitch sounding at a span seam against this
    held bass (None off the seam), and *require_root* marks the piece's FIRST
    sonority (finding 0315)."""

    onset: Fraction
    duration: Fraction
    prev_mel_midi: int | None
    mel_midi: int
    bass_base_pos: int
    inst_low: int
    inst_high: int
    seam_mel_midi: int | None
    pos_midi: PosMidi
    require_root: bool


def _gait_bass_candidates(
    *, beat: GaitBassBeat, prev_pos: int | None, prev_bass_midi: int | None,
) -> list[int]:
    """Every legal bass position for *beat*, in preference order: a chord tone
    (root/3rd/5th, any octave) sounding below the melody, CONSONANT under it (no
    fourth/tritone/second), within the instrument, forming no parallel perfect
    with the melody's move from the previous bass (D013). Preference: the root,
    then the nearest to the previous bass (stepwise), then an imperfect interval.

    At a span seam *beat.seam_mel_midi* names the melody pitch that SOUNDS at the
    seam against this (sustained) bass -- the span's first melody note at its
    open, its last at its close (which may be a weak note under the held last
    bass, not the note on this bass's own onset). The bass is then forced
    imperfect under that seam note (no octave/fifth), so neither span seam can
    complete a parallel perfect into the abutting cadence stamp. It is ALSO forced
    consonant there, which refuses the fourth -- measured stricter than Bach and
    NOT relaxed, because relaxing it alone widens the outer gap (finding 0398).

    When *beat.require_root* is set the candidates narrow to the chord ROOT: the
    piece's FIRST sonority is a structural arrival that must plant the root in
    the bass (piece_checker_harmony.check_rooted_arrivals, finding 0315). An empty
    list means no legal bass follows *prev_pos* here; the line search decides
    what that means for the span."""
    target: int = prev_bass_midi if prev_bass_midi is not None else FIGURATION_LOWER_TARGET_MIDI
    legal: list[tuple[int, int, int]] = []  # (pos, midi, chord offset)
    for o in _BASS_CHORD_OFFSETS:
        if beat.require_root and o != 0:
            continue  # a structural opening plants the ROOT, not an inversion
        for oc in range(-3, 3):
            pos: int = beat.bass_base_pos + o + 7 * oc
            m: int = beat.pos_midi(pos)
            if m < beat.inst_low or m > beat.inst_high or m >= beat.mel_midi:
                continue
            iv: int = (beat.mel_midi - m) % 12
            if iv not in _CONSONANT_ABOVE_BASS:
                continue
            if beat.seam_mel_midi is not None:
                # Imperfect AND consonant under the pitch sounding at the seam,
                # so the seam vertical cannot be one end of a parallel perfect.
                if m >= beat.seam_mel_midi:
                    continue
                seam_iv: int = (beat.seam_mel_midi - m) % 12
                if seam_iv in PIECE_PERFECT_SEMITONE_CLASSES or seam_iv not in _CONSONANT_ABOVE_BASS:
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
            0 if t[2] == 0 else 1,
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
        return (f"no root-position bass fits below the opening melody {beat.mel_midi} in "
                f"[{beat.inst_low}, {beat.inst_high}] -- the piece's first sonority must plant the "
                "root (rooted-arrival, finding 0315); widen the register or revisit the opening "
                "melody (L021, fallback is a sin)")
    after: list[int] = sorted(beats[k - 1].pos_midi(p) for p in prevs if p is not None)
    seam: str = (f", imperfect under the seam pitch {beat.seam_mel_midi}"
                 if beat.seam_mel_midi is not None else "")
    return (f"no legal gait bass line exists for this span: every parallel-clean consonant "
            f"chord-tone line dies at onset {beat.onset}, below melody {beat.mel_midi} in "
            f"[{beat.inst_low}, {beat.inst_high}]{seam}, after previous bass {after} (every "
            "earlier bass choice was searched) -- revisit the melody or the register; never "
            "degrade to a parallel or dissonant bass (L021, fallback is a sin)")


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
    line: list[int] = []
    for k in range(len(beats)):
        prev_pos: int | None = line[-1] if line else None
        line.append(next(
            p for p in _line_candidates(beats=beats, k=k, prev_pos=prev_pos) if p in can_finish[k + 1]
        ))
    return line


def _seam_bass_position(
    *, mel_pos: int, chord_degrees: frozenset[int],
    near: int, pl_low: int, pl_high: int,
) -> int:
    """A chord-tone bass position (in the absolute diatonic-position frame)
    below *mel_pos*, IMPERFECT under it (a third or sixth, not a fifth/octave),
    nearest *near*. The span's opening and closing verticals are pinned here so
    neither can complete a parallel perfect into the abutting cadence stamp --
    the solver cannot see the next span, so the seam is forced imperfect at
    source, exactly as the gait bass does. No fallback (L021, D008/D010): if no
    imperfect chord tone fits below the melody, this raises rather than degrading
    to a perfect or non-chord-tone seam bass -- the #0278 hard-stop, surfacing the
    register/planner problem instead of deferring the fault to the checker."""
    imperfect: list[int] = [
        p for p in range(pl_low, pl_high + 1)
        if p < mel_pos
        and ((p % 7) + 1) in chord_degrees  # lawcheck: L028 diatonic-degree wrap (position -> scale degree), an identity not a clock
        and (mel_pos - p) % 7 in (2, 5)  # lawcheck: L028 diatonic wrap of a vertical interval, an identity not a clock
    ]
    assert imperfect, (
        f"no imperfect chord-tone bass (a third or sixth) fits below seam melody position "
        f"{mel_pos} in [{pl_low}, {pl_high}] for chord {sorted(chord_degrees)} -- widen the "
        f"register or revisit the melody; never degrade to a perfect or non-chord-tone seam "
        f"bass (L021, fallback is a sin)"
    )
    return min(imperfect, key=lambda p: abs(p - near))
