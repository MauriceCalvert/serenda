"""Figuration content generator — the prelude body (figure over bass).

The non-imitative sibling of episode_renderer. Where the episode
renderer sequences a subject-derived PairedSkeleton into co-equal
counterpoint, this realises a single generic broken-chord figure over a
supporting bass directly from the progression-driven harmonic grid
(docs/Tier3_Design/prelude_probe.md §4.5, PD-6). The two fairness fixes
of Probe 1 live here and in harmonic_planner._figuration_bar_proto: the
harmony is a goal-directed progression (not #0061's transposition
sequence) and the texture is figure/accompaniment (not the
invention-episode co-equal pair).

Determinism (A005): every pitch is a direct function of the grid and the
fixed figure constants — no RNG. Chromatic spelling is the same grid-
driven spell_lines the other renderers use, so dominant-prep leading
tones and secondary dominants colour the figure for free.
"""

import logging
from fractions import Fraction

from common.constants import (
    FIGURATION_BASS_INVERSION_OFFSETS,
    FIGURATION_BASS_ROOT_BIAS,
    FIGURATION_CHORD_TONE_LADDER,
    FIGURATION_CHROMATIC_PATTERN,
    FIGURATION_DRIVE_FUNCTIONS,
    FIGURATION_FIGURE_NOTE_VALUE,
    FIGURATION_FIGURE_ROLE_WAVE,
    FIGURATION_LOWER_TARGET_MIDI,
    FIGURATION_MELODY_PEAK_INDICES,
    FIGURATION_UPPER_TARGET_MIDI,
    PIECE_MAX_SPACING_SEMITONES,
    PIECE_PERFECT_SEMITONE_CLASSES,
    VALID_FIGURE_FAMILIES,
)
from common.domain import (
    FigurationSpec,
    HarmonicGrid,
    HarmonicSlot,
    Note,
    Scoring,
)
from checker.piece_checker import is_parallel_perfect_pair
from figuration.figuration_checker import figuration_bass_rhythm_faults
from figuration.rhythm_budget import (
    bass_note_band,
    choose_bass_rhythm,
    choose_soprano_rhythm,
    harmonic_tension,
    soprano_note_count,
)
from planner.harmonic_planner import natural_scale_pcs, slot_at, spell_lines
from subject_generator.harmony import (
    MAJOR_SCALE_ST,
    MINOR_SCALE_ST,
    diatonic_pos_to_midi,
    parse_key,
)
from subject_generator.metre import is_strong_beat_onset
from tracer import get_tracer

logger: logging.Logger = logging.getLogger(__name__)


def _root_degree_in_frame(slot: HarmonicSlot, frame_key: str) -> int:
    """The slot chord's root as a 1-based degree of *frame_key*'s natural
    scale. A raised root (a cross-frame secondary dominant) maps to the
    degree one semitone below it, as chord_degrees_in_frame does."""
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


def _voice_octave(
    root_degree: int,
    frame_key: str,
    target_midi: int,
    max_offset: int,
    inst_low: int,
    inst_high: int,
) -> int:
    """Octave placing this bar's chord root nearest *target_midi* while
    keeping the whole figure (root .. root+max_offset) on the instrument.

    Choosing the octave by distance to a FIXED target gives register
    continuity: a high root degree picks a lower octave than a low one, so
    successive bars' figures hover in the same band rather than leaping
    with the harmony."""
    root_pc, mode = parse_key(key=frame_key)
    scale: tuple[int, ...] = MAJOR_SCALE_ST if mode == "major" else MINOR_SCALE_ST
    best_oct: int | None = None
    best_dist: int | None = None
    for o in range(0, 9):
        base_pos: int = o * 7 + (root_degree - 1)
        root_midi: int = diatonic_pos_to_midi(
            pos=base_pos, root_pc=root_pc, scale=scale,
        )
        top_midi: int = diatonic_pos_to_midi(
            pos=base_pos + max_offset, root_pc=root_pc, scale=scale,
        )
        if root_midi < inst_low or top_midi > inst_high:
            continue
        dist: int = abs(root_midi - target_midi)
        if best_dist is None or dist < best_dist:
            best_dist, best_oct = dist, o
    assert best_oct is not None, (
        f"no octave places the figuration root (degree {root_degree} of "
        f"{frame_key!r}, span +{max_offset}) inside instrument range "
        f"[{inst_low}, {inst_high}]"
    )
    return best_oct


def _bar_figure_positions(
    bar_start: Fraction,
    bar_end: Fraction,
) -> list[Fraction]:
    """Onsets of the broken-chord stream filling one bar: a steady
    FIGURATION_FIGURE_NOTE_VALUE subdivision. The final note is shortened
    if the bar length is not an exact multiple (defensive: odd metres)."""
    onsets: list[Fraction] = []
    t: Fraction = bar_start
    while t < bar_end:
        onsets.append(t)
        t += FIGURATION_FIGURE_NOTE_VALUE
    return onsets


def _bar_base_positions(
    bar: int,
    spec: FigurationSpec,
    scoring: Scoring,
    bar_length: Fraction,
    harmonic_grid: HarmonicGrid,
    frame_key: str,
    max_offset: int,
) -> tuple[HarmonicSlot, int, int]:
    """The bar's slot and the upper/lower diatonic base positions
    (octave * 7 + root degree - 1), with each voice's octave chosen near
    its register target. Shared by both figure families."""
    upper_voice: int = spec.lead_voice
    lower_voice: int = 1 - upper_voice
    bar_start: Fraction = (bar - 1) * bar_length
    slot: HarmonicSlot = slot_at(grid=harmonic_grid, onset=bar_start)
    root_degree: int = _root_degree_in_frame(slot=slot, frame_key=frame_key)
    upper_oct: int = _voice_octave(
        root_degree=root_degree, frame_key=frame_key,
        target_midi=FIGURATION_UPPER_TARGET_MIDI, max_offset=max_offset,
        inst_low=scoring.assignments[upper_voice].sounding_low,
        inst_high=scoring.assignments[upper_voice].sounding_high,
    )
    lower_oct: int = _voice_octave(
        root_degree=root_degree, frame_key=frame_key,
        target_midi=FIGURATION_LOWER_TARGET_MIDI, max_offset=0,
        inst_low=scoring.assignments[lower_voice].sounding_low,
        inst_high=scoring.assignments[lower_voice].sounding_high,
    )
    return (
        slot,
        upper_oct * 7 + (root_degree - 1),
        lower_oct * 7 + (root_degree - 1),
    )


def _spell_chord_tone(natural_midi: int, slot: HarmonicSlot) -> int:
    """Raise a natural chord-tone MIDI by a semitone where the slot warrants
    it (a leading tone under a functioning dominant — the OD-1/B2 chord
    raise). Inline equivalent of spell_lines' chord-raise pass for a leaping
    figure (no stepwise-descent exception applies to an arpeggio); used by
    the chromatic path, which computes final MIDI directly so its explicit
    chromatic neighbours bypass spell_lines."""
    if natural_midi % 12 in slot.raised_natural_pcs:
        return natural_midi + 1
    return natural_midi


def render_figuration(
    spec: FigurationSpec,
    scoring: Scoring,
    bar_length: Fraction,
    metre: tuple[int, int],
    harmonic_grid: HarmonicGrid,
    figure_family: str,
) -> list[Note]:
    """Render one figuration span to Notes (figure over bass), in the
    family the lock selects (Probe 2 / prelude_probe.md §5).

    Per bar the slot chord (from the progression grid) is realised as a
    figure in the upper voice over a voice-led bass in the lower voice. The
    "arpeggio" family arpeggiates chord tones in a COMPUTED rhythm (the budget
    engine, finding #0073); the "chromatic" family threads chromatic lower
    neighbours between them.

    Parallel-clean by construction: see _render_arpeggio_span.
    """
    assert figure_family in VALID_FIGURE_FAMILIES, (
        f"unknown figure_family {figure_family!r}"
    )
    if figure_family == "chromatic":
        return _render_chromatic_span(
            spec=spec, scoring=scoring, bar_length=bar_length,
            harmonic_grid=harmonic_grid,
        )
    return _render_arpeggio_span(
        spec=spec, scoring=scoring, bar_length=bar_length, metre=metre,
        harmonic_grid=harmonic_grid,
    )


def _imperfect_above(upper_midi: int, bass_midi: int) -> bool:
    """True if *upper_midi* sits an imperfect consonance (a third/sixth — not a
    unison/octave/fifth) above *bass_midi*. The figure's boundary notes must
    satisfy this so a seam can never be a parallel PERFECT (D013)."""
    return (upper_midi - bass_midi) % 12 not in PIECE_PERFECT_SEMITONE_CLASSES


def _bass_line_pos(
    root_base_pos: int,
    prev_bass_midi: int | None,
    ceil_midi: int,
    inst_low: int,
    inst_high: int,
    pos_midi,
) -> int:
    """The bar's bass position (prelude_full.md S2): the chord tone — root, 3rd
    or 5th, in any octave — nearest the previous bass note, so the bass walks by
    step (an alternating-inversion sequence line) instead of leaping with the
    root. Kept on the instrument and below the figure register (no crossing);
    the first bar seeds from the bass register target."""
    target: int = (
        prev_bass_midi if prev_bass_midi is not None
        else FIGURATION_LOWER_TARGET_MIDI
    )
    best_pos: int | None = None
    best_dist: int | None = None
    for inv in FIGURATION_BASS_INVERSION_OFFSETS:
        for oct_shift in range(-2, 3):
            pos: int = root_base_pos + inv + 7 * oct_shift
            m: int = pos_midi(pos)
            if m < inst_low or m > inst_high or m >= ceil_midi:
                continue
            # Prefer the root: it only inverts when an inversion is closer than
            # the root by more than the bias (so the harmony keeps its bass).
            dist: int = abs(m - target) + (0 if inv == 0 else FIGURATION_BASS_ROOT_BIAS)
            if best_dist is None or dist < best_dist:
                best_dist, best_pos = dist, pos
    assert best_pos is not None, (
        f"no bass chord tone fits the register [{inst_low}, {inst_high}) "
        f"below {ceil_midi}"
    )
    return best_pos


def _walk_parallel(
    prev_bass: int, prev_fig: int, this_bass: int, this_fig: int,
) -> bool:
    """True if the bass moving prev_bass->this_bass under the figure moving
    prev_fig->this_fig is a parallel perfect (both same direction into the same
    perfect interval mod 12). The walking bass uses this to refuse a beat.

    Delegates to the checker's authority (#0087, A007/L017): the two verticals
    are (figure-over-bass) before and after the move, so the figure is the
    upper-voice argument and the bass the lower. There is exactly one MIDI
    parallel-perfect predicate in the codebase and it lives in piece_checker;
    this seam guard must agree with the checker that judges the result, by
    construction rather than by coincidence."""
    return is_parallel_perfect_pair(
        a1=prev_fig, b1=prev_bass, a2=this_fig, b2=this_bass,
    )


def _first_legal_bass(
    cands: list[int],
    prev_m: int,
    pf: int,
    tf: int,
    last: bool,
    close_midi: int,
    fig_floor_midi: int,
    bass_floor_midi: int,
    inst_low: int,
    inst_high: int,
    allow_repeat: bool,
    pos_midi,
) -> int | None:
    """The first candidate position that is on the instrument, below the figure
    (no crossing) and inside the spacing window, does not re-strike *prev_m*
    (unless *allow_repeat* — the last-resort pass), forms no parallel perfect
    with the figure (D013), and — at the bar's last onset — does not sit a
    perfect below the figure's closing note (the imperfect-seam invariant).
    Returns None if every candidate is refused."""
    for c in cands:
        m: int = pos_midi(c)
        if m < inst_low or m > inst_high or m >= fig_floor_midi or m < bass_floor_midi:
            continue
        if not allow_repeat and m == prev_m:
            continue
        if last and (close_midi - m) % 12 in PIECE_PERFECT_SEMITONE_CLASSES:
            continue
        if _walk_parallel(prev_m, pf, m, tf):
            continue
        return c
    return None


def _walk_bass_pitches(
    onsets: list[Fraction],
    is_strong: list[bool],
    anchor_pos: int,
    next_anchor_pos: int,
    chord_root_pos: int,
    close_midi: int,
    fig_at,
    fig_floor_midi: int,
    bass_floor_midi: int,
    inst_low: int,
    inst_high: int,
    pos_midi,
) -> list[int]:
    """A NON-STALLING walking bass pitch for each engine onset (finding #0073):
    the bar's rhythm comes from the partition engine; this lays the melodic line
    over it. The first onset takes the bar anchor; STRONG onsets take a chord
    tone (root/3rd/5th), WEAK onsets a passing step, the LAST onset the step
    approach to the next bar's anchor.

    The line NEVER re-strikes a pitch to fill time (the rejected stall): it
    always moves by step/neighbour, ranging the register as needed so a fast
    passage has somewhere to go. Equal pitches are refused first and only
    admitted as a last resort if every move is otherwise illegal. Parallel- and
    seam-cleanliness are enforced at source (_first_legal_bass), never repaired."""
    chord_offsets: tuple[int, ...] = (0, 2, 4)  # root, 3rd, 5th in the bass
    positions: list[int] = [anchor_pos]
    n: int = len(onsets)
    nxt_m: int = pos_midi(next_anchor_pos)
    for k in range(1, n):
        prev: int = positions[-1]
        prev_m: int = pos_midi(prev)
        pf: int = fig_at(onsets[k - 1])
        tf: int = fig_at(onsets[k])
        last: bool = k == n - 1
        if last:
            cands: list[int] = sorted(
                {next_anchor_pos - 1, next_anchor_pos + 1, next_anchor_pos,
                 next_anchor_pos - 2, next_anchor_pos + 2},
                key=lambda p: abs(p - next_anchor_pos),
            )
        elif is_strong[k]:
            mid_target: float = (prev_m + nxt_m) / 2
            cands = sorted(
                {chord_root_pos + o + 7 * oc
                 for o in chord_offsets for oc in (-2, -1, 0, 1)},
                key=lambda p: abs(pos_midi(p) - mid_target),
            )
        else:
            # Weak onsets step from the previous note — prev itself is excluded
            # so a passing tone always MOVES (the non-stalling rule).
            target_m: float = prev_m + (nxt_m - prev_m) / (n - k)
            cands = sorted(
                {prev - 2, prev - 1, prev + 1, prev + 2},
                key=lambda p: abs(pos_midi(p) - target_m),
            )
        chosen: int | None = _first_legal_bass(
            cands=cands, prev_m=prev_m, pf=pf, tf=tf, last=last,
            close_midi=close_midi, fig_floor_midi=fig_floor_midi,
            bass_floor_midi=bass_floor_midi, inst_low=inst_low,
            inst_high=inst_high, allow_repeat=False, pos_midi=pos_midi,
        )
        if chosen is None:
            chosen = _first_legal_bass(
                cands=cands, prev_m=prev_m, pf=pf, tf=tf, last=last,
                close_midi=close_midi, fig_floor_midi=fig_floor_midi,
                bass_floor_midi=bass_floor_midi, inst_low=inst_low,
                inst_high=inst_high, allow_repeat=True, pos_midi=pos_midi,
            )
        positions.append(chosen if chosen is not None else prev)
    return positions


def _span_open_voicing(
    upper_base_pos: int,
    lower_base_pos: int,
    ladder: tuple[int, ...],
    peak_indices: tuple[int, ...],
    inst_low: int,
    inst_high: int,
    pos_midi,
) -> tuple[int, int]:
    """The first bar of a span: pick (bass_pos, peak_offset) whose downbeat
    vertical (peak over bass) is IMPERFECT — so the cadence -> span seam can
    never be a parallel perfect whatever the cadence played — AND within the
    spacing ceiling, preferring the highest peak then a bass near the register
    target. Brute-forced over the chord-tone inversions and the upper peaks (a
    handful of combinations), deterministic."""
    ceil_midi: int = pos_midi(upper_base_pos)
    best: tuple[tuple[int, int], int, int] | None = None
    for peak_i in peak_indices:
        peak_off: int = ladder[peak_i]
        pk: int = pos_midi(upper_base_pos + peak_off)
        for inv in FIGURATION_BASS_INVERSION_OFFSETS:
            for oct_shift in range(-2, 3):
                bpos: int = lower_base_pos + inv + 7 * oct_shift
                bm: int = pos_midi(bpos)
                if bm < inst_low or bm > inst_high or bm >= ceil_midi:
                    continue
                if pk - bm > PIECE_MAX_SPACING_SEMITONES or not _imperfect_above(pk, bm):
                    continue
                key: tuple[int, int] = (pk, -abs(bm - FIGURATION_LOWER_TARGET_MIDI))
                if best is None or key > best[0]:
                    best = (key, bpos, peak_off)
    assert best is not None, "no clean span-open voicing fits the register"
    return best[1], best[2]


def _render_arpeggio_span(
    spec: FigurationSpec,
    scoring: Scoring,
    bar_length: Fraction,
    metre: tuple[int, int],
    harmonic_grid: HarmonicGrid,
) -> list[Note]:
    """The arpeggio family (prelude_full.md S1-S3, rhythm recomputed by #0073):
    a voiced broken-chord figure in a COMPUTED rhythm with an EMERGENT MELODY on
    top, over a non-stalling walking bass whose rhythm is the soprano's
    complement.

    Per bar the slot chord is voiced as a three-tone stack [anchor, mid, peak]
    above the bass (FIGURATION_CHORD_TONE_LADDER). The PEAK is chosen as the
    chord tone nearest the previous bar's peak, so a stepwise top line rises
    across the span. Both voices' rhythms are COMPUTED from a per-bar budget and
    realised through the shared partition engine (rhythm_budget, A002/D005), not
    drawn from a table: the soprano figure gets a note count rising with the arc
    and on a driving harmony (it holds a figure across a stretch); the bass gets
    the INVERSE band and the renderer picks the member most rhythmically
    complementary to the realised soprano (it runs where the soprano sustains,
    sustains where it runs). The soprano's role wave forces the figure to open on
    the peak and close on the anchor; the bass walks step-wise over the engine's
    onsets, never re-striking a pitch.

    Parallel-clean by an IMPERFECT-ENDPOINT invariant: the figure closes EVERY
    bar on a chord tone IMPERFECT above the bass note sounding under it, so the
    bar boundary and the span<->cadence seam can never be a parallel PERFECT; the
    walking bass additionally refuses, at source, any onset that would form a
    parallel perfect with the figure (D013) — prevention, never repair."""
    upper_voice: int = spec.lead_voice
    lower_voice: int = 1 - upper_voice
    frame_key: str = spec.from_key
    root_pc, mode = parse_key(key=frame_key)
    scale: tuple[int, ...] = MAJOR_SCALE_ST if mode == "major" else MINOR_SCALE_ST
    ladder: tuple[int, ...] = FIGURATION_CHORD_TONE_LADDER
    max_offset: int = max(ladder)
    bass_inst = scoring.assignments[lower_voice]

    def pos_midi(pos: int) -> int:
        return diatonic_pos_to_midi(pos=pos, root_pc=root_pc, scale=scale)

    # (onset, duration, natural-midi, degree) per voice, before spelling.
    raw: dict[int, list[tuple[Fraction, Fraction, int, int]]] = {
        upper_voice: [], lower_voice: [],
    }
    prev_peak_midi: int | None = None
    prev_bass_midi: int | None = None

    for bar in range(spec.start_bar, spec.start_bar + spec.bars):
        bar_start: Fraction = (bar - 1) * bar_length
        bar_end: Fraction = bar * bar_length
        slot, upper_base_pos, lower_base_pos = _bar_base_positions(
            bar=bar, spec=spec, scoring=scoring, bar_length=bar_length,
            harmonic_grid=harmonic_grid, frame_key=frame_key,
            max_offset=max_offset,
        )

        # S2: a voice-led bass (the chord tone nearest the previous bass) and
        # the emergent-melody peak (nearest the previous peak). A span's first
        # bar instead brute-forces an imperfect, spacing-safe opening voicing,
        # since it has no in-span predecessor and faces the cadence seam.
        if prev_peak_midi is None:
            bass_pos, peak_off = _span_open_voicing(
                upper_base_pos=upper_base_pos, lower_base_pos=lower_base_pos,
                ladder=ladder, peak_indices=FIGURATION_MELODY_PEAK_INDICES,
                inst_low=bass_inst.sounding_low, inst_high=bass_inst.sounding_high,
                pos_midi=pos_midi,
            )
        else:
            bass_pos = _bass_line_pos(
                root_base_pos=lower_base_pos, prev_bass_midi=prev_bass_midi,
                ceil_midi=pos_midi(upper_base_pos),
                inst_low=bass_inst.sounding_low, inst_high=bass_inst.sounding_high,
                pos_midi=pos_midi,
            )
            peak_idx: int = min(
                FIGURATION_MELODY_PEAK_INDICES,
                key=lambda i: abs(pos_midi(upper_base_pos + ladder[i]) - prev_peak_midi),
            )
            peak_off: int = ladder[peak_idx]
        bass_midi: int = pos_midi(bass_pos)
        prev_peak_midi = pos_midi(upper_base_pos + peak_off)

        # The figure CLOSES (and the bar's low anchor is) the lowest chord tone
        # imperfect above this bar's bass — the parallel invariant, generalised
        # to the inverted bass. mid is the highest chord tone between them.
        close_off: int = min(
            o for o in ladder
            if _imperfect_above(pos_midi(upper_base_pos + o), bass_midi)
        )
        mid_off: int = max(
            (o for o in ladder if close_off < o < peak_off), default=close_off,
        )
        tones: list[int] = [
            upper_base_pos + close_off,
            upper_base_pos + mid_off,
            upper_base_pos + peak_off,
        ]
        prev_bass_midi = bass_midi

        # Arc + drive: density rises toward the span's cadence and on a driving
        # harmony (a span's last bar always drives — the approach to the close).
        # The lead figure's count moves with the arc; the bass takes the inverse.
        arc_pos: Fraction = Fraction(bar - spec.start_bar, max(1, spec.bars - 1))
        is_pre_cadence: bool = bar == spec.start_bar + spec.bars - 1
        drive: bool = slot.function in FIGURATION_DRIVE_FUNCTIONS or is_pre_cadence

        # The SOPRANO figure rhythm — COMPUTED from the budget — then this bar's
        # broken-chord shape (the role wave: open on the peak, close on the
        # anchor, so the figure top is the emergent melody and the close is
        # imperfect above the bass).
        s_count: int = soprano_note_count(
            arc_pos=arc_pos, metre=metre, bar_length=bar_length,
        )
        s_durs: list[Fraction] = choose_soprano_rhythm(
            bar_length=bar_length, metre=metre, zone_onset=bar_start, count=s_count,
        )
        roles: list[int] = [
            FIGURATION_FIGURE_ROLE_WAVE[i % len(FIGURATION_FIGURE_ROLE_WAVE)]
            for i in range(len(s_durs))
        ]
        roles[0] = 2  # open on the peak
        if len(roles) > 1:
            roles[-1] = 0  # close on the anchor (imperfect above the bass)
        fig_start: int = len(raw[upper_voice])
        t: Fraction = bar_start
        for role, dur in zip(roles, s_durs):
            pos: int = tones[role]
            raw[upper_voice].append((t, dur, pos_midi(pos), (pos % 7) + 1))
            t += dur
        bar_fig: list[tuple[Fraction, Fraction, int, int]] = raw[upper_voice][fig_start:]

        # The next bar's bass anchor — the walk's target, and the contour
        # distance (diatonic steps) that sizes the bass run.
        if bar + 1 < spec.start_bar + spec.bars:
            _ns, next_ub, next_lb = _bar_base_positions(
                bar=bar + 1, spec=spec, scoring=scoring, bar_length=bar_length,
                harmonic_grid=harmonic_grid, frame_key=frame_key,
                max_offset=max_offset,
            )
            next_anchor_pos: int = _bass_line_pos(
                root_base_pos=next_lb, prev_bass_midi=bass_midi,
                ceil_midi=pos_midi(next_ub),
                inst_low=bass_inst.sounding_low, inst_high=bass_inst.sounding_high,
                pos_midi=pos_midi,
            )
        else:
            next_anchor_pos = bass_pos

        def fig_at(when: Fraction, _bf=bar_fig) -> int:
            cur: int = _bf[0][2]
            for onset, _d, midi, _g in _bf:
                if onset > when:
                    break
                cur = midi
            return cur

        fig_lo: int = min(m for _o, _d, m, _g in bar_fig)
        fig_hi: int = max(m for _o, _d, m, _g in bar_fig)
        bass_floor_midi: int = max(
            bass_inst.sounding_low, fig_hi - PIECE_MAX_SPACING_SEMITONES,
        )

        # The BASS rhythm — the soprano's COMPLEMENT: an inverse-density band,
        # floored to cover the contour to the next anchor, from which the most
        # rhythmically complementary partition is chosen (it runs where the
        # soprano sustains, sustains where it runs). The walk then lays a
        # non-stalling melodic line over those onsets.
        contour_steps: int = abs(next_anchor_pos - bass_pos)
        tension: int = harmonic_tension(root_pc=slot.root_pc, tonic_pc=root_pc)
        band: tuple[int, int] = bass_note_band(
            soprano_count=s_count, drive=drive, tension=tension,
            contour_steps=contour_steps, metre=metre, bar_length=bar_length,
        )
        b_durs: list[Fraction] = choose_bass_rhythm(
            bar_length=bar_length, metre=metre, zone_onset=bar_start,
            band=band, soprano_durations=s_durs,
        )
        bass_onsets: list[Fraction] = []
        t = bar_start
        for d in b_durs:
            bass_onsets.append(t)
            t += d
        is_strong: list[bool] = [
            is_strong_beat_onset(onset=o, metre=metre) for o in bass_onsets
        ]
        positions: list[int] = _walk_bass_pitches(
            onsets=bass_onsets, is_strong=is_strong, anchor_pos=bass_pos,
            next_anchor_pos=next_anchor_pos, chord_root_pos=lower_base_pos,
            close_midi=bar_fig[-1][2], fig_at=fig_at, fig_floor_midi=fig_lo,
            bass_floor_midi=bass_floor_midi,
            inst_low=bass_inst.sounding_low, inst_high=bass_inst.sounding_high,
            pos_midi=pos_midi,
        )
        # Emit, coalescing consecutive equal pitches into ONE sustained note (a
        # held bass, never a re-articulation) — the sole place a repeat becomes
        # a tie rather than a re-strike.
        k: int = 0
        while k < len(positions):
            j: int = k
            while j + 1 < len(positions) and positions[j + 1] == positions[k]:
                j += 1
            onset: Fraction = bass_onsets[k]
            end: Fraction = (
                bass_onsets[j + 1] if j + 1 < len(bass_onsets) else bar_end
            )
            bpos: int = positions[k]
            raw[lower_voice].append(
                (onset, end - onset, pos_midi(bpos), (bpos % 7) + 1),
            )
            k = j + 1

    get_tracer().trace_decision(
        f"L2f Figuration bars {spec.start_bar}-"
        f"{spec.start_bar + spec.bars - 1} in {frame_key}: arpeggio "
        f"figure with emergent melody (v{upper_voice}) over voice-led bass "
        f"(v{lower_voice})"
    )

    # Coordinated chromatic spelling over both lines against the grid.
    ordered: list[tuple[int, list[tuple[Fraction, Fraction, int, int]]]] = sorted(
        raw.items(),
    )
    for _v, items in ordered:
        items.sort(key=lambda t: t[0])
    spelled: list[list[int]] = spell_lines(
        lines=[
            ([m for _o, _d, m, _g in items], [o for o, _d, _m, _g in items])
            for _v, items in ordered
        ],
        grid=harmonic_grid,
    )
    notes: list[Note] = []
    for (voice, items), pitches in zip(ordered, spelled):
        for (onset, dur, _nat, degree), pitch in zip(items, pitches):
            notes.append(Note(
                pitch=pitch, onset=onset, duration=dur, voice=voice,
                degree=degree,
            ))
    notes.sort(key=lambda n: (n.onset, n.voice))

    # The bass rhythm is COMPUTED never to stall; this guard detects a regression
    # at source (D010, #0073) — the budget should make it unreachable.
    stalls: list[str] = figuration_bass_rhythm_faults(
        notes=notes, spec=spec, bar_length=bar_length,
    )
    assert not stalls, (
        "figuration bass stalled despite the computed-rhythm budget — fix the "
        f"budget/walk in rhythm_budget.py, not here (#0073): {stalls}"
    )
    return notes


def _render_chromatic_span(
    spec: FigurationSpec,
    scoring: Scoring,
    bar_length: Fraction,
    harmonic_grid: HarmonicGrid,
) -> list[Note]:
    """The chromatic family (Probe 2, §5.2): each weak eighth is the
    chromatic LOWER NEIGHBOUR of the next chord tone (a semitone below it,
    resolving up by step). Final MIDI is computed directly — the explicit
    chromatic neighbours bypass spell_lines (whose chord-raise pass is
    applied inline to chord tones via _spell_chord_tone). Every chromatic
    neighbour resolves by a semitone to a licit chord tone, so the figural
    chromatic warrant (amended L010) licenses it; the neighbours fall on
    weak beats, so no strong-beat dissonance arises."""
    upper_voice: int = spec.lead_voice
    lower_voice: int = 1 - upper_voice
    frame_key: str = spec.from_key
    root_pc, mode = parse_key(key=frame_key)
    scale: tuple[int, ...] = MAJOR_SCALE_ST if mode == "major" else MINOR_SCALE_ST
    max_offset: int = max(off for off, _n in FIGURATION_CHROMATIC_PATTERN)

    notes: list[Note] = []
    for bar in range(spec.start_bar, spec.start_bar + spec.bars):
        bar_start: Fraction = (bar - 1) * bar_length
        bar_end: Fraction = bar * bar_length
        slot, upper_base_pos, lower_base_pos = _bar_base_positions(
            bar=bar, spec=spec, scoring=scoring, bar_length=bar_length,
            harmonic_grid=harmonic_grid, frame_key=frame_key,
            max_offset=max_offset,
        )

        onsets: list[Fraction] = _bar_figure_positions(
            bar_start=bar_start, bar_end=bar_end,
        )
        for i, onset in enumerate(onsets):
            dur: Fraction = min(FIGURATION_FIGURE_NOTE_VALUE, bar_end - onset)
            offset, is_neighbour = FIGURATION_CHROMATIC_PATTERN[
                i % len(FIGURATION_CHROMATIC_PATTERN)
            ]
            pos: int = upper_base_pos + offset
            chord_tone: int = _spell_chord_tone(
                natural_midi=diatonic_pos_to_midi(
                    pos=pos, root_pc=root_pc, scale=scale,
                ),
                slot=slot,
            )
            midi: int = chord_tone - 1 if is_neighbour else chord_tone
            notes.append(Note(
                pitch=midi, onset=onset, duration=dur, voice=upper_voice,
                degree=(pos % 7) + 1,
            ))

        bass_midi: int = _spell_chord_tone(
            natural_midi=diatonic_pos_to_midi(
                pos=lower_base_pos, root_pc=root_pc, scale=scale,
            ),
            slot=slot,
        )
        notes.append(Note(
            pitch=bass_midi, onset=bar_start, duration=bar_end - bar_start,
            voice=lower_voice, degree=(lower_base_pos % 7) + 1,
        ))

    get_tracer().trace_decision(
        f"L2f Figuration bars {spec.start_bar}-"
        f"{spec.start_bar + spec.bars - 1} in {frame_key}: chromatic-neighbour "
        f"figure (v{upper_voice}) over held bass (v{lower_voice})"
    )
    notes.sort(key=lambda n: (n.onset, n.voice))
    return notes
