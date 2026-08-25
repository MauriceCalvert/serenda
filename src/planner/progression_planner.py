"""Progression planner -- composed functional progressions for the
non-imitative models (the through-composed harmonic engine).

A composition_model supplies the *shape* of a span's harmony; this module
is the shared shape library that turns a span length into a real,
goal-directed progression of root degrees. It is the engine the prelude,
the minuet and (later) the ground bass all draw on -- the lift out of the
old four-chord bar-loop the operator's ear read as "a series of arpeggios,
not a prelude" (2026-06-22): a loop is not a progression.

The figuration (prelude) shape is the DESCENDING CIRCLE OF FIFTHS -- the
canonical prelude backbone -- anchored on the tonic at both ends so the
sequence resolves home before the cadence stamp takes over (no V -> IV
retrogression into a self-prepared cadence's pre-dominant, #0053).

Determinism (A005): a progression is a pure function of the span length --
no RNG, no piece state. The returned degrees are diatonic scale degrees in
the span's local key; chord quality per mode (and the leading tone where a
V resolves down a fifth into a tonic) is assigned downstream by
harmonic_planner._resolve, so the shape is mode-agnostic here.
"""

from typing import TYPE_CHECKING

from common.constants import DESCENDING_FIFTHS_DEGREE_CYCLE
from planner.harmonic_grammar import plan_grammar_progression
from rng import RngSource
from theory.grid_harmony import natural_scale_pcs

if TYPE_CHECKING:
    from common.domain import EpisodeSpec

# The grammar walks DEGREES, and its class weights are read off the diatonic scale, so it needs a
# key to know which degree-steps are steps and which are thirds. Major and minor differ only in
# the third/sixth/seventh, which moves the class of a handful of pairs; the callers here pass the
# span's own key where they have it. C major is the neutral frame for a caller that does not.
_GRAMMAR_FRAME_KEY: str = "C"


def plan_figuration_progression(
    span_bars: int,
    cycle: tuple[int, ...] = DESCENDING_FIFTHS_DEGREE_CYCLE,
    rng: "RngSource | None" = None,
    key: str = _GRAMMAR_FRAME_KEY,
) -> tuple[int, ...]:
    """The root-degree progression for one figuration span.

    With *rng* (the caller's planner stream) the interior is walked by the measured harmonic
    GRAMMAR (`planner.harmonic_grammar`) -- the campaign's step 3. Without it, the historical
    behaviour: walk *cycle* (default a descending circle of fifths, I IV vii iii vi ii V). The
    endpoint contract is identical either way, which is what makes the grammar a drop-in: the
    cadence handoff does not know the difference.

    The cycle path survives for callers that have no planner stream to draw from, and for the
    genres whose ground IS the genre. It is not a fallback (L021): where it runs it is the
    authored answer, not a degraded one.

    Historical description of the cycle path, unchanged: tonic-anchored at both ends.

    The cycle selects the harmonic flavour (the minuet draws one per piece from
    GAIT_PROGRESSION_CYCLES for harmonic variety; the prelude keeps the default).
    Whatever the cycle, the tail is resolved home so the sequence hands cleanly
    to the cadence -- the variety lives in the phrase interior.

    One degree per bar. The walk opens on the tonic (cycle[0] == 1) and is
    resolved home at the close so the harmony hands cleanly to the cadence:

    - span_bars >= 2: the final bar is the tonic (T -> the cadence's own
      pre-dominant; never a span-ending V that would retrogress into it).
    - span_bars >= 3: the penultimate bar is the dominant, so the sequence
      closes with a real V -> I rather than an arbitrary mid-cycle chord.

    Interior V -> I arrivals fall out of the cycle for free (... ii V | I ...),
    giving the leading tones a circle-of-fifths prelude colours through
    _resolve's dominant upgrade. Examples (degrees):

        span_bars=1  -> (1,)
        span_bars=2  -> (1, 1)
        span_bars=3  -> (1, 5, 1)
        span_bars=11 -> (1, 4, 7, 3, 6, 2, 5, 1, 4, 5, 1)
    """
    assert span_bars >= 1, (
        f"a figuration span must have >= 1 bar, got {span_bars}"
    )
    assert cycle and cycle[0] == 1, (
        f"a progression cycle must open on the tonic (degree 1), got {cycle}"
    )
    if rng is not None:
        return plan_grammar_progression(bars=span_bars, key=key, rng=rng)
    degrees: list[int] = [cycle[i % len(cycle)] for i in range(span_bars)]
    if span_bars >= 2:
        degrees[-1] = 1   # resolve the sequence home (T -> cadence PD)
    if span_bars >= 3:
        degrees[-2] = 5   # ... approached by its dominant (a real V -> I)
    return tuple(degrees)


def _diminished_degrees(key: str) -> frozenset[int]:
    """The scale degrees of *key* whose natural triad is DIMINISHED -- degree 7 in a
    major key (vii-dim), degree 2 in a minor key (ii-dim). A diminished triad has NO
    omissible tone (the root+dim-fifth tritone names its quality, so root, third AND
    fifth are all essential; checker.piece_checker_harmony._omissible_fifth), which a
    two-voice texture cannot state across a half-bar. Computed from the scale, not
    hard-coded, so it follows the key's own spelling."""
    pcs: tuple[int, ...] = natural_scale_pcs(key=key)

    def _semitones_above_root(degree: int, third_or_fifth: int) -> int:
        """The interval (semitones) from *degree*'s pitch class up to the chord tone
        *third_or_fifth* scale-steps above it -- a real interval between two pitch
        classes, one unit."""
        root_pc: int = pcs[(degree - 1) % 7]
        tone_pc: int = pcs[(degree - 1 + third_or_fifth) % 7]
        return (tone_pc - root_pc) % 12  # lawcheck: L028 semitone interval between two pitch classes

    return frozenset(
        d for d in range(1, 8)
        if _semitones_above_root(d, 2) == 3 and _semitones_above_root(d, 4) == 6
    )


def assign_episode_progressions(
    episodes: list["EpisodeSpec"], *, seed: int, voice_count: int,
) -> list["EpisodeSpec"]:
    """Give every episode its moving-bass harmony (`EpisodeSpec.harmonic_progression`).

    Called by the imitative model right after `plan_episodes`, from ABOVE both the planner and
    episode layers so it may reach the grammar walker the episode layer must not import (planner
    already imports episode -- the reverse would cycle). Each episode draws its own stream, salted
    by its index, so a piece's several episodes sequence independently (A005: RNG in the planner).

    *voice_count* gates the diminished-degree withholding (`plan_episode_progression`): a two-voice
    episode cannot state a root-position diminished triad, so the walk never puts one in the grid."""
    from dataclasses import replace as _replace
    from random import Random

    from common.constants import SEED_EPISODE_HARMONY_SALT

    return [
        _replace(ep, harmonic_progression=plan_episode_progression(
            bars=ep.bars, key=ep.from_key,
            rng=Random(seed + SEED_EPISODE_HARMONY_SALT + i),
            voice_count=voice_count,
        ))
        for i, ep in enumerate(episodes)
    ]


def plan_episode_progression(
    *, bars: int, key: str, rng: "RngSource", voice_count: int,
) -> tuple[int, ...]:
    """One episode span's moving-bass harmony: a root DEGREE per HALF-bar, so the
    returned tuple is ``2 * bars`` degrees in *key*.

    The imitative episode was a single held transposition-root triad for its whole
    span (`harmonic_planner_lines._episode_bar_proto`, now retired): a non-modulating
    gap has zero transposition, so the chord-tone figure saw one chord across the bar
    and TILED it (`prize_C_7_21` bars 7/19-20; operator ruling 2026-08-21 -- episodes
    need real harmonic motion). This gives the span a real SEQUENCE over a moving bass
    instead.

    The walk is the SAME mined, genre-invariant root-motion grammar the figuration path
    draws (`planner.harmonic_grammar`; A002 -- one walker, not two), measured not fitted
    (`constants_harmonic_grammar`). Two departures from the figuration call, both because
    the episode is a MID-piece span whose figure tiles one cell per chord:

      * ``max_root_run=1`` -- the harmony must move every half-bar, exactly the
        device-schedule body's contract (`harmonic_grammar_sampler._forbidden_next`): the
        spun/tiling figure has no cross-bar variation, so a held root renders as a repeated
        cell. This also switches the grammar's `same` (prolongation) OFF, which is right
        here: a held chord is the very tile we are removing.
      * ``close=()`` -- an OPEN walk. The episode hands to the next entry or to a cadence
        span, both of which establish their own harmony; it must not resolve itself home
        (that is the cadence's job, and a self-resolved episode would double the arrival).

    A TWO-VOICE episode also WITHHOLDS the key's diminished-triad degree(s) from the walk
    (`_diminished_degrees`): a root-position diminished triad has no omissible tone, so two
    voices cannot state it across a half-bar (the chord is LABELLED but never sounded --
    chord_not_stated). This is what Bach's two-part inventions do -- the diminished/dominant
    colour is an IMPLIED tritone between two melodic lines or a passing chord, never a
    spelled root-position triad in the harmonic skeleton (operator ruling 2026-08-21). Three
    or more voices can spell it, so the withholding is gated on *voice_count*."""
    assert bars >= 1, f"an episode span must have >= 1 bar, got {bars}"
    avoid: frozenset[int] = (
        _diminished_degrees(key) if voice_count == 2 else frozenset()
    )
    return plan_grammar_progression(
        bars=2 * bars, key=key, rng=rng, close=(), max_root_run=1, avoid=avoid,
    )


# The WTC prelude's single tonic-anchored harmonic arc (846 architecture;
# the WTC 846 prelude architecture (source dossier retired in the canonical.db rebuild, #0269)). Module-private -- only
# plan_prelude_arc composes it. The cycle walk above is a per-bar churn; this arc gives
# the harmony STAGES that TRAVEL, with no chord ever held more than _ARC_MAX_BARS_PER_
# CHORD bars (operator ruling 2026-07-11: "no more than 2 bars" -- a longer hold reads as
# a rut with the current static figure).
_ARC_MIN_BARS: int = 12                          # below this the arc has no room; use the cycle
_ARC_MAX_BARS_PER_CHORD: int = 2                 # the operator's harmonic-rhythm cap
_ARC_HEAD_CELL: tuple[int, ...] = (1, 2, 5, 1)   # 846's cadential tonic prolongation (I-ii-V-I)
_ARC_EXCURSION: tuple[int, ...] = (4, 7, 3, 6, 2)  # descending-fifths interior (head owns 1, dominant owns 5)


def plan_prelude_arc(span_bars: int) -> tuple[int, ...]:
    """The WTC prelude's whole-body harmonic arc for one home-key span: a tonic-
    PROLONGATION head (the cadential I-ii-V-I cell, chords changing every bar), ONE
    directed descending-fifths EXCURSION, a DOMINANT arrival and a TONIC close that hands
    home to the cadence stamp (846; WTC 846 prelude family, authored; source dossier retired in the canonical.db rebuild, #0269). NO chord is held more than
    _ARC_MAX_BARS_PER_CHORD bars, so the harmony always travels and never stalls in a rut
    (operator ruling: "no more than 2 bars"). A short span (< _ARC_MIN_BARS) has no room
    and falls back to the directed cycle. Deterministic (A005): a pure function of the
    span length. NB the diatonic circle is only ~7 chords, so a LONG span fills with a
    long tonic-prolongation head -- richer chords (7ths / applied dominants) are the next
    lever to fill length with fresh harmony rather than more head."""
    assert span_bars >= 1, f"a prelude arc span must have >= 1 bar, got {span_bars}"
    if span_bars < _ARC_MIN_BARS:
        return plan_figuration_progression(span_bars)
    hold: int = _ARC_MAX_BARS_PER_CHORD
    # The directed second half: excursion (<= hold bars/degree) -> dominant -> tonic.
    tail: list[int] = []
    for degree in _ARC_EXCURSION:
        tail += [degree] * hold
    tail += [5] * hold + [1] * hold
    if len(tail) > span_bars - len(_ARC_HEAD_CELL):
        # Not enough room for a doubled tail + a real head: walk each stage ONCE.
        tail = list(_ARC_EXCURSION) + [5, 1]
    head_bars: int = span_bars - len(tail)
    # Head: the cadential cell tiled -- the chord changes every bar, and the only repeat
    # is a two-bar tonic at each cell seam (<= hold), so the head never stalls either.
    head: list[int] = [_ARC_HEAD_CELL[i % len(_ARC_HEAD_CELL)] for i in range(head_bars)]
    return tuple((head + tail)[:span_bars])
