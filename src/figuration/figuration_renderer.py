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
    FIGURATION_BASS_BEAT_VALUE,
    FIGURATION_BASS_DRIVE_FUNCTIONS,
    FIGURATION_BASS_INVERSION_OFFSETS,
    FIGURATION_BASS_ROOT_BIAS,
    FIGURATION_BASS_RUN_VALUE,
    FIGURATION_CHORD_TONE_LADDER,
    FIGURATION_CHROMATIC_PATTERN,
    FIGURATION_FIGURE_NOTE_VALUE,
    FIGURATION_FIGURE_RHYTHMS,
    FIGURATION_LOWER_TARGET_MIDI,
    FIGURATION_PHRASE_BARS,
    FIGURATION_MELODY_PEAK_INDICES,
    FIGURATION_UPPER_TARGET_MIDI,
    PIECE_MAX_SPACING_SEMITONES,
    VALID_FIGURE_FAMILIES,
)
from common.domain import (
    FigurationSpec,
    HarmonicGrid,
    HarmonicSlot,
    Note,
    Scoring,
)
from planner.harmonic_planner import natural_scale_pcs, slot_at, spell_lines
from subject_generator.harmony import (
    MAJOR_SCALE_ST,
    MINOR_SCALE_ST,
    diatonic_pos_to_midi,
    parse_key,
)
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


def span_phrase_count(bars: int) -> int:
    """How many figure-rhythm sections (phrases) a span of *bars* occupies —
    one per FIGURATION_PHRASE_BARS, rounded up. The driver advances the global
    rhythm cursor by this between spans so no rhythm repeats (S3)."""
    return (bars + FIGURATION_PHRASE_BARS - 1) // FIGURATION_PHRASE_BARS


def render_figuration(
    spec: FigurationSpec,
    scoring: Scoring,
    bar_length: Fraction,
    metre: tuple[int, int],
    harmonic_grid: HarmonicGrid,
    figure_family: str,
    pattern_start: int = 0,
) -> list[Note]:
    """Render one figuration span to Notes (figure over bass), in the
    family the lock selects (Probe 2 / prelude_probe.md §5).

    Per bar the slot chord (from the progression grid) is realised as a
    figure in the upper voice over a voice-led bass in the lower voice. The
    "arpeggio" family arpeggiates chord tones in a per-section rhythm
    (prelude_full.md S1-S3); the "chromatic" family threads chromatic lower
    neighbours between them. *pattern_start* is the global figure-rhythm
    cursor at this span's first bar, so each section draws an unused rhythm.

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
        spec=spec, scoring=scoring, bar_length=bar_length,
        harmonic_grid=harmonic_grid, pattern_start=pattern_start,
    )


def _imperfect_above(upper_midi: int, bass_midi: int) -> bool:
    """True if *upper_midi* sits an imperfect consonance (a third/sixth — not a
    unison/octave/fifth) above *bass_midi*. The figure's boundary notes must
    satisfy this so a seam can never be a parallel PERFECT (D013)."""
    return (upper_midi - bass_midi) % 12 not in (0, 7)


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
    perfect interval mod 12). The walking bass uses this to refuse a beat."""
    i1: int = (prev_fig - prev_bass) % 12
    if i1 not in (0, 7) or (this_fig - this_bass) % 12 != i1:
        return False
    bd: int = (this_bass > prev_bass) - (this_bass < prev_bass)
    fd: int = (this_fig > prev_fig) - (this_fig < prev_fig)
    return bd != 0 and bd == fd


def _walking_bass(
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
    """A WALKING bass for one bar (prelude_full.md S3c): an independent line,
    one note per *onset*, departing the bar's anchor and approaching the NEXT
    bar's anchor by step. STRONG beats take a CHORD TONE (root/3rd/5th —
    consonant with the chord-tone figure, R015); WEAK beats take a passing step
    between them. The final beat is the step approach to the next anchor, chosen
    so the bar's closing vertical (figure-close over this note) stays imperfect
    and the bar-line seam parallel-clean. Every beat is refused if it would make
    a parallel perfect with the figure (D013) or leave the no-crossing / spacing
    window below the figure — prevention at source, never repair."""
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
                {chord_root_pos + o + 7 * oc for o in chord_offsets for oc in (-2, -1, 0, 1)},
                key=lambda p: abs(pos_midi(p) - mid_target),
            )
        else:
            target_m: float = prev_m + (nxt_m - prev_m) / (n - k)
            cands = sorted(
                {prev - 2, prev - 1, prev, prev + 1, prev + 2},
                key=lambda p: abs(pos_midi(p) - target_m),
            )
        chosen: int | None = None
        for c in cands:
            m: int = pos_midi(c)
            if m < inst_low or m > inst_high or m >= fig_floor_midi or m < bass_floor_midi:
                continue
            if last and (close_midi - m) % 12 in (0, 7):
                continue
            if _walk_parallel(prev_m, pf, m, tf):
                continue
            chosen = c
            break
        positions.append(chosen if chosen is not None else prev)
    return positions


def _bass_passing_pos(pos: int, nxt: int) -> int | None:
    """The single diatonic passing position between *pos* and *nxt* when they
    are a THIRD apart (two diatonic steps), else None. A third is the only gap
    one passing tone fills stepwise on BOTH sides — the run-bar subdivision."""
    if abs(nxt - pos) != 2:
        return None
    return pos + (1 if nxt > pos else -1)


def _voice_bass_rhythm(
    positions: list[int],
    onsets: list[Fraction],
    next_anchor_pos: int,
    drive: bool,
    fig_at,
    fig_floor_midi: int,
    bass_floor_midi: int,
    inst_low: int,
    inst_high: int,
    pos_midi,
) -> list[tuple[Fraction, int]]:
    """Voice the crotchet walking line *positions* into a VARIED rhythm
    (prelude_full.md S3, bass redesigned): returns (onset, position) attacks —
    the renderer derives each duration from the gap to the next attack.

    Two contour-driven transforms, both at source (D008, no repair pass):
      - MERGE: consecutive equal positions collapse to ONE attack, so a pitch
        the walk would re-strike is held as a SUSTAINED note (the old quaver-
        walk stall becomes a breath). Applies on every bar.
      - SUBDIVIDE (drive bars only): when a held attack steps a THIRD to the
        next attack WITHIN the bar, a passing quaver is inserted in its tail, so
        the bar flows in running eighths. The passing tone is refused unless it
        is a clean diatonic step below the figure (parallel-clean, in the
        no-crossing / spacing window) — the generator then keeps the crotchet.

    The bar's LAST attack is never subdivided: it is the seam note the figure
    closes imperfect above (the bar-line parallel invariant), so it stays
    whole."""
    run_value: Fraction = FIGURATION_BASS_RUN_VALUE
    attacks: list[tuple[Fraction, int]] = []
    i: int = 0
    while i < len(positions):
        pos: int = positions[i]
        j: int = i
        while j + 1 < len(positions) and positions[j + 1] == pos:
            j += 1
        onset: Fraction = onsets[i]
        end: Fraction = (
            onsets[j + 1] if j + 1 < len(onsets)
            else onsets[-1] + FIGURATION_BASS_BEAT_VALUE
        )
        is_last: bool = j + 1 >= len(positions)
        passing: int | None = (
            _bass_passing_pos(pos=pos, nxt=positions[j + 1])
            if drive and not is_last else None
        )
        attacks.append((onset, pos))
        if passing is None:
            i = j + 1
            continue
        pass_onset: Fraction = end - run_value
        pm: int = pos_midi(passing)
        clean: bool = (
            bass_floor_midi <= pm < fig_floor_midi
            and inst_low <= pm <= inst_high
            and not _walk_parallel(
                pos_midi(pos), fig_at(onset), pm, fig_at(pass_onset))
            and not _walk_parallel(
                pm, fig_at(pass_onset), pos_midi(positions[j + 1]), fig_at(end))
        )
        if clean:
            attacks.append((pass_onset, passing))
        i = j + 1
    return attacks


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


def _emit_scaled(
    items: list[tuple[Fraction, Fraction, int, int]],
    pattern: list[tuple[int, Fraction]],
    bar_start: Fraction,
    bar_end: Fraction,
    bar_length: Fraction,
    pos_of_role: list[int],
    pos_midi,
) -> None:
    """Lay one bar of a (role, nominal-duration) pattern onto *items*,
    scaling nominal whole-note durations to the actual bar length. The final
    note is clamped so the figure never spills past the barline (defensive:
    odd metres / rounding)."""
    t: Fraction = bar_start
    for role, nominal in pattern:
        if t >= bar_end:
            break
        dur: Fraction = min(nominal * bar_length, bar_end - t)
        pos: int = pos_of_role[role]
        items.append((t, dur, pos_midi(pos), (pos % 7) + 1))
        t += nominal * bar_length


def _render_arpeggio_span(
    spec: FigurationSpec,
    scoring: Scoring,
    bar_length: Fraction,
    harmonic_grid: HarmonicGrid,
    pattern_start: int,
) -> list[Note]:
    """The arpeggio family (prelude_full.md S1-S3): a voiced broken-chord figure
    in MIXED rhythm with an EMERGENT MELODY on top, the rhythm changing per
    section.

    Per bar the slot chord is voiced as a three-tone stack [anchor, mid, peak]
    above the bass (FIGURATION_CHORD_TONE_LADDER). The PEAK is chosen as the
    chord tone nearest the previous bar's peak, so a stepwise top line rises
    across the span instead of the octave-above-root that merely tracked the
    harmony (the old "runs of arpeggios"). The bar's figure rhythm is drawn
    from FIGURATION_FIGURE_RHYTHMS by a global cursor (*pattern_start* +
    the within-span phrase index) so no rhythm repeats in a piece (S3a); the
    bass walks the crotchet grid as a melodic line (_walking_bass) and
    _voice_bass_rhythm voices its RHYTHM from the line and the bar's harmonic
    function — running eighths through harmonic tension, breathing crotchets
    and sustained notes on stable bars (S3, bass redesigned).

    Parallel-clean by an IMPERFECT-ENDPOINT invariant (no per-bar guard): the
    bass is constant within the bar (oblique motion mid-bar), and the figure
    opens a span and closes EVERY bar on a chord tone IMPERFECT above that
    bar's bass. A boundary vertical that is a third/sixth can never be a
    parallel PERFECT, so neither the bar boundary nor the span<->cadence seam
    (whose cadence notes are rendered elsewhere) can clash — and this holds for
    the S2 voice-led bass, which moves through inversions rather than re-rooting
    one root."""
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

        # S3: this bar's figure rhythm — a fresh, unused pattern per section
        # (the global cursor never repeats within a piece).
        pattern_idx: int = pattern_start + (bar - spec.start_bar) // FIGURATION_PHRASE_BARS
        assert pattern_idx < len(FIGURATION_FIGURE_RHYTHMS), (
            f"figure-rhythm vocabulary exhausted at section {pattern_idx} "
            f"(have {len(FIGURATION_FIGURE_RHYTHMS)}): this prelude has more "
            f"sections than distinct rhythms. Add patterns to "
            f"FIGURATION_FIGURE_RHYTHMS or raise FIGURATION_PHRASE_BARS."
        )
        fig_start: int = len(raw[upper_voice])
        _emit_scaled(
            items=raw[upper_voice],
            pattern=list(FIGURATION_FIGURE_RHYTHMS[pattern_idx]),
            bar_start=bar_start, bar_end=bar_end, bar_length=bar_length,
            pos_of_role=tones, pos_midi=pos_midi,
        )
        bar_fig: list[tuple[Fraction, Fraction, int, int]] = raw[upper_voice][fig_start:]

        # The bass WALKS the crotchet grid every bar (the accepted S3c melodic
        # line); _voice_bass_rhythm then voices its RHYTHM from the line and the
        # bar's harmonic function — running eighths on a driving bar, breathing
        # crotchets / sustained notes on a stable one.
        bass_onsets: list[Fraction] = []
        t: Fraction = bar_start
        while t < bar_end:
            bass_onsets.append(t)
            t += FIGURATION_BASS_BEAT_VALUE
        # Strong beats fall on the half-bar grid (beats 1 and 3 in 4/4).
        half: Fraction = bar_length / 2
        is_strong: list[bool] = [
            (o - bar_start) % half == 0 for o in bass_onsets
        ]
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
        positions: list[int] = _walking_bass(
            onsets=bass_onsets, is_strong=is_strong, anchor_pos=bass_pos,
            next_anchor_pos=next_anchor_pos, chord_root_pos=lower_base_pos,
            close_midi=pos_midi(upper_base_pos + close_off),
            fig_at=fig_at, fig_floor_midi=fig_lo,
            bass_floor_midi=bass_floor_midi,
            inst_low=bass_inst.sounding_low, inst_high=bass_inst.sounding_high,
            pos_midi=pos_midi,
        )
        # The bar runs (eighths) on a driving function or as the drive into a
        # cadence (its last bar); otherwise it breathes (crotchets / sustains).
        is_pre_cadence: bool = bar == spec.start_bar + spec.bars - 1
        drive: bool = (
            slot.function in FIGURATION_BASS_DRIVE_FUNCTIONS or is_pre_cadence
        )
        attacks: list[tuple[Fraction, int]] = _voice_bass_rhythm(
            positions=positions, onsets=bass_onsets,
            next_anchor_pos=next_anchor_pos, drive=drive, fig_at=fig_at,
            fig_floor_midi=fig_lo, bass_floor_midi=bass_floor_midi,
            inst_low=bass_inst.sounding_low, inst_high=bass_inst.sounding_high,
            pos_midi=pos_midi,
        )
        for k, (onset, pos) in enumerate(attacks):
            nxt_onset: Fraction = (
                attacks[k + 1][0] if k + 1 < len(attacks) else bar_end
            )
            raw[lower_voice].append((
                onset, nxt_onset - onset, pos_midi(pos), (pos % 7) + 1,
            ))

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
