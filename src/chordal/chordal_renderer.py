"""Chordal (homophonic) texture renderer — voices moving together over a bass.

The Texture-axis case-3 realiser (voice_instrument_model.md §2, finding #0080).
Where the figuration renderer spins ONE figure over a bass and the episode
renderer sequences co-equal counterpoint, this voices the harmonic grid as a
HOMOPHONIC block: the upper voices attack TOGETHER on the beat (a real chord),
voice-led from chord to chord, over a continuo bass.

Three rules the build rests on (the finding):

1. **The continuo bass is frozen context (OD-1).** The bass is not a co-equal
   contender — it is the chord ROOT per slot, voice-led by step, rendered FIRST
   as a fixed line. The upper voices are then solved AGAINST it (it is a
   `FrozenNeighbour` to their solve, not a free dimension).

2. **Voice-led, not stamped (D004 / D010).** Block chords stamped in parallel
   make the parallel fifths/octaves piece_checker rejects. The upper voices are
   voiced through the episode solver's frozen-fold path
   (`solve_episode_voice(frozen_neighbours=...)`, the per-voice core of the
   approach-A joint solve, OD-1): each upper voice is solved against the bass
   AND every already-placed upper voice, so every pairwise parallel / spacing /
   strong-beat-dissonance veto fires at SOURCE (D010 prevent). A naive stamp is
   not shippable; this is.

3. **The 3b held-off-voice rhythm (D013).** The max-coincident-attacks rule
   forbids all `voice_count` voices sharing an attack. The continuo bass attacks
   on the bar DOWNBEAT and holds the whole bar (on the harmony, gapless); the
   upper voices attack just AFTER it — the bass leads, the chord answers, the
   continuo idiom — and again at the mid-bar. So the bass falls on no upper-chord
   offset: no offset is ever a full-tutti attack, and because the bass moves only
   where the uppers hold and the uppers only where the bass holds, every
   upper-vs-bass motion is oblique. The guard
   (`piece_checker._check_max_coincident_attacks`) detects a regression; this
   generator prevents it.

Playability (2b): every chord vertical passes `forces.playability.vertical_veto`
for the scored Forces — on a keyboard the two-hands / hand-span feasibility check
(finding #0075). A vertical no two hands can hold is a planning fault the caller
sees, not a silently mis-voiced chord.

Determinism (A005): every pitch is a function of the grid, the scored register,
and the solver config — no RNG. The solver is the same deterministic DP the
episodes use, so two renders of the same brief are byte-identical.
"""

from __future__ import annotations

from dataclasses import dataclass
from fractions import Fraction

from common.domain import (
    HarmonicGrid,
    HarmonicSlot,
    Note,
    Scoring,
)
from episode.render_middle import (
    InteriorOuter,
    interior_outer_from_line,
    layer_interior_voice,
)
from forces.playability import reach_for_bodies, vertical_veto
from planner.harmonic_planner import (
    natural_scale_pcs,
    slot_at,
)
from subject_generator.harmony import (
    MAJOR_SCALE_ST,
    MINOR_SCALE_ST,
    diatonic_pos_to_midi,
    parse_key,
)
from tracer import get_tracer

__all__: list[str] = ["render_chordal"]

# The continuo bass register target (concert MIDI): the octave anchor the bass
# root hugs, so the foundation sits low and steady under the moving chords.
# Module-private (only this renderer reads it), so it lives here at minimal
# scope (the tiered-constant ruling).
_BASS_REGISTER_TARGET_MIDI: int = 43  # ~ G2, a baroque continuo floor

# The upper-chord register targets (concert MIDI), top voice first: the band each
# upper voice is anchored in, stacked in CLOSE POSITION above the bass so the
# chord is hand-spannable on the keyboard (the 2b veto: one hand spans <= 10
# semitones). The top voice sings around g' (67), the inner voice a third below —
# a tight, singable homophonic stack the right hand can hold as a unit, not
# voices flung an octave apart. Read by index from the top (voice 0 = highest);
# deeper textures extend the descent by a fixed step.
_UPPER_REGISTER_TARGETS_MIDI: tuple[int, ...] = (69, 64)
_UPPER_REGISTER_STEP_MIDI: int = 5  # how far each further-down voice descends

# The half-width (semitones) of an upper voice's compass around its register
# target: the voice voice-leads within +/- this of its target, no further. Chosen
# WITH the 5-semitone target gap so (a) the WIDEST two-voice spread
# (gap + 2*half_width = 5 + 4 = 9) stays inside the keyboard hand span (the 2b
# veto, <= 10 semitones), and (b) the bands do NOT overlap (gap 5 > 2*half_width
# 4), so the soprano can never cross below the inner voice (L004).
_UPPER_COMPASS_HALF_WIDTH: int = 2

# The continuo bass is GAPLESS and ON THE HARMONY: one note per bar from the
# downbeat, held the WHOLE bar (so it never falls silent under the chord — a gap
# is what makes the checker's common-offset walk jump a bar and read an
# upper-vs-bass parallel). It attacks on the bar downbeat, where the upper voices
# do NOT (they lag by `_CHORD_ANTICIPATION` below), so no offset is shared by all
# voices (the 3b held-off rhythm, D013). Because the bass moves only on the
# downbeat (where the uppers hold) and the uppers move only after it (where the
# bass holds), every upper-vs-bass motion is OBLIQUE — no upper-vs-bass parallel
# is possible, and the gapless bass keeps the checker's walk dense so it sees the
# oblique steps rather than a false parallel across a silence.

# The upper chord attacks per bar, as fractions of the bar: two half-note chords,
# the first an eighth-note AFTER the downbeat (so the bass leads and the chord
# answers — the continuo idiom — and the downbeat is the bass's alone), the
# second on the mid-bar. Two attacks per bar give the voice-leading solve a real
# moving line even in a one-bar span and read as a steady homophonic pulse.
_CHORD_ANTICIPATION: Fraction = Fraction(1, 8)
_CHORD_ONSET_FRACTIONS: tuple[Fraction, ...] = (
    _CHORD_ANTICIPATION, Fraction(1, 2),
)

# The diatonic root-tone offsets a voice-led bass may pick from, in any octave:
# the chord ROOT (0), the third (2) and the fifth (4) — so the continuo can walk
# by step to the nearest chord tone instead of leaping with every root.
_BASS_CHORD_TONE_OFFSETS: tuple[int, ...] = (0, 2, 4)


@dataclass(frozen=True)
class _ChordSlotPlan:
    """One bar's homophonic plan: the upper-chord attack onsets (just after the
    downbeat and at the mid-bar), the continuo bass attack onset (the downbeat)
    and its end (the bar end — gapless), the slot harmony, and the local key
    frame the bar voices in."""

    bar: int
    chord_onsets: tuple[Fraction, ...]  # the upper-voice attacks (lagging the bass)
    bar_end: Fraction                   # exclusive end of the bar
    bass_onset: Fraction                # the continuo attack (the downbeat)
    bass_end: Fraction                  # exclusive end of the bass note (bar end)
    slot: HarmonicSlot
    frame_key: str


def _bar_plans(
    start_bar: int,
    bars: int,
    bar_length: Fraction,
    harmonic_grid: HarmonicGrid,
    frame_key: str,
) -> list[_ChordSlotPlan]:
    """One `_ChordSlotPlan` per bar of the span. The continuo bass attacks on the
    downbeat and holds the WHOLE bar (gapless, on the harmony); the upper voices
    attack just after it and again at the mid-bar (two half-note chords). The bass
    falls on no upper-chord offset, so no offset is ever shared by all
    `voice_count` voices (the 3b held-off rhythm, D013), and the bass and the
    upper voices never move together (oblique motion → no upper-vs-bass
    parallel)."""
    plans: list[_ChordSlotPlan] = []
    for i in range(bars):
        bar: int = start_bar + i
        bar_start: Fraction = (bar - 1) * bar_length
        bar_end: Fraction = bar * bar_length
        slot: HarmonicSlot = slot_at(grid=harmonic_grid, onset=bar_start)
        chord_onsets: tuple[Fraction, ...] = tuple(
            bar_start + bar_length * f for f in _CHORD_ONSET_FRACTIONS
        )
        plans.append(_ChordSlotPlan(
            bar=bar,
            chord_onsets=chord_onsets,
            bar_end=bar_end,
            bass_onset=bar_start,
            bass_end=bar_end,
            slot=slot,
            frame_key=frame_key,
        ))
    return plans


def _chord_root_degree(slot: HarmonicSlot, frame_key: str) -> int:
    """The slot chord's root as a 1-based degree of *frame_key*'s natural scale.
    A raised root (a secondary dominant) maps to the degree one semitone below
    it (the same mapping chord_degrees_in_frame uses)."""
    pcs: tuple[int, ...] = natural_scale_pcs(key=frame_key)
    for d in range(1, 8):
        if pcs[d - 1] == slot.root_pc:
            return d
    for d in range(1, 8):
        if (pcs[d - 1] + 1) % 12 == slot.root_pc:
            return d
    assert False, (
        f"slot root pc {slot.root_pc} maps to no degree in frame {frame_key!r}"
    )


def _nearest_chord_tone_pos(
    root_pos: int,
    prev_midi: int | None,
    seed_target_midi: int,
    inst_low: int,
    inst_high: int,
    root_pc: int,
    scale: tuple[int, ...],
) -> int:
    """The bass diatonic position (root / third / fifth in any octave) nearest
    the previous bass note (or *seed_target_midi* on the first bar), kept on the
    instrument. So the continuo walks by the smallest step to the next chord
    instead of leaping with the root — a voice-led foundation. The root is
    preferred on ties so the harmony keeps its bass."""
    target: int = prev_midi if prev_midi is not None else seed_target_midi
    best_pos: int | None = None
    best_key: tuple[int, int] | None = None
    for offset in _BASS_CHORD_TONE_OFFSETS:
        for octave in range(0, 9):
            # The chord tone is the root degree plus the diatonic offset (a
            # third / fifth above the root), realised at this octave.
            pos: int = octave * 7 + root_pos + offset
            midi: int = diatonic_pos_to_midi(pos=pos, root_pc=root_pc, scale=scale)
            if midi < inst_low or midi > inst_high:
                continue
            # Prefer the smallest melodic step; break ties toward the root.
            key: tuple[int, int] = (abs(midi - target), 0 if offset == 0 else 1)
            if best_key is None or key < best_key:
                best_key, best_pos = key, pos
    assert best_pos is not None, (
        f"no bass chord tone (root degree pos {root_pos}) fits the continuo "
        f"register [{inst_low}, {inst_high}]"
    )
    return best_pos


def _render_continuo_bass(
    plans: list[_ChordSlotPlan],
    bass_voice: int,
    scoring: Scoring,
) -> tuple[list[Note], InteriorOuter]:
    """The frozen continuo bass (OD-1): one held root-position chord tone per
    bar, voice-led by step, syncopated off the upper-chord attack (3b). Returns:

    * the REAL syncopated bass Notes (one per bar, attacking at the bar's
      `bass_onset` — the off-beat — and held to the bar end), for emission;
    * the frozen `InteriorOuter` the upper voices voice-lead against, sampled on
      the UPPER-CHORD (downbeat) grid: its value at each downbeat is the bass
      pitch SOUNDING there (the previous bar's bass, held across the bar line; the
      first downbeat takes bar 1's own bass as the reference, since no bass has
      sounded yet). The bass moves only at the off-beat, where the upper voices
      hold; the upper voices move only at the downbeat, where the bass holds — so
      every upper-vs-bass motion is OBLIQUE and no upper-vs-bass parallel is even
      possible. The frozen context still pins the upper voices to a vertical
      consonant against the held bass."""
    inst = scoring.assignments[bass_voice]
    frame_key: str = plans[0].frame_key
    root_pc, mode = parse_key(key=frame_key)
    scale: tuple[int, ...] = MAJOR_SCALE_ST if mode == "major" else MINOR_SCALE_ST

    # The real bass: (onset, midi, degree, duration) per bar at the off-beat.
    bar_midi: list[int] = []
    bar_degree: list[int] = []
    prev_midi: int | None = None
    for plan in plans:
        root_degree: int = _chord_root_degree(slot=plan.slot, frame_key=frame_key)
        root_pos: int = root_degree - 1  # 0-based diatonic degree index
        pos: int = _nearest_chord_tone_pos(
            root_pos=root_pos, prev_midi=prev_midi,
            seed_target_midi=_BASS_REGISTER_TARGET_MIDI,
            inst_low=inst.sounding_low, inst_high=inst.sounding_high,
            root_pc=root_pc, scale=scale,
        )
        midi: int = diatonic_pos_to_midi(pos=pos, root_pc=root_pc, scale=scale)
        bar_midi.append(midi)
        bar_degree.append((pos % 7) + 1)
        prev_midi = midi

    notes: list[Note] = [
        Note(
            pitch=bar_midi[i], onset=plan.bass_onset,
            duration=plan.bass_end - plan.bass_onset,
            voice=bass_voice, degree=bar_degree[i],
        )
        for i, plan in enumerate(plans)
    ]

    # The frozen context on the UPPER-CHORD grid: the bass pitch SOUNDING at each
    # upper attack. The bass is gapless (one note per bar, whole bar), so at every
    # upper attack inside bar i the sounding bass is bar i's bass. The upper
    # voices voice-lead against this sustained, on-harmony vertical.
    held_line: list[tuple[Fraction, int, int, Fraction]] = []
    for i, plan in enumerate(plans):
        onsets: tuple[Fraction, ...] = plan.chord_onsets
        for j, onset in enumerate(onsets):
            seg_end: Fraction = (
                onsets[j + 1] if j + 1 < len(onsets) else plan.bar_end
            )
            held_line.append((onset, bar_midi[i], bar_degree[i], seg_end - onset))
    frozen: InteriorOuter = interior_outer_from_line(
        voice=bass_voice, raw_line=held_line, key=frame_key,
    )
    return notes, frozen


def _upper_register_target(upper_voice: int) -> int:
    """The concert-MIDI register target for an upper chord voice (voice 0 = the
    top). The first voices read the close-position stack `_UPPER_REGISTER_TARGETS
    _MIDI`; a deeper texture extends the descent by `_UPPER_REGISTER_STEP_MIDI`
    per further voice, so the chord stays a tight stack however many voices it
    has."""
    if upper_voice < len(_UPPER_REGISTER_TARGETS_MIDI):
        return _UPPER_REGISTER_TARGETS_MIDI[upper_voice]
    extra: int = upper_voice - (len(_UPPER_REGISTER_TARGETS_MIDI) - 1)
    return _UPPER_REGISTER_TARGETS_MIDI[-1] - extra * _UPPER_REGISTER_STEP_MIDI


def _frozen_from_rendered(
    voice: int,
    notes: list[Note],
    frame_key: str,
) -> InteriorOuter:
    """Build a frozen `InteriorOuter` from an already-RENDERED (spelled) upper
    voice, so the next voice down is voice-led against it. The line's notes carry
    spelled (possibly raised) pitches; the diatonic position is recovered from
    the note's DEGREE at the octave whose natural-degree MIDI matches the spelled
    pitch (tolerating a chromatic +1 raise — a leading tone is still degree 7 for
    voice-leading). Register facts read these natural positions; pitch-class facts
    read the degrees, both the frame the checker judges."""
    root_pc, mode = parse_key(key=frame_key)
    scale: tuple[int, ...] = MAJOR_SCALE_ST if mode == "major" else MINOR_SCALE_ST
    line: list[Note] = sorted(notes, key=lambda n: n.onset)

    def _natural_pos(pitch: int, degree: int) -> int:
        # The octave whose natural-degree MIDI is the spelled pitch, or one
        # semitone below it (a raised leading tone). Search a generous octave
        # band so any rendered register resolves.
        for octave in range(0, 11):
            pos: int = octave * 7 + (degree - 1)
            nat: int = diatonic_pos_to_midi(pos=pos, root_pc=root_pc, scale=scale)
            if nat == pitch or nat == pitch - 1:
                return pos
        assert False, (
            f"no diatonic octave maps degree {degree} to spelled pitch {pitch} "
            f"(root_pc {root_pc}) for the frozen upper voice {voice}"
        )

    positions: list[int] = [_natural_pos(n.pitch, n.degree) for n in line]
    base_pos: int = positions[0]
    return InteriorOuter(
        voice=voice,
        degrees=tuple(n.degree for n in line),
        pitch_levels=tuple(p - base_pos for p in positions),
        grid_positions=tuple((n.onset, n.duration) for n in line),
        opening_degree=line[0].degree,
        base_pos=base_pos,
    )


def _render_upper_voice(
    upper_voice: int,
    frozen: list[InteriorOuter],
    plans: list[_ChordSlotPlan],
    scoring: Scoring,
    metre: tuple[int, int],
    harmonic_grid: HarmonicGrid,
    top_voice: int,
) -> list[Note]:
    """One upper voice, voice-led as a moving line against the frozen prior
    voices (the bass and any already-placed upper voices). Reuses
    `layer_interior_voice` — the shared free-line-vs-frozen-context solve that is
    the per-voice core of the approach-A joint solve (OD-1): every pairwise
    parallel / spacing / strong-beat-dissonance veto folds over the frozen
    context, so the chord progression is voice-led at source (D004 / D010), never
    a stamped block.

    The upper voice rides the MERGED grid of the frozen voices (so it attacks on
    every chord onset), is anchored in its OWN register band (above the bass, in
    close position so the chord is hand-spannable), and is spelled against the
    grid by `layer_interior_voice`.

    Its compass is a TIGHT band around its register target — clamped to the
    instrument — not the keyboard's full union: the upper voices must stay a
    hand-spannable stack (the 2b veto), so each is held within
    `_UPPER_COMPASS_HALF_WIDTH` of its target rather than free across the whole
    keyboard. The widest two upper targets plus their windows stay inside one
    hand's span by construction."""
    target: int = _upper_register_target(upper_voice=upper_voice)
    inst = scoring.assignments[upper_voice]
    compass: tuple[int, int] = (
        max(inst.sounding_low, target - _UPPER_COMPASS_HALF_WIDTH),
        min(inst.sounding_high, target + _UPPER_COMPASS_HALF_WIDTH),
    )
    # The TOP voice's span-boundary chords are pinned imperfect against the bass
    # (frozen[0], the continuo), so a span boundary cannot start or end a parallel
    # perfect into the adjacent cadence stamp (the imperfect-endpoint invariant,
    # #0080). Inner voices need no boundary pin — the top-vs-bass outer pair is
    # where a seam parallel perfect forms.
    boundary_bass: InteriorOuter | None = frozen[0] if upper_voice == top_voice else None
    return layer_interior_voice(
        outers=frozen,
        interior_voice=upper_voice,
        interior_compass=compass,
        key=plans[0].frame_key,
        metre=metre,
        mode=parse_key(key=plans[0].frame_key)[1],
        harmonic_grid=harmonic_grid,
        top_voice=top_voice,
        register_target_midi=target,
        boundary_imperfect_against=boundary_bass,
    )


def _veto_chord_verticals(
    notes: list[Note],
    scoring: Scoring,
) -> None:
    """The 2b playability gate: every realised chord vertical must pass the
    Forces-conditioned `vertical_veto`. Group the pitches sounding at each
    distinct onset by the physical instrument (body) carrying them — on a
    keyboard all hands ride one body, so this is the two-hands / hand-span
    feasibility check (#0075). A vertical no two hands can hold is a planning
    fault the caller must see, so assert with the veto reason (D015 permits an
    assert on an unstable/infeasible plan, distinct from a musical fault)."""
    reach = reach_for_bodies(
        frozenset(inst.body or inst.name for inst in scoring.assignments.values())
    )
    body_of: dict[int, str] = {
        v: (inst.body or inst.name) for v, inst in scoring.assignments.items()
    }
    onsets: list[Fraction] = sorted({n.onset for n in notes})
    for onset in onsets:
        sounding: list[Note] = [
            n for n in notes if n.onset <= onset < n.onset + n.duration
        ]
        by_body: dict[str, list[int]] = {}
        for n in sounding:
            by_body.setdefault(body_of[n.voice], []).append(n.pitch)
        pitches_by_body: dict[str, tuple[int, ...]] = {
            body: tuple(sorted(pitches)) for body, pitches in by_body.items()
        }
        veto: str | None = vertical_veto(
            pitches_by_body=pitches_by_body,
            reach_by_body={b: reach[b] for b in pitches_by_body},
        )
        assert veto is None, (
            f"chordal vertical at onset {onset} ({pitches_by_body}) is "
            f"unplayable on the scored Forces: {veto}. The chord voicing must "
            f"keep every body's simultaneity hand-reachable (#0075/2b) — widen "
            f"the register, thin the chord, or rescore; do not emit an "
            f"unplayable vertical."
        )


def render_chordal(
    start_bar: int,
    bars: int,
    bar_length: Fraction,
    metre: tuple[int, int],
    harmonic_grid: HarmonicGrid,
    scoring: Scoring,
    voice_count: int,
    frame_key: str,
) -> list[Note]:
    """Render a chordal (homophonic) span to Notes: upper voices moving together
    over a continuo bass, voice-led from chord to chord.

    The bass (voice `voice_count - 1`) is the frozen continuo root line; the
    upper voices (0 .. voice_count - 2) are solved as moving lines against it and
    each other (the approach-A frozen fold, OD-1). The upper voices attack
    together on each bar (a real chord); the bass is syncopated off that attack
    (3b, D013). Every vertical passes the 2b playability veto.

    Parallel-clean and spacing-clean by construction: the per-voice frozen-fold
    solve vetoes every parallel perfect / spacing breach / unprepared strong-beat
    dissonance against the bass and every prior upper voice at source (D010), so
    the checker finds none."""
    assert voice_count >= 2, (
        f"chordal texture needs at least two voices (a chord over a bass), "
        f"got voice_count={voice_count}"
    )
    bass_voice: int = voice_count - 1
    top_voice: int = 0
    plans: list[_ChordSlotPlan] = _bar_plans(
        start_bar=start_bar, bars=bars, bar_length=bar_length,
        harmonic_grid=harmonic_grid, frame_key=frame_key,
    )

    bass_notes, bass_frozen = _render_continuo_bass(
        plans=plans, bass_voice=bass_voice, scoring=scoring,
    )

    notes: list[Note] = list(bass_notes)
    frozen: list[InteriorOuter] = [bass_frozen]
    # Upper voices placed top-DOWN so each sees the voices above it already
    # fixed: the soprano against the bass, then each inner voice against the
    # bass AND the soprano (and any inner voice above it). Every new line is
    # voice-led against ALL prior lines — the chord is voiced as a unit.
    for upper_voice in range(0, bass_voice):
        upper_notes: list[Note] = _render_upper_voice(
            upper_voice=upper_voice, frozen=frozen, plans=plans,
            scoring=scoring, metre=metre, harmonic_grid=harmonic_grid,
            top_voice=top_voice,
        )
        notes.extend(upper_notes)
        frozen.append(_frozen_from_rendered(
            voice=upper_voice, notes=upper_notes, frame_key=frame_key,
        ))

    _veto_chord_verticals(notes=notes, scoring=scoring)

    notes.sort(key=lambda n: (n.onset, n.voice))
    get_tracer().trace_decision(
        f"L2c Chordal bars {start_bar}-{start_bar + bars - 1} in {frame_key}: "
        f"{voice_count - 1} upper voices voice-led as a block over a downbeat "
        f"continuo bass (v{bass_voice}), homophonic"
    )
    return notes
