"""Figuration content generator -- the prelude body (figure over bass).

The non-imitative sibling of episode_renderer. Where the episode
renderer sequences a subject-derived PairedSkeleton into co-equal
counterpoint, this realises a single generic broken-chord figure over a
supporting bass directly from the progression-driven harmonic grid
(docs/Tier3_Design/prelude_probe.md S4.5, PD-6). The two fairness fixes
of Probe 1 live here and in harmonic_planner._figuration_bar_proto: the
harmony is a goal-directed progression (not #0061's transposition
sequence) and the texture is figure/accompaniment (not the
invention-episode co-equal pair).

Determinism (A005): every pitch is a direct function of the grid and the
fixed figure constants -- no RNG. Chromatic spelling is the same grid-
driven spell_lines the other renderers use, so dominant-prep leading
tones and secondary dominants colour the figure for free.
"""

import logging
from dataclasses import dataclass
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
    FIGURATION_MELODY_TROUGH_INDICES,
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
from figuration._emit import spell_and_emit
from figuration._skeleton import PosMidi, key_pos_midi, voice_base_pos
from theory.grid_harmony import slot_at
from theory.harmony import parse_key
from theory.metre import is_strong_beat_onset
from tracer import NULL_TRACER, Tracer

# render_figuration is the public entry. _walk_parallel is a private helper but
# is imported by name from the sibling figuration-family renderers (gait,
# ground) and a delegation test; __all__ governs only `import *`, so those
# explicit cross-module imports are unaffected. The per-bar register primitives
# (_root_degree_in_frame, _voice_octave) now live in _skeleton.
__all__: list[str] = ["render_figuration"]

logger: logging.Logger = logging.getLogger(__name__)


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


@dataclass(frozen=True)
class _LineRoles:
    """The per-span register-role binding (finding #0072). The FIGURE rides one
    register and the WALK the complementary one; which voice INDEX each maps to
    is fixed here so voice 0 stays above voice 1 (L004) whichever leads.

    soprano-leads (the default, byte-identical): figure in the HIGH register =
    voice 0; walk in the LOW register = voice 1. bass-leads: figure in the LOW
    register = voice 1; walk in the HIGH register = voice 0. ``fig_is_upper`` is
    the vertical sense the producers and guards read (the figure on top, or the
    walk on top)."""
    fig_voice:     int   # voice index carrying the running figure
    walk_voice:    int   # voice index carrying the slow melodic line
    fig_target:    int   # register target (MIDI) for the figure's base octave
    walk_target:   int   # register target (MIDI) for the walk's base octave
    fig_is_upper:  bool  # True: figure above walk (soprano-leads); False: below


def _line_roles(spec: FigurationSpec) -> _LineRoles:
    """Resolve the span's register-role binding from ``spec.lead_role``. Voice
    ``spec.lead_voice`` is the historical figuring voice (always the HIGH-register
    voice in the keyboard scoring); ``1 - lead_voice`` is its pair. The figure
    rides the HIGH-register voice when the soprano leads and the LOW-register
    voice when the bass leads, so the higher-sounding line is always
    ``lead_voice`` (voice 0) -- no crossing."""
    upper_voice: int = spec.lead_voice
    lower_voice: int = 1 - upper_voice
    if spec.lead_role == "bass":
        return _LineRoles(
            fig_voice=lower_voice, walk_voice=upper_voice,
            fig_target=FIGURATION_LOWER_TARGET_MIDI,
            walk_target=FIGURATION_UPPER_TARGET_MIDI,
            fig_is_upper=False,
        )
    return _LineRoles(
        fig_voice=upper_voice, walk_voice=lower_voice,
        fig_target=FIGURATION_UPPER_TARGET_MIDI,
        walk_target=FIGURATION_LOWER_TARGET_MIDI,
        fig_is_upper=True,
    )


def _bar_base_positions(
    bar: int,
    roles: _LineRoles,
    scoring: Scoring,
    bar_length: Fraction,
    harmonic_grid: HarmonicGrid,
    frame_key: str,
    max_offset: int,
) -> tuple[HarmonicSlot, int, int]:
    """The bar's slot and the FIGURE / WALK diatonic base positions
    (octave * 7 + root degree - 1), each voice's octave chosen near its register
    target. The figure carries the whole arpeggio span (``max_offset``); the walk
    is a single line (offset 0). Shared by both figure families; the register
    role (which line is higher) is owned by *roles* (finding #0072)."""
    bar_start: Fraction = (bar - 1) * bar_length
    slot: HarmonicSlot = slot_at(grid=harmonic_grid, onset=bar_start)
    return (
        slot,
        voice_base_pos(
            slot=slot, frame_key=frame_key,
            target_midi=roles.fig_target, max_offset=max_offset,
            inst_low=scoring.assignments[roles.fig_voice].sounding_low,
            inst_high=scoring.assignments[roles.fig_voice].sounding_high,
        ),
        voice_base_pos(
            slot=slot, frame_key=frame_key,
            target_midi=roles.walk_target, max_offset=0,
            inst_low=scoring.assignments[roles.walk_voice].sounding_low,
            inst_high=scoring.assignments[roles.walk_voice].sounding_high,
        ),
    )


def _spell_chord_tone(natural_midi: int, slot: HarmonicSlot) -> int:
    """Raise a natural chord-tone MIDI by a semitone where the slot warrants
    it (a leading tone under a functioning dominant -- the OD-1/B2 chord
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
    tracer: Tracer = NULL_TRACER,
) -> list[Note]:
    """Render one figuration span to Notes (figure over bass), in the
    family the lock selects (Probe 2 / prelude_probe.md S5).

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
            harmonic_grid=harmonic_grid, tracer=tracer,
        )
    return _render_arpeggio_span(
        spec=spec, scoring=scoring, bar_length=bar_length, metre=metre,
        harmonic_grid=harmonic_grid, tracer=tracer,
    )


def _imperfect_above(upper_midi: int, bass_midi: int) -> bool:
    """True if *upper_midi* sits an imperfect consonance (a third/sixth -- not a
    unison/octave/fifth) above *bass_midi*. The figure's boundary notes must
    satisfy this so a seam can never be a parallel PERFECT (D013)."""
    return (upper_midi - bass_midi) % 12 not in PIECE_PERFECT_SEMITONE_CLASSES


def _bass_line_pos(
    root_base_pos: int,
    prev_bass_midi: int | None,
    seed_target_midi: int,
    floor_midi: int,
    ceil_midi: int,
    inst_low: int,
    inst_high: int,
    pos_midi,
) -> int:
    """The bar's WALK anchor (prelude_full.md S2): the chord tone -- root, 3rd or
    5th, in any octave -- nearest the previous walk note, so the line walks by step
    (an alternating-inversion sequence line) instead of leaping with the root.
    Kept on the instrument and inside the walk's register window (floor_midi,
    ceil_midi) -- its side of the figure (no crossing, finding #0072); the first
    bar seeds from *seed_target_midi* (the walk's register target).

    The window is [floor_midi, ceil_midi): the figure sits on the other side of
    it, so confining the anchor here keeps voice 0 above voice 1 whichever leads."""
    target: int = (
        prev_bass_midi if prev_bass_midi is not None else seed_target_midi
    )
    best_pos: int | None = None
    best_dist: int | None = None
    for inv in FIGURATION_BASS_INVERSION_OFFSETS:
        for oct_shift in range(-2, 3):
            pos: int = root_base_pos + inv + 7 * oct_shift
            m: int = pos_midi(pos)
            if m < inst_low or m > inst_high or m >= ceil_midi or m < floor_midi:
                continue
            # Prefer the root: it only inverts when an inversion is closer than
            # the root by more than the bias (so the harmony keeps its bass).
            dist: int = abs(m - target) + (0 if inv == 0 else FIGURATION_BASS_ROOT_BIAS)
            if best_dist is None or dist < best_dist:
                best_dist, best_pos = dist, pos
    assert best_pos is not None, (
        f"no walk chord tone fits the register [{inst_low}, {inst_high}) "
        f"inside [{floor_midi}, {ceil_midi})"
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
    walk_low_midi: int,
    walk_high_midi: int,
    inst_low: int,
    inst_high: int,
    allow_repeat: bool,
    pos_midi,
) -> int | None:
    """The first candidate position that is on the instrument, inside the walk's
    register window [walk_low_midi, walk_high_midi) (its side of the figure -- no
    crossing, finding #0072), does not re-strike *prev_m* (unless *allow_repeat*
    -- the last-resort pass), forms no parallel perfect with the figure (D013),
    and -- at the bar's last onset -- is not a perfect interval from the figure's
    closing note (the imperfect-seam invariant). Returns None if every candidate
    is refused.

    The window [low, high) is the figure's spacing band on whichever side the
    walk sits: below the figure when the soprano leads, above it when the bass
    leads. The parallel and seam checks are interval-class predicates (mod 12),
    so they hold whichever line is on top -- the only thing the register role
    flips is the window."""
    for c in cands:
        m: int = pos_midi(c)
        if m < inst_low or m > inst_high or m >= walk_high_midi or m < walk_low_midi:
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
    fig_before,
    walk_low_midi: int,
    walk_high_midi: int,
    inst_low: int,
    inst_high: int,
    pos_midi,
) -> list[int]:
    """A NON-STALLING walking line pitch for each engine onset (finding #0073):
    the bar's rhythm comes from the partition engine; this lays the melodic line
    over it. The first onset takes the bar anchor; STRONG onsets take a chord
    tone (root/3rd/5th), WEAK onsets a passing step, the LAST onset the step
    approach to the next bar's anchor.

    The line NEVER re-strikes a pitch to fill time (the rejected stall): it
    always moves by step/neighbour, ranging the register as needed so a fast
    passage has somewhere to go. Equal pitches are refused first and only
    admitted as a last resort if every move is otherwise illegal. Parallel- and
    seam-cleanliness are enforced at source (_first_legal_bass), never repaired.

    The walk's register window [walk_low_midi, walk_high_midi) is its side of the
    figure -- below when the soprano leads, above when the bass leads (finding
    #0072). The candidate shapes are register-agnostic (octaves about the chord
    root, step neighbours about the previous note), so the same generator serves
    either side; only the window flips."""
    chord_offsets: tuple[int, ...] = (0, 2, 4)  # root, 3rd, 5th
    positions: list[int] = [anchor_pos]
    n: int = len(onsets)
    nxt_m: int = pos_midi(next_anchor_pos)
    for k in range(1, n):
        prev: int = positions[-1]
        prev_m: int = pos_midi(prev)
        # The prior figure pitch the checker pairs against the walk note sustained
        # into onsets[k] is the figure note IMMEDIATELY before onsets[k], not the
        # one at the walk's previous onset (they differ only when the walk sustains
        # across intervening figure attacks -- the sustain-leak the guard must close
        # to agree with the checker, #0099). Contiguous walk/figure onsets make
        # this equal to fig_at(onsets[k-1]), so the soprano-led corpus is unchanged.
        pf: int = fig_before(onsets[k])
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
            # Weak onsets step from the previous note -- prev itself is excluded
            # so a passing tone always MOVES (the non-stalling rule).
            target_m: float = prev_m + (nxt_m - prev_m) / (n - k)
            cands = sorted(
                {prev - 2, prev - 1, prev + 1, prev + 2},
                key=lambda p: abs(pos_midi(p) - target_m),
            )
        chosen: int | None = _first_legal_bass(
            cands=cands, prev_m=prev_m, pf=pf, tf=tf, last=last,
            close_midi=close_midi, walk_low_midi=walk_low_midi,
            walk_high_midi=walk_high_midi, inst_low=inst_low,
            inst_high=inst_high, allow_repeat=False, pos_midi=pos_midi,
        )
        if chosen is None:
            chosen = _first_legal_bass(
                cands=cands, prev_m=prev_m, pf=pf, tf=tf, last=last,
                close_midi=close_midi, walk_low_midi=walk_low_midi,
                walk_high_midi=walk_high_midi, inst_low=inst_low,
                inst_high=inst_high, allow_repeat=True, pos_midi=pos_midi,
            )
        positions.append(chosen if chosen is not None else prev)
    return positions


def _span_open_voicing(
    fig_base_pos: int,
    walk_base_pos: int,
    ladder: tuple[int, ...],
    peak_indices: tuple[int, ...],
    fig_is_upper: bool,
    walk_target_midi: int,
    inst_low: int,
    inst_high: int,
    pos_midi,
) -> tuple[int, int]:
    """The first bar of a span: pick (walk_pos, peak_offset) whose downbeat
    vertical (figure peak vs walk anchor) is IMPERFECT -- so the cadence -> span
    seam can never be a parallel perfect whatever the cadence played -- AND within
    the spacing ceiling, with the walk on its side of the figure peak (no
    crossing). Preference: the most outward peak (the brightest top when the
    figure leads, the deepest bottom when the bass leads), then a walk anchor near
    its register target. Brute-forced over the chord-tone inversions and the peaks
    (a handful of combinations), deterministic.

    Register-role generalised (finding #0072): when the figure is the upper line
    the walk anchor must sit BELOW the figure's lowest tone; when the figure is the
    lower line the walk sits ABOVE its highest tone (the figure's INNER edge facing
    the walk -- its whole arpeggio span stays on its side, no crossing whichever
    close is later chosen). ``walk_target_midi`` is the walk voice's register
    target; its octave is searched on the walk instrument [inst_low, inst_high]."""
    # The figure's edge facing the walk: its lowest tone (offset 0) when it leads
    # from above -- the soprano-leads cap, byte-identical -- its highest tone
    # (max ladder offset) when it leads from below.
    edge_midi: int = (
        pos_midi(fig_base_pos) if fig_is_upper
        else pos_midi(fig_base_pos + max(ladder))
    )
    best: tuple[tuple[int, int], int, int] | None = None
    for peak_i in peak_indices:
        peak_off: int = ladder[peak_i]
        pk: int = pos_midi(fig_base_pos + peak_off)
        for inv in FIGURATION_BASS_INVERSION_OFFSETS:
            for oct_shift in range(-2, 3):
                wpos: int = walk_base_pos + inv + 7 * oct_shift
                wm: int = pos_midi(wpos)
                if wm < inst_low or wm > inst_high:
                    continue
                if fig_is_upper and wm >= edge_midi:
                    continue
                if not fig_is_upper and wm <= edge_midi:
                    continue
                hi_m: int = pk if fig_is_upper else wm
                lo_m: int = wm if fig_is_upper else pk
                if hi_m - lo_m > PIECE_MAX_SPACING_SEMITONES or not _imperfect_above(hi_m, lo_m):
                    continue
                # Prefer the most OUTWARD figure peak (brightest top when the
                # figure leads from above, deepest bottom when from below), then a
                # walk anchor near its register target.
                peak_key: int = pk if fig_is_upper else -pk
                key: tuple[int, int] = (peak_key, -abs(wm - walk_target_midi))
                if best is None or key > best[0]:
                    best = (key, wpos, peak_off)
    assert best is not None, "no clean span-open voicing fits the register"
    return best[1], best[2]


def _render_arpeggio_span(
    spec: FigurationSpec,
    scoring: Scoring,
    bar_length: Fraction,
    metre: tuple[int, int],
    harmonic_grid: HarmonicGrid,
    tracer: Tracer = NULL_TRACER,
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
    bar on a chord tone IMPERFECT against the walk note sounding with it, so the
    bar boundary and the span<->cadence seam can never be a parallel PERFECT; the
    walking line additionally refuses, at source, any onset that would form a
    parallel perfect with the figure (D013) -- prevention, never repair.

    Figure-trading (finding #0072): which REGISTER carries the figure is owned by
    ``spec.lead_role`` via ``_line_roles``. The default ("soprano") runs the
    figure HIGH (voice 0) over the slow line LOW (voice 1) -- byte-identical to the
    pre-trade engine. With ``lead_role == "bass"`` the figure runs LOW (voice 1)
    and the slow melodic line sings HIGH (voice 0); voice 0 still stays above
    voice 1 (L004), and every parallel/seam guard holds whichever line leads
    because it is an interval-class (mod-12) predicate, not a register test."""
    roles: _LineRoles = _line_roles(spec=spec)
    fig_voice: int = roles.fig_voice
    walk_voice: int = roles.walk_voice
    frame_key: str = spec.from_key
    frame_tonic_pc: int = parse_key(key=frame_key)[0]
    ladder: tuple[int, ...] = FIGURATION_CHORD_TONE_LADDER
    max_offset: int = max(ladder)
    # The figure's emergent-melody extreme reaches AWAY from the slow line: the
    # ladder's high end when the figure leads from above, its low end from below
    # (finding #0072). The role wave still opens on this extreme and closes on the
    # imperfect anchor nearest the slow line.
    peak_indices: tuple[int, ...] = (
        FIGURATION_MELODY_PEAK_INDICES if roles.fig_is_upper
        else FIGURATION_MELODY_TROUGH_INDICES
    )
    walk_inst = scoring.assignments[walk_voice]
    pos_midi: PosMidi = key_pos_midi(key=frame_key)

    # (onset, duration, natural-midi, degree) per voice, before spelling.
    raw: dict[int, list[tuple[Fraction, Fraction, int, int]]] = {
        fig_voice: [], walk_voice: [],
    }
    prev_peak_midi: int | None = None
    prev_walk_midi: int | None = None

    for bar in range(spec.start_bar, spec.start_bar + spec.bars):
        bar_start: Fraction = (bar - 1) * bar_length
        bar_end: Fraction = bar * bar_length
        slot, fig_base_pos, walk_base_pos = _bar_base_positions(
            bar=bar, roles=roles, scoring=scoring, bar_length=bar_length,
            harmonic_grid=harmonic_grid, frame_key=frame_key,
            max_offset=max_offset,
        )

        # S2: a voice-led walk (the chord tone nearest the previous walk note) and
        # the emergent-melody peak (nearest the previous peak). A span's first
        # bar instead brute-forces an imperfect, spacing-safe opening voicing,
        # since it has no in-span predecessor and faces the cadence seam.
        if prev_peak_midi is None:
            walk_pos, peak_off = _span_open_voicing(
                fig_base_pos=fig_base_pos, walk_base_pos=walk_base_pos,
                ladder=ladder, peak_indices=peak_indices,
                fig_is_upper=roles.fig_is_upper, walk_target_midi=roles.walk_target,
                inst_low=walk_inst.sounding_low, inst_high=walk_inst.sounding_high,
                pos_midi=pos_midi,
            )
        else:
            walk_pos = _bass_line_pos(
                root_base_pos=walk_base_pos, prev_bass_midi=prev_walk_midi,
                seed_target_midi=roles.walk_target,
                floor_midi=(walk_inst.sounding_low if roles.fig_is_upper
                            else pos_midi(fig_base_pos + max_offset) + 1),
                ceil_midi=(pos_midi(fig_base_pos) if roles.fig_is_upper
                           else walk_inst.sounding_high + 1),
                inst_low=walk_inst.sounding_low, inst_high=walk_inst.sounding_high,
                pos_midi=pos_midi,
            )
            peak_idx: int = min(
                peak_indices,
                key=lambda i: abs(pos_midi(fig_base_pos + ladder[i]) - prev_peak_midi),
            )
            peak_off: int = ladder[peak_idx]
        walk_midi: int = pos_midi(walk_pos)
        prev_peak_midi = pos_midi(fig_base_pos + peak_off)

        # The figure CLOSES (and the bar's inner anchor is) the chord tone nearest
        # the walk that is IMPERFECT against this bar's walk note -- the parallel
        # invariant, generalised to either register role. When the figure leads
        # from above the anchor is the LOWEST such tone (the close reaches DOWN
        # toward the walk); from below it is the HIGHEST (the close reaches UP).
        # mid is the chord tone between the anchor and the peak.
        imperfect_offs: list[int] = [
            o for o in ladder
            if _imperfect_above(
                max(pos_midi(fig_base_pos + o), walk_midi),
                min(pos_midi(fig_base_pos + o), walk_midi),
            )
        ]
        assert imperfect_offs, (
            f"no figure chord tone is imperfect against the walk at bar {bar}"
        )
        close_off: int = min(imperfect_offs) if roles.fig_is_upper else max(imperfect_offs)
        if roles.fig_is_upper:
            mid_off: int = max(
                (o for o in ladder if close_off < o < peak_off), default=close_off,
            )
        else:
            mid_off = min(
                (o for o in ladder if peak_off < o < close_off), default=close_off,
            )
        tones: list[int] = [
            fig_base_pos + close_off,
            fig_base_pos + mid_off,
            fig_base_pos + peak_off,
        ]
        prev_walk_midi = walk_midi

        # Arc + drive: density rises toward the span's cadence and on a driving
        # harmony (a span's last bar always drives -- the approach to the close).
        # The lead figure's count moves with the arc; the bass takes the inverse.
        arc_pos: Fraction = Fraction(bar - spec.start_bar, max(1, spec.bars - 1))
        is_pre_cadence: bool = bar == spec.start_bar + spec.bars - 1
        drive: bool = slot.function in FIGURATION_DRIVE_FUNCTIONS or is_pre_cadence

        # The FIGURE rhythm -- COMPUTED from the budget -- then this bar's
        # broken-chord shape (the role wave: open on the peak -- the outward
        # extreme -- close on the anchor -- the chord tone IMPERFECT against the
        # slow line -- so the figure's outward note is the emergent melody and the
        # seam is parallel-clean whichever register leads).
        s_count: int = soprano_note_count(
            arc_pos=arc_pos, metre=metre, bar_length=bar_length,
        )
        s_durs: list[Fraction] = choose_soprano_rhythm(
            bar_length=bar_length, metre=metre, zone_onset=bar_start, count=s_count,
        )
        wave_roles: list[int] = [
            FIGURATION_FIGURE_ROLE_WAVE[i % len(FIGURATION_FIGURE_ROLE_WAVE)]
            for i in range(len(s_durs))
        ]
        wave_roles[0] = 2  # open on the peak (the outward extreme)
        if len(wave_roles) > 1:
            wave_roles[-1] = 0  # close on the anchor (imperfect against the slow line)
        fig_start: int = len(raw[fig_voice])
        t: Fraction = bar_start
        for role, dur in zip(wave_roles, s_durs):
            pos: int = tones[role]
            raw[fig_voice].append((t, dur, pos_midi(pos), (pos % 7) + 1))
            t += dur
        bar_fig: list[tuple[Fraction, Fraction, int, int]] = raw[fig_voice][fig_start:]

        # The next bar's walk anchor -- the walk's target, and the contour
        # distance (diatonic steps) that sizes the run.
        if bar + 1 < spec.start_bar + spec.bars:
            _ns, next_fb, next_wb = _bar_base_positions(
                bar=bar + 1, roles=roles, scoring=scoring, bar_length=bar_length,
                harmonic_grid=harmonic_grid, frame_key=frame_key,
                max_offset=max_offset,
            )
            next_anchor_pos: int = _bass_line_pos(
                root_base_pos=next_wb, prev_bass_midi=walk_midi,
                seed_target_midi=roles.walk_target,
                floor_midi=(walk_inst.sounding_low if roles.fig_is_upper
                            else pos_midi(next_fb + max_offset) + 1),
                ceil_midi=(pos_midi(next_fb) if roles.fig_is_upper
                           else walk_inst.sounding_high + 1),
                inst_low=walk_inst.sounding_low, inst_high=walk_inst.sounding_high,
                pos_midi=pos_midi,
            )
        else:
            next_anchor_pos = walk_pos

        def fig_at(when: Fraction, _bf=bar_fig) -> int:
            cur: int = _bf[0][2]
            for onset, _d, midi, _g in _bf:
                if onset > when:
                    break
                cur = midi
            return cur

        def fig_before(when: Fraction, _bf=bar_fig) -> int:
            """The figure pitch sounding IMMEDIATELY before *when* -- the last
            figure onset STRICTLY less than *when* (the bar's first figure note if
            none precedes). This is the figure pitch the checker pairs against the
            walk note that the walk is SUSTAINING into *when*: the parallel guard
            must see the same prior vertical the checker does, or a parallel that
            forms while the figure attacks UNDER a sustained walk note slips past
            the guard and only the checker catches it (the #0023/#0028 sustain-leak
            class, now reachable on the bass-led walk whose sparser line sustains
            across several figure attacks, #0099). For a walk onset contiguous with
            a figure onset this equals fig_at(prev walk onset), so the soprano-led
            corpus is unaffected."""
            cur: int = _bf[0][2]
            for onset, _d, midi, _g in _bf:
                if onset >= when:
                    break
                cur = midi
            return cur

        fig_lo: int = min(m for _o, _d, m, _g in bar_fig)
        fig_hi: int = max(m for _o, _d, m, _g in bar_fig)
        # The walk's register window -- its side of the figure within the spacing
        # ceiling (finding #0072). Below the figure when it leads from above (the
        # historical band), above the figure when it leads from below.
        if roles.fig_is_upper:
            walk_low_midi: int = max(
                walk_inst.sounding_low, fig_hi - PIECE_MAX_SPACING_SEMITONES,
            )
            walk_high_midi: int = fig_lo
        else:
            walk_low_midi = fig_hi + 1
            walk_high_midi = min(
                walk_inst.sounding_high + 1, fig_lo + PIECE_MAX_SPACING_SEMITONES + 1,
            )

        # The WALK rhythm -- the figure's COMPLEMENT: an inverse-density band,
        # floored to cover the contour to the next anchor, from which the most
        # rhythmically complementary partition is chosen (it runs where the figure
        # sustains, sustains where it runs). The walk then lays a non-stalling
        # melodic line over those onsets.
        contour_steps: int = abs(next_anchor_pos - walk_pos)
        tension: int = harmonic_tension(
            root_pc=slot.root_pc, tonic_pc=frame_tonic_pc,
        )
        band: tuple[int, int] = bass_note_band(
            soprano_count=s_count, drive=drive, tension=tension,
            contour_steps=contour_steps, metre=metre, bar_length=bar_length,
            variety_index=(None if roles.fig_is_upper else bar - spec.start_bar),
        )
        # When the bass leads, the SLOW upper walk takes this complement every
        # bar; pass the bar index so a flat stretch rotates the walk's rhythm
        # instead of freezing it (finding #0072). The soprano-led path passes
        # None -- its engraved bytes are unchanged.
        b_durs: list[Fraction] = choose_bass_rhythm(
            bar_length=bar_length, metre=metre, zone_onset=bar_start,
            band=band, soprano_durations=s_durs,
            variety_index=(None if roles.fig_is_upper else bar - spec.start_bar),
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
            onsets=bass_onsets, is_strong=is_strong, anchor_pos=walk_pos,
            next_anchor_pos=next_anchor_pos, chord_root_pos=walk_base_pos,
            close_midi=bar_fig[-1][2], fig_at=fig_at, fig_before=fig_before,
            walk_low_midi=walk_low_midi,
            walk_high_midi=walk_high_midi,
            inst_low=walk_inst.sounding_low, inst_high=walk_inst.sounding_high,
            pos_midi=pos_midi,
        )
        # Emit, coalescing consecutive equal pitches into ONE sustained note (a
        # held bass, never a re-articulation) -- the sole place a repeat becomes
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
            raw[walk_voice].append(
                (onset, end - onset, pos_midi(bpos), (bpos % 7) + 1),
            )
            k = j + 1

    tracer.trace_decision(
        f"L2f Figuration bars {spec.start_bar}-"
        f"{spec.start_bar + spec.bars - 1} in {frame_key}: arpeggio "
        f"figure ({spec.lead_role}-led) with emergent melody (v{fig_voice}) over "
        f"voice-led walk (v{walk_voice})"
    )

    # Coordinated chromatic spelling over both lines against the grid, then
    # emit canonically-sorted Notes (the shared figuration-family tail).
    notes: list[Note] = spell_and_emit(raw=raw, harmonic_grid=harmonic_grid)

    # The bass rhythm is COMPUTED never to stall; this guard detects a regression
    # at source (D010, #0073) -- the budget should make it unreachable.
    stalls: list[str] = figuration_bass_rhythm_faults(
        notes=notes, spec=spec, bar_length=bar_length,
    )
    assert not stalls, (
        "figuration bass stalled despite the computed-rhythm budget -- fix the "
        f"budget/walk in rhythm_budget.py, not here (#0073): {stalls}"
    )
    return notes


def _render_chromatic_span(
    spec: FigurationSpec,
    scoring: Scoring,
    bar_length: Fraction,
    harmonic_grid: HarmonicGrid,
    tracer: Tracer = NULL_TRACER,
) -> list[Note]:
    """The chromatic family (Probe 2, S5.2): each weak eighth is the
    chromatic LOWER NEIGHBOUR of the next chord tone (a semitone below it,
    resolving up by step). Final MIDI is computed directly -- the explicit
    chromatic neighbours bypass spell_lines (whose chord-raise pass is
    applied inline to chord tones via _spell_chord_tone). Every chromatic
    neighbour resolves by a semitone to a licit chord tone, so the figural
    chromatic warrant (amended L010) licenses it; the neighbours fall on
    weak beats, so no strong-beat dissonance arises."""
    # The chromatic family is a held-bass texture (one bass note per bar): it has
    # no walking line to trade with, so figure-trading (finding #0072) does not
    # apply. A "bass"-led request here is a planning error -- the figure would
    # cross a static bass -- so assert rather than silently mis-voice.
    assert spec.lead_role == "soprano", (
        f"the chromatic figure family has a held bass, not a trading walk; "
        f"lead_role must be 'soprano', got {spec.lead_role!r} -- only the "
        f"arpeggio family trades (finding #0072). Fix the figuration model."
    )
    roles: _LineRoles = _line_roles(spec=spec)
    upper_voice: int = roles.fig_voice
    lower_voice: int = roles.walk_voice
    frame_key: str = spec.from_key
    pos_midi: PosMidi = key_pos_midi(key=frame_key)
    max_offset: int = max(off for off, _n in FIGURATION_CHROMATIC_PATTERN)

    notes: list[Note] = []
    for bar in range(spec.start_bar, spec.start_bar + spec.bars):
        bar_start: Fraction = (bar - 1) * bar_length
        bar_end: Fraction = bar * bar_length
        slot, upper_base_pos, lower_base_pos = _bar_base_positions(
            bar=bar, roles=roles, scoring=scoring, bar_length=bar_length,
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
                natural_midi=pos_midi(pos),
                slot=slot,
            )
            midi: int = chord_tone - 1 if is_neighbour else chord_tone
            notes.append(Note(
                pitch=midi, onset=onset, duration=dur, voice=upper_voice,
                degree=(pos % 7) + 1,
            ))

        bass_midi: int = _spell_chord_tone(
            natural_midi=pos_midi(lower_base_pos),
            slot=slot,
        )
        notes.append(Note(
            pitch=bass_midi, onset=bar_start, duration=bar_end - bar_start,
            voice=lower_voice, degree=(lower_base_pos % 7) + 1,
        ))

    tracer.trace_decision(
        f"L2f Figuration bars {spec.start_bar}-"
        f"{spec.start_bar + spec.bars - 1} in {frame_key}: chromatic-neighbour "
        f"figure (v{upper_voice}) over held bass (v{lower_voice})"
    )
    notes.sort(key=lambda n: (n.onset, n.voice))
    return notes
