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
from theory.harmony import parse_key

if TYPE_CHECKING:
    from common.domain import EpisodeSpec

# The grammar walks DEGREES, and its class weights are read off the diatonic scale, so it needs a
# key to know which degree-steps are steps and which are thirds. Major and minor differ only in
# the third/sixth/seventh, which moves the class of a handful of pairs; the callers here pass the
# span's own key where they have it. C major is the neutral frame for a caller that does not.
_GRAMMAR_FRAME_KEY: str = "C"
# The delivering close: a walk that ends on the dominant, handing the resolution to what follows.
_DOMINANT_CLOSE: tuple[int, ...] = (5,)
# The scale degree of the subtonic -- in a minor key the natural VII (`_minor_subtonic`).
_SUBTONIC_DEGREE: int = 7


def plan_figuration_progression(
    span_bars: int,
    cycle: tuple[int, ...] = DESCENDING_FIFTHS_DEGREE_CYCLE,
    rng: "RngSource | None" = None,
    key: str = _GRAMMAR_FRAME_KEY,
    close: tuple[int, ...] | None = None,
) -> tuple[int, ...]:
    """The root-degree progression for one figuration span.

    *close* (grammar path only) is the span's terminal contract (`planner.harmonic_grammar`): None keeps the default
    ``(5, 1)``; a span handing to a DOWNBEAT ARRIVAL ends on its dominant, ``(5,)`` (`periodic.build_spans`).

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
    assert close is None or rng is not None, "a span's terminal contract is the grammar walk's; pass its rng"
    if rng is not None:
        if close is not None:
            return plan_grammar_progression(bars=span_bars, key=key, rng=rng, close=close)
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


def _minor_subtonic(key: str) -> frozenset[int]:
    """The natural SUBTONIC (degree 7) of a MINOR key -- VII, the major triad a whole tone below
    the tonic -- or nothing in a major key, whose degree 7 is the diminished vii (already
    `_diminished_degrees`'). See `plan_episode_progression` for why a two-voice episode withholds it."""
    return frozenset({_SUBTONIC_DEGREE}) if parse_key(key)[1] == "minor" else frozenset()


def assign_episode_progressions(
    episodes: list["EpisodeSpec"], *, seed: int, voice_count: int, slice_name: str = "",
    metre: tuple[int, int] = (4, 4), key_journey: list[tuple[int, str]] | None = None,
    episode_slice: str = "",
) -> list["EpisodeSpec"]:
    """Give every episode its moving-bass harmony (`EpisodeSpec.harmonic_progression`).

    Called by the imitative model right after `plan_episodes`, from ABOVE both the planner and
    episode layers so it may reach the grammar walker the episode layer must not import (planner
    already imports episode -- the reverse would cycle). Each episode draws its own stream, salted
    by its index, so a piece's several episodes sequence independently (A005: RNG in the planner).

    *voice_count* gates the diminished-degree withholding (`plan_episode_progression`): a two-voice
    episode cannot state a root-position diminished triad, so the walk never puts one in the grid.

    A same-key `D.sequence` panel is a SEQUENCE instead (W6 section 3.1,
    `planner.sequence_progression`): its per-unit step is drawn from *slice_name*'s floor-3 runs
    and stamped as `sequence_step`, and its harmony is one unit's model shifted by the line's offset
    every unit. *metre* sizes the unit (a bar, or a statement's own bars).

    A `link` that hands on to its own key closes on that key's DOMINANT (`close=(5,)`, the
    grammar's delivering close): the statement after it is prepared, not reached from wherever the
    walk stopped (blind Bob: *"it gets there from IV, not V"*, *"arrives off a C chord, not a D"*).
    *key_journey* says which key the bar after each episode is in; a link into a new key is the
    arrival's to prepare (W3), and keeps its open walk.

    *episode_slice* (a woven genre's `episode_sequences`, 2026-10-03): EVERY same-key episode is then a sequence, its
    step drawn per episode from that slice's runs, never the previous episode's (`planner.episode_sequence_draw`); a
    delivering link still closes on its dominant. "" -- every episode as above."""
    steps: tuple[int, ...] | None = _drawn_steps(
        episodes=episodes, episode_slice=episode_slice, seed=seed, metre=metre) if episode_slice else None
    return [
        _episode_harmony(ep, index=i, seed=seed, voice_count=voice_count,
                         slice_name=slice_name, metre=metre,
                         delivers=_delivers_its_key(ep=ep, key_journey=key_journey),
                         drawn=None if steps is None else steps[i])
        for i, ep in enumerate(episodes)
    ]


def _unit(ep: "EpisodeSpec", metre: tuple[int, int]) -> int:
    """An episode's sequence UNIT in bars: a bar, or its statement's own bars when it is longer."""
    from common.episode_transposition import unit_bars
    from theory.metre import bar_length
    from theory.statement_span import statement_span

    return unit_bars(statement_span=statement_span(total_duration=ep.skeleton.total_duration, metre=metre),
                     bar_length=bar_length(metre))


def _drawn_steps(*, episodes: list["EpisodeSpec"], episode_slice: str, seed: int,
                 metre: tuple[int, int]) -> tuple[int, ...]:
    """Every episode's drawn sequence step, in order (`planner.episode_sequence_draw`)."""
    from planner.episode_sequence_draw import draw_episode_steps
    from planner.sequence_progression import units_of

    return draw_episode_steps(units=[units_of(bars=ep.bars, unit=_unit(ep, metre)) for ep in episodes],
                              slice_name=episode_slice, seed=seed, devices=[ep.device for ep in episodes])


def _delivers_its_key(
    *, ep: "EpisodeSpec", key_journey: list[tuple[int, str]] | None,
) -> bool:
    """True for a same-key `link` whose next bar is still in its key -- the statement it hands to
    is in the key the link walks in, so the link can prepare it with that key's dominant."""
    from common.domain_development import LINK_DEVICE
    from planner.key_planner import key_at_bar

    if key_journey is None or ep.device != LINK_DEVICE or ep.from_key != ep.to_key:
        return False
    return key_at_bar(key_journey=key_journey, bar=ep.start_bar + ep.bars) == ep.to_key


def _episode_harmony(
    ep: "EpisodeSpec", *, index: int, seed: int, voice_count: int, slice_name: str,
    metre: tuple[int, int], delivers: bool = False, drawn: int | None = None,
) -> "EpisodeSpec":
    """One episode's harmony: the free walk, or -- on a same-key sequence panel, or any same-key episode given a
    *drawn* step -- the sequence."""
    from dataclasses import replace as _replace
    from random import Random

    from common.constants import SEED_EPISODE_HARMONY_SALT, SEED_EPISODE_SEQUENCE_SALT
    from common.episode_transposition import unit_bars
    from planner.sequence_progression import (
        SEQUENCE_DEVICES, draw_step, load_sequence_steps, sequence_progression, units_of)
    from theory.metre import bar_length
    from theory.statement_span import statement_span

    rng: Random = Random(seed + SEED_EPISODE_HARMONY_SALT + index)
    if drawn is not None and ep.from_key == ep.to_key:
        roots: tuple[int, ...] = sequence_progression(
            bars=ep.bars, unit=_unit(ep, metre), step=drawn, key=ep.from_key, rng=rng)
        return _replace(ep, sequence_step=drawn,
                        harmonic_progression=roots[:-1] + _DOMINANT_CLOSE if delivers else roots)
    if ep.device not in SEQUENCE_DEVICES or ep.from_key != ep.to_key:
        return _replace(ep, harmonic_progression=plan_episode_progression(
            bars=ep.bars, key=ep.from_key, rng=rng, voice_count=voice_count,
            close=_DOMINANT_CLOSE if delivers else ()))
    assert slice_name, (
        f"the {ep.device} panel at bar {ep.start_bar} needs its genre's device_grammar slice to "
        f"draw its sequence step from, and none was named")
    unit: int = unit_bars(
        statement_span=statement_span(total_duration=ep.skeleton.total_duration, metre=metre),
        bar_length=bar_length(metre))
    step: int = draw_step(
        device=ep.device, units=units_of(bars=ep.bars, unit=unit),
        table=load_sequence_steps(slice_name=slice_name),
        rng=Random(seed + SEED_EPISODE_SEQUENCE_SALT + index))
    return _replace(ep, sequence_step=step, harmonic_progression=sequence_progression(
        bars=ep.bars, unit=unit, step=step, key=ep.from_key, rng=rng))


def plan_episode_progression(
    *, bars: int, key: str, rng: "RngSource", voice_count: int, close: tuple[int, ...] = (),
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
        device-schedule body's contract (`harmonic_grammar_sampler._violates_tail`): the
        spun/tiling figure has no cross-bar variation, so a held root renders as a repeated
        cell. This also switches the grammar's `same` (prolongation) OFF, which is right
        here: a held chord is the very tile we are removing.
      * ``close=()`` -- an OPEN walk by default. The episode hands to the next entry or to a
        cadence span, both of which establish their own harmony; it must not resolve itself home
        (that is the cadence's job, and a self-resolved episode would double the arrival). A link
        that hands on to its own key passes ``close=(5,)`` instead: it ends on the dominant, which
        PREPARES the statement without resolving it (`assign_episode_progressions`).

    A TWO-VOICE episode also WITHHOLDS the key's diminished-triad degree(s) from the walk
    (`_diminished_degrees`): a root-position diminished triad has no omissible tone, so two
    voices cannot state it across a half-bar (the chord is LABELLED but never sounded --
    chord_not_stated). This is what Bach's two-part inventions do -- the diminished/dominant
    colour is an IMPLIED tritone between two melodic lines or a passing chord, never a
    spelled root-position triad in the harmonic skeleton (operator ruling 2026-08-21). Three
    or more voices can spell it, so the withholding is gated on *voice_count*.

    A two-voice MINOR episode also withholds its natural VII (`_minor_subtonic`, operator ruling
    2026-09-28). The walk reads intervals, not functions, and with ii-dim withheld VII was the
    tonic's ONLY step neighbour: drawn off i 41% of the time, it sounded as a dominant that resolves
    nowhere (i-VII-i, V-VII-V), the natural 7th cancelling the leading tone a beat after it sounded
    (duetto Am/2468 bar 12, D#5 -> D5: *"it moves into a major key, too happy"*). Bach's seven minor
    two-part inventions use VII 13 times in 153 bars of minor key area and resolve it to i 0 times;
    every one sits in a SEQUENCE (8 in descending-fifths chains, 2 over a bass falling through the
    natural 7th) or a MODULATION into the relative major (3). Those are other engines' shapes -- the
    `D.sequence` panels (which do not come through here) and the seam pivot into III (V/bIII) -- so
    the free walk gives VII nothing to do. Tried first and refused on the measurement: admitting VII
    only as the step into III made the walk take VII -> III, a V-I into the relative major, three
    times in five bars (the key-finder read bars 12-14 as G then D major) and raised the walk's
    major-triad share from 47% to 52%; withholding VII brings it to 38%. The dominant of i is
    degree 5, which the resolve pass gives its leading tone (L010)."""
    assert bars >= 1, f"an episode span must have >= 1 bar, got {bars}"
    avoid: frozenset[int] = (
        _diminished_degrees(key) | _minor_subtonic(key) if voice_count == 2 else frozenset()
    )
    return plan_grammar_progression(
        bars=2 * bars, key=key, rng=rng, close=close, max_root_run=1, avoid=avoid,
    )
